"""Read-only quota inventory. Changes are intentionally outside this script."""

from datetime import date, timedelta
import argparse
from pathlib import Path
from bl_read import read, pages, output, preflight, run, number


def assess(item, today, soon):
    switch = item.get("autoStop")
    remaining = item.get("remaining")
    try:
        expiry = date.fromisoformat(str(item.get("expires")))
        available = number(remaining)
        if available < 0:
            raise ValueError("负余额")
    except ValueError:
        return "待核实", "额度或日期未知，核实后再调用"
    if expiry < today or available == 0:
        reason = "已过期" if expiry < today else "已用尽"
    elif expiry <= today + timedelta(days=soon):
        reason = f"{(expiry-today).days} 天内到期"
    elif item.get("usageBand") == "high":
        reason = "已用至少 80%"
    else:
        reason = "仍有余额"
    urgent = reason != "仍有余额"
    if switch == "unsupported":
        return "不支持用完即停", reason + "，调用前核实计费"
    if switch is True:
        return ("中断风险" if urgent else "已开启"), reason + "，额度耗尽后会停用"
    if switch is False:
        return ("付费风险" if urgent else "未开启"), reason + "，耗尽后可能付费"
    return "待核实", reason + "，开关状态未知"


def cell(value):
    return (
        str(value if value is not None else "—")
        .replace("|", r"\|")
        .replace("<", "&lt;")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def summary(data, today, soon, recent=None, requested=None):
    if not isinstance(data, dict) or not isinstance(data.get("pagination"), dict):
        raise ValueError("额度响应缺少分页信息")
    items, meta = data.get("items"), data["pagination"]
    if (
        not isinstance(items, list)
        or meta.get("hasMore") is not False
        or type(meta.get("total")) is not int
        or meta["total"] != len(items)
        or meta.get("page", 1) != 1
        or not all(isinstance(row, dict) and row.get("model") for row in items)
    ):
        raise ValueError("额度清单不完整，请检查当前身份和返回结果")
    if not items and not requested and not recent:
        return f"# 免费额度检查\n\n检查日 {today} · 只读\n\n未返回额度记录。请核实当前账号和模型计费规则，不能据此认定免费。\n"
    by_name = {row["model"]: row for row in items}
    if len(by_name) != len(items):
        raise ValueError("包含重名模型，无法确认操作范围")
    targets = set(requested) if requested else set(by_name) | (recent or set())
    priorities = ["付费风险", "中断风险", "待核实", "不支持用完即停", "未开启", "已开启"]
    counters = dict.fromkeys(priorities, 0)
    rows = []
    for model in sorted(targets):
        item = by_name.get(model, {})
        label, note = (
            assess(item, today, soon) if item else ("待核实", "额度清单未匹配该模型，不能推断免费")
        )
        counters[label] += 1
        active = "未查" if recent is None else ("有" if model in recent else "未匹配")
        mode = item.get("autoStop")
        flag = (
            "开"
            if mode is True
            else "关" if mode is False else "不支持" if mode == "unsupported" else "未知"
        )
        fields = [model, active, item.get("remaining"), item.get("expires"), flag, label, note]
        rows.append(
            (active != "有", priorities.index(label), "| " + " | ".join(map(cell, fields)) + " |")
        )
    lines = [
        "# 免费额度检查",
        "",
        f"检查日 {today} · 到期提醒 {soon} 天 · {len(rows)} 个模型 · 只读",
        "",
        "　".join(f"**{label}** {value}" for label, value in counters.items()),
        "",
        "余额按各模型计量单位分别展示。开关影响本账号所有工作空间。未开启、未知或不支持时，调用前请核对费用。",
    ]
    if recent is not None:
        lines += [
            "",
            "近期指截至昨天的 7 个完整自然日的在线推理，按模型标识精确匹配可见用量。未匹配不代表没有使用。",
        ]
    lines += [
        "",
        "| 模型 | 近期调用 | 剩余 | 到期日 | 用完即停 | 结论 | 说明 |",
        "|---|---|---:|---|---|---|---|",
    ]
    return "\n".join(lines + [line for _, _, line in sorted(rows)]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config")
    parser.add_argument(
        "--recent", action="store_true", help="同时查询同账号最近七个完整日的模型用量"
    )
    parser.add_argument("--expiring", type=int, default=7)
    parser.add_argument("--model", help="逗号分隔的模型标识")
    parser.add_argument("--out", default="quota.md")
    args = parser.parse_args()
    if args.expiring < 0 or args.expiring > 365 or Path(args.out).exists():
        raise ValueError("到期阈值需在 0–365 天，输出文件不得已存在")
    requested = {name.strip() for name in args.model.split(",")} if args.model is not None else None
    if requested is not None and "" in requested:
        raise ValueError("请明确指定模型")
    preflight(["benefit free-tier"] + (["usage models"] if args.recent else []))
    today = date.today()
    recent = None
    if args.recent:
        active = pages(
            ["usage", "models"],
            str(today - timedelta(days=7)),
            str(today - timedelta(days=1)),
            ["--inference-type", "online"],
            args.config,
        )
        recent = {item["model"] for item in active}
    flags = ["--model", ",".join(sorted(requested))] if requested else []
    result = read(["benefit", "free-tier", "--quota-status", "all", "--all", *flags], args.config)
    output(args.out, summary(result, today, args.expiring, recent, requested))


if __name__ == "__main__":
    run(main)
