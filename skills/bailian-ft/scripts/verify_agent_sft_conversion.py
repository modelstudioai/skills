"""Verify a local SFT package and paired encoder exports. Never execute user training code."""

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import zipfile
import zlib
from contextlib import ExitStack
from itertools import zip_longest
from pathlib import Path


class Invalid(ValueError):
    pass


def check(ok, field):
    if not ok:
        raise Invalid(field)


def unique(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate_key")
    return result


def read_json(raw):
    try:
        value = json.loads(raw, object_pairs_hook=unique)
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise Invalid("invalid_json") from exc
    check(isinstance(value, dict), "expected_object")
    return value


def digest(path):
    if path is None:
        return None
    result = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def package(a):
    folder = a.destination
    manifest = read_json((folder / "manifest.json").read_bytes())
    for name, path in (("config", a.config), ("tools", a.tools), ("source", a.source),
                       ("data", folder / "data.jsonl")):
        check(manifest.get(name + "_sha256") == digest(path), name + "_changed")
    check(manifest.get("mode") in ("strict", "intent"), "mode")
    check(manifest.get("target") in ("standard", "per_message", "tool_boundary"), "target")
    data = folder / "data.jsonl"
    with zipfile.ZipFile(folder / "data.zip") as archive:
        check(archive.namelist() == ["data.jsonl"], "zip_members")
        check(archive.infolist()[0].file_size == data.stat().st_size, "zip_size")
        with archive.open("data.jsonl") as packed, data.open("rb") as plain:
            for block in iter(lambda: plain.read(1024 * 1024), b""):
                check(block == packed.read(len(block)), "zip_content")
            check(not packed.read(1), "zip_content")
    # Replay the installed converter, never a command from a receipt. A stale package
    # must fail even when both the ZIP and its local checksum were replaced together.
    with tempfile.TemporaryDirectory() as scratch:
        dest = Path(scratch) / "replay"
        cmd = [sys.executable, "-I", "-B", Path(__file__).with_name("convert_agent_sft.py"),
               a.source.resolve(), dest, "--mode", manifest["mode"], "--target", manifest["target"]]
        for option, value in (("--config", a.config), ("--tools", a.tools)):
            if value:
                cmd.extend((option, value.resolve()))
        result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        check(result.returncode == 0, "conversion_replay_failed")
        replay = read_json((dest / "manifest.json").read_bytes())
        check(replay == manifest and digest(dest / "data.jsonl") == manifest["data_sha256"], "replay_mismatch")
    return manifest


def trace(raw, line, number, manifest, max_length, *, binary_mask):
    row = read_json(raw)
    check(type(row.get("line")) is int and row["line"] == number, "trace_line")
    check(row.get("row_sha256") == hashlib.sha256(line.rstrip(b"\r\n")).hexdigest(), "stale_row")
    for field in ("config_sha256", "target"):
        check(row.get(field) == manifest[field], "stale_" + field)
    ids, labels = row.get("input_ids"), row.get("labels")
    check(isinstance(ids, list) and ids and isinstance(labels, list) and len(labels) == len(ids), "trace_shape")
    original = row.get("untruncated_length")
    check(type(original) is int and original >= len(ids), "untruncated_length")
    check("channel" in row and (row["channel"] is None or isinstance(row["channel"], str)), "channel")
    check("loss_scale" in row, "missing_loss_scale")
    weights = row["loss_scale"]
    if weights is None:
        # In binary encoding, labels are the complete mask.
        check(binary_mask, "missing_explicit_loss_scale")
        weights = [int(label != -100) for label in labels]
    check(isinstance(weights, list) and len(weights) == len(ids), "weight_shape")
    for token, label, weight in zip(ids, labels, weights):
        check(type(token) is int and token >= 0 and type(label) is int and label in (-100, token), "invalid_label")
        check(type(weight) in (float, int) and math.isfinite(weight) and weight >= 0, "invalid_weight")
    check(labels[0] == -100, "expected_unshifted_labels")
    active = sum(label != -100 for label in labels)
    check(active > 0 and any(w > 0 and l != -100 for l, w in zip(labels, weights)), "no_supervision")
    clipped = original != len(ids) or original > max_length
    return (ids, labels, weights), active, row["channel"] or "", clipped


def paired(a, manifest, report):
    config = read_json(a.config.read_bytes())
    for key in ("template", "agent_template", "swift_version", "tokenizer", "loss_scale", "truncation_strategy"):
        check(isinstance(config.get(key), str) and config[key].strip(), "missing_" + key)
    for key in ("is_binary_loss_scale", "add_non_thinking_prefix", "enable_channel_loss"):
        check(type(config.get(key)) is bool, "missing_" + key)
    limit = config.get("max_length")
    check(type(limit) is int and limit > 0, "max_length")
    check(not a.source_encoded.samefile(a.target_encoded), "same_export")
    exports = [digest(p) for p in (a.source_encoded, a.target_encoded)]
    counts = dict(input_ids=0, labels=0, loss_scale=0, channel=0, truncation=0)
    stats = [{"tokens": 0, "active_labels": 0, "named_channel_rows": 0} for _ in range(2)]
    first = None
    different = 0
    # The config describes the source. Per-message and boundary targets must
    # always supply their own weights, even when the source was binary.
    binary = config["is_binary_loss_scale"]
    masks = (binary, binary and manifest["target"] == "standard")
    paths = [a.source, a.destination / "data.jsonl", a.source_encoded, a.target_encoded]
    with ExitStack() as opened:
        streams = [opened.enter_context(p.open("rb")) for p in paths]
        rows = 0
        for rows, lines in enumerate(zip_longest(*streams), 1):
            report["line"] = rows
            check(None not in lines, "row_count")
            src = read_json(lines[0])
            expected = src.get("channel", src.get("extra", {}).get("channel")) or ""
            sides = [trace(lines[i+2], lines[i], rows, manifest, limit, binary_mask=masks[i])
                     for i in range(2)]
            diff = {}
            for (arrays, active, channel, clipped), totals in zip(sides, stats):
                totals["tokens"] += len(arrays[0])
                totals["active_labels"] += active
                totals["named_channel_rows"] += bool(channel)
                if channel != expected:
                    diff["channel"] = 1
                if clipped:
                    diff["truncation"] = 1
            positions = {}
            for field, left, right in zip(("input_ids", "labels", "loss_scale"), sides[0][0], sides[1][0]):
                for index, (x, y) in enumerate(zip_longest(left, right)):
                    if x == y or (field == "loss_scale" and None not in (x, y)
                                  and math.isclose(x, y, rel_tol=1e-6, abs_tol=0)):
                        continue
                    diff[field] = diff.get(field, 0) + 1
                    positions.setdefault(field, index)
            if diff:
                different += 1
                if not first:
                    first = {"line": rows, "counts": diff, "first_token_index": positions}
                for field, count in diff.items():
                    counts[field] += count
    report.pop("line", None)
    check(rows == manifest["rows"] and rows > 0, "row_count")
    current = [digest(p) for p in paths]
    check(current == [manifest["source_sha256"], manifest["data_sha256"], *exports]
          and digest(a.config) == manifest["config_sha256"], "changed_during_check")
    report.update(source=stats[0], target_encoding=stats[1], mismatches=counts,
                  different_rows=different, first_difference=first, max_length=limit,
                  source_export_sha256=exports[0], target_export_sha256=exports[1])
    if different:
        report.update(status="SEMANTIC_DIFF", encoding_match=False)
        return 2
    # Intent changes require their own review, even if this split happens to match.
    report.update(status="TOKEN_EQUIVALENT" if manifest["mode"] == "strict" else "STRUCTURE_VERIFIED",
                  encoding_match=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    for flag in ("config", "tools", "source-encoded", "target-encoded", "report"):
        parser.add_argument("--" + flag, type=Path)
    args = parser.parse_args()
    report = {"status": "BLOCKED"}
    try:
        m = package(args)
        report.update({k: m[k] for k in ("mode", "target", "rows", "source_sha256", "data_sha256", "config_sha256")})
        if args.source_encoded or args.target_encoded:
            check(args.source_encoded and args.target_encoded and args.config, "need_config_and_both_exports")
            code = paired(args, m, report)
        else:
            report["status"] = "STRUCTURE_VERIFIED"
            code = 0
        if args.report:
            with args.report.open("x", encoding="utf-8") as stream:
                print(json.dumps(report, ensure_ascii=False), file=stream)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RuntimeError, zipfile.BadZipFile, zlib.error, EOFError) as exc:
        report.update(status="BLOCKED", error=str(exc) if isinstance(exc, Invalid) else type(exc).__name__)
        code = 1
    print(json.dumps(report, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
