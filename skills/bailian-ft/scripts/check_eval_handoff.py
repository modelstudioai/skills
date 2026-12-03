"""校验单次推理、二元评分的双侧评测交付。只校验逐样本记录与汇总的内部一致性。"""

import argparse
import json
from pathlib import Path
import sys


SIDES = ("baseline", "candidate")
OUTCOMES = ("correct", "incorrect", "inference_failed")


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON 含重复字段或业务样本 ID")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("JSON 含无效数值")


def summarize_ledger(ledger):
    counts = {"total": len(ledger)}
    for side in SIDES:
        counts[f"{side}_correct"] = sum(row[side] == "correct" for row in ledger.values())
        counts[f"{side}_failed_ids"] = [key for key, row in ledger.items() if row[side] == "inference_failed"]
    counts["common_success"] = sum("inference_failed" not in row.values() for row in ledger.values())
    for field, before, after in (("improved_id", "incorrect", "correct"), ("regressed_id", "correct", "incorrect")):
        counts[field] = next((key for key, row in ledger.items()
                              if row["baseline"] == before and row["candidate"] == after), None)
    return counts


def verify(handoff):
    comparison = handoff.get("comparison") if isinstance(handoff, dict) else None
    ledger = comparison.get("by_case") if isinstance(comparison, dict) else None
    if not isinstance(ledger, dict) or not ledger:
        raise ValueError("comparison.by_case 必须是含业务样本 ID 的非空对象")
    for index, (case_id, row) in enumerate(ledger.items(), 1):
        if not isinstance(case_id, str) or not case_id.strip() or not isinstance(row, dict) or set(row) != set(SIDES):
            raise ValueError(f"by_case 第 {index} 条缺少业务样本 ID 或双方状态")
        for side in SIDES:
            if row[side] not in OUTCOMES:
                raise ValueError(f"by_case 第 {index} 条的 {side} 状态无效")

    summary = summarize_ledger(ledger)
    for side in SIDES:
        field = f"{side}_failed_ids"
        expected = summary[field]
        actual = comparison.get(field)
        if (not isinstance(actual, list) or not all(isinstance(key, str) for key in actual)
                or len(actual) != len(expected) or set(actual) != set(expected)):
            raise ValueError(f"{field} 与逐样本记录不一致")

    counts = {k: summary[k] for k in ("total", "baseline_correct", "candidate_correct", "common_success")}
    for field, count in counts.items():
        if type(comparison.get(field)) is not int or comparison[field] != count:
            raise ValueError(f"{field} 与逐样本记录不一致，应为 {count}")
    for field, before, after in (("improved_id", "incorrect", "correct"), ("regressed_id", "correct", "incorrect")):
        eligible = {key for key, row in ledger.items() if row["baseline"] == before and row["candidate"] == after}
        example = comparison.get(field)
        if field not in comparison or (eligible and (not isinstance(example, str) or example not in eligible)) or (
                not eligible and example is not None):
            raise ValueError(f"{field} 与共同推理成功样本的逐侧状态不一致")
    return counts


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="comparison 需含 by_case、total、baseline_correct、candidate_correct、baseline_failed_ids、"
               "candidate_failed_ids、common_success、improved_id、regressed_id。缺页或评分未完成时先补齐回执。",
    )
    parser.add_argument("handoff", help="交付 JSON 文件；用 - 从标准输入读取")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.handoff == "-" else Path(args.handoff).read_text(encoding="utf-8")
        counts = verify(json.loads(raw, object_pairs_hook=unique_fields, parse_constant=reject_constant))
    except OSError:
        parser.exit(1, "无法读取交付文件\n")
    except UnicodeError:
        parser.exit(1, "交付文件需要 UTF-8 编码\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
