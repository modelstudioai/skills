"""Check local RL dry-run inputs without importing application code or sending a job."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


def same_json(left, right):
    # Equality in Python would also accept true for 1 and 1.0 for 1.
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def local_file(root, name):
    path = (root / name).resolve()
    return root in path.parents and path.is_file() and path.stat().st_size > 0


def check_files(spec):
    errors = []
    functions = spec["functions"]
    if not any(f["type"] == "rollout" for f in functions):
        errors.append("missing_rollout")
    for n, f in enumerate(functions):
        fc = f.get("fcmodel") or {}
        folder = fc.get("zipdir")
        parts = (fc.get("classpath") or "").split(".")
        if not folder or len(parts) < 2 or not all(p.isidentifier() for p in parts):
            errors.append(f"functions[{n}].local_entry_unverified")
            continue
        root = Path(folder).resolve()
        module = Path(*parts[:-1])
        if not (local_file(root, module.with_suffix(".py")) or local_file(root, module / "__init__.py")):
            errors.append(f"functions[{n}].module_missing")
        req = fc.get("requirements_path")
        if req and not local_file(root, req):
            errors.append(f"functions[{n}].requirements_missing")
    return errors


def compare_original(spec, args):
    p = subprocess.run(["bl", "finetune", "get", "--config", args.config, "--job-id", args.job_id,
                        "--output", "json", "--biz-from", "bailian-ft"], capture_output=True,
                       stdin=subprocess.DEVNULL, check=True, timeout=60)
    reply = json.loads(p.stdout)
    if reply.get("error"):
        raise ValueError
    job = reply.get("output", reply)
    if job["job_id"] != args.job_id or job["training_type"] != "reinforcement":
        raise ValueError
    errors = []
    if spec["model"]["name"] != job["base_model"]:
        errors.append("model")
    files = [(r, d["file_id"]) for r in ("training", "validation") for d in (job.get(r + "_datasets") or [])]
    if not any(r == "training" and fid for r, fid in files) or files != [
            (d["type"], d.get("file_id")) for d in spec["datasets"]]:
        errors.append("dataset_roles_or_files")
    training = spec["training"]
    for key in ("charge_type", "mtu_spec_code", "mtu_capacity"):
        if job.get(key) is None or not same_json(job[key], training["resources"].get(key)):
            errors.append(key)
    old, new = job["hyper_parameters"], training["hyper_parameters"]
    if not isinstance(old, dict) or not old or not isinstance(new, dict):
        raise ValueError
    changed = sum(k not in old or k not in new or not same_json(old[k], new[k]) for k in old.keys() | new.keys())
    if changed:
        errors.append("hyper_parameters")
    return dict(parameter_count=len(old), changed=changed, config_errors=errors)


def inspect(preview, args):
    if (preview["action"] != "finetune.rl.run" or preview.get("job_id") or preview.get("is_opd")
            or preview["spec"]["training"]["type"] != "reinforcement"):
        raise ValueError
    spec = preview["spec"]
    result = dict(file_errors=check_files(spec), scope="static_only")
    if args.job_id:
        result.update(compare_original(spec, args))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job-id", help="Compare the original job in the selected profile (read only).")
    parser.add_argument("--config")
    args = parser.parse_args()
    if bool(args.job_id) != bool(args.config):
        parser.error("--config and --job-id must be provided together")
    try:
        result = inspect(json.load(sys.stdin), args)
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RuntimeError, subprocess.SubprocessError):
        sys.exit("Cannot verify dry-run or original job. Check profile, job, and response format.")
    print(json.dumps(result))
    sys.exit(int(bool(result["file_errors"] or result.get("config_errors"))))
