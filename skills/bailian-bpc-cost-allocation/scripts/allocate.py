"""Allocate postpaid bills to a CSV mapping using exact amounts. Never updates cloud data."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from datetime import date
from bl_read import check_period, number, output, pages, preflight, read, run, window

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
except ImportError:
    raise SystemExit("缺少 openpyxl，请先按 SKILL.md 准备 Python 环境")


def mapping(path):
    result = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, []) != ["type", "id", "team", "project"]:
            raise ValueError("映射表头应为 type,id,team,project")
        for index, row in enumerate(reader, 2):
            if not row:
                continue
            if len(row) != 4 or not all(field.strip() for field in row):
                raise ValueError(f"映射表第 {index} 行缺列或有空值")
            kind, identifier, team, project = (field.strip() for field in row)
            if kind not in ("workspace", "key") or any(
                field.strip().lower().startswith("sk-") for field in row
            ):
                raise ValueError(
                    f"映射表第 {index} 行需使用 workspace 或 key 和标识符，严禁填写密钥原文"
                )
            identity = (kind, identifier)
            if identity in result:
                raise ValueError(f"映射表第 {index} 行标识重复，请先核对")
            result[identity] = (team, project)
    if not result:
        raise ValueError("请提供非空的项目映射表")
    return result


def match(row, entries):
    targets = {
        kind: entries[(kind, str(value))]
        for kind, value in [("workspace", row.get("workSpaceId")), ("key", row.get("apiKeyId"))]
        if value and (kind, str(value)) in entries
    }
    if not targets:
        return None, None, "未匹配"
    if len(set(targets.values())) > 1:
        return None, None, "映射冲突"
    team, project = next(iter(targets.values()))
    return (
        team,
        project,
        {"workspace": "工作空间", "key": "Key ID"}.get("+".join(targets), "两者一致"),
    )


def sheet(book, name, headers, rows):
    tab = book.create_sheet(name)
    tab.append(headers)
    tab.freeze_panes = "A2"
    tab.sheet_view.showGridLines = False
    tab.sheet_properties.pageSetUpPr.fitToPage = True
    tab.sheet_properties.tabColor = "12867C"
    widths = [max(14, len(title) * 2 + 4) for title in headers]
    for line in rows:
        tab.append(line)
    for line in tab:
        for cell in line:
            if isinstance(cell.value, str):
                cell.data_type = "s"  # protect text starting with an Excel operator
            header = cell.row == 1
            shade = "133E50" if header else ("EAF5F4" if cell.row % 2 == 0 else "FFFFFF")
            cell.fill = PatternFill("solid", fgColor=shade)
            cell.font = Font(
                name="Arial", size=11, color="FFFFFF" if header else "174357", bold=header
            )
            cell.alignment = Alignment(vertical="center")
            if isinstance(cell.value, Decimal):
                cell.number_format = "#,##0.00##########;[Red]-#,##0.00##########;0.00"
            widths[cell.column - 1] = min(
                56, max(widths[cell.column - 1], len(str(cell.value)) * 1.6 + 3)
            )
        tab.row_dimensions[line[0].row].height = 27 if line[0].row == 1 else 21
    for index, width in enumerate(widths, 1):
        tab.column_dimensions[get_column_letter(index)].width = width
    tab.auto_filter.ref = tab.dimensions


def build(rows, entries, totals, start, end):
    if not rows:
        raise ValueError("查询范围没有账单行，请核实可见空间、账期和付费类型")
    book = Workbook()
    book.remove(book.active)
    summary, projects, models = defaultdict(Decimal), defaultdict(Decimal), defaultdict(Decimal)
    assigned, unmatched = defaultdict(Decimal), defaultdict(Decimal)
    adjustments = defaultdict(Decimal)
    detail, issues, adjustment_rows = [], [], []
    names = {}

    def alias(field, value):
        if not value:
            return "—"
        names.setdefault(field, {})
        return names[field].setdefault(value, f"{field}-{len(names[field])+1:03d}")

    for index, row in enumerate(rows, 1):
        currency = str(row.get("currency") or "").strip()
        day = str(row.get("billingDate") or "")[:10]
        if not currency or not start <= date.fromisoformat(day).isoformat() <= end:
            raise ValueError(f"第 {index} 行日期越界或币种缺失")
        amount = number(row.get("requireAmount"))
        team, project, reason = match(row, entries)
        is_adjustment = (
            not row.get("workSpaceId")
            and not row.get("apiKeyId")
            and any(
                str(row.get(field, "")).strip().casefold() == "wipe zero"
                for field in ("lineItemType", "lineItemCategory")
            )
        )
        if is_adjustment:
            adjustments[currency] += amount
            reason = "抹零调整（Wipe Zero）"
        elif team is None:
            unmatched[currency] += amount
        else:
            assigned[currency] += amount
            summary[currency, team] += amount
            projects[currency, team, project] += amount
        model = row.get("modelName") or row.get("baseModel") or "未标注"
        if not is_adjustment:
            models[currency, model] += amount
        record = [
            index,
            day,
            currency,
            team or "—",
            project or "—",
            reason,
            model,
            alias("空间", row.get("workSpaceId")),
            alias("Key", row.get("apiKeyId")),
            row.get("amountTypeName") or "—",
            str(row.get("billQuantity") or "0") if row.get("billQuantity") is not None else "—",
            row.get("stepQuantityUnit") or "—",
            amount,
            format(amount, "f"),
        ]
        detail.append(record)
        if is_adjustment:
            adjustment_rows.append(record)
        elif team is None:
            issues.append(record)
    checks = []
    ok = True
    for currency in sorted(set(assigned) | set(unmatched) | set(adjustments) | set(totals)):
        billed = totals.get(currency)
        found = currency in assigned or currency in unmatched or currency in adjustments
        subtotal = assigned[currency] + unmatched[currency] + adjustments[currency]
        delta = subtotal - billed if billed is not None and found else None
        if delta is None:
            state = "缺少同币种对照"
        elif delta != 0:
            state = "金额有差异"
        elif any(line[2] == currency for line in issues):
            state = "金额一致，归属待核"
        elif currency in {line[2] for line in adjustment_rows}:
            state = "金额一致，抹零已单列"
        else:
            state = "金额与归属均已核对"
        ok = ok and delta == 0 and not any(line[2] == currency for line in issues)
        checks.append(
            [
                start,
                end,
                currency,
                assigned[currency],
                unmatched[currency],
                adjustments[currency],
                subtotal,
                billed,
                delta,
                state,
            ]
        )
    sheet(
        book,
        "费用总览",
        ["币种", "已归属团队", "应付金额"],
        [[*key, val] for key, val in sorted(summary.items())],
    )
    sheet(
        book,
        "项目分账",
        ["币种", "团队", "项目", "应付金额"],
        [[*key, val] for key, val in sorted(projects.items())],
    )
    sheet(
        book,
        "模型分析",
        ["币种", "模型（含未归属）", "应付金额"],
        [[*key, val] for key, val in sorted(models.items())],
    )
    headings = [
        "行号",
        "账单日",
        "币种",
        "团队",
        "项目",
        "匹配依据",
        "模型",
        "空间代号",
        "Key 代号",
        "计费项",
        "计费量",
        "单位",
        "应付金额",
        "应付原值（文本）",
    ]
    sheet(book, "未归属费用", headings, issues)
    sheet(book, "账单调整", headings, adjustment_rows)
    sheet(book, "账单明细", headings, detail)
    sheet(
        book,
        "对账结果",
        [
            "起始日",
            "结束日",
            "币种",
            "已分摊",
            "未归属",
            "账单调整",
            "明细合计",
            "趋势合计",
            "差额",
            "状态",
        ],
        checks,
    )
    book.active = book["对账结果"]
    return book, ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ["start", "end", "mapping"]:
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--workspace")
    parser.add_argument("--config")
    parser.add_argument("--out", default="allocation.xlsx")
    args = parser.parse_args()
    if Path(args.out).exists() or not args.out.lower().endswith(".xlsx"):
        raise ValueError("请指定未占用的 .xlsx 文件名")
    window(args.start, args.end)
    entries = mapping(args.mapping)
    preflight(["billing details", "billing trend"])
    filters = ["--fee-type", "billing", "--charge-type", "postpaid", "--zero-filter", "false"]
    if args.workspace:
        filters.extend(["--workspace-id", args.workspace])
    rows = pages(["billing", "details"], args.start, args.end, filters, args.config)
    trend = read(
        ["billing", "trend", "--start", args.start, "--end", args.end, *filters], args.config
    )
    check_period(trend, args.start, args.end)
    total = trend["costTotals"]
    if not total.get("currency"):
        raise ValueError("趋势合计没有币种，无法对账")
    book, ok = build(
        rows, entries, {total["currency"]: number(total["amount"])}, args.start, args.end
    )
    buf = BytesIO()
    book.save(buf)
    output(args.out, buf.getvalue())
    print(
        f'账单 {len(rows)} 行 · 账单调整 {book["账单调整"].max_row-1} 行 · 未归属 {book["未归属费用"].max_row-1} 行'
    )
    if not ok:
        raise SystemExit("已生成待核对工作簿，请查看「对账结果」及「未归属费用」，暂勿定稿")
    print("金额与归属均已核对")


if __name__ == "__main__":
    run(main)
