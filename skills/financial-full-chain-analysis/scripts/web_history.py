#!/usr/bin/env python3
"""
网页历史数据校验与合并器

验证并合并 WebSearch/WebFetch 采集的历史价格数据。

模式:
  fill-missing  — 仅填充用户缺失日期的价格（默认）
  verify-only   — 对比网页价格与用户价格，报告差异
  replace       — 用网页价格替换用户价格（仅当用户明确要求时）

用法:
  python web_history.py --task-id '<task_id>' --source 'web-history.json' --mode fill-missing
"""

import argparse
import json
import math
import os
import re
import sys
from datetime import datetime, timedelta


# ---------------------------------------------------------------------------
# 沙箱路径
# ---------------------------------------------------------------------------

def _sandbox_dir(task_id: str) -> str:
    base = os.environ.get("REVIEW_SANDBOX", os.path.join(os.getcwd(), ".sandbox"))
    return os.path.join(base, task_id)


def _read_source(source_path: str) -> dict:
    """读取网页历史数据源文件"""
    if not os.path.isfile(source_path):
        # 尝试在沙箱中查找
        return {"error": f"源文件不存在: {source_path}"}
    with open(source_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _read_task_prices(sandbox: str) -> dict:
    """读取沙箱中已有的价格数据"""
    path = os.path.join(sandbox, "prices.json")
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_task_prices(sandbox: str, data: dict) -> str:
    """写入合并后的价格数据"""
    path = os.path.join(sandbox, "prices.json")
    os.makedirs(sandbox, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def _write_report(sandbox: str, data: dict) -> str:
    """写入校验报告"""
    path = os.path.join(sandbox, "web-history-report.json")
    os.makedirs(sandbox, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _to_float(val, default=None):
    if val is None or val == "":
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def _parse_date(date_str: str) -> datetime:
    """解析日期字符串"""
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def _is_valid_url(url: str) -> bool:
    """简单校验 URL 格式"""
    if not url or not isinstance(url, str):
        return False
    pattern = r'^https?://[^\s<>"]+\.[^\s<>"]+'
    return bool(re.match(pattern, url))


# ---------------------------------------------------------------------------
# 校验规则
# ---------------------------------------------------------------------------

def validate_evidence(evidence: list, review_period: dict = None) -> dict:
    """
    校验网页采集的证据数据

    返回:
      {
        "valid": [...],     # 通过校验的证据
        "invalid": [...],   # 未通过校验的证据（含原因）
        "warnings": [...]   # 警告信息
      }
    """
    valid = []
    invalid = []
    warnings = []

    # 解析复盘期间
    period_start = None
    period_end = None
    if review_period:
        start_str = review_period.get("start_date")
        end_str = review_period.get("end_date")
        if start_str:
            period_start = _parse_date(start_str)
        if end_str:
            period_end = _parse_date(end_str)

    # 检查复权类型一致性
    adjust_types = set()
    for ev in evidence:
        at = ev.get("adjust_type", "")
        if at:
            adjust_types.add(at)

    if len(adjust_types) > 1:
        warnings.append(f"复权类型不一致: {', '.join(adjust_types)}，请确认数据可比")

    for i, ev in enumerate(evidence):
        issues = []

        # 1. URL 校验
        url = ev.get("url", "")
        if not _is_valid_url(url):
            issues.append(f"URL 无效: {url}")

        # 2. 日期校验
        data_date_str = ev.get("data_date", "")
        data_date = _parse_date(data_date_str) if data_date_str else None
        if data_date is None:
            issues.append(f"日期无法解析: {data_date_str}")
        else:
            # 检查是否在复盘期间内
            if period_start and data_date < period_start:
                issues.append(f"日期 {data_date_str} 早于复盘起始日 {review_period.get('start_date')}")
            if period_end and data_date > period_end:
                issues.append(f"日期 {data_date_str} 晚于复盘截止日 {review_period.get('end_date')}")

            # 检查日期是否合理（不超过今天）
            if data_date > datetime.now():
                issues.append(f"日期 {data_date_str} 在未来")

        # 3. 价格校验
        close = _to_float(ev.get("close"))
        if close is None or close <= 0:
            issues.append(f"价格无效: {ev.get('close')}")

        # 4. 来源标注
        source = ev.get("source", "")
        if not source:
            warnings.append(f"第 {i + 1} 条证据缺少来源标注")

        if issues:
            invalid.append({
                "index": i,
                "evidence": ev,
                "issues": issues,
            })
        else:
            valid.append(ev)

    return {
        "valid": valid,
        "invalid": invalid,
        "warnings": warnings,
        "adjust_types": list(adjust_types),
    }


def check_price_reasonable(web_price: float, user_prices: dict, tolerance: float = 0.5) -> dict:
    """
    检查网页价格是否在合理范围内（与最近的用户价格偏差不超过 ±50%）

    参数:
      web_price: 网页采集的价格
      user_prices: 用户已有的价格数据 {date_str: price}
      tolerance: 偏差容忍度（默认 0.5 即 ±50%）
    """
    if not user_prices:
        return {"reasonable": True, "detail": "无用户价格可比较"}

    # 找最近的用户价格
    min_diff = None
    nearest_date = None
    nearest_price = None

    for date_str, price in user_prices.items():
        p = _to_float(price)
        if p is None or p <= 0:
            continue
        diff = abs(web_price - p) / p
        if min_diff is None or diff < min_diff:
            min_diff = diff
            nearest_date = date_str
            nearest_price = p

    if nearest_price is None:
        return {"reasonable": True, "detail": "无有效用户价格可比较"}

    if min_diff <= tolerance:
        return {
            "reasonable": True,
            "detail": f"与 {nearest_date} 价格 {nearest_price:.2f} 偏差 {min_diff * 100:.1f}%",
            "nearest_price": nearest_price,
            "deviation": round(min_diff, 4),
        }
    else:
        return {
            "reasonable": False,
            "detail": f"与 {nearest_date} 价格 {nearest_price:.2f} 偏差 {min_diff * 100:.1f}%，超出 ±{tolerance * 100:.0f}% 容忍度",
            "nearest_price": nearest_price,
            "deviation": round(min_diff, 4),
        }


# ---------------------------------------------------------------------------
# 合并模式
# ---------------------------------------------------------------------------

def mode_fill_missing(valid_evidence: list, user_prices: dict) -> dict:
    """
    fill-missing 模式: 仅填充用户缺失日期的价格
    """
    filled = {}
    skipped = []

    for ev in valid_evidence:
        date_str = ev.get("data_date", "")
        close = _to_float(ev.get("close"))

        if date_str in user_prices:
            skipped.append({
                "date": date_str,
                "reason": "用户已有该日期价格",
                "user_price": user_prices[date_str],
            })
            continue

        if date_str in filled:
            # 同一天多条证据，取平均
            existing = filled[date_str]
            existing["close"] = (existing["close"] + close) / 2
            existing["sources"].append(ev.get("source", "unknown"))
        else:
            filled[date_str] = {
                "close": close,
                "source": ev.get("source", "web"),
                "sources": [ev.get("source", "web")],
                "url": ev.get("url", ""),
                "filled": True,
                "adjust_type": ev.get("adjust_type", ""),
            }

    return {
        "filled": filled,
        "skipped": skipped,
        "filled_count": len(filled),
        "skipped_count": len(skipped),
    }


def mode_verify_only(valid_evidence: list, user_prices: dict) -> dict:
    """
    verify-only 模式: 对比网页价格与用户价格，报告差异
    """
    matches = []
    differences = []

    for ev in valid_evidence:
        date_str = ev.get("data_date", "")
        web_close = _to_float(ev.get("close"))

        if date_str not in user_prices:
            differences.append({
                "date": date_str,
                "web_price": web_close,
                "user_price": None,
                "detail": "用户无该日期数据",
            })
            continue

        user_close = _to_float(user_prices[date_str])
        if user_close is None:
            differences.append({
                "date": date_str,
                "web_price": web_close,
                "user_price": None,
                "detail": "用户该日期价格无效",
            })
            continue

        diff = abs(web_close - user_close)
        diff_pct = diff / user_close * 100 if user_close != 0 else 0

        entry = {
            "date": date_str,
            "web_price": web_close,
            "user_price": user_close,
            "diff": round(diff, 4),
            "diff_pct": round(diff_pct, 2),
            "source": ev.get("source", ""),
        }

        if diff_pct <= 1.0:
            matches.append(entry)
        else:
            differences.append(entry)

    return {
        "matches": matches,
        "differences": differences,
        "match_count": len(matches),
        "diff_count": len(differences),
    }


def mode_replace(valid_evidence: list, user_prices: dict) -> dict:
    """
    replace 模式: 用网页价格替换用户价格
    """
    replaced = {}
    original = {}

    for ev in valid_evidence:
        date_str = ev.get("data_date", "")
        close = _to_float(ev.get("close"))

        if date_str in user_prices:
            original[date_str] = user_prices[date_str]

        replaced[date_str] = {
            "close": close,
            "source": ev.get("source", "web"),
            "url": ev.get("url", ""),
            "replaced": True,
            "adjust_type": ev.get("adjust_type", ""),
        }

    return {
        "replaced": replaced,
        "original": original,
        "replaced_count": len(replaced),
    }


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def process(source_data: dict, task_prices: dict, mode: str, review_period: dict = None) -> dict:
    """处理网页历史数据"""
    symbol = source_data.get("symbol", "")
    evidence = source_data.get("evidence", [])

    if not evidence:
        return {"error": "无网页证据数据"}

    # 1. 校验
    validation = validate_evidence(evidence, review_period)

    # 2. 对有效证据进行价格合理性检查
    user_price_map = {}
    if isinstance(task_prices, dict):
        # 尝试从 prices 结构中提取日期-收盘价映射
        prices_list = task_prices.get("prices", [])
        if isinstance(prices_list, list):
            for p in prices_list:
                date_str = p.get("date", "")
                close = p.get("close")
                if date_str and close is not None:
                    user_price_map[date_str] = close
        elif isinstance(prices_list, dict):
            user_price_map = prices_list

    reasonable_checks = []
    final_valid = []
    for ev in validation["valid"]:
        close = _to_float(ev.get("close"))
        if close and user_price_map:
            check = check_price_reasonable(close, user_price_map)
            reasonable_checks.append({
                "date": ev.get("data_date", ""),
                "price": close,
                **check,
            })
            if check["reasonable"]:
                final_valid.append(ev)
            # 不合理的价格不加入有效列表
        else:
            final_valid.append(ev)

    # 3. 按模式处理
    if mode == "fill-missing":
        merge_result = mode_fill_missing(final_valid, user_price_map)
    elif mode == "verify-only":
        merge_result = mode_verify_only(final_valid, user_price_map)
    elif mode == "replace":
        merge_result = mode_replace(final_valid, user_price_map)
    else:
        return {"error": f"未知模式: {mode}"}

    return {
        "symbol": symbol,
        "mode": mode,
        "total_evidence": len(evidence),
        "valid_evidence": len(validation["valid"]),
        "invalid_evidence": len(validation["invalid"]),
        "validation": {
            "invalid_items": validation["invalid"],
            "warnings": validation["warnings"],
            "adjust_types": validation["adjust_types"],
        },
        "reasonable_checks": reasonable_checks,
        "merge_result": merge_result,
        "metadata": {
            "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "script": "web_history.py",
        },
    }


def main():
    parser = argparse.ArgumentParser(description="网页历史数据校验与合并")
    parser.add_argument("--task-id", required=True, help="任务 ID")
    parser.add_argument("--source", required=True, help="网页历史数据源文件路径")
    parser.add_argument(
        "--mode",
        choices=["fill-missing", "verify-only", "replace"],
        default="fill-missing",
        help="合并模式（默认 fill-missing）",
    )
    args = parser.parse_args()

    sandbox = _sandbox_dir(args.task_id)

    # 读取输入
    source_data = _read_source(args.source)
    if "error" in source_data:
        print(json.dumps(source_data, ensure_ascii=False, indent=2))
        sys.exit(1)

    task_prices = _read_task_prices(sandbox)

    # 获取复盘期间（从沙箱配置中读取）
    review_period = None
    config_path = os.path.join(sandbox, "config.json")
    if os.path.isfile(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
            review_period = config.get("review_period")

    # 处理
    result = process(source_data, task_prices, args.mode, review_period)

    # 写报告
    report_path = _write_report(sandbox, result)

    # 如果是 fill-missing 或 replace 模式，合并价格写入沙箱
    if args.mode in ("fill-missing", "replace") and "merge_result" in result:
        merge = result["merge_result"]
        merged_data = merge.get("filled", merge.get("replaced", {}))

        if merged_data:
            # 合并到已有价格数据
            if isinstance(task_prices, dict):
                existing_prices = task_prices.get("prices", [])
                if isinstance(existing_prices, list):
                    existing_dates = {p.get("date") for p in existing_prices}
                    for date_str, price_info in merged_data.items():
                        if date_str not in existing_dates:
                            existing_prices.append({
                                "date": date_str,
                                "close": price_info.get("close"),
                                "source": price_info.get("source", "web"),
                                "web_filled": True,
                            })
                    task_prices["prices"] = existing_prices
                else:
                    # dict 形式
                    for date_str, price_info in merged_data.items():
                        task_prices[date_str] = price_info.get("close")

            output_path = _write_task_prices(sandbox, task_prices)
            result["merged_to"] = output_path

    # 输出
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
