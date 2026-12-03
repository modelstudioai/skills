"""从已有 Console 原始逐次分页核算单采样二值报告，按业务样本 ID 对照冻结的完全匹配基线。"""

import argparse
import json
import re
from pathlib import Path

from check_eval_handoff import reject_constant, summarize_ledger, unique_fields
from check_eval_report import report_data, require


PAGE_FIELDS = {"taskId", "evalTargetCode", "pageNum", "pageSize"}
BASELINE_KEYS = ("baseline", "冻结评测集与基座回执")


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_fields, parse_constant=reject_constant)


def documents(path):
    if path.is_dir():
        pages = sorted(path.glob("report-*.json"))
        require(pages, "归档目录中缺少 report-N.json")
        for page in pages:
            yield parse(page.read_text(encoding="utf-8"))
        return
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".md":
        blocks = re.findall(r"^```json[^\S\n]*\n(.*?)^```[^\S\n]*$", raw, re.M | re.S | re.I)
        require(blocks, "Markdown 回执缺少完整的 json 代码块")
        for block in blocks:
            yield parse(block)
    else:
        yield parse(raw)


def positive(value):
    return type(value) is int and value > 0


def text(value):
    return isinstance(value, str) and bool(value.strip())


def single(values, reason):
    require(len(values) == 1, reason)
    return next(iter(values))


def operations(doc, name):
    for key in (name, "zeldaEasy.broadscope-eval." + name):
        entries = doc.get(key, [])
        require(isinstance(entries, list), f"{name} 回执应为数组")
        yield from entries


def pages_in(doc):
    if "cookbookReport" in doc:
        archive = doc["cookbookReport"]
        origin = archive["scope"]
        scope = tuple(origin.get(key) for key in ("workspaceId", "profile", "site", "region"))
        require(all(map(text, scope)), "归档分页缺少空间、profile、站点或地域")
        yield scope, archive["request"], doc
    elif text(doc.get("workspace")):
        if "request" in doc and "reply" in doc:
            yield (doc["workspace"],), doc["request"]["reqDTO"], doc["reply"]
        for call in operations(doc, "modelEvalService.getEvalReport"):
            require(call.get("workspace", doc["workspace"]) == doc["workspace"],
                    "分页声明的工作空间与外层回执不匹配")
            yield (doc["workspace"],), call["request"]["reqDTO"], call["reply"]


def report_rows(pages):
    numbered = {}
    size = total = None
    for request, reply in pages:
        page, rows_per_page = request["pageNum"], request["pageSize"]
        require(positive(page) and positive(rows_per_page), "页码及页大小须为正整数")
        try:
            data = report_data(reply)
        except ValueError as error:
            raise ValueError(f"请重查第 {page} 页，{error}") from error
        count, rows = data.get("totalCount"), data.get("data")
        require(positive(count) and isinstance(rows, list), f"第 {page} 页缺少有效分母或逐行记录")
        for field, expected in (("pageNum", page), ("pageSize", rows_per_page)):
            require(positive(data.get(field, expected)) and data.get(field, expected) == expected,
                    f"第 {page} 页回执与请求分页不一致")
        require(total is None or (total, size) == (count, rows_per_page), "分页间的分母或页大小冲突")
        total, size = count, rows_per_page
        wanted = min(size, total - (page - 1) * size)
        require(wanted > 0 and len(rows) == wanted, f"第 {page} 页应收 {max(0, wanted)} 行，实收 {len(rows)} 行")
        if page in numbered:
            # JSON numbers and booleans must not compare equal in a repeated receipt.
            require(json.dumps(numbered[page], sort_keys=True) == json.dumps(rows, sort_keys=True),
                    f"同一报告第 {page} 页存在冲突回执")
        numbered[page] = rows
    next_page = 1
    for number in sorted(numbered):
        require(number == next_page, f"缺少第 {next_page} 页，请按原任务和目标补读")
        next_page += 1
    require(next_page > (total - 1) // size + 1, f"缺少第 {next_page} 页，请按原任务和目标补读")
    return [row for page in sorted(numbered) for row in numbered[page]]


def field(values, key):
    return single([v for v in values if v["key"] == key], "报告字段缺失或重复，请核对原维度与原分页")


def candidate_state(output, grade):
    score = grade.get("value")
    passed = grade.get("isPassed")
    if output.get("status") == "FAILED":
        require(output.get("error") and not output.get("value") and grade.get("status") == "FAILED"
                and type(score) is not bool and score in (None, "", 0, "0")
                and (passed is None or passed is False), "推理失败与原错误或评分回执冲突")
        return "inference_failed"
    require(output.get("status") == "SUCCEED" and not output.get("error") and text(output.get("value")),
            "推理状态或原始输出缺失")
    require(grade.get("status") == "SUCCEED" and not grade.get("error"), "评分尚未成功，请复核原维度")
    if "value" in grade:
        require(type(score) is not bool and score in (0, 1, "0", "1"), "需要二值评分 0 或 1")
        if "isPassed" in grade:
            require(passed is bool(int(score)), "评分值与通过标志冲突")
        passed = bool(int(score))
    require(type(passed) is bool, "评分缺少二值结果")
    return "correct" if passed else "incorrect"


def candidate_states(rows, dimension):
    states, native_ids, codes = {}, set(), set()
    for row in rows:
        require(type(row["sampleCount"]) is int and row["sampleCount"] == 1 and
                type(row["sampleIndex"]) is int and row["sampleIndex"] == 1, "仅支持每题单次采样的逐次记录")
        key = parse(field(row["evalSetFields"], "extra")["value"])["case_id"]
        require(text(key) and key not in states, "样本的业务 ID 缺失或重复")
        for seen, name in ((native_ids, "evalDataCode"), (codes, "code")):
            require(text(row.get(name)) and row[name] not in seen, "原题或逐次记录 ID 缺失或重复")
            seen.add(row[name])
        states[key] = candidate_state(field(row["actualOutputFields"], "output"),
                                      field(row["graderFields"], str(dimension)))
    return states


def baseline_states(baseline):
    states, evidence = {}, {}
    for sample in baseline["samples"]:
        key, gold, prediction = sample["case_id"], sample["gold"], sample["baseline"]
        error = sample["error"]
        require(text(key) and key not in states and text(gold), "基线业务 ID 缺失、重复或缺少金标")
        if error not in (None, ""):
            require(text(error) and prediction in (None, ""), "基线错误与预测值冲突")
            states[key] = "inference_failed"
        else:
            require(isinstance(prediction, str), "缺少基线预测且没有明确的推理失败回执")
            states[key] = "correct" if prediction == gold else "incorrect"
        evidence[key] = (gold, prediction, error)
    return states, evidence


def compare(docs, workspace=None, task_id=None, target=None, dimension=None, baseline=None):
    pages = [(scope, request, reply) for doc in docs for scope, request, reply in pages_in(doc)
             if set(request) == PAGE_FIELDS and (workspace is None or scope[0] == workspace)]
    if task_id is None:
        choices = {doc["comparison_task_id"] for doc in docs if "comparison_task_id" in doc
                   and (workspace is None or doc.get("workspace") == workspace)}
        task_id = single(choices or {req["taskId"] for _, req, _ in pages}, "请指定待核的唯一任务 --task-id")
    require(positive(task_id), "任务 ID 须为正整数")
    pages = [(scope, req, reply) for scope, req, reply in pages
             if positive(req["taskId"]) and req["taskId"] == task_id and (target is None or req["evalTargetCode"] == target)]
    scope, target = single({(scope, req["evalTargetCode"]) for scope, req, _ in pages},
                           "原始分页未唯一匹配空间、任务与目标，请核实 --workspace、--task-id、--target 及归档来源")
    require(text(target), "目标码缺失")
    workspace = scope[0]
    bundles = [doc for doc in docs if doc.get("workspace") == workspace]
    dimensions = model_id = None
    for bundle in bundles:
        for receipt in operations(bundle, "modelEvalService.get"):
            detail = report_data(receipt)
            if not positive(detail.get("id")) or detail["id"] != task_id:
                continue
            targets = detail["evaluationTaskConfig"]["graderTaskConfig"]["evalTargetList"]
            chosen = [t for t in targets if t.get("targetCode") == target]
            require(detail.get("status") == "FINISH" and len(chosen) == 1,
                    "任务详情与已完成的指定目标不匹配")
            recorded_model = chosen[0].get("config", {}).get("modelConfig", {}).get("modelId")
            if recorded_model is not None:
                require((text(recorded_model) or positive(recorded_model))
                        and (model_id is None or model_id == recorded_model), "同一任务目标的模型标识冲突")
                model_id = recorded_model
            if "比较用已发布模型" in bundle and bundle.get("comparison_task_id") == task_id:
                require(recorded_model == bundle["比较用已发布模型"],
                        "目标码与本次比较指定的已发布模型不匹配，请核对任务详情")
            ids = detail["dimensionIds"]
            require(isinstance(ids, list) and ids and all(positive(i) or text(i) for i in ids)
                    and len(set(map(str, ids))) == len(ids) and (dimensions is None or dimensions == ids),
                    "任务维度缺失、重复或存在冲突")
            dimensions = ids

    rows = report_rows([(req, reply) for _, req, reply in pages])
    if dimensions is None:
        dimensions = [grade["key"] for grade in rows[0]["graderFields"]]
    selected = [i for i in dimensions if dimension is None or str(i) == str(dimension)]
    dimension = single(selected, "请用 --dimension 指定原报告的唯一评分维度")
    states = candidate_states(rows, dimension)
    ledger = {k: {"candidate": state} for k, state in sorted(states.items())}
    comparison = {"task_id": task_id, "target_code": target, "dimension_id": dimension, "total": len(ledger),
                  "by_case": ledger, "candidate_correct": sum(s == "correct" for s in states.values()),
                  "candidate_failed_ids": [k for k in ledger if states[k] == "inference_failed"]}

    baselines = [bundle[key] for bundle in bundles if bundle.get("comparison_task_id", task_id) == task_id
                 for key in BASELINE_KEYS if key in bundle]
    if baseline is not None:
        require("workspace" in baseline, "外部冻结基线缺少工作空间")
        baselines.append(baseline)
    baseline_ledger = frozen = None
    for original in baselines:
        bound_task = original.get("comparison_task_id", task_id)
        require(original.get("workspace", workspace) == workspace and positive(bound_task) and bound_task == task_id,
                "冻结基线与原工作空间或比较任务不匹配")
        observed, evidence = baseline_states(original)
        require(observed.keys() == ledger.keys(), "冻结基线与候选报告的业务样本 ID 未一一对应")
        require(frozen is None or evidence == frozen, "同一比较出现冲突的冻结基线")
        baseline_ledger, frozen = observed, evidence
    if baseline_ledger is not None:
        for key in ledger:
            ledger[key]["baseline"] = baseline_ledger[key]
        comparison.update(summarize_ledger(ledger))
    return {"workspace": workspace, "comparison": comparison}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", nargs="+", type=Path, help="原始 JSON、带 json 代码块的 Markdown 或报告归档目录")
    parser.add_argument("--workspace")
    parser.add_argument("--task-id", type=int)
    parser.add_argument("--target")
    parser.add_argument("--dimension")
    parser.add_argument("--baseline", type=Path, help="含 workspace、samples 的同条件完全匹配冻结基线 JSON")
    args = parser.parse_args()
    try:
        docs = [d for path in args.receipts for obj in documents(path)
                for d in (obj if isinstance(obj, list) else [obj])]
        require(all(isinstance(d, dict) for d in docs), "原始回执须为 JSON 对象")
        baseline = parse(args.baseline.read_text(encoding="utf-8")) if args.baseline else None
        result = compare(docs, args.workspace, args.task_id, args.target, args.dimension, baseline)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    except (KeyError, IndexError, TypeError, AttributeError):
        parser.exit(1, "回执字段缺失或结构不符，请按原任务和维度核对来源。\n")
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
