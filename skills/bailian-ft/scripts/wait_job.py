"""按同一训练 ID 或部署 ModelCode 只读等待。标准输出为一份可续接的 JSON。"""

import argparse
import json
import os
import re
import subprocess
import sys
import time


class ReadError(Exception):
    """Only carry a fixed diagnostic code; CLI error streams may contain sensitive data."""


def read_cli(profile, arguments, timeout=30):
    try:
        run = subprocess.run(
            ["bl", *arguments, "--config", profile, "--output", "json"],
            capture_output=True, timeout=timeout,
            env={**os.environ, "BAILIAN_CALLER_TYPE": "script", "BAILIAN_CALLER_NAME": "bailian-ft"},
        )
    except OSError:
        raise ReadError("cli_unavailable") from None
    except subprocess.TimeoutExpired:
        raise ReadError("cli_timeout") from None
    try:
        document = json.loads(run.stdout)
    except (ValueError, UnicodeError):
        raise ReadError(f"cli_exit_{run.returncode}" if run.returncode else "invalid_cli_json") from None
    terminal_probe = (arguments[:3] == ["finetune", "opd", "watch"] and run.returncode == 1
                      and isinstance(document, dict) and document.get("terminal") is True
                      and document.get("status") in ("FAILED", "CANCELED", "CANCELLED"))
    if run.returncode and not terminal_probe:
        raise ReadError(f"cli_exit_{run.returncode}")
    if not isinstance(document, dict) or "error" in document:
        raise ReadError("invalid_cli_receipt")
    return document


def wait(args):
    choices = {
        "training": (["finetune", "get", "--job-id", args.id], "job_id", "SUCCEEDED"),
        "deployment": (["deploy", "get", "--deployed-model", args.id], "deployed_model", "RUNNING"),
        "opd": (["finetune", "opd", "watch", "--job-id", args.id, "--workspace-id", args.workspace_id],
                "job_id", "SUCCEEDED"),
    }
    command, identity, success = choices[args.kind]
    record = {"kind": args.kind, identity: args.id, "workspace_id": args.workspace_id, "last_status": None}
    deadline = time.monotonic() + args.poll_timeout
    while (remaining := deadline - time.monotonic()) > 0:
        try:
            reply = read_cli(args.config, command, min(30, remaining))
            if reply.get(identity) != args.id:
                raise ReadError("identity_mismatch")
            status = reply.get("status")
            if not isinstance(status, str) or not status.isascii() or not status.replace("_", "").isalpha():
                raise ReadError("missing_status")
            if status != record["last_status"]:
                print(status, file=sys.stderr, flush=True)
                record["last_status"] = status
            if status in ("PARTIALLY_SUCCEEDED", "PARTIAL_SUCCEEDED"):
                return {**record, "result": "partial"}, 1
            if status in ("FAILED", "CANCELED", "CANCELLED", "STOPPED", "DELETED"):
                if args.kind == "opd" and status == "FAILED":
                    try:
                        reply = read_cli(args.config, ["finetune", "opd", "get", "--job-id", args.id,
                                                      "--workspace-id", args.workspace_id],
                                         max(0.001, min(30, deadline - time.monotonic())))
                        detail = reply.get("output") or reply.get("data") or {}
                        if detail.get("job_id") == args.id:
                            match = re.search(r"requires\s+(\d+)\s+student GPUs\s*\+\s*(\d+)\s+teacher GPUs.*?capacity is\s+(\d+)",
                                              str(detail.get("message", "")), re.I)
                            if match:
                                student, teacher, declared = map(int, match.groups())
                                record["capacity_mismatch"] = {"student": student, "teacher": teacher,
                                                               "required": student + teacher, "declared": declared}
                    except ReadError as err:
                        record["detail_query"] = str(err)
                return {**record, "result": "unsuccessful_terminal"}, 1
            if status == success:
                if args.kind == "opd":
                    items = read_cli(args.config, ["finetune", "checkpoints", "--job-id", args.id],
                                     max(0.001, min(30, deadline - time.monotonic()))).get("items")
                    if not isinstance(items, list):
                        raise ReadError("invalid_checkpoint_receipt")
                    available = [
                        {k: row[k] for k in ("checkpoint", "step", "status", "model_name") if k in row}
                        for row in items if isinstance(row, dict) and row.get("checkpoint")
                        and row.get("status") not in ("FAILED", "DELETED", "EXPIRED")
                    ]
                    if not available:
                        raise ReadError("no_visible_checkpoint")
                    record["checkpoints"] = available
                if args.kind == "deployment":
                    capacity, ready = reply.get("capacity"), reply.get("ready_capacity")
                    if type(capacity) is int and type(ready) is int:
                        record["ready_capacity"], record["capacity"] = ready, capacity
                    if not (type(capacity) is int and capacity > 0 and type(ready) is int and ready < capacity):
                        return {**record, "result": "reached"}, 0
                else:
                    return {**record, "result": "reached"}, 0
            if status == "UNKNOWN" or (reply.get("terminal") is True and status != success):
                raise ReadError("unverified_state")
        except ReadError as err:
            if str(err) == "cli_timeout" and time.monotonic() >= deadline:
                break
            return {**record, "result": "read_incomplete", "reason": str(err)}, 1
        time.sleep(max(0, min(args.interval, deadline - time.monotonic())))
    return {**record, "result": "wait_timeout"}, 5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("training", "deployment", "opd"))
    parser.add_argument("id")
    parser.add_argument("--config", required=True)
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--interval", type=int, default=15)
    parser.add_argument("--poll-timeout", type=int, default=300)
    args = parser.parse_args()
    if args.interval < 1 or args.poll_timeout < 1:
        parser.error("等待窗口和轮询间隔须为正整数秒")
    result, code = wait(args)
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
