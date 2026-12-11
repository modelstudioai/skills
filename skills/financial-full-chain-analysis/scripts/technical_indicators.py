#!/usr/bin/env python3
"""
技术指标计算器

从 OHLC K 线数据计算常用技术指标：
MA、RSI、MACD、BOLL、成交量均线，并生成信号。

用法:
  python technical_indicators.py --input 'bars.json' --output 'technical.json'
"""

import argparse
import json
import math
import os
import sys
from datetime import datetime


# ---------------------------------------------------------------------------
# 纯 Python 统计函数
# ---------------------------------------------------------------------------

def _sma(values: list, period: int) -> list:
    """简单移动平均，返回与输入等长的列表，前 period-1 个为 None"""
    result = [None] * len(values)
    if len(values) < period:
        return result
    window_sum = sum(values[:period])
    result[period - 1] = window_sum / period
    for i in range(period, len(values)):
        window_sum += values[i] - values[i - period]
        result[i] = window_sum / period
    return result


def _ema(values: list, period: int) -> list:
    """指数移动平均，返回与输入等长的列表"""
    result = [None] * len(values)
    if len(values) < period:
        return result

    # 初始值用 SMA
    sma_init = sum(values[:period]) / period
    result[period - 1] = sma_init

    multiplier = 2.0 / (period + 1)
    for i in range(period, len(values)):
        result[i] = (values[i] - result[i - 1]) * multiplier + result[i - 1]
    return result


def _std_dev(values: list, period: int) -> list:
    """滚动标准差"""
    result = [None] * len(values)
    if len(values) < period:
        return result

    for i in range(period - 1, len(values)):
        window = values[i - period + 1: i + 1]
        mean = sum(window) / period
        variance = sum((x - mean) ** 2 for x in window) / period
        result[i] = math.sqrt(variance)
    return result


# ---------------------------------------------------------------------------
# 指标计算
# ---------------------------------------------------------------------------

def calc_ma(closes: list, periods=(5, 10, 20, 60)) -> dict:
    """计算移动平均线"""
    result = {}
    for p in periods:
        key = f"MA{p}"
        ma = _sma(closes, p)
        result[key] = ma
    return result


def calc_rsi(closes: list, period: int = 14) -> list:
    """
    计算 RSI（Relative Strength Index）
    使用 Wilder 平滑法（指数移动平均）
    """
    n = len(closes)
    result = [None] * n

    if n < period + 1:
        return result

    # 计算价格变化
    deltas = [closes[i] - closes[i - 1] for i in range(1, n)]

    # 初始平均涨幅和平均跌幅（用 SMA）
    gains = [max(d, 0) for d in deltas[:period]]
    losses = [max(-d, 0) for d in deltas[:period]]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    if avg_loss == 0:
        result[period] = 100.0
    else:
        rs = avg_gain / avg_loss
        result[period] = 100.0 - 100.0 / (1.0 + rs)

    # Wilder 平滑
    for i in range(period, len(deltas)):
        delta = deltas[i]
        gain = max(delta, 0)
        loss = max(-delta, 0)

        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period

        if avg_loss == 0:
            result[i + 1] = 100.0
        else:
            rs = avg_gain / avg_loss
            result[i + 1] = 100.0 - 100.0 / (1.0 + rs)

    return result


def calc_macd(closes: list, fast: int = 12, slow: int = 26, signal: int = 9) -> dict:
    """
    计算 MACD
    返回 DIF, DEA, histogram 序列
    """
    n = len(closes)
    ema_fast = _ema(closes, fast)
    ema_slow = _ema(closes, slow)

    dif = [None] * n
    for i in range(n):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            dif[i] = ema_fast[i] - ema_slow[i]

    # DEA = DIF 的 EMA(signal)
    # 找到 DIF 有效起始位置
    dif_start = slow - 1  # EMA(slow) 从 slow-1 开始有效
    dif_valid = [dif[i] for i in range(dif_start, n) if dif[i] is not None]

    dea_valid = _ema(dif_valid, signal) if len(dif_valid) >= signal else [None] * len(dif_valid)

    dea = [None] * n
    histogram = [None] * n

    for j, val in enumerate(dea_valid):
        idx = dif_start + j
        if idx < n:
            dea[idx] = val
            if dif[idx] is not None and val is not None:
                histogram[idx] = (dif[idx] - val) * 2  # 柱状图 = (DIF - DEA) × 2

    return {"DIF": dif, "DEA": dea, "histogram": histogram}


def calc_boll(closes: list, period: int = 20, num_std: float = 2.0) -> dict:
    """
    计算布林带
    中轨 = MA(period)
    上轨 = 中轨 + num_std × 标准差
    下轨 = 中轨 - num_std × 标准差
    """
    middle = _sma(closes, period)
    std = _std_dev(closes, period)

    upper = [None] * len(closes)
    lower = [None] * len(closes)

    for i in range(len(closes)):
        if middle[i] is not None and std[i] is not None:
            upper[i] = middle[i] + num_std * std[i]
            lower[i] = middle[i] - num_std * std[i]

    return {"upper": upper, "middle": middle, "lower": lower}


def calc_volume_ma(volumes: list, periods=(5, 20)) -> dict:
    """计算成交量均线"""
    result = {}
    for p in periods:
        key = f"VOL_MA{p}"
        result[key] = _sma(volumes, p)
    return result


# ---------------------------------------------------------------------------
# 信号检测
# ---------------------------------------------------------------------------

def detect_signals(closes: list, ma_data: dict, macd_data: dict,
                   rsi_data: list, boll_data: dict) -> list:
    """检测技术信号"""
    signals = []
    n = len(closes)
    if n < 2:
        return signals

    # MACD 金叉/死叉
    dif = macd_data["DIF"]
    dea = macd_data["DEA"]

    for i in range(n - 1, max(n - 5, 0), -1):
        if (dif[i] is not None and dif[i - 1] is not None and
                dea[i] is not None and dea[i - 1] is not None):
            # 金叉: DIF 从下穿上 DEA
            if dif[i - 1] <= dea[i - 1] and dif[i] > dea[i]:
                signals.append({
                    "indicator": "MACD",
                    "signal": "golden_cross",
                    "detail": "DIF上穿DEA",
                    "date_index": i,
                })
                break
            # 死叉: DIF 从上穿下 DEA
            elif dif[i - 1] >= dea[i - 1] and dif[i] < dea[i]:
                signals.append({
                    "indicator": "MACD",
                    "signal": "death_cross",
                    "detail": "DIF下穿DEA",
                    "date_index": i,
                })
                break

    # RSI 超买/超卖
    latest_rsi = rsi_data[-1] if rsi_data else None
    if latest_rsi is not None:
        if latest_rsi >= 80:
            signals.append({
                "indicator": "RSI14",
                "signal": "overbought",
                "detail": f"RSI={latest_rsi:.1f}，超买区域",
            })
        elif latest_rsi <= 20:
            signals.append({
                "indicator": "RSI14",
                "signal": "oversold",
                "detail": f"RSI={latest_rsi:.1f}，超卖区域",
            })

    # 布林带突破
    latest_close = closes[-1]
    latest_upper = boll_data["upper"][-1] if boll_data["upper"] else None
    latest_lower = boll_data["lower"][-1] if boll_data["lower"] else None

    if latest_upper is not None and latest_close > latest_upper:
        signals.append({
            "indicator": "BOLL",
            "signal": "break_upper",
            "detail": f"收盘价突破布林上轨 ({latest_upper:.2f})",
        })
    elif latest_lower is not None and latest_close < latest_lower:
        signals.append({
            "indicator": "BOLL",
            "signal": "break_lower",
            "detail": f"收盘价跌破布林下轨 ({latest_lower:.2f})",
        })

    # MA 多头/空头排列（短期均线在长期均线上方/下方）
    ma5 = ma_data.get("MA5", [])
    ma20 = ma_data.get("MA20", [])
    if ma5 and ma20 and ma5[-1] is not None and ma20[-1] is not None:
        if ma5[-1] > ma20[-1]:
            signals.append({
                "indicator": "MA",
                "signal": "bullish_alignment",
                "detail": "MA5 > MA20，短期多头排列",
            })
        else:
            signals.append({
                "indicator": "MA",
                "signal": "bearish_alignment",
                "detail": "MA5 < MA20，短期空头排列",
            })

    return signals


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def compute(bars_data: dict) -> dict:
    """计算全部技术指标"""
    symbol = bars_data.get("symbol", "")
    bars = bars_data.get("bars", [])

    if not bars:
        return {"error": "K线数据为空"}

    dates = [b.get("date", "") for b in bars]
    closes = [float(b["close"]) for b in bars]
    volumes = [float(b.get("volume", 0)) for b in bars]

    n = len(closes)

    # 计算指标
    ma_data = calc_ma(closes)
    rsi_data = calc_rsi(closes)
    macd_data = calc_macd(closes)
    boll_data = calc_boll(closes)
    vol_ma = calc_volume_ma(volumes)

    # 提取最新值
    def _latest(series):
        """取序列最后一个非 None 值"""
        for v in reversed(series):
            if v is not None:
                return round(v, 4)
        return None

    indicators = {
        "MA5": _latest(ma_data.get("MA5", [])),
        "MA10": _latest(ma_data.get("MA10", [])),
        "MA20": _latest(ma_data.get("MA20", [])),
        "MA60": _latest(ma_data.get("MA60", [])),
        "RSI14": _latest(rsi_data),
        "MACD": {
            "DIF": _latest(macd_data["DIF"]),
            "DEA": _latest(macd_data["DEA"]),
            "histogram": _latest(macd_data["histogram"]),
        },
        "BOLL": {
            "upper": _latest(boll_data["upper"]),
            "middle": _latest(boll_data["middle"]),
            "lower": _latest(boll_data["lower"]),
        },
        "VOL_MA5": _latest(vol_ma.get("VOL_MA5", [])),
        "VOL_MA20": _latest(vol_ma.get("VOL_MA20", [])),
    }

    # 信号检测
    signals = detect_signals(closes, ma_data, macd_data, rsi_data, boll_data)

    # 数据充足性提示
    data_notes = []
    if n < 5:
        data_notes.append("数据不足5条，MA5不可用")
    if n < 10:
        data_notes.append("数据不足10条，MA10不可用")
    if n < 20:
        data_notes.append("数据不足20条，MA20/BOLL不可用")
    if n < 27:
        data_notes.append("数据不足27条，RSI14不可用")
    if n < 60:
        data_notes.append("数据不足60条，MA60不可用")

    return {
        "symbol": symbol,
        "latest_date": dates[-1] if dates else "",
        "bar_count": n,
        "indicators": indicators,
        "signals": signals,
        "data_notes": data_notes,
        "metadata": {
            "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "script": "technical_indicators.py",
        },
    }


def main():
    parser = argparse.ArgumentParser(description="技术指标计算器")
    parser.add_argument("--input", required=True, help="输入 JSON 文件路径（bars.json）")
    parser.add_argument("--output", default=None, help="输出 JSON 文件路径（默认输出到 stdout）")
    args = parser.parse_args()

    # 读取输入
    if not os.path.isfile(args.input):
        print(json.dumps({"error": f"输入文件不存在: {args.input}"}, ensure_ascii=False))
        sys.exit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        bars_data = json.load(f)

    result = compute(bars_data)

    # 输出
    output_json = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_json)

    print(output_json)


if __name__ == "__main__":
    main()
