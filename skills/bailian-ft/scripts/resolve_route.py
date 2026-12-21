"""Bind one production bl invocation to a verified site, region, and workspace."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

REGIONS = {"cn-beijing": "https://dashscope.aliyuncs.com",
           "ap-southeast-1": "https://dashscope-intl.aliyuncs.com"}
SITES = ("domestic", "international")
PUBLIC = ["finetune", "capability"]
DOMAINS = {"workspace", "console", "dataset", "finetune", "deploy", "eval", "text", "multimodal", "image", "audio", "video"}


class RouteError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RouteError(message)


def profile_fields(site, region, workspace=None):
    require(site in SITES and region in REGIONS, "站点或地域不在已核实的生产网关表内")
    result = {"console_site": site, "console_region": region, "base_url": REGIONS[region]}
    if workspace is not None:
        require(re.fullmatch(r"(?:ws|llm)-[a-z0-9-]+", workspace), "请核实工作空间 ID")
        result["workspace_id"] = workspace
    return result


def init_profile(directory, fields):
    # Only initialize a new, private, credential-free CLI directory.
    directory.mkdir(mode=0o700)
    with (directory / "config.json").open("x", encoding="utf-8") as stream:
        json.dump(fields, stream)


def local(bl, env, *args):
    result = subprocess.run([bl, *args], env=env, capture_output=True, timeout=30)
    require(result.returncode == 0, "本机 CLI 配置或命令读取失败，请核对 bl 版本和 profile")
    try:
        data = json.loads(result.stdout)
    except ValueError:
        raise RouteError("CLI 未返回有效的本地配置或命令说明") from None
    require(isinstance(data, dict) and not data.get("error"), "读取本机配置或命令失败")
    return data


def option(argv, flag):
    matches = [i for i, word in enumerate(argv) if word.split("=", 1)[0] == flag]
    if not matches:
        return None
    require(len(matches) == 1, f"重复参数 {flag}")
    i = matches[0]
    value = argv[i].split("=", 1)[1] if "=" in argv[i] else next(iter(argv[i+1:i+2]), "")
    require(value and not value.startswith("-"), f"缺少参数值 {flag}")
    return value


def inspect_command(bl, env, argv):
    if argv[:1] == ["bl"]:
        argv.pop(0)
    require(argv and argv[0] in DOMAINS, "仅支持百炼生产业务命令，请核对该命令的实际网关")
    path = argv[:next((i for i, x in enumerate(argv) if x.startswith("-")), len(argv))]
    require(len(path) >= 2 and all(re.fullmatch(r"[a-z0-9-]+", x) for x in path), "请给出完整子命令")
    # Discover the command's auth domain offline. No business arguments are sent to introspection.
    info = local(bl, env, *path, "--introspect")
    leaves = [row for row in info.get("commands", []) if row.get("path") == path]
    require(len(leaves) == 1, "本机 CLI 未识别该子命令")
    auth = leaves[0].get("auth")
    require(path == PUBLIC or auth in ("apiKey", "console"), "仅对已确认的云端命令执行选路")
    for word in argv:
        flag = word.partition("=")[0]
        if flag.startswith("--"):
            require(re.fullmatch(r"--[a-z0-9-]+", flag) and flag not in {
                "--api-key", "--access-token", "--access-key-id", "--access-key-secret", "--security-token",
                "--console-gateway", "--endpoint", "--verbose", "--introspect", "--help", "--version",
            }, "不接受临时身份、调试输出或未核实的参数形式")
    if path == ["finetune", "text", "create"] and any("oss://" in x for x in argv):
        require(option(argv, "--oss-region"), "OSS 挂载必须指定已核对的桶地域 --oss-region")
    return path, auth


def verify(cfg, name, fields, env, auth, path, argv):
    public = path == PUBLIC
    workspace = fields.get("workspace_id")
    # The public catalog reads stored Console fields and ignores the model endpoint.
    for key, default in (("console_site", "domestic"), ("console_region", "cn-beijing")):
        actual = cfg.get(key) or (default if public else None)
        require(actual == fields[key], f"{key} 未配置或与目标不一致")
    if public:
        return None
    if workspace:
        require(cfg.get("workspace_id") == workspace, "profile 的 workspace_id 未绑定目标空间")
        require(not env.get("BAILIAN_WORKSPACE_ID") or env["BAILIAN_WORKSPACE_ID"] == workspace,
                "BAILIAN_WORKSPACE_ID 覆盖到其他空间")
    if auth == "console":
        oauth = cfg.get("aliyun_oauth") or {}
        if oauth.get("console_enabled"):
            # bl profileSite treats OAuth records saved before international support as domestic.
            require(oauth.get("console_site", "domestic") == fields["console_site"]
                    and oauth.get("console_region") == fields["console_region"],
                    "OAuth 会话的站点或地域与目标不一致，请在该站点重新授权")
        return None
    active = cfg.get("active") or {}
    require(name == "default" or "api_key_capabilities" not in cfg,
            "命名 profile 设置了 api_key_capabilities，可能回退默认账号，请使用专用配置")
    if active.get("api_key") == "env" and cfg.get("api_key"):
        raise RouteError("DASHSCOPE_API_KEY 覆盖了 profile 的身份，请使用隔离的同空间配置")
    require(active.get("api_key") in ("env", "config"), "缺少目标空间的模型 API Key")
    source = "DASHSCOPE_BASE_URL" if env.get("DASHSCOPE_BASE_URL", "").strip() else "profile.base_url"
    endpoint = option(argv, "--base-url")
    if endpoint:
        source = "--base-url"
    else:
        endpoint = env["DASHSCOPE_BASE_URL"] if source == "DASHSCOPE_BASE_URL" else cfg.get("base_url")
    approved = {fields["base_url"]}
    if workspace:
        approved.add(f"https://{workspace}.{fields['console_region']}.maas.aliyuncs.com")
    require(isinstance(endpoint, str) and endpoint.rstrip("/") in approved,
            f"{source} 与选定地域或工作空间不一致，或端点尚未核实")
    return endpoint.rstrip("/")


def check_singapore_mu(bl, env, name, argv):
    """Require an exact deployable ID and its own postpaid template before purchase."""
    model = option(argv, "--model-name")
    spec = option(argv, "--deploy-spec")
    capacity = option(argv, "--capacity")
    require(model and spec and capacity and re.fullmatch(r"[1-9][0-9]*", capacity),
            "新加坡 MU 部署须明确目标模型、后付模板和总容量")
    require(option(argv, "--billing-method") in (None, "POST_PAY"), "只支持已核实的 MU 后付方案")
    # Never derive a parent model name from a tuned ID. Short pages may precede the target.
    support = "已停止部署。请联系百炼模型部署支持人员，提供地域、工作空间、模型 ID 和训练任务 ID。"
    sources = ("custom",) if "-ft-" in model else ("custom", "base")
    for source in sources:
        seen = set()
        page = 1
        while True:
            data = local(bl, env, "deploy", "models", "--source", source, "--page", str(page),
                         "--page-size", "100", "--config", name, "--output", "json", "--biz-from", "bailian-ft")
            rows = data.get("items")
            require(isinstance(rows, list), "部署目录返回不完整，已停止创建")
            matches = [r for r in rows if r.get("model_name") == model]
            if matches:
                require(len(matches) == 1, "目标部署目录存在同名记录，请核对精确模型")
                postpaid = [t for p in matches[0].get("plans") or [] if p.get("plan") == "mu"
                            for t in p.get("templates") or [] if t.get("charge_type") == "post_paid"]
                require(postpaid, "未找到可用于本次后付 MU 部署的模板。" + support)
                templates = [t for t in postpaid if (t.get("deploy_spec") or t.get("template_id")) == spec]
                require(templates, "所选模板与当前模型不匹配。" + support)
                require(len(templates) == 1, "所选模板在部署目录中不唯一，已停止创建")
                unit = templates[0].get("capacity_unit_per_instance")
                require(type(unit) is int and unit > 0 and int(capacity) % unit == 0,
                        "容量与该模板的单实例单位不匹配或单位未知")
                return
            names = {r.get("model_name") for r in rows if r.get("model_name")}
            total = data.get("total")
            if not rows and total is None:
                break
            if type(total) is int and len(seen | names) >= total:
                break
            require(names - seen, "部署目录分页不完整，已停止创建")
            seen.update(names)
            page += 1
    raise RouteError("当前模型未找到任何可用于部署的模板。" + support)


def route(args):
    env = os.environ.copy()
    require(env.get("BAILIAN_PRE", "").strip().lower() in ("", "0", "false"), "预发或未知环境，生产路由已停止")
    env["BAILIAN_PRE"] = "0"
    fields = profile_fields(args.site, args.region, args.workspace_id)
    if args.init_dir:
        require(args.workspace_id and not args.command and not args.run and not args.profile,
                "初始化只接受站点、地域、工作空间和全新目录")
        init_profile(args.init_dir, fields)
        print(json.dumps({"profile": "default", **fields}, ensure_ascii=False))
        return 0
    argv = args.command[1:] if args.command[:1] == ["--"] else args.command[:]
    bl = shutil.which("bl")
    require(bl, "找不到 bl")
    path, auth = inspect_command(bl, env, argv)
    public = path == PUBLIC
    require(public or args.workspace_id or path == ["workspace", "list"], "本次操作必须指定目标工作空间")
    if args.region != "cn-beijing":
        require(path[:2] != ["finetune", "compress"], "当前模型压缩入口仅核实北京地域")
    profile = option(argv, "--config")
    require(not profile or not args.profile or args.profile == profile, "命令与指定的 profile 不一致")
    explicit = profile or args.profile
    for flag, value in (("--console-site", args.site), ("--console-region", args.region),
                        ("--workspace-id", args.workspace_id), ("--base-url", None)):
        actual = option(argv, flag)
        if actual is not None:
            require(not public and (actual == value or flag == "--base-url" and auth == "apiKey"),
                    f"{flag} 与目标或命令类型冲突")
    listing = local(bl, env, "config", "list", "--output", "json")
    names = listing.get("profiles", [])
    require(not explicit or explicit in names, "指定的 profile 不存在，禁止回退")
    active = listing.get("active_config")
    matches = {}
    errors = []
    for name in ([explicit] if explicit else names):
        try:
            cfg = local(bl, env, "config", "show", "--config", name, "--output", "json")
            require(cfg.get("config") == name, "CLI 返回了其他 profile")
            matches[name] = verify(cfg, name, fields, env, auth, path, argv)
        except RouteError as exc:
            errors.append(str(exc))
    with tempfile.TemporaryDirectory() as tmp:
        if public and not explicit and not matches:
            init_profile(Path(tmp) / "catalog", fields)
            env["BAILIAN_CONFIG_DIR"] = str(Path(tmp) / "catalog")
            matches["default"] = None
            active = "default"
        require(matches, "没有匹配配置。" + "；".join(dict.fromkeys(errors)))
        require(active in matches or len(matches) == 1, "多个匹配配置，请指定 --profile")
        name = active if active in matches else next(iter(matches))
        endpoint = matches[name]
        if not profile:
            argv.extend(["--config", name])
        # Pin Console resolution even if a later CLI process has a different active profile.
        if auth == "console" or path in (["finetune", "params"], ["finetune", "text", "create"]):
            for flag, value in (("--console-site", args.site), ("--console-region", args.region)):
                if option(argv, flag) is None:
                    argv.extend([flag, value])
        if endpoint:
            env["DASHSCOPE_BASE_URL"] = endpoint
        if args.workspace_id and not public:
            env["BAILIAN_WORKSPACE_ID"] = args.workspace_id
        if not option(argv, "--biz-from"):
            argv.extend(["--biz-from", "bailian-ft"])
        if not args.run:
            print(json.dumps({"profile": name, "site": args.site, "region": args.region, "workspace": args.workspace_id,
                              "model_endpoint": endpoint, "auth": auth, "command": path, "executed": False,
                              "temporary_catalog": env.get("BAILIAN_CONFIG_DIR") == str(Path(tmp) / "catalog")}))
            return 0
        if (args.site == "international" and args.region == "ap-southeast-1"
                and path == ["deploy", "text", "create"] and option(argv, "--plan") == "mu"
                and "--dry-run" not in argv):
            check_singapore_mu(bl, env, name, argv)
        return subprocess.run([bl, *argv], env=env).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--site", required=True, choices=SITES)
    parser.add_argument("--region", required=True, choices=REGIONS)
    parser.add_argument("--profile")
    parser.add_argument("--workspace-id")
    parser.add_argument("--init-dir", type=Path)
    parser.add_argument("--run", action="store_true", help="Execute one checked command, otherwise inspect only")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    try:
        return route(parser.parse_args())
    except RouteError as exc:
        print(str(exc), file=sys.stderr)
    except (OSError, subprocess.TimeoutExpired, TypeError, AttributeError, ValueError):
        print("无法核对生产路由，请检查 CLI、配置格式和目录是否为空", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
