"""Generate one offline, self-contained report from read-only bl queries."""

import argparse
from datetime import date, timedelta
import json
from pathlib import Path
from bl_read import check_period, number, output, pages, preflight, read, run, window


def change(current, previous):
    if current is None or not previous or previous < 0:
        return None
    return round((current - previous) * 100 / previous, 2)


def dates(start, end):
    first = date.fromisoformat(start)
    return [
        str(first + timedelta(days=offset))
        for offset in range((date.fromisoformat(end) - first).days + 1)
    ]


def series(rows, days, billing):
    table = {}
    for row in rows:
        stamp = row["period"].replace("-", "")
        key = date.fromisoformat(f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:]}").isoformat()
        if key in table or key not in days:
            raise ValueError("趋势日期重叠或越界")
        value = row.get("total")
        if billing and value is not None:
            value = value.get("amount")
        table[key] = float(number(value)) if value is not None else None
    return [table.get(day) for day in days]


def billing_total(data, expected=None):
    total = data.get("costTotals") or {}
    amount = number(total.get("amount"))
    currency = total.get("currency") or None
    # Unbilled dates can legitimately have no currency. A net zero with
    # nonzero components is different: do not silently combine unknown units.
    groups = data.get("groupByTotal") or []
    components = [point["total"] for point in data.get("resultByTime") or [] if point.get("total")]
    if not currency and (amount or any(number(part.get("amount")) for part in components + groups)):
        raise ValueError("存在非零账单但缺少币种，无法核对金额")
    for part in components + groups:
        if part.get("currency") and part["currency"] != currency:
            raise ValueError("趋势存在多个币种，已停止合计")
    if expected and currency and currency != expected:
        raise ValueError("账单币种不一致，已停止合计")
    return currency, amount


def comparison(query, days, previous, billing):
    current = query(days)
    history = query(previous)

    def extract(data, span):
        check_period(data, span[0], span[-1])
        if billing:
            unit, amount = billing_total(data)
        else:
            unit, amount = data.get("unit"), number(data.get("total"))
            if not unit:
                raise ValueError("用量缺少计量单位")
        if amount and not data.get("resultByTime"):
            raise ValueError("非零汇总缺少逐日数据")
        return unit, float(amount), series(data.get("resultByTime") or [], span, billing)

    unit, total, daily = extract(current, days)
    last_unit, prior, prior_days = extract(history, previous)
    if unit and last_unit and unit != last_unit:
        raise ValueError("前后期单位或币种不一致")
    return (
        dict(
            unit=unit or last_unit or "币种未返回",
            total=total,
            prior=prior,
            delta=change(total, prior),
            daily=daily,
            priorDays=prior_days,
        ),
        current,
        history,
    )


def other(group):
    return any(
        str(group.get(field, "")).casefold()
        in {"dimension_group_others_value", "other", "others", "其他"}
        for field in ("key", "name")
    )


def ranking(current, history, lookup=None):
    def amounts(payload):
        grouped = {}
        for group in payload.get("groupByTotal") or []:
            if other(group):
                continue
            key = group.get("key") or group.get("name")
            if not key or key in grouped:
                raise ValueError("费用分组缺失或重复")
            grouped[key] = group
        return grouped

    now, old = amounts(current), amounts(history)
    result = []
    for key in dict.fromkeys([*now, *old]):
        group = now.get(key) or old[key]

        def value(mapping, period):
            if key in mapping:
                return float(number(mapping[key]["amount"]))
            # Never interpret omission from a Top N list as a zero.
            if (
                lookup
                and group.get("key")
                and isinstance(key, str)
                and key.strip() == key
                and "," not in key
                and not key.startswith("-")
            ):
                return lookup(period, key)
            return None

        result.append([str(group.get("name") or key), value(now, "current"), value(old, "previous")])
    return sorted(result, key=lambda row: (row[1] is not None, row[1] or 0), reverse=True)


def remainder(data, rows, index):
    # The server's Others can include models recovered by our secondary queries.
    if any(row[index] is None for row in rows):
        return None
    return float(number(data["costTotals"]["amount"]) - sum(number(row[index]) for row in rows))


def models(rows):
    result = []
    for row in rows:
        label = row["model"]
        if not label:
            raise ValueError("模型名缺失")
        stats = {}
        for metric in row["metrics"]:
            code = metric["metricCode"]
            title = {
                "MODEL_USAGE_CALL_COUNT": "调用",
                "TOKEN": "Token",
                "MEDIA_DURATION": "媒体时长",
                "IMAGE_COUNT": "生成图片",
                "SPEECH_SYNTHESIS_CHARACTER": "语音合成字符",
            }.get(code, code)
            field = f'{title} · {metric["unit"]}'
            if field in stats:
                raise ValueError(f"{label} 同一指标重复，请核查")
            raw = metric.get("value")
            stats[field] = None if raw is None else float(number(raw))
        result.append([label, stats])
    return result


def collect(args):
    length = window(args.start, args.end)
    days = dates(args.start, args.end)
    first = date.fromisoformat(args.start)
    previous = dates(str(first - timedelta(days=length)), str(first - timedelta(days=1)))
    filters = ["--workspace-id", args.workspace] if args.workspace else []

    def query(span, kind, model=None):
        cmd = (
            [
                "billing",
                "trend",
                "--group-by",
                kind,
                "--fee-type",
                "billing",
                "--charge-type",
                "postpaid",
            ]
            if kind in ("base-model", "workspace", "api-key-id")
            else [
                "usage",
                "trend",
                "--metric",
                kind,
                "--group-by",
                "model",
                "--inference-type",
                "online",
            ]
        )
        if model is not None:
            cmd.extend(["--base-model", model, "--zero-filter", "false"])
        return read([*cmd, "--start", span[0], "--end", span[-1], *filters], args.config)

    cost, current, history = comparison(lambda span: query(span, "base-model"), days, previous, True)
    counts, _, _ = comparison(lambda span: query(span, "call-count"), days, previous, False)
    items = models(
        pages(
            ["usage", "models"],
            args.start,
            args.end,
            [*filters, "--inference-type", "online"],
            args.config,
        )
    )
    charts = {"账单金额": cost, "调用次数": counts}
    if any("Token · " in field for _, stats in items for field in stats):
        charts["Token 用量"] = comparison(lambda span: query(span, "token"), days, previous, False)[0]

    def lookup(period, key):
        span = days if period == "current" else previous
        detail = query(span, "base-model", key)
        check_period(detail, span[0], span[-1])
        _, amount = billing_total(detail, cost["unit"])
        if any(group.get("key") != key for group in detail.get("groupByTotal") or []):
            raise ValueError("单模型复查返回了其他分组，无法确认金额")
        return float(amount)

    comparison_rows = ranking(current, history, lookup)
    splits = {}
    for field, title in (("workspace", "空间"), ("api-key-id", "密钥")):
        data = query(days, field)
        check_period(data, args.start, args.end)
        _, split_total = billing_total(data, cost["unit"])
        if split_total != number(current["costTotals"]["amount"]):
            raise ValueError(f"{title}分组总额不一致，请核对查询范围或稍后重试")
        groups = sorted(
            data.get("groupByTotal") or [], key=lambda row: number(row["amount"]), reverse=True
        )
        splits[title] = [
            ["其他" if other(group) else f"{title} {index:02d}", float(number(group["amount"]))]
            for index, group in enumerate(groups, 1)
        ]
    return dict(
        days=days,
        previous=previous,
        charts=charts,
        items=items,
        groups=comparison_rows,
        residual=[remainder(current, comparison_rows, 1), remainder(history, comparison_rows, 2)],
        splits=splits,
        scope="指定工作空间" if args.workspace else "当前身份可见范围",
    )


def render(data):
    # JSON is inert data. Never parse service-provided names as markup.
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    return (
        Path(__file__)
        .with_name("report.html")
        .read_text(encoding="utf-8")
        .replace("__PAYLOAD__", payload)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--config")
    parser.add_argument("--workspace")
    parser.add_argument("--out", default="usage-report.html")
    args = parser.parse_args()
    if Path(args.out).exists():
        raise ValueError("输出文件已存在，请换名")
    preflight(["usage models", "usage trend", "billing trend"])
    data = collect(args)
    output(args.out, render(data))
    print(f'{len(data["items"])} 个模型 · {len(data["days"])} 天 · {data["scope"]}')


if __name__ == "__main__":
    run(main)
