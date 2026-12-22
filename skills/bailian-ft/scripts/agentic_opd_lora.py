"""Review or submit a workspace-bound Agentic OPD LoRA SDK job."""
import argparse
import asyncio
import importlib.metadata
import json
import logging
import os
from pathlib import Path
import shutil
import sys
import tempfile

from opd_openapi import LORA, LoraAPI
from opd_preflight import (atomic_json, authorization, batch_check, capacity_check, digest, file_digest,
                           object_file, reserve_attempt, stage, validate_overrides)
from preview_agentic_opd import dataset_summary
from resolve_route import RouteError, require


def prepare(args, folder, endpoint):
    """Snapshot the local inputs. Only the function sources, requirements and SDK go to FC."""
    source = args.workspace_dir.resolve(strict=True)
    package = folder / "package"
    package.mkdir()
    wheels = list(source.glob("dashscope-*.whl"))
    require(len(wheels) == 1, "工作目录须包含一个已核验的 DashScope wheel")
    wheel = wheels[0]
    config = folder / "job.yaml"
    shutil.copyfile(args.recipe, config)
    for path in [wheel, source / "requirements.txt", *(source / "functions").rglob("*.py")]:
        require(path.is_file() and not path.is_symlink() and source in path.resolve().parents,
                "组件文件缺失或越出工作目录")
        target = package / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    require(file_digest(package / wheel.name) == args.wheel_sha256, "SDK wheel 摘要与已核实版本不符")
    version = importlib.metadata.version("dashscope")
    require(wheel.name.startswith(f"dashscope-{version}-"), "隔离环境中的 SDK 与函数包版本不一致")
    # These settings are captured at SDK import, including the file and function gateways.
    require(not any(k.startswith("FC_") or k == "BAILIAN_FILE_API" for k in os.environ),
            "请在不含 FC_* 或 BAILIAN_FILE_API 覆盖项的独立进程运行")
    os.environ.update(DASHSCOPE_HTTP_BASE_URL=endpoint + "/api/v1", FC_PYPI_LIB="./" + wheel.name,
                      FC_LAYER_USED="True")
    from dashscope.finetune.agentic_rl import AgenticRL
    from dashscope.finetune.reinforcement import DASHSCOPE_HTTP_BASE_URL

    require(DASHSCOPE_HTTP_BASE_URL == endpoint + "/api/v1", "SDK 工作空间端点不符")
    client = AgenticRL(api_key=os.environ["DASHSCOPE_API_KEY"]).init(config_path=str(config))
    job = client.tuning
    require(str(job.training.type) == LORA and job.model.name and job.teacher_model,
            "需要显式 training.type=pg_opd_lora、学生和教师")
    roles = [str(f.type) for f in job.functions]
    require(roles.count("rollout") == 1 and set(roles) <= {"rollout", "reward"},
            "需要一个自定义 Rollout，可选 Reward")
    for f in job.functions:
        require(f.fcmodel and not f.entity_id and not f.fcmodel.extra_files and f.runtime and not f.runtime.env
                and f.fcmodel.requirements_path in ("requirements.txt", "./requirements.txt"),
                "请使用本轮组件源码与 requirements.txt，不传外部文件、环境变量或实例")
        module, _, cls = (f.fcmodel.classpath or "").rpartition(".")
        require(module.startswith("functions.") and all(n.isidentifier() for n in module.split("."))
                and cls.isidentifier() and package.joinpath(*module.split(".")).with_suffix(".py").is_file(),
                "组件 classpath 与源码不符")
        f.fcmodel.zipdir = str(package)
    rows = {}
    for ds in job.datasets:
        role = str(ds.type)
        require(role in ("training", "validation") and role not in rows and ds.file_name and not ds.file_id
                and str(ds.data_source_type) == "file_id" and not ds.download_url and not ds.mount_storage,
                "每个角色仅支持一份本地 JSONL 文件")
        original = (source / ds.file_name).resolve(strict=True)
        require(source in original.parents and original.suffix == ".jsonl", "数据须位于工作目录")
        path = folder / (role + ".jsonl")
        shutil.copyfile(original, path)
        rows[role] = dataset_summary(path.read_bytes())
        ds.file_name = str(path)
    require("training" in rows, "缺少训练数据")
    package_hash = digest({str(p.relative_to(package)): file_digest(p) for p in package.rglob("*") if p.is_file()})
    return client, rows, {"recipe": file_digest(config), "package": package_hash, "sdk": version,
                          "wheel": args.wheel_sha256}


def review(args, api, client, datasets, artifacts):
    job = client.tuning
    hp, resource = job.training.hyper_parameters or {}, job.training.resources or {}
    spec = resource.get("mtu_spec_code")
    require(resource.get("charge_type") == "mtu_postpaid" and spec and type(resource.get("mtu_capacity")) is int,
            "需要明确后付费 MTU 规格和容量")
    checks = [authorization(args)]
    groups = {name: api.parameters(job.model.name, spec, name) for name in ("hyper", "resource")}
    require(all(groups.values()), "训练或资源约束缺失，停止提交")
    checks.extend([stage("parameters", validate_overrides(groups["hyper"] + groups["resource"], hp)),
                   capacity_check(hp, resource, None), batch_check(hp, datasets["training"]["rows"], None)])
    scope = {"profile": args.config, "workspace_id": args.workspace_id, "student": job.model.name,
             "teacher": job.teacher_model, "mtu_spec": spec, "training_type": LORA}
    components = [{"type": str(f.type), "name": f.name, "classpath": f.fcmodel.classpath, "weight": f.weight,
                   "timeout": f.timeout, "runtime": f.runtime.model_dump(mode="json", exclude_none=True)}
                  for f in job.functions]
    return {"ok": all(c["status"] == "pass" for c in checks), "scope": scope, "endpoint": api.endpoint,
            "job_name": job.name, "stages": checks, "datasets": datasets, "components": components,
            "artifacts": artifacts, "hyper_parameters": hp, "resource_config": resource}


async def submit(client, record, attempt):
    # Split AgenticRL.run at its public stages so a timeout cannot trigger a second registration/upload.
    job = client.tuning
    record.update(stage="register")
    atomic_json(attempt, record)
    await client.register_functions(lazy_load=True)
    require(all(f.entity_id for f in job.functions), "缺少组件注册回执")
    record.update(stage="upload", components=[{"type": str(f.type), "entity_id": f.entity_id,
                                               "layer_code": f.runtime.layer_code} for f in job.functions])
    atomic_json(attempt, record)
    await client.upload_datasets(datasets=job.datasets)
    require(job.datasets and all(d.file_id for d in job.datasets), "缺少数据上传回执")
    for d in job.datasets:
        d.file_name = None
    record.update(stage="submit", files={str(d.type): d.file_id for d in job.datasets})
    atomic_json(attempt, record)
    require(str(job.training.type) == LORA, "训练类型改变，停止提交")
    result = client.submit_job(model=job.model.name, teacher_model=job.teacher_model, job_name=job.name)
    job_id = getattr(result.output, "job_id", None)
    require(result.status_code in (200, 201) and isinstance(job_id, str) and job_id, "受理状态未知，先对账")
    record.update(state="accepted", stage="accepted", job_id=job_id)
    atomic_json(attempt, record)
    return record


def execute(args):
    args.run_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    receipt = args.run_dir / "agentic-preflight.json"
    attempt = args.run_dir / "opd-attempt.json"
    if args.action == "submit":
        require(not attempt.exists(), "已有本轮操作记录，先按原空间对账")
        require(args.approved_digest and (args.approval_ref or "").strip(), "须提供本轮批准摘要和授权出处")
    api = LoraAPI(args, sdk_workspace=True)
    with tempfile.TemporaryDirectory() as tmp:
        client, datasets, artifacts = prepare(args, Path(tmp), api.endpoint)
        report = review(args, api, client, datasets, artifacts)
        fingerprint = digest(report)
        if args.action == "preflight":
            report["digest"] = fingerprint
            atomic_json(receipt, report)
            return report, 0 if report["ok"] else 1
        approved = object_file(receipt)
        require(report["ok"] and approved.pop("digest", None) == args.approved_digest == digest(approved) == fingerprint,
                "预检受阻或组件、数据、配置已变化，重新预检并确认")
        args.job_name = report["job_name"]
        record = reserve_attempt(args, attempt, fingerprint, report)
        return asyncio.run(submit(client, record, attempt)), 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "submit"))
    for name in ("config", "workspace-id", "wheel-sha256"):
        parser.add_argument("--" + name, required=True)
    for name in ("recipe", "workspace-dir", "run-dir"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--approved-digest")
    parser.add_argument("--approval-ref")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        result, code = execute(args)
    except Exception as exc:
        # SDK errors and logs may include signed URLs or dataset contents.
        result = {"ok": False, "error": str(exc) if isinstance(exc, RouteError) else type(exc).__name__,
                  "attempt_exists": (args.run_dir / "opd-attempt.json").exists()}
        code = 2
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
