#!/usr/bin/env python3
"""
持仓组合历史表现摘要计算器

从持仓数据出发，调用 finance_api.py 获取行情与历史价格，
计算组合收益、波动率、最大回撤、相关性等指标，
输出高密度 Markdown 摘要（不输出原始日度数据）。

用法:
  python portfolio_history_summary.py --holdings '<json>'
  echo '<json>' | python portfolio_history_summary.py
"""

import argparse
import json
import math
import os
import subprocess
import sys
from datetime import datetime


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _find_finance_api():
    """定位 finance_api.py（与本脚本同目录）"""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance_api.py")


def _call_finance_api(args: list, timeout: int = 30) -> dict:
    """调用 finance_api.py 并返回解析后的 JSON；失败返回 {"status": "error", ...}"""
    api_path = _find_finance_api()
    cmd = [sys.executable, api_path] + args
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        if result.returncode != 0:
            return {
                "status": "error",
                "message": f"exit code {result.returncode}",
                "stderr": result.stderr.strip(),
            }
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "timeout"}
    except json.JSONDecodeError:
        return {"status": "error", "message": "invalid JSON output"}
    except FileNotFoundError:
        return {"status": "error", "message": f"finance_api.py not found at {api_path}"}


def _safe_div(a, b, default=None):
    """安全除法，分母为零时返回 default"""
    if b is None or b == 0:
        return default
    return a / b


def _fmt_pct(value, decimals=2):
    """格式化百分比"""
    if value is None:
        return "N/A"
    return f"{value * 100:.{decimals}f}%"


def _fmt_money(value, decimals=2):
    """格式化金额"""
    if value is None:
        return "N/A"
    return f"¥{value:,.{decimals}f}"


# ---------------------------------------------------------------------------
# 纯 Python 统计函数（无 numpy/pandas 依赖）
# ---------------------------------------------------------------------------

def mean(xs):
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def std_dev(xs):
    """样本标准差"""
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    ss = sum((x - m) ** 2 for x in xs)
    return math.sqrt(ss / (n - 1))


def covariance(xs, ys):
    """样本协方差"""
    n = min(len(xs), len(ys))
    if n < 2:
        return 0.0
    mx, my = mean(xs[:n]), mean(ys[:n])
    return sum((xs[i] - mx) * (ys[i] - my) for i in range(n)) / (n - 1)


def correlation(xs, ys):
    """Pearson 相关系数"""
    sx, sy = std_dev(xs), std_dev(ys)
    if sx == 0 or sy == 0:
        return 0.0
    return covariance(xs, ys) / (sx * sy)


def max_drawdown(nav_series):
    """最大回撤（返回负值）"""
    if not nav_series:
        return 0.0
    peak = nav_series[0]
    mdd = 0.0
    for v in nav_series:
        if v > peak:
            peak = v
        dd = (v - peak) / peak if peak != 0 else 0.0
        if dd < mdd:
            mdd = dd
    return mdd


def annualized_volatility(daily_returns, trading_days=252):
    """年化波动率"""
    if len(daily_returns) < 2:
        return 0.0
    return std_dev(daily_returns) * math.sqrt(trading_days)


def cumulative_return(nav_series):
    """累计收益率"""
    if not nav_series or nav_series[0] == 0:
        return 0.0
    return (nav_series[-1] / nav_series[0]) - 1.0


def sharpe_ratio(ann_return, ann_vol, risk_free_rate=0.025):
    """夏普比率（默认无风险利率 2.5%）"""
    if ann_vol == 0:
        return 0.0
    return (ann_return - risk_free_rate) / ann_vol


# ---------------------------------------------------------------------------
# 数据获取
# ---------------------------------------------------------------------------

def fetch_current_quotes(codes):
    """获取当前行情"""
    resp = _call_finance_api(["quote", "--codes", ",".join(codes)])
    if resp.get("status") not in ("ok", "partial"):
        return None, resp.get("message", "unknown error")
    data = resp.get("data", [])
    quote_map = {}
    for item in data:
        quote_map[item["code"]] = item
    return quote_map, None


def fetch_history(code, count, adjust="pre"):
    """获取历史行情（前复权）"""
    resp = _call_finance_api([
        "history", "--code", code,
        "--period", "daily",
        "--count", str(count),
        "--adjust", adjust,
    ])
    if resp.get("status") not in ("ok", "partial"):
        return None, resp.get("message", "unknown error")
    series = resp.get("data", {}).get("series", [])
    return series, None


# ---------------------------------------------------------------------------
# 核心计算
# ---------------------------------------------------------------------------

def compute_portfolio(holdings, account, benchmark_code, period_days):
    """
    计算组合全部指标，返回结果字典。
    """
    codes = [h["code"] for h in holdings]
    results = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "holdings_detail": [],
        "portfolio_metrics": {},
        "benchmark_metrics": {},
        "correlation_matrix": {},
        "warnings": [],
        "is_static_simulation": True,  # 无交易历史，始终为静态模拟
    }

    # --- 1. 获取当前行情 ---
    quote_map, err = fetch_current_quotes(codes)
    if err:
        results["warnings"].append(f"获取行情失败: {err}")
        return results

    # --- 2. 计算持仓明细 ---
    total_market_value = 0.0
    holding_data = []

    for h in holdings:
        code = h["code"]
        quote = quote_map.get(code)
        if not quote:
            results["warnings"].append(f"{code} 行情数据缺失，跳过")
            continue

        current_price = quote.get("price", 0)
        quantity = h.get("quantity", 0)
        cost_price = h.get("cost_price", 0)
        market_value = current_price * quantity
        unrealized_pnl = (current_price - cost_price) * quantity
        unrealized_pnl_pct = _safe_div(current_price - cost_price, cost_price, 0)

        total_market_value += market_value

        holding_data.append({
            "code": code,
            "name": h.get("name", code),
            "quantity": quantity,
            "cost_price": cost_price,
            "current_price": current_price,
            "market_value": market_value,
            "unrealized_pnl": unrealized_pnl,
            "unrealized_pnl_pct": unrealized_pnl_pct,
        })

    # 计算权重
    for hd in holding_data:
        hd["weight"] = _safe_div(hd["market_value"], total_market_value, 0)

    results["holdings_detail"] = holding_data
    results["total_market_value"] = total_market_value
    results["cash"] = account.get("cash", 0)
    results["total_assets"] = account.get("total_assets", total_market_value + account.get("cash", 0))

    # --- 3. 获取历史数据并计算收益序列 ---
    all_daily_returns = {}  # code -> [daily_returns]
    benchmark_daily_returns = []
    actual_count = period_days + 10  # 多取几天以应对节假日

    # 获取每只股票的历史
    for hd in holding_data:
        code = hd["code"]
        series, err = fetch_history(code, actual_count)
        if err or not series:
            results["warnings"].append(f"{code} 历史数据获取失败: {err or '无数据'}")
            continue

        closes = [s["close"] for s in series]
        if len(closes) < 2:
            results["warnings"].append(f"{code} 历史数据不足")
            continue

        daily_ret = []
        for i in range(1, len(closes)):
            r = _safe_div(closes[i] - closes[i - 1], closes[i - 1], 0)
            daily_ret.append(r)
        all_daily_returns[code] = daily_ret

    # 获取基准历史
    if benchmark_code:
        bm_series, err = fetch_history(benchmark_code, actual_count)
        if err or not bm_series:
            results["warnings"].append(f"基准 {benchmark_code} 历史数据获取失败")
        else:
            bm_closes = [s["close"] for s in bm_series]
            if len(bm_closes) >= 2:
                benchmark_daily_returns = [
                    _safe_div(bm_closes[i] - bm_closes[i - 1], bm_closes[i - 1], 0)
                    for i in range(1, len(bm_closes))
                ]

    # --- 4. 计算组合日收益率 ---
    if all_daily_returns:
        # 找到公共长度
        min_len = min(len(v) for v in all_daily_returns.values())
        if benchmark_daily_returns:
            min_len = min(min_len, len(benchmark_daily_returns))

        if min_len < 2:
            results["warnings"].append("公共交易日数据不足，无法计算组合指标")
        else:
            # 组合日收益率（加权）
            portfolio_daily = []
            for t in range(min_len):
                r_p = 0.0
                for hd in holding_data:
                    code = hd["code"]
                    if code in all_daily_returns:
                        rets = all_daily_returns[code]
                        # 取最近 min_len 天
                        idx = len(rets) - min_len + t
                        if 0 <= idx < len(rets):
                            r_p += hd["weight"] * rets[idx]
                portfolio_daily.append(r_p)

            # 组合净值序列
            nav = [1.0]
            for r in portfolio_daily:
                nav.append(nav[-1] * (1 + r))

            # 组合指标
            ann_ret = cumulative_return(nav) * (252 / max(min_len, 1))
            ann_vol = annualized_volatility(portfolio_daily)
            mdd = max_drawdown(nav)
            sr = sharpe_ratio(ann_ret, ann_vol)

            results["portfolio_metrics"] = {
                "cumulative_return": cumulative_return(nav),
                "annualized_return": ann_ret,
                "annualized_volatility": ann_vol,
                "max_drawdown": mdd,
                "sharpe_ratio": sr,
                "trading_days": min_len,
            }

            # 基准指标
            if benchmark_daily_returns:
                bm_nav = [1.0]
                bm_rets = benchmark_daily_returns[-min_len:]
                for r in bm_rets:
                    bm_nav.append(bm_nav[-1] * (1 + r))

                bm_ann_ret = cumulative_return(bm_nav) * (252 / max(min_len, 1))
                bm_ann_vol = annualized_volatility(bm_rets)
                bm_mdd = max_drawdown(bm_nav)
                bm_sr = sharpe_ratio(bm_ann_ret, bm_ann_vol)

                results["benchmark_metrics"] = {
                    "cumulative_return": cumulative_return(bm_nav),
                    "annualized_return": bm_ann_ret,
                    "annualized_volatility": bm_ann_vol,
                    "max_drawdown": bm_mdd,
                    "sharpe_ratio": bm_sr,
                }

            # --- 5. 相关性矩阵 ---
            active_codes = [hd["code"] for hd in holding_data if hd["code"] in all_daily_returns]
            if len(active_codes) >= 2 and min_len >= 5:
                corr_matrix = {}
                for c1 in active_codes:
                    corr_matrix[c1] = {}
                    r1 = all_daily_returns[c1][-min_len:]
                    for c2 in active_codes:
                        r2 = all_daily_returns[c2][-min_len:]
                        corr_matrix[c1][c2] = correlation(r1, r2)
                results["correlation_matrix"] = corr_matrix
                if min_len < 20:
                    results["warnings"].append(
                        f"相关性计算仅基于 {min_len} 个交易日，样本量不足（建议 ≥ 20），结果仅供参考"
                    )
                elif min_len < 60:
                    results["warnings"].append(
                        f"相关性计算基于 {min_len} 个交易日，建议 ≥ 60 天以获得更稳健结果"
                    )

            # --- 6. 个股波动率与回撤 ---
            for hd in holding_data:
                code = hd["code"]
                if code in all_daily_returns:
                    rets = all_daily_returns[code][-min_len:]
                    stock_nav = [1.0]
                    for r in rets:
                        stock_nav.append(stock_nav[-1] * (1 + r))
                    hd["annualized_volatility"] = annualized_volatility(rets)
                    hd["max_drawdown"] = max_drawdown(stock_nav)
                    hd["cumulative_return"] = cumulative_return(stock_nav)

    return results


# ---------------------------------------------------------------------------
# Markdown 输出
# ---------------------------------------------------------------------------

def render_markdown(results):
    """将计算结果渲染为高密度 Markdown 摘要"""
    lines = []
    ts = results.get("timestamp", "N/A")

    lines.append(f"# 持仓组合分析摘要")
    lines.append(f"")
    lines.append(f"> 生成时间: {ts}")
    if results.get("is_static_simulation"):
        lines.append(f"> ⚠️ **当前权重静态模拟** — 未考虑历史调仓与交易成本")
    lines.append("")

    # --- 组合摘要 ---
    lines.append("## 组合摘要")
    lines.append("")

    total_mv = results.get("total_market_value", 0)
    cash = results.get("cash", 0)
    total_assets = results.get("total_assets", 0)
    n_holdings = len(results.get("holdings_detail", []))

    lines.append(f"- **总市值**: {_fmt_money(total_mv)}")
    lines.append(f"- **持仓数**: {n_holdings}")
    lines.append(f"- **现金**: {_fmt_money(cash)}")
    lines.append(f"- **总资产**: {_fmt_money(total_assets)}")

    pm = results.get("portfolio_metrics", {})
    bm = results.get("benchmark_metrics", {})

    if pm:
        lines.append(f"- **区间收益**: {_fmt_pct(pm.get('cumulative_return'))}")
        if bm:
            lines.append(f"  - 基准收益: {_fmt_pct(bm.get('cumulative_return'))}")
        lines.append(f"- **年化波动率**: {_fmt_pct(pm.get('annualized_volatility'))}")
        lines.append(f"- **最大回撤**: {_fmt_pct(pm.get('max_drawdown'))}")
        lines.append(f"- **夏普比率**: {pm.get('sharpe_ratio', 0):.2f}" if pm.get('sharpe_ratio') is not None else "- **夏普比率**: N/A")
        lines.append(f"- **计算区间**: {pm.get('trading_days', 0)} 个交易日")
    else:
        lines.append("- ⚠️ 组合指标不可用（历史数据不足）")
    lines.append("")

    # --- 持仓明细 ---
    lines.append("## 持仓明细")
    lines.append("")
    lines.append("| 代码 | 名称 | 数量 | 成本价 | 现价 | 市值 | 权重 | 浮盈亏 | 浮盈亏% |")
    lines.append("|------|------|------|--------|------|------|------|--------|---------|")

    for hd in results.get("holdings_detail", []):
        lines.append(
            f"| {hd['code']} "
            f"| {hd['name']} "
            f"| {hd['quantity']:,} "
            f"| {hd['cost_price']:.2f} "
            f"| {hd['current_price']:.2f} "
            f"| {_fmt_money(hd['market_value'])} "
            f"| {_fmt_pct(hd['weight'])} "
            f"| {_fmt_money(hd['unrealized_pnl'])} "
            f"| {_fmt_pct(hd['unrealized_pnl_pct'])} |"
        )
    lines.append("")

    # --- 风险指标 ---
    if pm:
        lines.append("## 风险指标")
        lines.append("")
        lines.append("| 指标 | 组合 | 基准 |")
        lines.append("|------|------|------|")

        bm_get = lambda key: bm.get(key) if bm else None

        rows = [
            ("年化波动率", pm.get("annualized_volatility"), bm_get("annualized_volatility")),
            ("最大回撤", pm.get("max_drawdown"), bm_get("max_drawdown")),
            ("年化收益", pm.get("annualized_return"), bm_get("annualized_return")),
            ("夏普比率", pm.get("sharpe_ratio"), bm_get("sharpe_ratio")),
        ]

        for label, pv, bv in rows:
            pv_str = f"{pv:.4f}" if isinstance(pv, float) and abs(pv) < 10 else (str(pv) if pv is not None else "N/A")
            bv_str = f"{bv:.4f}" if isinstance(bv, float) and abs(bv) < 10 else (str(bv) if bv is not None else "N/A")
            if label in ("年化波动率", "最大回撤", "年化收益"):
                pv_str = _fmt_pct(pv)
                bv_str = _fmt_pct(bv)
            elif label == "夏普比率":
                pv_str = f"{pv:.2f}" if pv is not None else "N/A"
                bv_str = f"{bv:.2f}" if bv is not None else "N/A"
            lines.append(f"| {label} | {pv_str} | {bv_str} |")
        lines.append("")

    # --- 个股风险 ---
    has_stock_risk = any("annualized_volatility" in hd for hd in results.get("holdings_detail", []))
    if has_stock_risk:
        lines.append("## 个股风险指标")
        lines.append("")
        lines.append("| 代码 | 名称 | 区间收益 | 年化波动率 | 最大回撤 |")
        lines.append("|------|------|----------|------------|----------|")
        for hd in results.get("holdings_detail", []):
            lines.append(
                f"| {hd['code']} "
                f"| {hd['name']} "
                f"| {_fmt_pct(hd.get('cumulative_return'))} "
                f"| {_fmt_pct(hd.get('annualized_volatility'))} "
                f"| {_fmt_pct(hd.get('max_drawdown'))} |"
            )
        lines.append("")

    # --- 相关性矩阵 ---
    corr = results.get("correlation_matrix", {})
    if corr:
        codes = list(corr.keys())
        names = []
        for c in codes:
            hd_match = [h for h in results.get("holdings_detail", []) if h["code"] == c]
            names.append(hd_match[0]["name"] if hd_match else c)

        lines.append("## 相关性矩阵")
        lines.append("")

        # 表头
        header = "| | " + " | ".join(names) + " |"
        sep = "|---|" + "|".join(["---"] * len(names)) + "|"
        lines.append(header)
        lines.append(sep)

        for i, c1 in enumerate(codes):
            row_vals = []
            for j, c2 in enumerate(codes):
                val = corr.get(c1, {}).get(c2, 0)
                row_vals.append(f"{val:.2f}")
            lines.append(f"| {names[i]} | " + " | ".join(row_vals) + " |")
        lines.append("")

    # --- 警告 ---
    warnings = results.get("warnings", [])
    if warnings:
        lines.append("## ⚠️ 注意事项")
        lines.append("")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="持仓组合历史表现摘要")
    parser.add_argument("--holdings", type=str, help="持仓 JSON 字符串")
    parser.add_argument("--period", type=int, default=60, help="回溯天数（默认 60）")
    args = parser.parse_args()

    # 读取输入
    if args.holdings:
        raw = args.holdings
    else:
        if sys.stdin.isatty():
            print("错误: 请通过 --holdings 参数或 stdin 提供持仓数据", file=sys.stderr)
            sys.exit(1)
        raw = sys.stdin.read()

    try:
        input_data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"错误: JSON 解析失败 — {e}", file=sys.stderr)
        sys.exit(1)

    holdings = input_data.get("holdings", [])
    if not holdings:
        print("错误: holdings 列表为空", file=sys.stderr)
        sys.exit(1)

    account = input_data.get("account", {})
    benchmark = input_data.get("benchmark", "")
    period_days = input_data.get("period_days", args.period)

    # 计算
    results = compute_portfolio(holdings, account, benchmark, period_days)

    # 输出 Markdown
    md = render_markdown(results)
    print(md)


if __name__ == "__main__":
    main()
