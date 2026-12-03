"""Coordinate local Python scorers sharing a frozen evaluation and receipt directory."""

import errno
import fcntl
from contextlib import contextmanager
from pathlib import Path


class ScorerAlreadyRunning(Exception):
    """Another local scoring process owns this evaluation."""


@contextmanager
def pending_samples(receipt_dir, frozen_ids, load_verified_ids):
    """Yield missing IDs in frozen order and hold ownership through receipt writes.

    load_verified_ids must read the current, reconciled receipts for this contract.
    Keep the same directory and lock file across restarts and alternate endpoints.
    """
    with (Path(receipt_dir) / ".scorer.lock").open("a") as lock_file:
        try:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
                raise ScorerAlreadyRunning from error
            raise
        ids = list(frozen_ids)
        if len(set(ids)) != len(ids):
            raise ValueError("The frozen evaluation contains duplicate sample IDs.")
        verified = set(load_verified_ids())
        yield [sample_id for sample_id in ids if sample_id not in verified]


def turn_decision(scope, restored_scope, attempts, confirmed_refusals, max_retries):
    """Decide one interrupted turn while the caller owns the evaluation lock.

    scope comes from the original dispatch (including its complete request body
    digest). attempts contains every dispatch in order, including empty receipts.
    confirmed_refusals maps individual request IDs to verified business codes.
    max_retries excludes the first dispatch.
    """
    model, sample, turn, digest = (scope[key] for key in ("model", "id", "turn", "body_sha256"))
    if not (isinstance(model, str) and model and isinstance(sample, str) and sample
            and type(turn) is int and turn >= 0 and isinstance(digest, str) and len(digest) == 64
            and all(c in "0123456789abcdef" for c in digest)):
        raise ValueError("Incomplete original turn identity")
    if not isinstance(attempts, list) or not isinstance(confirmed_refusals, dict):
        raise ValueError("Expected ordered receipts and reconciled refusal codes by request ID")
    if type(max_retries) is not int or max_retries < 0:
        raise ValueError("Invalid retry allowance")

    result = {"action": "reconcile", "error_request_ids": []}
    if not isinstance(restored_scope, dict) or type(restored_scope.get("turn")) is not int:
        return result
    if any(restored_scope.get(key) != scope[key] for key in ("model", "id", "turn", "body_sha256")):
        return result

    success = None
    refusals = set()
    for attempt in attempts:
        row = attempt.get("row") if isinstance(attempt, dict) else None
        if not isinstance(row, dict) or type(row.get("turn")) is not int:
            continue
        if (row.get("id"), row.get("turn"), row.get("body_sha256")) != (sample, turn, digest):
            continue
        rid = row.get("request_id")
        if not isinstance(rid, str) or not rid.strip():
            continue
        if row.get("model") not in (None, model):
            continue
        if type(row.get("http")) is int and 400 <= row["http"] < 600:
            result["error_request_ids"].append(rid)
        if row.get("http") == 200 and row.get("model") == model:
            message = row.get("assistant_message") or {}
            final = row.get("kind") == "final" and isinstance(row.get("raw"), str) and row["raw"].strip()
            tool_call = row.get("kind") == "tool_call" and isinstance(message, dict) and message.get("tool_calls")
            if success is None and (final or tool_call):
                success = rid
        elif (type(row.get("http")) is int and 400 <= row["http"] < 600
              and row.get("kind") == "upstream_error"
              and not row.get("raw") and isinstance(row.get("api_code"), str) and row["api_code"]
              and confirmed_refusals.get(rid) == row["api_code"]):
            # Failed responses may omit model. Their matching dispatch digest includes it.
            refusals.add(rid)

    if success is not None:
        return {**result, "action": "reuse", "request_id": success}
    if not attempts or len(refusals) != len(attempts):
        return result
    remaining = max_retries - (len(attempts) - 1)
    if remaining <= 0:
        return {**result, "action": "exhausted"}
    return {**result, "action": "retry", "max_additional": remaining}


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Read an interrupted evaluation's turn ledger without dispatching.")
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--output", type=Path, help="Also save this read-only decision snapshot to a new file.")
    args = parser.parse_args()
    ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    plans = []
    for item in ledger:
        decision = turn_decision(item["scope"], item["restored_scope"], item["attempts"],
                                 item["confirmed_refusals"], item["max_retries"])
        plans.append({**item["scope"], **decision})
    result = json.dumps(plans, ensure_ascii=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as export:
            export.write(result + "\n")
    print(result)
