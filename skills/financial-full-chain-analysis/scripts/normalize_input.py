#!/usr/bin/env python3
"""
输入标准化脚本 (Input Normalizer)

将 CSV / XLSX / JSON 格式的交易流水和持仓数据标准化为 canonical input.json，
写入任务沙箱。

用法:
  python normalize_input.py --task-id '<task_id>' --source 'uploads/input.xlsx'
  python normalize_input.py --task-id '<task_id>' --source 'uploads/trades.csv'
  python normalize_input.py --task-id '<task_id>' --source 'uploads/input.json'

列名映射（中文 → 标准字段）:
  日期/交易日期/Date          → date
  代码/证券代码/股票代码      → symbol
  名称/股票名称              → name
  方向/操作/Direction         → direction (buy/sell → 买入/卖出)
  价格/成交价/单价/Price      → price
  数量/成交数量/股数/Quantity → quantity
  金额/成交金额/Amount        → amount
  手续费/佣金/Fee             → fee
  备注/Note                   → note
"""

import argparse
import csv
import io
import json
import os
import re
import sys
from datetime import datetime

# 同目录模块导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from workspace_utils import (
    read_task_json, write_task_json, validate_path, get_sandbox_path,
    SandboxError, SecurityError,
)


# ---------------------------------------------------------------------------
# 列名映射表
# ---------------------------------------------------------------------------

COLUMN_ALIASES = {
    # date
    "日期": "date", "交易日期": "date", "成交日期": "date",
    "交割日期": "date", "date": "date", "trade_date": "date",
    "trade date": "date", "交易时间": "date",
    # symbol
    "代码": "symbol", "证券代码": "symbol", "股票代码": "symbol",
    "标的代码": "symbol", "symbol": "symbol", "code": "symbol",
    "ticker": "symbol", "证券编码": "symbol",
    # name
    "名称": "name", "股票名称": "name", "证券名称": "name",
    "标的名称": "name", "name": "name", "股票简称": "name",
    # direction
    "方向": "direction", "操作": "direction", "买卖方向": "direction",
    "交易方向": "direction", "direction": "direction", "side": "direction",
    "买卖": "direction", "交易类型": "direction",
    # price
    "价格": "price", "成交价": "price", "单价": "price",
    "成交价格": "price", "成交单价": "price", "price": "price",
    "成交均价": "price", "均价": "price",
    # quantity
    "数量": "quantity", "成交数量": "quantity", "股数": "quantity",
    "成交股数": "quantity", "quantity": "quantity", "shares": "quantity",
    "volume": "quantity", "手数": "quantity",
    # amount
    "金额": "amount", "成交金额": "amount", "交易额": "amount",
    "amount": "amount", "总额": "amount", "成交总额": "amount",
    # fee
    "手续费": "fee", "佣金": "fee", "费用": "fee",
    "交易费用": "fee", "fee": "fee", "commission": "fee",
    "印花税": "fee", "过户费": "fee",
    # note
    "备注": "note", "说明": "note", "摘要": "note",
    "note": "note", "remark": "note", "memo": "note",
}

# 方向值标准化
DIRECTION_MAP = {
    "buy": "buy", "买入": "buy", "买": "buy", "b": "buy",
    "sell": "sell", "卖出": "sell", "卖": "sell", "s": "sell",
    "入": "buy", "出": "sell",
}

# 金额容差（1%）
AMOUNT_TOLERANCE = 0.01


# ---------------------------------------------------------------------------
# 列名匹配
# ---------------------------------------------------------------------------

def _normalize_header(raw: str) -> str:
    """将原始列名标准化为 canonical 字段名；无法识别时返回原值"""
    stripped = raw.strip().lower()
    return COLUMN_ALIASES.get(stripped, COLUMN_ALIASES.get(raw.strip(), raw.strip()))


def _map_columns(headers: list) -> dict:
    """
    将原始列名列表映射到 {canonical_name: original_name}。
    无法识别的列保留原名。
    """
    mapping = {}
    for h in headers:
        canonical = _normalize_header(h)
        mapping[canonical] = h
    return mapping


# ---------------------------------------------------------------------------
# 方向值标准化
# ---------------------------------------------------------------------------

def _normalize_direction(raw: str) -> str:
    """将各种方向表示标准化为 'buy' 或 'sell'"""
    if not raw:
        return "buy"
    key = raw.strip().lower()
    result = DIRECTION_MAP.get(key)
    if result:
        return result
    # 尝试模糊匹配
    if "买" in raw or "buy" in key:
        return "buy"
    if "卖" in raw or "sell" in key:
        return "sell"
    return "buy"  # 默认


# ---------------------------------------------------------------------------
# 数值解析
# ---------------------------------------------------------------------------

def _parse_number(raw) -> float:
    """
    将各种数值表示解析为 float。
    支持: 1234, 1,234.56, "1234.56", "1,234.56"
    """
    if raw is None:
        return 0.0
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip()
    if not s or s in ("-", "--", "N/A", "n/a", ""):
        return 0.0
    # 去除千位分隔符
    s = s.replace(",", "").replace("，", "")
    # 去除货币符号
    s = re.sub(r"[¥$€£￥]", "", s).strip()
    try:
        return float(s)
    except ValueError:
        return 0.0


def _parse_date(raw) -> str:
    """
    将各种日期格式标准化为 YYYY-MM-DD。
    """
    if not raw:
        return ""
    s = str(raw).strip()
    # 尝试多种格式
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y.%m.%d",
                "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    # 回退：取前10个字符
    return s[:10] if len(s) >= 10 else s


# ---------------------------------------------------------------------------
# 行标准化
# ---------------------------------------------------------------------------

def _normalize_row(row: dict, col_map: dict) -> dict:
    """将一行原始数据映射为标准 trade dict"""
    trade = {}

    # date
    raw_date = row.get(col_map.get("date", ""), "")
    trade["date"] = _parse_date(raw_date)

    # symbol
    trade["symbol"] = str(row.get(col_map.get("symbol", ""), "")).strip()

    # name
    trade["name"] = str(row.get(col_map.get("name", ""), "")).strip()
    if not trade["name"]:
        trade["name"] = "该股票"

    # direction
    raw_dir = str(row.get(col_map.get("direction", ""), "")).strip()
    trade["direction"] = _normalize_direction(raw_dir)

    # price
    trade["price"] = _parse_number(row.get(col_map.get("price", ""), 0))

    # quantity
    trade["quantity"] = int(_parse_number(row.get(col_map.get("quantity", ""), 0)))

    # amount
    raw_amount = row.get(col_map.get("amount", ""), None)
    if raw_amount is not None and str(raw_amount).strip():
        trade["amount"] = _parse_number(raw_amount)
    else:
        trade["amount"] = trade["price"] * trade["quantity"]

    # fee
    trade["fee"] = _parse_number(row.get(col_map.get("fee", ""), 0))

    # note
    trade["note"] = str(row.get(col_map.get("note", ""), "")).strip()

    return trade


# ---------------------------------------------------------------------------
# 文件读取
# ---------------------------------------------------------------------------

def _read_csv(filepath: str) -> list:
    """读取 CSV 文件，返回标准化后的 trade 列表"""
    trades = []
    encodings = ["utf-8-sig", "utf-8", "gbk", "gb2312", "gb18030"]
    content = None
    for enc in encodings:
        try:
            with open(filepath, "r", encoding=enc) as f:
                content = f.read()
            break
        except (UnicodeDecodeError, UnicodeError):
            continue

    if content is None:
        raise SandboxError(f"无法以常见编码读取 CSV: {filepath}")

    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise SandboxError("CSV 文件缺少表头行")

    col_map = _map_columns(reader.fieldnames)

    for row in reader:
        trade = _normalize_row(row, col_map)
        if trade["date"] or trade["symbol"] or trade["price"] > 0:
            trades.append(trade)

    return trades


def _read_xlsx(filepath: str) -> list:
    """读取 XLSX 文件（需要 openpyxl）"""
    try:
        import openpyxl
    except ImportError:
        raise SandboxError(
            "读取 XLSX 需要 openpyxl 库。"
            "请运行 'pip install openpyxl' 安装，或将文件转换为 CSV 格式。"
        )

    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        raise SandboxError("XLSX 文件没有活动工作表")

    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        raise SandboxError("XLSX 文件数据不足（至少需要表头 + 1 行数据）")

    headers = [str(c).strip() if c is not None else "" for c in rows[0]]
    col_map = _map_columns(headers)

    trades = []
    for row_vals in rows[1:]:
        row_dict = {}
        for i, val in enumerate(row_vals):
            if i < len(headers):
                row_dict[headers[i]] = val
        trade = _normalize_row(row_dict, col_map)
        if trade["date"] or trade["symbol"] or trade["price"] > 0:
            trades.append(trade)

    wb.close()
    return trades


def _read_json_trades(filepath: str) -> list:
    """读取 JSON 文件（交易列表或完整 input 结构）"""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 如果顶层就是列表，视为 trades
    if isinstance(data, list):
        raw_trades = data
    elif isinstance(data, dict):
        if "trades" in data:
            raw_trades = data["trades"]
        else:
            # 单条交易
            raw_trades = [data]
    else:
        raise SandboxError(f"JSON 格式不支持: 期望 list 或 dict")

    trades = []
    for t in raw_trades:
        trade = {
            "date": _parse_date(t.get("date", "")),
            "symbol": str(t.get("symbol", "")).strip(),
            "name": str(t.get("name", "")).strip() or "该股票",
            "direction": _normalize_direction(str(t.get("direction", ""))),
            "price": _parse_number(t.get("price", 0)),
            "quantity": int(_parse_number(t.get("quantity", 0))),
            "amount": _parse_number(t.get("amount", 0)),
            "fee": _parse_number(t.get("fee", 0)),
            "note": str(t.get("note", "")).strip(),
        }
        # 如果 amount 缺失，从 price × quantity 计算
        if trade["amount"] == 0 and trade["price"] > 0 and trade["quantity"] > 0:
            trade["amount"] = trade["price"] * trade["quantity"]
        trades.append(trade)

    return trades


# ---------------------------------------------------------------------------
# 校验
# ---------------------------------------------------------------------------

def _validate_trades(trades: list, input_data: dict) -> list:
    """
    校验交易流水的完整性，返回警告列表。
    """
    warnings = []

    for i, t in enumerate(trades):
        # 金额校验: |amount - price × quantity| / amount < 1%
        expected = t["price"] * t["quantity"]
        if t["amount"] > 0 and expected > 0:
            diff = abs(t["amount"] - expected) / max(expected, 1)
            if diff > AMOUNT_TOLERANCE:
                warnings.append(
                    f"交易 #{i+1} ({t.get('date', '?')}) "
                    f"金额偏差 {diff:.1%}: "
                    f"记录 {t['amount']:.2f} vs 计算 {expected:.2f}"
                )

        # 价格/数量非负
        if t["price"] < 0:
            warnings.append(f"交易 #{i+1}: 价格为负 ({t['price']})")
        if t["quantity"] < 0:
            warnings.append(f"交易 #{i+1}: 数量为负 ({t['quantity']})")

    # 日期范围校验
    period_start = input_data.get("period_start", "")
    period_end = input_data.get("period_end", "")
    if period_start and period_end:
        for i, t in enumerate(trades):
            if t["date"]:
                if t["date"] < period_start:
                    warnings.append(
                        f"交易 #{i+1} 日期 {t['date']} 早于期间起始 {period_start}"
                    )
                if t["date"] > period_end:
                    warnings.append(
                        f"交易 #{i+1} 日期 {t['date']} 晚于期间结束 {period_end}"
                    )

    return warnings


def _quantity_conservation_check(trades: list, holdings: list) -> list:
    """
    期末数量守恒校验:
      期初持仓 + 买入总量 - 卖出总量 ≈ 期末持仓
    """
    warnings = []
    if not holdings:
        return warnings

    # 按 symbol 汇总交易数量
    buy_qty = {}
    sell_qty = {}
    for t in trades:
        sym = t.get("symbol", "")
        if not sym:
            continue
        if t["direction"] == "buy":
            buy_qty[sym] = buy_qty.get(sym, 0) + t["quantity"]
        else:
            sell_qty[sym] = sell_qty.get(sym, 0) + t["quantity"]

    # 与期末持仓比对
    for h in holdings:
        sym = h.get("symbol", "")
        if not sym:
            continue
        end_qty = h.get("quantity", 0)
        net = buy_qty.get(sym, 0) - sell_qty.get(sym, 0)
        if end_qty > 0 and net != end_qty:
            # 可能期初有持仓，只在不一致时警告
            diff = abs(net - end_qty)
            if diff > 0:
                warnings.append(
                    f"标的 {sym}: 净流入 {net} 与期末持仓 {end_qty} "
                    f"不一致（差额 {diff}，可能因期初持仓）"
                )

    return warnings


# ---------------------------------------------------------------------------
# 主逻辑
# ---------------------------------------------------------------------------

def normalize(task_id: str, source: str) -> dict:
    """
    读取 source 文件，标准化后写入 input.json。
    返回 {"status": "ok", "trade_count": N, "warnings": [...]}
    """
    sandbox = get_sandbox_path(task_id)
    abs_source = validate_path(task_id, source)

    if not os.path.isfile(abs_source):
        raise SandboxError(f"源文件不存在: {source}")

    ext = os.path.splitext(abs_source)[1].lower()

    # 读取交易流水
    if ext == ".csv":
        trades = _read_csv(abs_source)
    elif ext in (".xlsx", ".xls"):
        trades = _read_xlsx(abs_source)
    elif ext == ".json":
        trades = _read_json_trades(abs_source)
    else:
        raise SandboxError(f"不支持的文件格式: {ext}（支持 .csv / .xlsx / .json）")

    # 尝试读取已有的 input.json 进行合并
    existing = {}
    try:
        existing = read_task_json(task_id, "input.json")
    except (SandboxError, SecurityError):
        pass

    # 合并：新交易追加到已有交易列表
    merged_trades = existing.get("trades", []) + trades

    # 构建标准化输入
    input_data = {
        "period_start": existing.get("period_start", ""),
        "period_end": existing.get("period_end", ""),
        "initial_assets": existing.get("initial_assets", 0),
        "cash": existing.get("cash", 0),
        "trades": merged_trades,
        "holdings": existing.get("holdings", []),
        "prices": existing.get("prices", {}),
        "current_prices": existing.get("current_prices", {}),
        "plan": existing.get("plan", {}),
    }

    # 校验
    warnings = _validate_trades(trades, input_data)
    warnings.extend(
        _quantity_conservation_check(merged_trades, input_data.get("holdings", []))
    )

    # 写入
    write_task_json(task_id, "input.json", input_data)

    return {
        "status": "ok",
        "task_id": task_id,
        "source": source,
        "trade_count": len(trades),
        "total_trades": len(merged_trades),
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="交易复盘输入标准化 (Input Normalizer)"
    )
    parser.add_argument(
        "--task-id", required=True,
        help="任务 ID（由 review.py init 生成）"
    )
    parser.add_argument(
        "--source", required=True,
        help="源文件路径（相对于沙箱根目录，如 'uploads/input.xlsx'）"
    )
    args = parser.parse_args()

    try:
        result = normalize(args.task_id, args.source)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (SecurityError, SandboxError) as exc:
        error = {"status": "error", "message": str(exc)}
        print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        error = {"status": "error", "message": f"未预期的错误: {exc}"}
        print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
