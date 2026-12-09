"""Verify saved Console pages for one target and one scoring dimension, offline."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys

from upload_eval_file import business_ok, gateway_ok


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def report_data(receipt):
    gateway = receipt.get("data", {})
    version = gateway.get("DataV2", {}) if isinstance(gateway, dict) else {}
    business = version.get("data", {}) if isinstance(version, dict) else {}
    require(all(gateway_ok(layer) for layer in (receipt, gateway, version, business))
            and business_ok(business) and isinstance(business.get("data"), dict),
            "网关或业务回执未成功")
    return business["data"]


def rows(folder, context, expected, k=None):
    prefix = "benchmark-" if "benchmarkCode" in context["request"] else "report-"
    if k is not None:
        prefix = f"aggregate-{k}-"
    page_count = max(1, (expected + 99) // 100)
    paths = list(folder.glob(f"{prefix}*.json"))
    require(len(paths) == page_count, f"{prefix} 的页数与应有的 {page_count} 页不符，请复核全套分页")
    for page in range(1, page_count + 1):
        path = folder / f"{prefix}{page}.json"
        with path.open(encoding="utf-8") as stream:
            receipt = json.load(stream)
        request = {**context["request"], "pageNum": page, "pageSize": 100}
        if k is not None:
            request.update(aggregateMetricType="PASS_AT_K", metricK=k)
        require(receipt.get("cookbookReport") == {**context, "request": request},
                f"{path.name} 与当前空间、任务、目标或分页不符")
        data = report_data(receipt)
        require(type(data.get("totalCount")) is int and data["totalCount"] == expected,
                f"{path.name} 的总数与冻结分母不符")
        require(data.get("pageNum", page) == page and data.get("pageSize", 100) == 100,
                f"{path.name} 的服务端页码或页大小不符")
        records = data["data"]
        require(isinstance(records, list) and len(records) == min(100, expected - (page - 1) * 100),
                f"{path.name} 的行数与本页位置不符")
        yield from records


def pass_at_k_matches(samples, passed, k, value):
    # The verified aggregate receipt uses the probability of at least one pass in k draws.
    if passed == 0:
        return value == 0
    if samples - passed < k:
        return value == 1
    all_failed = 1.0
    for i in range(k):
        all_failed *= (samples - passed - i) / (samples - i)
    expected = 1.0 - all_failed
    # Keep the wire value. Allow one adjacent binary64 value, not display precision.
    return math.nextafter(expected, 0.0) <= value <= math.nextafter(expected, 1.0)


def summarize(folder, scope, task_id, target, cases, samples, dimension, k=None):
    require(cases > 0 and samples > 0, "题数和采样次数须为正整数")
    require(k is None or (samples > 1 and 1 <= k <= samples), "聚合需要多次采样且 K 在有效范围内")
    context = {"scope": scope, "request": {"taskId": task_id, "evalTargetCode": target}}
    attempts = {}
    codes = set()
    for row in rows(folder, context, cases * samples):
        code, case, index = row["code"], row["evalDataCode"], row["sampleIndex"]
        require(isinstance(code, str) and code.strip() and code not in codes, "逐次报告含空或重复记录码")
        require(isinstance(case, str) and case.strip(), "逐次报告缺少原题键")
        require(type(index) is int and 1 <= index <= samples
                and type(row["sampleCount"]) is int and row["sampleCount"] == samples, "采样序号或次数不符")
        group = attempts.setdefault(case, {})
        require(index not in group, "同题采样序号重复")
        fields = [field for field in row["graderFields"] if field["key"] == dimension]
        require(len(fields) == 1, "原维度缺失或重复")
        field = fields[0]
        passed = field.get("isPassed")
        group[index] = passed if field.get("status") == "SUCCEED" and type(passed) is bool else None
        codes.add(code)
    require(len(attempts) == cases and all(len(group) == samples for group in attempts.values()),
            "题数或逐题采样分母不齐")
    details = {}
    for case, group in attempts.items():
        counts = Counter(group.values())
        details[case] = {"passed": counts[True], "notPassed": counts[False], "unscored": counts[None]}
    if k is not None:
        seen = set()
        for row in rows(folder, context, cases, k):
            case = row["evalDataCode"]
            require(case in details and case not in seen, "聚合报告原题重复或与逐次明细不匹配")
            seen.add(case)
            metrics = [metric for metric in row["metrics"] if metric["dimensionKey"] == dimension]
            require(len(metrics) == 1, "聚合报告缺少原维度或维度重复")
            metric = metrics[0]
            for record in (row, metric):
                require(record.get("aggregateMetricType") == "PASS_AT_K" and type(record.get("k")) is int
                        and record["k"] == k and type(record.get("sampleCount")) is int
                        and record["sampleCount"] == samples, "聚合指标类型、K 或采样次数不符")
            value = metric.get("value")
            if details[case]["unscored"]:
                require(value is None, "未全部评分的题目返回了数值，请复核当前版本")
            else:
                require(type(metric.get("passedCount")) is int and metric["passedCount"] == details[case]["passed"]
                        and type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1,
                        "聚合通过数或指标值与逐次明细不符")
                require(pass_at_k_matches(samples, metric["passedCount"], k, value),
                        "Pass@K 与逐次明细按已核版本复算的结果不符，请保留原回执并核对当前控制台版本")
            details[case]["passAtK"] = value
    return {"taskId": task_id, "target": target, "dimension": dimension, "cases": cases,
            "expectedAttempts": cases * samples, "attemptsRead": len(codes), "samplesPerCase": samples,
            "unscoredAttempts": sum(item["unscored"] for item in details.values()), "metricK": k, "byCase": details}


def check_benchmark(folder, scope, task_id, target, benchmark, level, cases):
    require(cases >= 0 and benchmark.strip(), "基准报告需要原库码及所选范围的冻结题数")
    request = {"taskId": task_id, "evalTargetCode": target, "benchmarkCode": benchmark}
    if level:
        request["levelPath"] = level
    codes = set()
    for row in rows(folder, {"scope": scope, "request": request}, cases):
        code = row.get("code")
        require(isinstance(code, str) and code.strip() and code not in codes, "基准报告记录码缺失或重复")
        codes.add(code)
    return {"taskId": task_id, "target": target, "benchmarkCode": benchmark, "levelPath": level,
            "expectedCases": cases, "recordsRead": len(codes)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", type=json.loads, required=True)
    parser.add_argument("--task-id", type=int, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--cases", type=int, required=True)
    parser.add_argument("--samples", type=int)
    kind = parser.add_mutually_exclusive_group(required=True)
    kind.add_argument("--dimension")
    kind.add_argument("--benchmark")
    parser.add_argument("--level-path", default="")
    parser.add_argument("--aggregate-k", type=int)
    args = parser.parse_args()
    try:
        if args.benchmark is not None:
            require(args.samples is None and args.aggregate_k is None, "基准报告只按原库和层级核对")
            result = check_benchmark(Path.cwd(), args.scope, args.task_id, args.target,
                                     args.benchmark, args.level_path, args.cases)
        else:
            require(args.samples is not None and not args.level_path, "自定义报告需要每题采样数和原维度")
            result = summarize(Path.cwd(), args.scope, args.task_id, args.target, args.cases,
                               args.samples, args.dimension, args.aggregate_k)
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        print(f"报告核对未通过（{exc}）", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
