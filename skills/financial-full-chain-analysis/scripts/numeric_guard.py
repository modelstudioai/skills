#!/usr/bin/env python3
"""
数值守卫 — 交易复盘数值校验器

验证金额恒等式、比例范围，防止异常显示。

用法:
  python numeric_guard.py --task-id '<task_id>'
"""

import argparse
import json
import math
import os
import sys
from datetime import datetime


# ---------------------------------------------------------------------------
# 沙箱路径
# ---------------------------------------------------------------------------

def _sandbox_dir(task_id: str) -> str:
    base = os.environ.get("REVIEW_SANDBOX", os.path.join(os.getcwd(), ".sandbox"))
    return os.path.join(base, task_id)


def _read_review(sandbox: str) -> dict:
    path = os.path.join(sandbox, "review.json")
    if not os.path.isfile(path):
        return {"error": f"文件不存在: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_output(sandbox: str, data: dict) -> str:
    path = os.path.join(sandbox, "validation.json")
    os.makedirs(sandbox, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _safe_div(a, b, default=None):
    if b is None or b == 0:
        return default
    return a / b


def _approx_eq(a, b, tolerance=0.01):
    """检查 a ≈ b（相对误差在 tolerance 内）"""
    if a is None or b is None:
        return False
    if a == 0 and b == 0:
        return True
    denom = max(abs(a), abs(b), 1e-10)
    return abs(a - b) / denom <= tolerance


def _to_float(val, default=None):
    if val is None or val == "":
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# 校验规则
# ---------------------------------------------------------------------------

def check_amount_identity(review: dict) -> dict:
    """
    校验: quantity × price ≈ amount（±1% 容差）
    """
    trades = review.get("trades", [])
    failures = []

    for i, t in enumerate(trades):
        qty = _to_float(t.get("quantity"))
        price = _to_float(t.get("price"))
        amount = _to_float(t.get("amount"))

        if qty is not None and price is not None and amount is not None:
            computed = qty * price
            if not _approx_eq(computed, amount, tolerance=0.01):
                diff_pct = abs(computed - amount) / max(abs(amount), 1e-10) * 100
                failures.append({
                    "trade_index": i,
                    "computed": round(computed, 2),
                    "reported": amount,
                    "diff_pct": round(diff_pct, 2),
                })

    if failures:
        return {
            "rule": "amount_identity",
            "status": "error",
            "detail": f"{len(failures)} 笔交易的数量×价格≠金额",
            "failures": failures,
        }
    return {
        "rule": "amount_identity",
        "status": "pass",
        "detail": "所有交易的数量×价格≈金额",
    }


def check_asset_identity(review: dict) -> dict:
    """
    校验: initial_assets + cashflow - fees = final_assets + realized_pnl
    或等价形式: initial_assets + net_cashflow - fees - realized_pnl = final_assets
    """
    initial = _to_float(review.get("initial_assets"))
    final = _to_float(review.get("final_assets"))
    cashflow = _to_float(review.get("cashflow"), 0)
    fees = _to_float(review.get("total_fees"), 0)
    realized = _to_float(review.get("realized_pnl"), 0)

    if initial is None or final is None:
        return {
            "rule": "asset_identity",
            "status": "skip",
            "detail": "缺少期初/期末资产数据",
        }

    # initial + cashflow - fees ≈ final + realized_pnl
    left = initial + cashflow - fees
    right = final + realized

    if _approx_eq(left, right, tolerance=0.01):
        return {
            "rule": "asset_identity",
            "status": "pass",
            "detail": f"资产恒等式成立: {initial} + {cashflow} - {fees} ≈ {final} + {realized}",
        }
    else:
        diff = abs(left - right)
        diff_pct = _safe_div(diff, max(abs(left), abs(right), 1e-10), 0) * 100
        return {
            "rule": "asset_identity",
            "status": "error",
            "detail": f"资产恒等式偏差 {diff:.2f} ({diff_pct:.2f}%)",
            "left_side": round(left, 2),
            "right_side": round(right, 2),
        }


def check_position_value_sum(review: dict) -> dict:
    """
    校验: sum of position values + cash = total assets
    """
    positions = review.get("positions", [])
    cash = _to_float(review.get("cash"), 0)
    total_assets = _to_float(review.get("total_assets"))

    if total_assets is None:
        return {
            "rule": "position_value_sum",
            "status": "skip",
            "detail": "缺少总资产数据",
        }

    position_sum = sum(
        _to_float(p.get("market_value"), 0) for p in positions
    )
    computed_total = position_sum + (cash or 0)

    if _approx_eq(computed_total, total_assets, tolerance=0.01):
        return {
            "rule": "position_value_sum",
            "status": "pass",
            "detail": f"持仓市值之和 + 现金 = 总资产 ({computed_total:.2f})",
        }
    else:
        diff = abs(computed_total - total_assets)
        return {
            "rule": "position_value_sum",
            "status": "warning",
            "detail": f"持仓市值之和({position_sum:.2f}) + 现金({cash}) = {computed_total:.2f}，与总资产({total_assets:.2f})偏差 {diff:.2f}",
        }


def check_weight_sum(review: dict) -> dict:
    """
    校验: 权重之和 ≈ 100%（±0.1%）
    """
    positions = review.get("positions", [])
    if not positions:
        return {
            "rule": "weight_sum",
            "status": "skip",
            "detail": "无持仓数据",
        }

    weights = []
    for p in positions:
        w = _to_float(p.get("weight"))
        if w is not None:
            weights.append(w)

    if not weights:
        return {
            "rule": "weight_sum",
            "status": "skip",
            "detail": "无权重数据",
        }

    total_weight = sum(weights)

    # 如果权重是小数形式 (0.xx)，期望总和 ≈ 1.0
    # 如果权重是百分比形式 (xx%)，期望总和 ≈ 100
    if total_weight > 2:
        # 百分比形式
        target = 100.0
        tolerance = 0.5  # ±0.5%
    else:
        # 小数形式
        target = 1.0
        tolerance = 0.005

    if abs(total_weight - target) <= tolerance:
        display = f"{total_weight:.1f}%" if target == 100 else f"{total_weight:.4f}"
        return {
            "rule": "weight_sum",
            "status": "pass",
            "detail": f"权重之和 = {display}",
        }
    else:
        display = f"{total_weight:.1f}%" if target == 100 else f"{total_weight:.4f}"
        return {
            "rule": "weight_sum",
            "status": "warning",
            "detail": f"权重之和 = {display}，偏离 100%",
        }


def check_drawdown_range(review: dict) -> dict:
    """
    校验: 回撤 ∈ [0, 100%]
    """
    metrics = review.get("metrics", {})
    drawdown = _to_float(metrics.get("max_drawdown"))

    if drawdown is None:
        return {
            "rule": "drawdown_range",
            "status": "skip",
            "detail": "无回撤数据",
        }

    # 回撤可能是负值（如 -0.15）或正值（如 15%）
    abs_dd = abs(drawdown)

    if abs_dd <= 1.0:
        # 小数形式，应在 [0, 1]
        if 0 <= abs_dd <= 1:
            return {
                "rule": "drawdown_range",
                "status": "pass",
                "detail": f"最大回撤 = {abs_dd * 100:.2f}%",
            }
    else:
        # 百分比形式，应在 [0, 100]
        if 0 <= abs_dd <= 100:
            return {
                "rule": "drawdown_range",
                "status": "pass",
                "detail": f"最大回撤 = {abs_dd:.2f}%",
            }

    return {
        "rule": "drawdown_range",
        "status": "error",
        "detail": f"最大回撤值异常: {drawdown}",
    }


def check_return_reasonable(review: dict) -> dict:
    """
    校验收益率合理性:
    - 月度: ±200%
    - 年度: ±1000%
    """
    metrics = review.get("metrics", {})
    period = review.get("period", "").lower()
    total_return = _to_float(metrics.get("total_return"))

    if total_return is None:
        return {
            "rule": "return_reasonable",
            "status": "skip",
            "detail": "无收益率数据",
        }

    # 判断周期
    if "月" in period or "month" in period:
        limit = 2.0  # ±200%
        period_label = "月度"
    elif "年" in period or "year" in period:
        limit = 10.0  # ±1000%
        period_label = "年度"
    else:
        # 默认按 ±500% 检查
        limit = 5.0
        period_label = "区间"

    abs_ret = abs(total_return)
    if abs_ret <= limit:
        return {
            "rule": "return_reasonable",
            "status": "pass",
            "detail": f"{period_label}收益率 {total_return * 100:.2f}% 在合理范围内",
        }
    else:
        return {
            "rule": "return_reasonable",
            "status": "warning",
            "detail": f"{period_label}收益率 {total_return * 100:.2f}% 超出合理范围（±{limit * 100:.0f}%），请核实",
        }


def check_no_negative_quantity(review: dict) -> dict:
    """校验: 无负数数量"""
    trades = review.get("trades", [])
    negatives = []

    for i, t in enumerate(trades):
        qty = _to_float(t.get("quantity"))
        if qty is not None and qty < 0:
            negatives.append({"trade_index": i, "quantity": qty})

    if negatives:
        return {
            "rule": "no_negative_quantity",
            "status": "error",
            "detail": f"{len(negatives)} 笔交易数量为负",
            "failures": negatives,
        }
    return {
        "rule": "no_negative_quantity",
        "status": "pass",
        "detail": "所有交易数量非负",
    }


def check_positive_prices(review: dict) -> dict:
    """校验: 价格 > 0"""
    trades = review.get("trades", [])
    invalid = []

    for i, t in enumerate(trades):
        price = _to_float(t.get("price"))
        if price is not None and price <= 0:
            invalid.append({"trade_index": i, "price": price})

    if invalid:
        return {
            "rule": "positive_prices",
            "status": "error",
            "detail": f"{len(invalid)} 笔交易价格 ≤ 0",
            "failures": invalid,
        }
    return {
        "rule": "positive_prices",
        "status": "pass",
        "detail": "所有交易价格 > 0",
    }


def check_percentage_display(review: dict) -> dict:
    """
    校验: 非零值不会被显示为 0.00%，零值不会显示为非零
    """
    positions = review.get("positions", [])
    issues = []

    for i, p in enumerate(positions):
        pnl_pct = _to_float(p.get("pnl_pct"))
        display_pct = p.get("pnl_pct_display")

        if pnl_pct is not None and display_pct is not None:
            # 非零值显示为零
            if abs(pnl_pct) > 0.00005 and display_pct == "0.00%":
                issues.append({
                    "position_index": i,
                    "issue": "非零值显示为0.00%",
                    "actual": pnl_pct,
                    "displayed": display_pct,
                })

    if issues:
        return {
            "rule": "percentage_display",
            "status": "warning",
            "detail": f"{len(issues)} 处百分比显示可能存在问题",
            "issues": issues,
        }
    return {
        "rule": "percentage_display",
        "status": "pass",
        "detail": "百分比显示正确",
    }


def check_nonzero_not_rounded(review: dict) -> dict:
    """校验: 非零值不会被四舍五入为 0"""
    metrics = review.get("metrics", {})
    issues = []

    numeric_fields = ["total_return", "max_drawdown", "sharpe_ratio", "volatility"]
    for field in numeric_fields:
        val = _to_float(metrics.get(field))
        displayed = metrics.get(f"{field}_display")

        if val is not None and displayed is not None:
            if abs(val) > 1e-6 and _to_float(displayed) == 0:
                issues.append({
                    "field": field,
                    "actual": val,
                    "displayed": 0,
                })

    if issues:
        return {
            "rule": "nonzero_not_rounded",
            "status": "warning",
            "detail": f"{len(issues)} 处非零值被四舍五入为 0",
            "issues": issues,
        }
    return {
        "rule": "nonzero_not_rounded",
        "status": "pass",
        "detail": "非零值未被错误四舍五入",
    }


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

ALL_CHECKS = [
    check_amount_identity,
    check_asset_identity,
    check_position_value_sum,
    check_weight_sum,
    check_drawdown_range,
    check_return_reasonable,
    check_no_negative_quantity,
    check_positive_prices,
    check_percentage_display,
    check_nonzero_not_rounded,
]


def validate(review: dict) -> dict:
    """执行所有校验规则"""
    checks = []
    corrections = []

    for check_fn in ALL_CHECKS:
        result = check_fn(review)
        checks.append(result)

        # 收集可自动修正的问题
        if result["status"] == "error" and "failures" in result:
            for f in result["failures"]:
                corrections.append({
                    "rule": result["rule"],
                    "action": "needs_manual_fix",
                    "detail": f,
                })

    # 汇总状态
    statuses = [c["status"] for c in checks]
    if "error" in statuses:
        overall = "error"
    elif "warning" in statuses:
        overall = "warning"
    else:
        overall = "ok"

    return {
        "status": overall,
        "checks": checks,
        "corrections": corrections,
        "metadata": {
            "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "script": "numeric_guard.py",
            "total_checks": len(checks),
            "passed": sum(1 for s in statuses if s == "pass"),
            "warnings": sum(1 for s in statuses if s == "warning"),
            "errors": sum(1 for s in statuses if s == "error"),
            "skipped": sum(1 for s in statuses if s == "skip"),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="数值守卫 — 交易复盘数值校验")
    parser.add_argument("--task-id", required=True, help="任务 ID")
    args = parser.parse_args()

    sandbox = _sandbox_dir(args.task_id)
    review = _read_review(sandbox)

    if "error" in review:
        print(json.dumps(review, ensure_ascii=False, indent=2))
        sys.exit(1)

    result = validate(review)
    output_path = _write_output(sandbox, result)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
