#!/usr/bin/env python3
"""
不完整交易推导器

处理缺失日期或数量的交易记录：
- 守恒推导：已知期末持仓量时，通过数量守恒（期初 + 买入 - 卖出 = 期末）推导缺失数量
- 等份场景：当数量无法确定时，生成等份场景用于路径分析
- 单位仓位分析：将所有交易归一化为 1 单位进行比例分析

用法:
  python incomplete_trade.py --task-id '<task_id>'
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
    """返回任务沙箱目录"""
    base = os.environ.get("REVIEW_SANDBOX", os.path.join(os.getcwd(), ".sandbox"))
    return os.path.join(base, task_id)


def _read_input(sandbox: str) -> dict:
    """从沙箱读取 incomplete-input.json"""
    path = os.path.join(sandbox, "incomplete-input.json")
    if not os.path.isfile(path):
        return {"error": f"输入文件不存在: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_output(sandbox: str, data: dict) -> str:
    """将推导结果写入沙箱 input.json"""
    path = os.path.join(sandbox, "input.json")
    os.makedirs(sandbox, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _safe_div(a, b, default=None):
    """安全除法"""
    if b is None or b == 0:
        return default
    return a / b


def _is_missing(val) -> bool:
    """判断值是否缺失"""
    return val is None or val == "" or val == "unknown" or val == "?"


def _to_float(val, default=None):
    """尝试转为浮点数"""
    if _is_missing(val):
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# 守恒推导
# ---------------------------------------------------------------------------

def conservation_derive(trades: list, final_holding: float, initial_holding: float = 0) -> list:
    """
    通过数量守恒推导缺失的交易数量。
    守恒公式: initial + sum(buys) - sum(sells) = final

    参数:
      trades: 交易列表，每条包含 direction(buy/sell), quantity, price, date 等
      final_holding: 期末持仓量（已知）
      initial_holding: 期初持仓量（默认 0）

    返回:
      更新后的交易列表，缺失数量已填充并标记 derived: true
    """
    result = []
    missing_indices = []
    known_buy_sum = 0.0
    known_sell_sum = 0.0

    # 第一遍：统计已知数量
    for i, t in enumerate(trades):
        qty = _to_float(t.get("quantity"))
        direction = t.get("direction", "").lower()

        if _is_missing(qty):
            missing_indices.append(i)
            result.append(dict(t))
        else:
            entry = dict(t)
            entry["quantity"] = qty
            if direction in ("buy", "买入", "b"):
                known_buy_sum += qty
            elif direction in ("sell", "卖出", "s"):
                known_sell_sum += qty
            result.append(entry)

    # 如果只有一个缺失，用守恒公式推导
    if len(missing_indices) == 1 and not _is_missing(final_holding):
        idx = missing_indices[0]
        direction = result[idx].get("direction", "").lower()
        # initial + buys - sells = final
        # 缺失的是买入: missing_buy = final - initial - known_buy_sum + known_sell_sum
        # 缺失的是卖出: missing_sell = initial + known_buy_sum - known_sell_sum - final
        if direction in ("buy", "买入", "b"):
            derived_qty = final_holding - initial_holding - known_buy_sum + known_sell_sum
        elif direction in ("sell", "卖出", "s"):
            derived_qty = initial_holding + known_buy_sum - known_sell_sum - final_holding
        else:
            derived_qty = None

        if derived_qty is not None and derived_qty > 0:
            result[idx]["quantity"] = round(derived_qty, 4)
            result[idx]["derived"] = True
            result[idx]["derive_method"] = "conservation"
        else:
            result[idx]["derived"] = False
            result[idx]["derive_note"] = "守恒推导结果为负或零，无法推导"
    elif len(missing_indices) > 1:
        # 多个缺失无法唯一确定
        for idx in missing_indices:
            result[idx]["derived"] = False
            result[idx]["derive_note"] = "多条交易缺失数量，守恒推导无法唯一确定"

    return result


# ---------------------------------------------------------------------------
# 等份场景生成
# ---------------------------------------------------------------------------

def generate_equal_share_scenarios(trades: list, total_quantity: float, n_scenarios: int = 3) -> list:
    """
    当数量无法通过守恒确定时，生成等份分配场景。
    仅用于路径分析，不用于计算实际盈亏。

    参数:
      trades: 交易列表
      total_quantity: 总交易数量（如已知总买入量）
      n_scenarios: 生成场景数

    返回:
      场景列表，每个场景是完整的交易列表
    """
    missing_indices = [
        i for i, t in enumerate(trades) if _is_missing(_to_float(t.get("quantity")))
    ]

    if not missing_indices:
        return []

    n_missing = len(missing_indices)
    scenarios = []

    # 场景 1：均分
    equal_qty = round(total_quantity / n_missing, 4) if n_missing > 0 else 0
    scenario_equal = []
    for i, t in enumerate(trades):
        entry = dict(t)
        if i in missing_indices:
            entry["quantity"] = equal_qty
            entry["derived"] = True
            entry["derive_method"] = "equal_share"
            entry["scenario"] = "均分"
        scenario_equal.append(entry)
    scenarios.append({"name": "均分场景", "trades": scenario_equal})

    # 场景 2：前大后小（递减）
    if n_missing >= 2:
        weights_dec = [(n_missing - j) for j in range(n_missing)]
        total_w = sum(weights_dec)
        scenario_dec = []
        mi = 0
        for i, t in enumerate(trades):
            entry = dict(t)
            if i in missing_indices:
                qty = round(total_quantity * weights_dec[mi] / total_w, 4)
                entry["quantity"] = qty
                entry["derived"] = True
                entry["derive_method"] = "equal_share"
                entry["scenario"] = "前大后小"
                mi += 1
            scenario_dec.append(entry)
        scenarios.append({"name": "前大后小场景", "trades": scenario_dec})

    # 场景 3：前小后大（递增）
    if n_missing >= 2:
        weights_inc = [(j + 1) for j in range(n_missing)]
        total_w = sum(weights_inc)
        scenario_inc = []
        mi = 0
        for i, t in enumerate(trades):
            entry = dict(t)
            if i in missing_indices:
                qty = round(total_quantity * weights_inc[mi] / total_w, 4)
                entry["quantity"] = qty
                entry["derived"] = True
                entry["derive_method"] = "equal_share"
                entry["scenario"] = "前小后大"
                mi += 1
            scenario_inc.append(entry)
        scenarios.append({"name": "前小后大场景", "trades": scenario_inc})

    return scenarios[:n_scenarios]


# ---------------------------------------------------------------------------
# 单位仓位分析
# ---------------------------------------------------------------------------

def unit_position_analysis(trades: list) -> list:
    """
    将所有交易归一化为 1 单位，用于比例分析。
    每笔交易的数量设为 1，价格保持原值，用于计算单位成本、单位盈亏等。

    返回:
      归一化后的交易列表
    """
    result = []
    for t in trades:
        entry = dict(t)
        original_qty = _to_float(t.get("quantity"))
        price = _to_float(t.get("price"))

        entry["original_quantity"] = original_qty
        entry["quantity"] = 1.0
        entry["unit_amount"] = price  # 1 单位 × 价格 = 价格
        entry["is_unit_position"] = True

        if original_qty and price:
            entry["original_amount"] = round(original_qty * price, 4)

        result.append(entry)

    return result


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def process(input_data: dict) -> dict:
    """处理不完整交易数据"""
    trades = input_data.get("trades", [])
    final_holding = _to_float(input_data.get("final_holding"))
    initial_holding = _to_float(input_data.get("initial_holding"), 0)
    total_quantity = _to_float(input_data.get("total_quantity"))

    output = {
        "task_info": input_data.get("task_info", {}),
        "original_trades": trades,
        "derived_trades": [],
        "scenarios": [],
        "unit_analysis": [],
        "warnings": [],
        "metadata": {
            "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "script": "incomplete_trade.py",
        },
    }

    # 检查有多少缺失
    missing_count = sum(
        1 for t in trades if _is_missing(_to_float(t.get("quantity")))
    )

    if missing_count == 0:
        output["derived_trades"] = trades
        output["warnings"].append("所有交易数量已知，无需推导")
        return output

    output["metadata"]["missing_count"] = missing_count

    # 1. 尝试守恒推导
    if not _is_missing(final_holding):
        derived = conservation_derive(trades, final_holding, initial_holding or 0)
        still_missing = sum(
            1 for t in derived if _is_missing(_to_float(t.get("quantity")))
        )
        output["derived_trades"] = derived

        if still_missing == 0:
            output["metadata"]["derive_method"] = "conservation"
            output["warnings"].append("通过守恒推导成功补全所有缺失数量")
            # 仍然生成单位分析
            output["unit_analysis"] = unit_position_analysis(derived)
            return output
        else:
            output["warnings"].append(
                f"守恒推导后仍有 {still_missing} 条交易数量缺失"
            )
    else:
        output["warnings"].append("期末持仓量未知，无法使用守恒推导")

    # 2. 等份场景（用于路径分析）
    if total_quantity and total_quantity > 0:
        scenarios = generate_equal_share_scenarios(trades, total_quantity)
        output["scenarios"] = scenarios
        output["metadata"]["derive_method"] = "equal_share_scenarios"
        output["warnings"].append("已生成等份场景，仅用于路径分析，不可用于实际盈亏计算")
    else:
        # 3. 单位仓位分析
        unit_trades = unit_position_analysis(trades)
        output["unit_analysis"] = unit_trades
        output["metadata"]["derive_method"] = "unit_position"
        output["warnings"].append("使用单位仓位模式（每笔交易 = 1 单位），结果仅为比例参考")

    return output


def main():
    parser = argparse.ArgumentParser(description="不完整交易推导器")
    parser.add_argument("--task-id", required=True, help="任务 ID")
    args = parser.parse_args()

    sandbox = _sandbox_dir(args.task_id)
    input_data = _read_input(sandbox)

    if "error" in input_data:
        print(json.dumps(input_data, ensure_ascii=False, indent=2))
        sys.exit(1)

    result = process(input_data)
    output_path = _write_output(sandbox, result)

    # 输出结果到 stdout
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
