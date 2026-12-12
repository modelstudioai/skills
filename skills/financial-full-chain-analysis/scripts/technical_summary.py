#!/usr/bin/env python3
"""
技术指标摘要计算器

为一只或多只股票计算最新交易日的技术指标，输出紧凑 Markdown 表格。

用法:
  python technical_summary.py --codes 600519.SH,000858.SZ
  python technical_summary.py --codes 600519.SH --indicators MA5,MA20,RSI14,MACD,BOLL,KDJ
  python technical_summary.py --codes 600519.SH --count 120
"""

import argparse
import json
import math
import os
import subprocess
import sys


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _find_finance_api():
    """定位 finance_api.py（与本脚本同目录）"""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance_api.py")


def _call_finance_api(args: list, timeout: int = 30) -> dict:
    """调用 finance_api.py 并返回解析后的 JSON"""
    api_path = _find_finance_api()
    cmd = [sys.executable, api_path] + args
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        if result.returncode != 0:
            return {"status": "error", "message": f"exit code {result.returncode}", "stderr": result.stderr.strip()}
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "timeout"}
    except json.JSONDecodeError:
        return {"status": "error", "message": "invalid JSON output"}
    except FileNotFoundError:
        return {"status": "error", "message": f"finance_api.py not found at {api_path}"}


def _safe_div(a, b, default=None):
    if b is None or b == 0:
        return default
    return a / b


def _fmt(value, decimals=2):
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}"


# ---------------------------------------------------------------------------
# 纯 Python 技术指标计算
# ---------------------------------------------------------------------------

def calc_sma(values, period):
    """简单移动平均"""
    if len(values) < period:
        return None
    return sum(values[-period:]) / period


def calc_ema(values, period):
    """指数移动平均"""
    if len(values) < period:
        return None
    multiplier = 2.0 / (period + 1)
    # 初始值 = SMA
    ema = sum(values[:period]) / period
    for v in values[period:]:
        ema = (v - ema) * multiplier + ema
    return ema


def calc_rsi(closes, period=14):
    """RSI 相对强弱指标"""
    if len(closes) < period + 1:
        return None
    gains = []
    losses = []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))

    # 使用 Wilder 平滑（等价于 EMA with alpha=1/period）
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period

    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - 100.0 / (1.0 + rs)


def calc_macd(closes, fast=12, slow=26, signal=9):
    """MACD 指标"""
    if len(closes) < slow + signal:
        return None, None, None

    # 计算 EMA 序列
    def ema_series(values, period):
        multiplier = 2.0 / (period + 1)
        result = [sum(values[:period]) / period]
        for v in values[period:]:
            result.append((v - result[-1]) * multiplier + result[-1])
        return result

    ema_fast = ema_series(closes, fast)
    ema_slow = ema_series(closes, slow)

    # 对齐：ema_fast 从 index fast-1 开始，ema_slow 从 index slow-1 开始
    offset = slow - fast
    dif_series = []
    for i in range(len(ema_slow)):
        dif_series.append(ema_fast[i + offset] - ema_slow[i])

    if len(dif_series) < signal:
        return None, None, None

    # DEA = EMA(DIF, signal)
    dea_series = ema_series(dif_series, signal)

    dif = dif_series[-1]
    dea = dea_series[-1]
    hist = 2.0 * (dif - dea)

    return dif, dea, hist


def calc_boll(closes, period=20, num_std=2):
    """布林带"""
    if len(closes) < period:
        return None, None, None
    window = closes[-period:]
    mid = sum(window) / period
    variance = sum((x - mid) ** 2 for x in window) / period
    std = math.sqrt(variance)
    upper = mid + num_std * std
    lower = mid - num_std * std
    return upper, mid, lower


def calc_kdj(closes, highs, lows, n=9, k_smooth=3, d_smooth=3):
    """KDJ 指标"""
    if len(closes) < n:
        return None, None, None

    k_val = 50.0
    d_val = 50.0

    for i in range(n - 1, len(closes)):
        window_high = max(highs[i - n + 1: i + 1])
        window_low = min(lows[i - n + 1: i + 1])
        if window_high == window_low:
            rsv = 50.0
        else:
            rsv = (closes[i] - window_low) / (window_high - window_low) * 100.0
        k_val = (2.0 / k_smooth) * k_val + (1.0 / k_smooth) * rsv
        d_val = (2.0 / d_smooth) * d_val + (1.0 / d_smooth) * k_val

    j_val = 3.0 * k_val - 2.0 * d_val
    return k_val, d_val, j_val


# ---------------------------------------------------------------------------
# 信号判断
# ---------------------------------------------------------------------------

def ma_signal(price, ma_val, ma_label):
    """均线信号"""
    if ma_val is None:
        return "数据不足"
    if price > ma_val:
        return f"价格在{ma_label}上方"
    elif price < ma_val:
        return f"价格在{ma_label}下方"
    else:
        return f"价格等于{ma_label}"


def ma_alignment(ma_values):
    """检查均线多头/空头排列"""
    filtered = [(k, v) for k, v in ma_values.items() if v is not None]
    if len(filtered) < 2:
        return ""
    # 按周期排序
    sorted_mas = sorted(filtered, key=lambda x: int(x[0].replace("MA", "")))
    values = [v for _, v in sorted_mas]
    if all(values[i] >= values[i + 1] for i in range(len(values) - 1)):
        return "多头排列"
    elif all(values[i] <= values[i + 1] for i in range(len(values) - 1)):
        return "空头排列"
    return ""


def rsi_signal(rsi_val):
    if rsi_val is None:
        return "数据不足"
    if rsi_val > 80:
        return "严重超买"
    elif rsi_val > 70:
        return "超买"
    elif rsi_val < 20:
        return "严重超卖"
    elif rsi_val < 30:
        return "超卖"
    elif rsi_val > 55:
        return "中性偏多"
    elif rsi_val < 45:
        return "中性偏空"
    else:
        return "中性"


def macd_signal(dif, dea, hist):
    if dif is None or dea is None:
        return "数据不足"
    if dif > dea and hist > 0:
        return "金叉（看多）"
    elif dif < dea and hist < 0:
        return "死叉（看空）"
    elif dif > dea:
        return "DIF在DEA上方"
    else:
        return "DIF在DEA下方"


def boll_signal(price, upper, mid, lower):
    if upper is None:
        return "数据不足"
    if price >= upper:
        return "触及上轨（压力）"
    elif price <= lower:
        return "触及下轨（支撑）"
    elif price > mid:
        return "中轨上方"
    elif price < mid:
        return "中轨下方"
    else:
        return "中轨附近"


def kdj_signal(k, d, j):
    if k is None:
        return "数据不足"
    if j > 100:
        return "超买"
    elif j < 0:
        return "超卖"
    elif k > d and j > 80:
        return "高位金叉"
    elif k < d and j < 20:
        return "低位死叉"
    elif k > d:
        return "中性偏多"
    elif k < d:
        return "中性偏空"
    else:
        return "中性"


# ---------------------------------------------------------------------------
# 数据获取与指标计算
# ---------------------------------------------------------------------------

def fetch_technical_data(code, count):
    """从 finance_api.py 获取历史行情数据用于技术指标计算"""
    # 需要足够多的数据点来计算所有指标
    # MA250 需要 250 天，MACD 需要 slow+signal ≈ 35 天，KDJ 需要 9 天
    fetch_count = max(count, 300)  # 至少取 300 天以满足 MA250

    resp = _call_finance_api([
        "history", "--code", code,
        "--period", "daily",
        "--count", str(fetch_count),
        "--adjust", "pre",
    ])

    if resp.get("status") not in ("ok", "partial"):
        return None, resp.get("message", "unknown error")

    series = resp.get("data", {}).get("series", [])
    if not series:
        return None, "无历史数据"

    return series, None


def compute_indicators(series, indicators, stock_name, stock_code):
    """计算指定技术指标"""
    closes = [s["close"] for s in series]
    highs = [s.get("high", s["close"]) for s in series]
    lows = [s.get("low", s["close"]) for s in series]
    latest_date = series[-1].get("date", "N/A")
    latest_close = closes[-1]
    data_points = len(closes)

    results = {
        "code": stock_code,
        "name": stock_name,
        "date": latest_date,
        "close": latest_close,
        "data_points": data_points,
        "indicators": [],
        "data_quality": [],
    }

    # MA 值收集（用于判断排列）
    ma_values = {}

    for ind in indicators:
        ind_upper = ind.upper()

        # --- 均线 ---
        if ind_upper.startswith("MA") and ind_upper[2:].isdigit():
            period = int(ind_upper[2:])
            val = calc_sma(closes, period)
            ma_values[ind_upper] = val
            signal = ma_signal(latest_close, val, ind_upper)

            # 数据质量
            if data_points >= period:
                quality = "✓"
            else:
                quality = f"✗ 窗口不足（需{period}天，仅{data_points}天）"

            results["indicators"].append({
                "name": ind_upper,
                "value": _fmt(val, 2) if val is not None else "N/A",
                "signal": signal,
            })
            results["data_quality"].append({"name": ind_upper, "status": quality})

        # --- RSI ---
        elif ind_upper in ("RSI14", "RSI"):
            period = 14
            val = calc_rsi(closes, period)
            signal = rsi_signal(val)
            quality = "✓" if data_points >= period + 1 else f"✗ 窗口不足"
            results["indicators"].append({
                "name": f"RSI({period})",
                "value": _fmt(val, 1) if val is not None else "N/A",
                "signal": signal,
            })
            results["data_quality"].append({"name": f"RSI({period})", "status": quality})

        elif ind_upper.startswith("RSI") and ind_upper[3:].isdigit():
            period = int(ind_upper[3:])
            val = calc_rsi(closes, period)
            signal = rsi_signal(val)
            quality = "✓" if data_points >= period + 1 else f"✗ 窗口不足"
            results["indicators"].append({
                "name": f"RSI({period})",
                "value": _fmt(val, 1) if val is not None else "N/A",
                "signal": signal,
            })
            results["data_quality"].append({"name": f"RSI({period})", "status": quality})

        # --- MACD ---
        elif ind_upper == "MACD":
            dif, dea, hist = calc_macd(closes)
            signal = macd_signal(dif, dea, hist)
            min_required = 26 + 9  # slow + signal
            quality = "✓" if data_points >= min_required else f"✗ 窗口不足（需{min_required}天）"

            if dif is not None:
                value_str = f"DIF:{_fmt(dif, 2)} DEA:{_fmt(dea, 2)} 柱:{_fmt(hist, 2)}"
            else:
                value_str = "N/A"

            results["indicators"].append({
                "name": "MACD",
                "value": value_str,
                "signal": signal,
            })
            results["data_quality"].append({"name": "MACD", "status": quality})

        # --- BOLL ---
        elif ind_upper == "BOLL":
            upper, mid, lower = calc_boll(closes)
            signal = boll_signal(latest_close, upper, mid, lower)
            quality = "✓" if data_points >= 20 else f"✗ 窗口不足"

            if upper is not None:
                value_str = f"上:{_fmt(upper, 1)} 中:{_fmt(mid, 1)} 下:{_fmt(lower, 1)}"
            else:
                value_str = "N/A"

            results["indicators"].append({
                "name": "BOLL(20,2)",
                "value": value_str,
                "signal": signal,
            })
            results["data_quality"].append({"name": "BOLL(20,2)", "status": quality})

        # --- KDJ ---
        elif ind_upper == "KDJ":
            k, d, j = calc_kdj(closes, highs, lows)
            signal = kdj_signal(k, d, j)
            quality = "✓" if data_points >= 9 else f"✗ 窗口不足"

            if k is not None:
                value_str = f"K:{_fmt(k, 0)} D:{_fmt(d, 0)} J:{_fmt(j, 0)}"
            else:
                value_str = "N/A"

            results["indicators"].append({
                "name": "KDJ(9,3,3)",
                "value": value_str,
                "signal": signal,
            })
            results["data_quality"].append({"name": "KDJ(9,3,3)", "status": quality})

    # 均线排列判断
    if len(ma_values) >= 2:
        alignment = ma_alignment(ma_values)
        if alignment:
            results["indicators"].append({
                "name": "均线排列",
                "value": alignment,
                "signal": alignment,
            })

    return results


# ---------------------------------------------------------------------------
# Markdown 输出
# ---------------------------------------------------------------------------

def render_stock_markdown(ind_result):
    """渲染单只股票的技术指标 Markdown"""
    lines = []
    code = ind_result["code"]
    name = ind_result["name"]
    date = ind_result["date"]
    close = ind_result["close"]

    lines.append(f"## {code} {name} 技术指标 (截至 {date})")
    lines.append("")
    lines.append(f"最新收盘价: **{close:.2f}**")
    lines.append("")
    lines.append("| 指标 | 数值 | 信号 |")
    lines.append("|------|------|------|")

    for ind in ind_result["indicators"]:
        lines.append(f"| {ind['name']} | {ind['value']} | {ind['signal']} |")

    lines.append("")

    # 数据质量
    quality_parts = []
    for q in ind_result["data_quality"]:
        quality_parts.append(f"{q['name']} {q['status']}")

    if quality_parts:
        lines.append(f"**数据质量**: {' | '.join(quality_parts)}")
        lines.append("")

    # 数据点提示
    dp = ind_result["data_points"]
    if dp < 250:
        lines.append(f"> ⚠️ 历史数据仅 {dp} 个交易日，MA120/MA250 等长周期指标可能不准确")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="技术指标摘要计算器")
    parser.add_argument(
        "--codes", type=str, required=True,
        help="股票代码，逗号分隔（如 600519.SH,000858.SZ）"
    )
    parser.add_argument(
        "--indicators", type=str,
        default="MA5,MA10,MA20,MA60,MA120,MA250,RSI14,MACD,BOLL,KDJ",
        help="技术指标列表，逗号分隔（默认: MA5,MA10,MA20,MA60,MA120,MA250,RSI14,MACD,BOLL,KDJ）"
    )
    parser.add_argument(
        "--period", type=str, default="daily",
        help="K线周期（默认 daily）"
    )
    parser.add_argument(
        "--count", type=int, default=60,
        help="输出摘要中使用的数据天数（默认 60，实际会取更多以满足长周期指标）"
    )
    args = parser.parse_args()

    codes = [c.strip() for c in args.codes.split(",") if c.strip()]
    indicators = [i.strip() for i in args.indicators.split(",") if i.strip()]

    if not codes:
        print("错误: 未指定股票代码", file=sys.stderr)
        sys.exit(1)

    all_md = []

    for code in codes:
        # 获取历史数据
        series, err = fetch_technical_data(code, args.count)
        if err:
            all_md.append(f"## {code}\n")
            all_md.append(f"> ⚠️ 数据获取失败: {err}\n")
            continue

        # 尝试获取股票名称（从 series 中或通过 quote）
        stock_name = code  # 默认用代码作为名称
        quote_resp = _call_finance_api(["quote", "--codes", code])
        if quote_resp.get("status") == "ok" and quote_resp.get("data"):
            stock_name = quote_resp["data"][0].get("name", code)

        # 计算指标
        ind_result = compute_indicators(series, indicators, stock_name, code)

        # 渲染 Markdown
        md = render_stock_markdown(ind_result)
        all_md.append(md)

    print("\n---\n\n".join(all_md))


if __name__ == "__main__":
    main()
