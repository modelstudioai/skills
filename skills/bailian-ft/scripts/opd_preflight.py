"""Read-only checks for a pure-model OPD request, or submit the reviewed request once."""
import argparse
import hashlib
from datetime import datetime, timezone
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import shutil
import re
import subprocess
import sys
import tempfile

from opd_openapi import LORA, LoraAPI, OpenAPIError, add_training_type, lora_body


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


def file_digest(path):
    with path.open("rb") as stream:
        checksum = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
        return checksum.hexdigest()


def object_file(path):
    if path is None:
        return {}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} 应为 JSON 对象")
    return value


@lru_cache(maxsize=1)
def attribution_options():
    help_result = subprocess.run(["bl", "--help"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
    return ["--biz-from", "bailian-ft"] if b"--biz-from" in help_result.stdout else []


def call(scope, *args):
    try:
        command = ["bl", *args, "--config", scope.config, "--output", "json", *attribution_options()]
        result = subprocess.run(command, capture_output=True, text=True, timeout=300,
                                env={**os.environ, "BAILIAN_CALLER_TYPE": "script", "BAILIAN_CALLER_NAME": "bailian-ft"})
    except (OSError, subprocess.TimeoutExpired):
        return {}, [], "CLI_UNAVAILABLE_OR_TIMEOUT"
    try:
        data = json.loads(result.stdout)
    except ValueError:
        data = {}
    warnings = []
    code = None
    for line in result.stderr.splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("warning"), dict):
            warnings.append({k: obj["warning"][k] for k in ("code", "message") if k in obj["warning"]})
        if isinstance(obj, dict) and isinstance(obj.get("error"), dict):
            code = obj["error"].get("code")
    if result.returncode or not isinstance(data, dict) or not data:
        return {}, warnings, str(code or f"CLI_EXIT_{result.returncode}")
    return data, warnings, None


def stage(name, issues, **values):
    return {"name": name, "status": "blocked" if issues else "pass", "issues": issues, **values}


def read_inputs(a):
    supplied = {}
    problems = []
    for key, path in (("hyper", a.hyper_parameters_file), ("resource", a.resource_config_file), ("evidence", a.evidence)):
        try:
            supplied[key] = object_file(path)
        except (ValueError, OSError) as exc:
            supplied[key] = {}
            problems.append(f"检查 {key} 文件格式与可读性 ({type(exc).__name__})")
    hp = dict(supplied["hyper"])
    for item in a.hp:
        name, sep, value = item.partition("=")
        if not sep or not name or not value:
            problems.append("--hp 需要 name=value")
        else:
            if a.training_type == LORA:
                try:
                    value = json.loads(value)
                except json.JSONDecodeError:
                    pass  # Unquoted enum or module name.
            hp[name] = value
    if "training_type" in hp or (a.training_type != LORA and any(k.startswith("lora_") for k in hp)):
        problems.append("训练类型须单独指定，LoRA 超参需要 --training-type pg_opd_lora")
    resource = dict(supplied["resource"])
    if a.mtu_spec:
        resource["mtu_spec_code"] = a.mtu_spec
    if a.mtu_count is not None:
        resource["mtu_capacity"] = a.mtu_count
    if resource.get("charge_type", "mtu_postpaid") != "mtu_postpaid":
        problems.append("纯模型 OPD 需要 mtu_postpaid")
    scope = {"profile": a.config, "workspace_id": a.workspace_id, "student": a.base_model,
             "teacher": a.teacher_model, "mtu_spec": resource.get("mtu_spec_code")}
    if a.training_type == LORA:
        scope["training_type"] = LORA
        if not positive(resource.get("mtu_capacity")) or type(resource.get("mtu_capacity")) is not int:
            problems.append("LoRA 需要明确的正整数 mtu_capacity")
    evidence = supplied["evidence"]
    if evidence and (evidence.get("scope") != scope or not isinstance(evidence.get("source"), str)
                     or not evidence["source"].strip() or not isinstance(evidence.get("defaults", {}), dict)):
        problems.append("补齐同一师生、规格、profile 和空间的依据来源与 defaults")
        evidence = {}
    return hp, resource, evidence, scope, stage("inputs", problems)


def data_check(a):
    rows, issues, warnings = [], [], []
    local_count = 0
    count_known = True
    for role, inputs in (("datasets", a.datasets), ("validations", a.validations)):
        if inputs is None:
            continue
        for raw in inputs.split(","):
            value = raw.strip()
            path = Path(value)
            if value and path.is_file():
                if a.training_type == LORA:
                    issues.append(f"{role} 请先校验并上传本地文件，使用原空间的 Files ID")
                    continue
                checksum = file_digest(path)
                report, cli_warnings, error = call(a, "dataset", "validate", "--file", value,
                                                   "--schema", "chatml", "--full-validate")
                warnings.extend(cli_warnings)
                warnings.extend({k: issue[k] for k in ("code", "message", "line") if k in issue}
                                for issue in (report.get("warnings") or []) if isinstance(issue, dict))
                count = report.get("stats", {}).get("totalRecords")
                if error or report.get("valid") is not True or type(count) is not int or count < 1:
                    issues.append(f"{role} 全量校验失败，按本地校验回执修复数据 ({error or 'INVALID_DATA'})")
                    count_known = count_known and role != "datasets"
                elif role == "datasets":
                    local_count += count
                rows.append({"role": role, "path": str(path.resolve()), "sha256": checksum, "rows": count})
            elif re.fullmatch(r"file[-_][A-Za-z0-9_-]+", value):
                rows.append({"role": role, "file_id": value})
                if role == "datasets":
                    count_known = False
            else:
                issues.append(f"{role} 需要存在的本地文件或原上传回执中的 Files ID")
    return stage("datasets", issues, inputs=rows), local_count if count_known else None, warnings


def positive(value):
    try:
        if isinstance(value, bool):
            return None
        n = int(str(value))
        return n if n > 0 else None
    except (ValueError, TypeError):
        return None


def validate_overrides(rows, overrides):
    by_name = {row.get("name"): row for row in rows if isinstance(row, dict)}
    issues = []
    for name, value in overrides.items():
        row = by_name.get(name)
        if row is None:
            if name != "save_strategy" or value not in ("steps", "epoch"):
                issues.append(f"{name}: unsupported")
            continue
        if row.get("editable") is False:
            issues.append(f"{name}: not_editable")
            continue
        options = row.get("support_values") or []
        text = str(value).lower() if isinstance(value, bool) else str(value)
        if options and text not in [str(x) for x in options]:
            issues.append(f"{name}: not_supported")
            continue
        bounds = row.get("data_range") or []
        kind = row.get("type")
        if kind not in ("number", "intInputNumber", "floatInputNumber") and len(bounds) != 2 and row.get("step") is None:
            continue
        try:
            number = float(value)
            if not math.isfinite(number) or isinstance(value, bool) or (kind == "intInputNumber" and not number.is_integer()):
                raise ValueError()
            lower = float(bounds[0]) if len(bounds) == 2 and bounds[0] is not None else None
            upper = float(bounds[1]) if len(bounds) == 2 and bounds[1] is not None else None
            if (lower is not None and (number < lower or (number == lower and row.get("left_range") == "exclude"))
                    or upper is not None and (number > upper or (number == upper and row.get("right_range") == "exclude"))):
                issues.append(f"{name}: out_of_range")
                continue
            step = float(row.get("step") or 0)
            if step > 0:
                increments = (number - (lower or 0)) / step
                if not math.isclose(increments, round(increments), rel_tol=0, abs_tol=1e-9):
                    issues.append(f"{name}: invalid_step")
        except (TypeError, ValueError, OverflowError):
            issues.append(f"{name}: invalid_number_or_descriptor")
    return issues


def capacity_check(hp, resource, mode):
    names = ("nnodes_training", "n_gpus_training", "nnodes_rollout", "n_gpus_rollout",
             "opd_teacher_nnodes", "opd_teacher_n_gpus_per_node", "opd_teacher_num_replicas")
    values = [positive(hp.get(k)) for k in names]
    declared = positive(resource.get("mtu_capacity"))
    if not all(values) or declared is None:
        return stage("capacity", ["补齐待发容量和七项布局或出示同组合有效默认值"], declared=declared)
    tn, tg, rn, rg, teacher_nodes, teacher_cards, replicas = values
    teacher = teacher_nodes * teacher_cards * replicas
    totals = {"external": (tn + rn) * tg + teacher, "internal": tn * tg + rn * rg + teacher}
    issues = []
    if mode not in (None, "internal", "external"):
        issues.append("教师模式仅接受已核实的 external 或 internal")
    elif mode and totals[mode] != declared:
        issues.append("声明容量与已确认教师模式不符")
    elif not mode and declared not in totals.values():
        issues.append("声明容量与两种布局均不符")
    elif not mode and totals["external"] != totals["internal"]:
        issues.append("两种估算不同，先核实本组合实际教师模式再批准开训")
    return stage("capacity", issues, declared=declared, teacher_mode=mode, teacher_gpus=teacher, estimates=totals)


def batch_check(hp, local_count, verified):
    batch, epochs = positive(hp.get("batch_size")), positive(hp.get("n_epochs"))
    issues = []
    # The raw local count is an upper bound after preprocessing.
    count = local_count if verified is None else positive(verified)
    if verified is not None and (count is None or (local_count is not None and count > local_count)):
        issues.append("有效题数与输入不符，核对原文件回执")
    if not (count and batch and epochs):
        issues.append("核实同一训练输入的有效题数、batch_size、n_epochs")
    steps = count * epochs // batch if count and batch and epochs else None
    if steps == 0:
        issues.append("本轮为零步，补题或调整批大小、轮数后重新预检")
    mini, rollouts = positive(hp.get("ppo_mini_batch_size")), positive(hp.get("n_rollouts"))
    if mini and (not rollouts or not batch or mini > batch * rollouts):
        issues.append("核对 ppo_mini_batch_size ≤ batch_size × n_rollouts")
    return stage("batch", issues, records=count, count_basis="confirmed" if verified is not None else "local_upper_bound",
                 steps=steps, min_records=math.ceil(batch / epochs) if batch and epochs else None)


def run_args(a):
    args = ["finetune", "opd", "run", "--base-model", a.base_model, "--teacher-model", a.teacher_model,
            "--workspace-id", a.workspace_id, "--datasets", a.datasets, "--job-name", a.job_name]
    for name in ("validations", "hyper_parameters_file", "resource_config_file", "mtu_spec", "mtu_count"):
        v = getattr(a, name)
        if v is not None:
            args.extend(["--" + name.replace("_", "-"), str(v)])
    for item in a.hp:
        args.extend(["--hp", item])
    return args


def authorization(a):
    auth, _, err = call(a, "finetune", "opd", "authorize", "--yes", "--workspace-id", a.workspace_id)
    required = [r for r in auth.get("checks", []) if r.get("required")]
    ready = not err and auth.get("ok") is True and required and all(r.get("status") == "READY" for r in required)
    return stage("authorize", [] if ready else [err or "在原空间完成所缺准入或角色授权后重查"],
                 checks=[{k: r.get(k) for k in ("name", "status", "required")} for r in auth.get("checks", [])])


def preflight(a, api=None):
    hp, resource, evidence, scope, inputs = read_inputs(a)
    data, local_count, warnings = data_check(a)
    checks = [inputs, data]
    checks.append(authorization(a))
    spec = scope["mtu_spec"]
    groups, issues, rows = {}, [], []
    for group in ("hyper", "resource"):
        if spec and a.training_type == LORA:
            try:
                descriptors, err = api.parameters(a.base_model, spec, group), None
            except OpenAPIError as exc:
                descriptors, err = None, str(exc)
        elif spec:
            result, _, err = call(a, "finetune", "opd", "params", "--workspace-id", a.workspace_id,
                                  "--base-model", a.base_model, "--mtu-spec-code", spec, "--param-type", group)
            descriptors = result.get("output", {}).get("hyper_params")
        else:
            descriptors, err = None, "MISSING_MTU_SPEC"
        groups[group] = len(descriptors) if isinstance(descriptors, list) else None
        if err or not groups[group]:
            issues.append(f"{group}: {err or 'EMPTY_SCHEMA'}，未取得该组合的参数约束")
        else:
            rows.extend(descriptors)
    if all(groups.values()):
        issues.extend(validate_overrides(rows, hp))
    parameters = stage("parameters", issues, groups=groups)
    if a.training_type == LORA:
        # Keep the reviewed constraints visible without applying recommendations as overrides.
        fields = ("type", "editable", "support_values", "data_range", "left_range", "right_range",
                  "step", "defaultValue", "recommend_value")
        parameters["constraints"] = {row["name"]: {k: row[k] for k in fields if k in row} for row in rows}
    checks.append(parameters)
    resolved = {**evidence.get("defaults", {}), **hp}
    checks.append(capacity_check(resolved, resource, evidence.get("teacher_mode")))
    evidence_ids = [r.get("file_id", r.get("sha256")) for r in data["inputs"] if r["role"] == "datasets"]
    verified = evidence.get("effective_records")
    if verified is not None and evidence.get("training_inputs") != evidence_ids:
        data["status"] = "blocked"
        data["issues"].append("实收条数的训练 Files ID 或本地摘要与本次输入不符")
    checks.append(batch_check(resolved, local_count, verified))
    if a.training_type == LORA:
        body = lora_body(a, data["inputs"], hp, resource)
        preview, err = {}, None
        valid_route = bool(body.get("training_datasets")) and api.workspace == a.workspace_id
    else:
        preview, cli_warnings, err = call(a, *run_args(a), "--dry-run")
        warnings.extend(cli_warnings)
        body = preview.get("body") or {}
        valid_route = preview.get("action") == "finetune.opd.run" and preview.get("workspace_id") == a.workspace_id
    preview_issues = []
    limit = positive(resolved.get("opd_teacher_max_model_len"))
    if limit and any((positive(resolved.get(k)) or 0) > limit for k in ("max_length", "max_prompt_length")):
        preview_issues.append("学生长度超过已核实的教师上限，修正后重验")
    valid = (valid_route and body.get("training_type") == a.training_type
             and body.get("model") == a.base_model and body.get("teacher_model") == a.teacher_model
             and body.get("job_name") == a.job_name and body.get("resource_config", {}).get("charge_type") == "mtu_postpaid")
    if not valid or err:
        preview_issues.append(err or "预演参数与原请求不符")
    checks.append(stage("preview", preview_issues))
    return {"ok": all(s["status"] == "pass" for s in checks), "scope": scope, "stages": checks,
            "body_preview": body, "pending_uploads": preview.get("pending_uploads", []), "warnings": warnings,
            "evidence": evidence}


def atomic_json(path, obj):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as out:
        try:
            json.dump(obj, out, ensure_ascii=False)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            os.unlink(out.name)
            raise
    os.replace(out.name, path)


def execute(a):
    a.run_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    attempt = a.run_dir / "opd-attempt.json"
    if a.action == "submit":
        if not a.approved_digest or not a.approval_ref or not a.approval_ref.strip():
            raise ValueError("付费提交须提供已审阅的摘要和可追溯的本轮用户授权")
        if attempt.exists():
            raise ValueError("此运行目录已有提交记录；先按原 ID 或原空间对账")
    api = LoraAPI(a) if a.training_type == LORA else None
    report = preflight(a, api)
    if api:
        report["endpoint"] = api.endpoint
    fingerprint = digest(report)
    if a.action == "preflight":
        report["digest"] = fingerprint
        atomic_json(a.run_dir / "opd-preflight.json", report)
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["ok"] else 1
    approved = object_file(a.run_dir / "opd-preflight.json")
    if (not report["ok"] or approved.pop("digest", None) != a.approved_digest
            or digest(approved) != a.approved_digest or fingerprint != a.approved_digest):
        raise ValueError("预检受阻或当前输入、告警或配置与获准报告不同；重新预检并确认")
    if api:
        # Only Files IDs are accepted here. Submit the verified in-memory body unchanged.
        return submit_once(a, None, attempt, fingerprint, report, api)
    with tempfile.TemporaryDirectory(prefix="opd-inputs-", dir=a.run_dir) as folder:
        frozen = freeze_submission(a, report, Path(folder))
        return submit_once(a, frozen, attempt, fingerprint, report)


def freeze_submission(a, report, folder):
    """Use the exact reviewed bytes even if another process edits a source during upload."""
    frozen = argparse.Namespace(**vars(a))
    paths = {}
    for role in ("datasets", "validations"):
        values = []
        for item in report["stages"][1]["inputs"]:
            if item["role"] != role:
                continue
            if "path" in item:
                original = Path(item["path"])
                subdir = folder / str(len(paths))
                subdir.mkdir()
                copy = subdir / original.name
                shutil.copyfile(original, copy)
                if file_digest(copy) != item["sha256"]:
                    raise ValueError("本地数据在预检后发生变化；重新预检并确认")
                paths[str(copy)] = item["path"]
                values.append(str(copy))
            else:
                values.append(item["file_id"])
        setattr(frozen, role, ",".join(values) if values else None)
    # Freeze native wire values (including OPD learning-rate strings) and re-preview.
    body = report["body_preview"]
    frozen.hp, frozen.mtu_spec, frozen.mtu_count = [], None, None
    frozen.hyper_parameters_file = folder / "hyper.json" if "hyper_parameters" in body else None
    if frozen.hyper_parameters_file:
        atomic_json(frozen.hyper_parameters_file, body["hyper_parameters"])
    frozen.resource_config_file = folder / "resource.json"
    atomic_json(frozen.resource_config_file, body["resource_config"])
    preview, _, err = call(a, *run_args(frozen), "--dry-run")
    candidate = preview.get("body", {})
    def canonical(request):
        request = json.loads(json.dumps(request))
        for key in ("training_datasets", "validation_datasets"):
            for entry in request.get(key, []):
                value = entry.get("file_id")
                if value in paths:
                    entry["file_id"] = paths[value]
                elif value and Path(value).is_file():
                    entry["file_id"] = str(Path(value).resolve())
        return request
    if err or canonical(candidate) != canonical(body):
        raise ValueError("冻结后的待发请求与获准预演不同；停止提交")
    return frozen


def reserve_attempt(a, attempt, fingerprint, report):
    # Reserve the only submission slot before invoking bl or OpenAPI, including after a crash or timeout.
    record = {"state": "acceptance_unknown", "started_at": datetime.now(timezone.utc).isoformat(), "scope": report["scope"], "job_name": a.job_name,
              "approved_digest": fingerprint, "approval_ref": a.approval_ref}
    try:
        with os.fdopen(os.open(attempt, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600), "w", encoding="utf-8") as out:
            json.dump(record, out, ensure_ascii=False)
            out.flush()
            os.fsync(out.fileno())
    except FileExistsError:
        raise ValueError("同一运行的提交已经启动，沿原记录对账") from None
    return record


def submit_once(a, frozen, attempt, fingerprint, report, api=None):
    record = reserve_attempt(a, attempt, fingerprint, report)
    if a.training_type == LORA:
        try:
            job_id, err = api.request(body=report["body_preview"]).get("job_id"), None
        except OpenAPIError as exc:
            job_id, err = None, str(exc)
    else:
        result, _, err = call(a, *run_args(frozen), "--yes")
        job_id = (result.get("output") or result.get("data") or {}).get("job_id")
    if isinstance(job_id, str) and job_id.strip() and not err:
        record.update(state="accepted", job_id=job_id)
    else:
        record.update(next="reconcile_opd.py", error=err or "MISSING_JOB_ID")
    atomic_json(attempt, record)
    print(json.dumps(record, ensure_ascii=False))
    return 0 if record["state"] == "accepted" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preflight", "submit"])
    add_training_type(parser)
    for name in ("config", "workspace-id", "base-model", "teacher-model", "datasets", "job-name"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--validations")
    parser.add_argument("--mtu-spec")
    parser.add_argument("--mtu-count", type=int)
    parser.add_argument("--hp", action="append", default=[])
    for name in ("hyper-parameters-file", "resource-config-file", "evidence"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--approved-digest")
    parser.add_argument("--approval-ref")
    try:
        return execute(parser.parse_args())
    except (ValueError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
