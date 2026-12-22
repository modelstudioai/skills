"""Inspect the bundled tool-intent Agentic OPD example without running its code."""

import argparse
import ast
import hashlib
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path


DEMO = "extra_demos/tool_intent_agentic_opd/"
MIB = 1024 * 1024


def member_bytes(package, relative, limit):
    member = package.getinfo(DEMO + relative)
    if (member.file_size > limit or member.is_dir()
            or member.compress_type not in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED)):
        raise ValueError("unsupported_member")
    return package.read(member)


def script_resources(source):
    functions = [node for node in ast.parse(source.decode("utf-8")).body
                 if isinstance(node, ast.AsyncFunctionDef) and node.name == "submit"]
    if len(functions) != 1:
        raise ValueError("unsupported_submit")
    calls = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Attribute) and node.func.attr == "run"
             and isinstance(node.func.value, ast.Name) and node.func.value.id == "client"]
    if len(calls) != 1:
        raise ValueError("ambiguous_sdk_call")
    fields = {field.arg: field.value for field in calls[0].keywords}
    if None in fields or len(fields) != len(calls[0].keywords):
        raise ValueError("ambiguous_sdk_call")
    for name, argument in (("model", "student_model"), ("teacher_model", "teacher_model")):
        value = fields.get(name)
        if (not isinstance(value, ast.Attribute) or value.attr != argument
                or not isinstance(value.value, ast.Name) or value.value.id != "args"):
            raise ValueError("unsupported_model_binding")
    resource_dict = fields.get("resources")
    if not isinstance(resource_dict, ast.Dict):
        raise ValueError("nonliteral_resources")
    resources = {}
    for key, value in zip(resource_dict.keys, resource_dict.values):
        if (not isinstance(key, ast.Constant) or not isinstance(key.value, str)
                or key.value in resources or not isinstance(value, ast.Constant)):
            raise ValueError("nonliteral_resources")
        resources[key.value] = value.value
    if (set(resources) != {"charge_type", "mtu_spec_code", "mtu_capacity"}
            or resources["charge_type"] not in ("mtu_postpaid", "mtu_prepaid")
            or not isinstance(resources["mtu_spec_code"], str)
            or not re.fullmatch(r"MTU[0-9]+", resources["mtu_spec_code"])
            or type(resources["mtu_capacity"]) is not int or resources["mtu_capacity"] <= 0):
        raise ValueError("unsupported_resources")
    return resources


def dataset_summary(raw):
    lines = raw.decode("utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or any(not isinstance(json.loads(line), dict) for line in lines):
        raise ValueError("invalid_dataset")
    return {"rows": len(lines), "sha256": hashlib.sha256(raw).hexdigest()}


def inspect_package(args):
    with args.package.open("rb") as stream:
        if stream.seek(0, 2) > 128 * MIB:
            raise ValueError("unsupported_size")
        with zipfile.ZipFile(stream) as package:
            names = package.namelist()
            if len(names) != len(set(names)):
                raise ValueError("duplicate_members")
            source = member_bytes(package, "submit_job.py", MIB)
            resources = script_resources(source)
            datasets = {role: dataset_summary(member_bytes(package, f"data/{role}.jsonl", 16 * MIB))
                        for role in ("train", "validation")}
            wheels = [name[len(DEMO):] for name in names if name.startswith(DEMO)
                      and re.fullmatch(r"dashscope-[a-zA-Z0-9._+!-]+\.whl", name[len(DEMO):])]
            if len(wheels) != 1:
                raise ValueError("ambiguous_wheel")
            digest = hashlib.sha256(member_bytes(package, wheels[0], 32 * MIB)).hexdigest()
            readme = (member_bytes(package, "README.md", MIB).decode("utf-8")
                      if DEMO + "README.md" in names else "")
    hashes = re.findall(r"\bwheel\s+sha-?256\b(?:\s+is)?\s*[:=]?\s*`?([0-9a-f]{64})\b", readme, re.I)
    # The customer demo identifies the SDK commit and checksum on consecutive lines.
    hashes += re.findall(
        r"The bundled wheel was built from dashscope/dashscope-sdk-python at `[0-9a-f]{7,40}`\.\s+"
        r"Its SHA256 is `([0-9a-f]{64})`", readme, re.I,
    )
    expected = hashes[0].lower() if len(hashes) == 1 else None
    blockers = []
    if expected is None:
        blockers.append("wheel_checksum_unverified")
    elif digest != expected:
        blockers.append("wheel_checksum_mismatch")
    if resources["mtu_capacity"] != args.mtu_count:
        blockers.append("mtu_capacity_mismatch")
    return {"mode": "static", "student": args.student, "teacher": args.teacher,
            "requested_mtu": args.mtu_count, "resources": resources, "datasets": datasets,
            "script_sha256": hashlib.sha256(source).hexdigest(),
            "wheel": {"name": wheels[0], "sha256": digest, "expected_sha256": expected},
            "blockers": blockers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--student", required=True)
    parser.add_argument("--teacher", required=True)
    parser.add_argument("--mtu-count", required=True, type=int)
    args = parser.parse_args()
    if args.mtu_count < 1 or not args.student.strip() or not args.teacher.strip():
        print(json.dumps({"error": "invalid_preview_input"}))
        return 1
    try:
        report = inspect_package(args)
    except (OSError, EOFError, ValueError, SyntaxError, KeyError, RuntimeError, zipfile.BadZipFile, zlib.error):
        print(json.dumps({"error": "invalid_or_unsupported_package"}))
        return 1
    print(json.dumps(report, ensure_ascii=False))
    return 2 if report["blockers"] else 0


if __name__ == "__main__":
    sys.exit(main())
