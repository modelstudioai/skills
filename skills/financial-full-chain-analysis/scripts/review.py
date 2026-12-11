#!/usr/bin/env python3
"""
交易复盘确定性计算引擎 (Investment Review Engine)

子命令:
  init  — 创建沙箱任务，生成 task_id
  run   — 读取 input.json，执行会计计算与行为分析，输出 review.json / report.json / manifest.json

用法:
  python review.py init --task-name 'investment-review' --frequency month
  python review.py run  --task-id '<task_id>'

核心算法:
  - 移动加权平均成本法 (Moving Weighted Average Cost)
  - 已实现 / 未实现盈亏
  - 时间加权收益率
  - 最大回撤（含峰值日、谷值日、恢复日）
  - 标的 / 行业集中度
  - 交易行为标签（追涨 / 杀跌 / 亏损加仓 / 止盈 / 止损 等）
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict

# 同目录模块导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from workspace_utils import (
    generate_task_id, ensure_sandbox, get_sandbox_path,
    read_task_json, write_task_json, list_artifacts,
    SandboxError, SecurityError,
)


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _safe_div(a, b, default=0.0):
    """安全除法"""
    if b is None or b == 0:
        return default
    return a / b


def _round2(v):
    """保留两位小数"""
    if v is None:
        return None
    return round(v, 2)


def _pct(v, decimals=4):
    """格式化百分比"""
    if v is None:
        return None
    return round(v * 100, decimals)


# ---------------------------------------------------------------------------
# 移动加权平均成本计算
# ---------------------------------------------------------------------------

class CostTracker:
    """
    按标的跟踪移动加权平均成本。
    每次买入重新计算均价；卖出时均价不变，记录已实现盈亏。
    """

    def __init__(self):
        # symbol → {"quantity": int, "avg_cost": float, "total_cost": float}
        self._positions = {}
        self._trade_results = []  # 每笔交易的计算结果

    def get_position(self, symbol):
        return self._positions.get(symbol, {
            "quantity": 0, "avg_cost": 0.0, "total_cost": 0.0
        })

    def process_trade(self, trade, index):
        """
        处理一笔交易，更新持仓成本并记录结果。
        返回该笔交易的计算结果 dict。
        """
        symbol = trade.get("symbol", f"_anon_{index}")
        direction = trade.get("direction", "buy")
        price = trade.get("price", 0.0)
        quantity = trade.get("quantity", 0)
        fee = trade.get("fee", 0.0)
        date = trade.get("date", "")

        pos = dict(self.get_position(symbol))
        result = {
            "index": index,
            "date": date,
            "symbol": symbol,
            "name": trade.get("name", "该股票"),
            "direction": direction,
            "price": price,
            "quantity": quantity,
            "fee": fee,
            "avg_cost_before": _round2(pos["avg_cost"]),
            "quantity_before": pos["quantity"],
        }

        if direction == "buy":
            new_total_cost = pos["total_cost"] + price * quantity + fee
            new_quantity = pos["quantity"] + quantity
            new_avg_cost = _safe_div(new_total_cost, new_quantity, 0.0)

            result["avg_cost_after"] = _round2(new_avg_cost)
            result["quantity_after"] = new_quantity
            result["realized_pnl"] = 0.0
            result["realized_pnl_note"] = "买入不产生已实现盈亏"

            pos["total_cost"] = new_total_cost
            pos["quantity"] = new_quantity
            pos["avg_cost"] = new_avg_cost

        else:  # sell
            sell_amount = price * quantity - fee
            cost_basis = pos["avg_cost"] * quantity
            realized_pnl = sell_amount - cost_basis

            result["avg_cost_after"] = _round2(pos["avg_cost"])
            result["quantity_after"] = max(0, pos["quantity"] - quantity)
            result["realized_pnl"] = _round2(realized_pnl)
            result["cost_basis"] = _round2(cost_basis)
            result["sell_net"] = _round2(sell_amount)
            result["pnl_pct"] = _round2(
                _safe_div(realized_pnl, cost_basis) * 100 if cost_basis else 0
            )

            pos["quantity"] = max(0, pos["quantity"] - quantity)
            pos["total_cost"] = pos["avg_cost"] * pos["quantity"]

        self._positions[symbol] = pos
        self._trade_results.append(result)
        return result


# ---------------------------------------------------------------------------
# 时间加权收益率 (Time-Weighted Return)
# ---------------------------------------------------------------------------

def _compute_twr(trades, prices, initial_assets, period_start, period_end):
    """
    计算时间加权收益率。
    将期间按交易日期切分为子区间，每个子区间计算持有期收益，再连乘。
    """
    if not trades or initial_assets <= 0:
        return {"twr": None, "twr_pct": None, "sub_periods": []}

    # 收集所有关键日期（交易日期）
    trade_dates = sorted(set(t["date"] for t in trades if t.get("date")))
    if not trade_dates:
        return {"twr": None, "twr_pct": None, "sub_periods": []}

    # 构建每日 NAV 序列（如果有逐日行情）
    all_price_dates = set()
    for sym, price_list in (prices or {}).items():
        for p in price_list:
            all_price_dates.add(p["date"])

    nav_series = _build_nav_series(
        trades, prices, initial_assets, period_start, period_end
    )

    if len(nav_series) < 2:
        return {"twr": None, "twr_pct": None, "sub_periods": []}

    # 按子区间计算收益率并连乘
    cumulative = 1.0
    sub_periods = []
    for i in range(1, len(nav_series)):
        prev_nav = nav_series[i - 1]["nav"]
        curr_nav = nav_series[i]["nav"]
        if prev_nav > 0:
            ret = (curr_nav - prev_nav) / prev_nav
        else:
            ret = 0.0
        cumulative *= (1 + ret)
        sub_periods.append({
            "date": nav_series[i]["date"],
            "nav": _round2(curr_nav),
            "return": _round2(ret * 100),
        })

    twr = cumulative - 1
    return {
        "twr": _round2(twr),
        "twr_pct": _pct(twr),
        "sub_periods": sub_periods,
    }


# ---------------------------------------------------------------------------
# NAV 序列构建
# ---------------------------------------------------------------------------

def _build_nav_series(trades, prices, initial_assets, period_start, period_end):
    """
    构建逐日 NAV 序列。
    NAV = cash + Σ(holding_qty_i × close_price_i)
    """
    if not period_start or not period_end:
        return []

    # 生成日期范围
    start = datetime.strptime(period_start, "%Y-%m-%d")
    end = datetime.strptime(period_end, "%Y-%m-%d")
    all_dates = []
    d = start
    while d <= end:
        all_dates.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)

    # 按日期索引价格
    price_map = {}  # {symbol: {date: close}}
    for sym, plist in (prices or {}).items():
        price_map[sym] = {}
        for p in plist:
            price_map[sym][p["date"]] = p.get("close", p.get("price", 0))

    # 按日期排序交易
    trades_by_date = defaultdict(list)
    for t in trades:
        if t.get("date"):
            trades_by_date[t["date"]].append(t)

    # 模拟逐日持仓
    positions = {}  # symbol → quantity
    cash = initial_assets  # 假设期初全为现金
    nav_series = []

    for date in all_dates:
        # 处理当日交易
        for t in trades_by_date.get(date, []):
            sym = t.get("symbol", "")
            qty = t.get("quantity", 0)
            price = t.get("price", 0)
            fee = t.get("fee", 0)
            if t["direction"] == "buy":
                cash -= price * qty + fee
                positions[sym] = positions.get(sym, 0) + qty
            else:
                cash += price * qty - fee
                positions[sym] = max(0, positions.get(sym, 0) - qty)

        # 计算当日 NAV
        market_value = 0.0
        for sym, qty in positions.items():
            if qty > 0 and sym in price_map and date in price_map[sym]:
                market_value += qty * price_map[sym][date]
            elif qty > 0:
                # 无当日行情，用最近已知价格
                last_price = _last_known_price(price_map.get(sym, {}), date)
                market_value += qty * last_price

        nav = cash + market_value
        nav_series.append({"date": date, "nav": _round2(nav)})

    return nav_series


def _last_known_price(prices_by_date: dict, target_date: str) -> float:
    """获取 target_date 或之前的最近已知价格"""
    candidates = [d for d in prices_by_date if d <= target_date]
    if not candidates:
        return 0.0
    latest = max(candidates)
    return prices_by_date[latest]


# ---------------------------------------------------------------------------
# 最大回撤
# ---------------------------------------------------------------------------

def _compute_max_drawdown(nav_series):
    """
    计算最大回撤及峰值日、谷值日、恢复日。
    nav_series: [{"date": "YYYY-MM-DD", "nav": float}, ...]
    """
    if len(nav_series) < 2:
        return {
            "max_drawdown": None,
            "max_drawdown_pct": None,
            "peak_date": None,
            "trough_date": None,
            "recovery_date": None,
        }

    peak_nav = nav_series[0]["nav"]
    peak_date = nav_series[0]["date"]
    max_dd = 0.0
    max_dd_peak_date = peak_date
    max_dd_trough_date = nav_series[0]["date"]
    current_peak_date = peak_date

    for item in nav_series:
        nav = item["nav"]
        date = item["date"]

        if nav > peak_nav:
            peak_nav = nav
            current_peak_date = date

        dd = _safe_div(peak_nav - nav, peak_nav, 0.0)
        if dd > max_dd:
            max_dd = dd
            max_dd_peak_date = current_peak_date
            max_dd_trough_date = date

    # 寻找恢复日
    recovery_date = None
    if max_dd > 0:
        found_trough = False
        for item in nav_series:
            if item["date"] == max_dd_trough_date:
                found_trough = True
                continue
            if found_trough and item["nav"] >= peak_nav:
                recovery_date = item["date"]
                break

    return {
        "max_drawdown": _round2(max_dd),
        "max_drawdown_pct": _pct(max_dd),
        "peak_date": max_dd_peak_date,
        "trough_date": max_dd_trough_date,
        "recovery_date": recovery_date,
    }


# ---------------------------------------------------------------------------
# 集中度分析
# ---------------------------------------------------------------------------

def _compute_concentration(trade_results, current_prices, positions):
    """
    按标的计算集中度（基于已实现 + 未实现市值）。
    """
    symbol_pnl = defaultdict(float)
    symbol_volume = defaultdict(float)

    for tr in trade_results:
        sym = tr["symbol"]
        symbol_pnl[sym] += tr.get("realized_pnl", 0)
        symbol_volume[sym] += tr.get("price", 0) * tr.get("quantity", 0)

    # 加上未实现持仓市值
    total_value = 0.0
    symbol_values = {}
    for sym, pos in positions.items():
        qty = pos["quantity"]
        cost = pos["avg_cost"]
        curr_price = (current_prices or {}).get(sym, cost)
        mv = qty * curr_price
        symbol_values[sym] = _round2(mv)
        total_value += mv

    # 集中度
    concentration = {}
    for sym, val in symbol_values.items():
        pct = _safe_div(val, total_value, 0.0) * 100 if total_value > 0 else 0
        concentration[sym] = {
            "market_value": val,
            "weight_pct": _round2(pct),
            "realized_pnl": _round2(symbol_pnl.get(sym, 0)),
        }

    return {
        "total_market_value": _round2(total_value),
        "by_symbol": concentration,
    }


# ---------------------------------------------------------------------------
# 未实现盈亏
# ---------------------------------------------------------------------------

def _compute_unrealized_pnl(positions, current_prices):
    """
    计算每个持仓标的的未实现盈亏。
    unrealized_pnl = (current_price - avg_cost) × quantity
    """
    results = []
    total = 0.0

    for sym, pos in positions.items():
        qty = pos["quantity"]
        avg_cost = pos["avg_cost"]
        if qty <= 0:
            continue
        curr_price = (current_prices or {}).get(sym, avg_cost)
        pnl = (curr_price - avg_cost) * qty
        pnl_pct = _safe_div(curr_price - avg_cost, avg_cost, 0.0) * 100

        results.append({
            "symbol": sym,
            "quantity": qty,
            "avg_cost": _round2(avg_cost),
            "current_price": _round2(curr_price),
            "market_value": _round2(qty * curr_price),
            "unrealized_pnl": _round2(pnl),
            "unrealized_pnl_pct": _round2(pnl_pct),
        })
        total += pnl

    return {"details": results, "total_unrealized_pnl": _round2(total)}


# ---------------------------------------------------------------------------
# 行为标签
# ---------------------------------------------------------------------------

def _label_behaviors(trade_results, prices, plan):
    """
    为每笔交易生成行为标签。
    标签基于价格与成本关系、时间序列和交易计划。
    """
    stop_loss = (plan or {}).get("stop_loss", None)
    target = (plan or {}).get("target", None)
    labels = []

    for i, tr in enumerate(trade_results):
        sym = tr["symbol"]
        direction = tr["direction"]
        price = tr["price"]
        avg_cost_before = tr.get("avg_cost_before") or 0
        qty_before = tr.get("quantity_before", 0)
        tags = []

        # 获取该标的历史价格序列
        sym_prices = (prices or {}).get(sym, [])

        if direction == "buy":
            if avg_cost_before > 0 and qty_before > 0:
                # 加仓行为判断
                if price > avg_cost_before:
                    tags.append("上涨加仓")
                    # 追涨判断：买入价高于近期均价 5% 以上
                    recent_avg = _recent_avg_price(sym_prices, tr["date"], 5)
                    if recent_avg > 0 and price > recent_avg * 1.05:
                        tags.append("追涨")
                elif price < avg_cost_before:
                    tags.append("亏损加仓")
                else:
                    tags.append("平价加仓")
            else:
                # 首次建仓
                recent_avg = _recent_avg_price(sym_prices, tr["date"], 5)
                if recent_avg > 0 and price > recent_avg * 1.05:
                    tags.append("追涨")
                tags.append("建仓")

        else:  # sell
            realized_pnl = tr.get("realized_pnl", 0)
            if avg_cost_before and avg_cost_before > 0:
                pnl_pct = (price - avg_cost_before) / avg_cost_before

                # 止盈 / 止损判断
                if target and pnl_pct >= target:
                    tags.append("止盈")
                elif stop_loss and pnl_pct <= -stop_loss:
                    tags.append("止损")
                elif realized_pnl > 0:
                    tags.append("盈利卖出")
                elif realized_pnl < 0:
                    tags.append("亏损卖出")
                    # 杀跌判断：卖出价低于近期均价 5% 以上
                    recent_avg = _recent_avg_price(sym_prices, tr["date"], 5)
                    if recent_avg > 0 and price < recent_avg * 0.95:
                        tags.append("杀跌")
                else:
                    tags.append("平价卖出")
            else:
                tags.append("卖出")

        labels.append({
            "index": tr["index"],
            "date": tr["date"],
            "symbol": sym,
            "name": tr.get("name", "该股票"),
            "direction": direction,
            "price": price,
            "tags": tags,
        })

    return labels


def _recent_avg_price(price_list, target_date, window=5):
    """计算 target_date 之前 window 个交易日的平均收盘价"""
    if not price_list:
        return 0.0
    prior = [p["close"] for p in price_list if p.get("date", "") <= target_date]
    if not prior:
        return 0.0
    recent = prior[-window:]
    return sum(recent) / len(recent)


# ---------------------------------------------------------------------------
# 账户收益汇总
# ---------------------------------------------------------------------------

def _compute_account_summary(trade_results, unrealized, initial_assets, cash):
    """
    汇总账户层面收益。
    """
    total_realized = sum(tr.get("realized_pnl", 0) for tr in trade_results)
    total_fees = sum(tr.get("fee", 0) for tr in trade_results)
    total_unrealized = unrealized.get("total_unrealized_pnl", 0)
    total_pnl = total_realized + total_unrealized

    # 期末持仓市值
    end_market_value = sum(
        d["market_value"] for d in unrealized.get("details", [])
    )

    # 净投入
    total_buy = sum(
        tr["price"] * tr["quantity"]
        for tr in trade_results if tr["direction"] == "buy"
    )
    total_sell = sum(
        tr["price"] * tr["quantity"]
        for tr in trade_results if tr["direction"] == "sell"
    )
    net_invested = total_buy - total_sell

    return {
        "initial_assets": _round2(initial_assets),
        "total_realized_pnl": _round2(total_realized),
        "total_unrealized_pnl": _round2(total_unrealized),
        "total_pnl": _round2(total_pnl),
        "total_fees": _round2(total_fees),
        "end_market_value": _round2(end_market_value),
        "net_invested": _round2(net_invested),
        "total_buy_amount": _round2(total_buy),
        "total_sell_amount": _round2(total_sell),
        "pnl_pct": _round2(
            _safe_div(total_pnl, initial_assets, 0) * 100
        ) if initial_assets > 0 else None,
    }


# ---------------------------------------------------------------------------
# 报告数据生成
# ---------------------------------------------------------------------------

def _build_report_data(review):
    """
    生成可视化就绪的报告数据（report.json）。
    """
    report = {
        "charts": [],
        "tables": [],
    }

    # 1. NAV 曲线数据
    nav_series = review.get("nav_series", [])
    if nav_series:
        report["charts"].append({
            "type": "line",
            "id": "nav_curve",
            "title": "账户权益曲线",
            "x_axis": "date",
            "y_axis": "nav",
            "data": nav_series,
            "annotations": [
                {
                    "date": review.get("drawdown", {}).get("peak_date"),
                    "label": "峰值",
                    "type": "peak",
                },
                {
                    "date": review.get("drawdown", {}).get("trough_date"),
                    "label": "谷值",
                    "type": "trough",
                },
            ],
        })

    # 2. 标的集中度饼图
    concentration = review.get("concentration", {})
    by_symbol = concentration.get("by_symbol", {})
    if by_symbol:
        report["charts"].append({
            "type": "pie",
            "id": "concentration",
            "title": "持仓集中度",
            "data": [
                {"symbol": sym, "weight": info["weight_pct"]}
                for sym, info in by_symbol.items()
            ],
        })

    # 3. 交易明细表
    trade_details = []
    for tr in review.get("trade_results", []):
        trade_details.append({
            "date": tr["date"],
            "symbol": tr["symbol"],
            "name": tr.get("name", "该股票"),
            "direction": "买入" if tr["direction"] == "buy" else "卖出",
            "price": tr["price"],
            "quantity": tr["quantity"],
            "amount": _round2(tr["price"] * tr["quantity"]),
            "fee": tr["fee"],
            "realized_pnl": tr.get("realized_pnl", 0),
            "avg_cost_after": tr.get("avg_cost_after"),
        })
    if trade_details:
        report["tables"].append({
            "id": "trade_details",
            "title": "交易明细",
            "columns": [
                "date", "symbol", "name", "direction",
                "price", "quantity", "amount", "fee",
                "realized_pnl", "avg_cost_after",
            ],
            "data": trade_details,
        })

    # 4. 行为标签表
    behavior_labels = review.get("behavior_labels", [])
    if behavior_labels:
        report["tables"].append({
            "id": "behavior_labels",
            "title": "交易行为标签",
            "columns": ["date", "symbol", "name", "direction", "price", "tags"],
            "data": [
                {
                    "date": bl["date"],
                    "symbol": bl["symbol"],
                    "name": bl.get("name", "该股票"),
                    "direction": "买入" if bl["direction"] == "buy" else "卖出",
                    "price": bl["price"],
                    "tags": "、".join(bl["tags"]),
                }
                for bl in behavior_labels
            ],
        })

    # 5. 盈亏汇总表
    account = review.get("account_summary", {})
    if account:
        report["tables"].append({
            "id": "account_summary",
            "title": "账户收益汇总",
            "data": account,
        })

    # 6. 未实现盈亏表
    unrealized_details = review.get("unrealized_pnl", {}).get("details", [])
    if unrealized_details:
        report["tables"].append({
            "id": "unrealized_pnl",
            "title": "未实现盈亏",
            "data": unrealized_details,
        })

    return report


# ---------------------------------------------------------------------------
# init 子命令
# ---------------------------------------------------------------------------

def cmd_init(args):
    """创建沙箱任务"""
    task_id = generate_task_id()
    sandbox = ensure_sandbox(task_id)

    task_meta = {
        "task_id": task_id,
        "task_name": args.task_name,
        "frequency": args.frequency,
        "created_at": datetime.now().isoformat(),
        "status": "initialized",
        "sandbox": sandbox,
    }
    write_task_json(task_id, "task.json", task_meta)

    result = {
        "task_id": task_id,
        "sandbox": sandbox,
        "status": "initialized",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# run 子命令
# ---------------------------------------------------------------------------

def cmd_run(args):
    """执行确定性复盘计算"""
    task_id = args.task_id

    # 读取输入
    try:
        input_data = read_task_json(task_id, "input.json")
    except (SandboxError, SecurityError) as exc:
        _exit_error(f"读取 input.json 失败: {exc}")

    # 尝试读取 web-history.json 补充价格数据
    web_prices = {}
    try:
        web_history = read_task_json(task_id, "web-history.json")
        if isinstance(web_history, dict):
            web_prices = web_history.get("prices", {})
        elif isinstance(web_history, list):
            # 列表格式：合并为 {symbol: [price_entries]}
            for entry in web_history:
                sym = entry.get("symbol", "")
                if sym and "prices" in entry:
                    web_prices[sym] = entry["prices"]
    except (SandboxError, SecurityError):
        pass  # web-history.json 可选

    # 合并价格：用户提供的优先，web 数据补缺
    prices = dict(input_data.get("prices", {}))
    for sym, plist in web_prices.items():
        if sym not in prices:
            prices[sym] = plist
        else:
            existing_dates = {p["date"] for p in prices[sym]}
            for p in plist:
                if p["date"] not in existing_dates:
                    prices[sym].append(p)

    current_prices = input_data.get("current_prices", {})
    plan = input_data.get("plan", {})
    trades = input_data.get("trades", [])
    initial_assets = input_data.get("initial_assets", 0)
    cash = input_data.get("cash", 0)
    period_start = input_data.get("period_start", "")
    period_end = input_data.get("period_end", "")

    # 按日期排序交易
    trades.sort(key=lambda t: t.get("date", ""))

    # ---- 1. 移动加权平均成本 ----
    tracker = CostTracker()
    trade_results = []
    for i, t in enumerate(trades):
        result = tracker.process_trade(t, i)
        trade_results.append(result)

    # 期末持仓
    positions = {}
    for sym in set(
        list(tracker._positions.keys())
    ):
        pos = tracker._positions[sym]
        if pos["quantity"] > 0:
            positions[sym] = pos

    # ---- 2. 未实现盈亏 ----
    unrealized = _compute_unrealized_pnl(positions, current_prices)

    # ---- 3. 账户收益汇总 ----
    account_summary = _compute_account_summary(
        trade_results, unrealized, initial_assets, cash
    )

    # ---- 4. NAV 序列 & 时间加权收益 ----
    nav_series = _build_nav_series(
        trades, prices, initial_assets, period_start, period_end
    )
    twr = _compute_twr(trades, prices, initial_assets, period_start, period_end)

    # ---- 5. 最大回撤 ----
    drawdown = _compute_max_drawdown(nav_series)

    # ---- 6. 集中度 ----
    concentration = _compute_concentration(
        trade_results, current_prices, positions
    )

    # ---- 7. 行为标签 ----
    behavior_labels = _label_behaviors(trade_results, prices, plan)

    # ---- 汇总 review.json ----
    review = {
        "task_id": task_id,
        "period": {
            "start": period_start,
            "end": period_end,
        },
        "account_summary": account_summary,
        "twr": twr,
        "drawdown": drawdown,
        "unrealized_pnl": unrealized,
        "concentration": concentration,
        "trade_results": trade_results,
        "behavior_labels": behavior_labels,
        "nav_series": nav_series,
        "positions": {
            sym: {
                "quantity": pos["quantity"],
                "avg_cost": _round2(pos["avg_cost"]),
                "total_cost": _round2(pos["total_cost"]),
            }
            for sym, pos in positions.items()
        },
    }

    write_task_json(task_id, "review.json", review)

    # ---- report.json ----
    report = _build_report_data(review)
    write_task_json(task_id, "report.json", report)

    # ---- manifest.json ----
    artifacts = list_artifacts(task_id)
    manifest = {
        "task_id": task_id,
        "status": "completed",
        "completed_at": datetime.now().isoformat(),
        "artifacts": artifacts,
        "trade_count": len(trades),
        "symbols": list(set(t.get("symbol", "") for t in trades)),
        "data_quality": {
            "has_prices": bool(prices),
            "has_current_prices": bool(current_prices),
            "has_plan": bool(plan),
            "nav_points": len(nav_series),
        },
    }
    write_task_json(task_id, "manifest.json", manifest)

    # 输出摘要
    output = {
        "status": "completed",
        "task_id": task_id,
        "trade_count": len(trades),
        "account_summary": account_summary,
        "drawdown": drawdown,
        "twr": {"twr": twr.get("twr"), "twr_pct": twr.get("twr_pct")},
        "artifacts": artifacts,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# 错误处理
# ---------------------------------------------------------------------------

def _exit_error(message, code=1):
    error = {"status": "error", "message": message}
    print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
    sys.exit(code)


# ---------------------------------------------------------------------------
# CLI 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="交易复盘确定性计算引擎"
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # init
    p_init = subparsers.add_parser("init", help="创建沙箱任务")
    p_init.add_argument(
        "--task-name", default="investment-review",
        help="任务名称（默认 investment-review）"
    )
    p_init.add_argument(
        "--frequency", default="month",
        choices=["day", "week", "month", "custom"],
        help="复盘频率（默认 month）"
    )

    # run
    p_run = subparsers.add_parser("run", help="执行确定性复盘")
    p_run.add_argument(
        "--task-id", required=True,
        help="任务 ID（由 init 生成）"
    )

    args = parser.parse_args()

    if args.command == "init":
        cmd_init(args)
    elif args.command == "run":
        cmd_run(args)
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
