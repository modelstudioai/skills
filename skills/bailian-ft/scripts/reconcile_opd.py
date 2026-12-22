"""在原训练身份分页读取 OPD 任务，核对已有创建意图。全程不发起上传或训练。"""

import argparse
import json
import re
import sys
from urllib.parse import quote

from opd_openapi import LORA, LoraAPI, add_training_type
from wait_job import ReadError, read_cli


def same_files(detail, role, expected):
    descriptors = detail.get(role + "_datasets")
    legacy = detail.get(role + "_file_ids")
    if descriptors is not None:
        if not isinstance(descriptors, list) or not all(
            isinstance(row, dict) and row.get("data_source_type") == "file_id"
            and row.get("type", role) == role and isinstance(row.get("file_id"), str)
            for row in descriptors
        ):
            return None
        ids = [row["file_id"] for row in descriptors]
        if legacy and legacy != ids:
            return None
    elif isinstance(legacy, list) and all(isinstance(value, str) for value in legacy):
        ids = legacy
    else:
        return None
    return ids == expected


def detail_match(detail, job, args):
    if not isinstance(detail, dict) or detail.get("job_id") != job:
        return None
    if "workspace_id" in detail and detail["workspace_id"] != args.workspace_id:
        return None
    name = detail.get("job_name")
    if args.agentic and name:
        # AgenticRL appends the first eight hex digits of a UUID on submit.
        if not re.fullmatch(re.escape(args.job_name) + r"-[0-9a-f]{8}", name):
            return False
        name = name[:-9]
    fields = [(name, args.job_name),
              (detail.get("model") or detail.get("base_model"), args.base_model),
              (detail.get("teacher_model"), args.teacher_model), (detail.get("training_type"), args.training_type)]
    if any(value and value != expected for value, expected in fields):
        return False
    checks = [same_files(detail, "training", args.train_file_id),
              same_files(detail, "validation", args.validation_file_id)]
    if False in checks:
        return False
    if any(not value for value, _ in fields) or None in checks or (args.agentic and not detail.get("rollout")):
        return None
    return True


def reconcile(args):
    seen, candidates = set(), []
    page, total = 1, None
    incomplete = False
    result = {"duplicate_check": "unknown", "workspace_id": args.workspace_id, "candidates": candidates,
              "pages_read": 0, "scanned": 0, "resubmit": False}
    try:
        api = LoraAPI(args, sdk_workspace=args.agentic) if args.training_type == LORA else None
        while True:
            if api:
                listing = api.request(query={"model": args.base_model, "page_no": page, "page_size": 100})
                rows, count = listing.get("jobs"), listing.get("total")
            else:
                listing = read_cli(args.config, ["finetune", "list", "--base-model", args.base_model,
                                                  "--page", str(page), "--page-size", "100"])
                rows, count = listing.get("items"), listing.get("total")
            if not isinstance(rows, list) or type(count) is not int or count < 0:
                raise ReadError("invalid_page")
            if total is not None and total != count:
                raise ReadError("total_changed")
            total = count
            result["pages_read"] = page
            for row in rows:
                job = row.get("job_id") if isinstance(row, dict) else None
                if not isinstance(job, str) or not job or job in seen:
                    raise ReadError("missing_or_repeated_id")
                seen.add(job)
                result["scanned"] = len(seen)
                if len(seen) > total:
                    raise ReadError("total_changed")
                model = row.get("model" if api else "base_model")
                if model not in (None, "", args.base_model):
                    raise ReadError("filter_mismatch")
                if row.get("training_type") not in (None, "", args.training_type):
                    continue
                if api:
                    detail = api.request("/" + quote(job, safe=""))
                else:
                    detail = read_cli(args.config, ["finetune", "opd", "get", "--job-id", job,
                                                    "--workspace-id", args.workspace_id]).get("output")
                matched = detail_match(detail, job, args)
                if matched:
                    candidates.append(job)
                elif matched is None:
                    incomplete = True
            if len(seen) == total:
                break
            if not rows:
                raise ReadError("early_empty_page")
            page += 1
    except (ReadError, ValueError) as err:
        return {**result, "reason": str(err)}, 1
    if incomplete or len(candidates) != 1:
        reason = "missing_detail" if incomplete else "multiple_candidates" if candidates else "no_exact_match"
        return {**result, "reason": reason}, 1
    return {**result, "duplicate_check": "possibly_created", "job_id": candidates[0]}, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_training_type(parser)
    for field in ("config", "workspace-id", "base-model", "teacher-model", "job-name"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--train-file-id", action="append", required=True)
    parser.add_argument("--validation-file-id", action="append", default=[])
    parser.add_argument("--agentic", action="store_true", help="按 AgenticRL 追加随机后缀前的名称对账")
    args = parser.parse_args()
    if args.agentic and args.training_type != LORA:
        parser.error("--agentic 需要 --training-type pg_opd_lora")
    result, code = reconcile(args)
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
