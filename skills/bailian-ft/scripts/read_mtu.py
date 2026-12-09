"""Read a prepaid instance or a job's MTU records in their verified workspace."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from upload_eval_file import business_ok, gateway_ok


class IncompleteReceipt(ValueError):
    """The returned data cannot establish the requested scope or coverage."""


def bl(*args):
    result = subprocess.run(["bl", *args], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
    if result.returncode:
        # The underlying error can include account data; a failed request never selects another identity.
        raise ValueError(f"bl 查询失败（退出码 {result.returncode}），请核对原身份及权限。")
    return json.loads(result.stdout)


def console(args, path, query):
    if args.switch_agent is None or args.switch_agent < 1:
        raise ValueError("需使用 Console 复核，请先取得原工作空间的正数 switch_agent。")
    api = "zeldaHttp.dashscopeFinetune./zelda/api/v1/finetune/" + path + ".m_efm"
    receipt = bl("console", "call", "--config", args.config, "--console-site", args.site,
                 "--console-region", args.region, "--workspace-id", args.workspace_id,
                 "--console-switch-agent", str(args.switch_agent), "--api", api,
                 "--data", json.dumps({"input": query}), "--output", "json")
    gateway = receipt.get("data") if isinstance(receipt, dict) else None
    version = gateway.get("DataV2") if isinstance(gateway, dict) else None
    result = version.get("data") if isinstance(version, dict) else None
    if not all(gateway_ok(layer) for layer in (receipt, gateway, version, result)) or not business_ok(result):
        raise ValueError("原空间 Console 业务回执未成功。")
    return result.get("data")


def file_revision(path):
    try:
        stat = os.stat(path)
    except OSError:
        return None
    return f"{stat.st_dev}:{stat.st_ino}:{stat.st_ctime_ns}:{stat.st_mtime_ns}:{stat.st_size}"


def scope_for(args):
    return {"profile": args.config, "site": args.site, "region": args.region, "workspaceId": args.workspace_id}


def current_config_binding(args):
    config = bl("config", "show", "--config", args.config, "--output", "json")
    active = config.get("active", {})
    url = config.get("DASHSCOPE_BASE_URL") if active.get("base_url") == "env" else config.get("base_url")
    path = config.get("config_file")
    if (config.get("config") != args.config or active.get("api_key") != "config" or not string(url)
            or config.get("api_key_capabilities") or not string(path)
            or config.get("workspace_id") not in (None, "", args.workspace_id)
            or config.get("console_site") not in (None, "", args.site)
            or config.get("console_region") not in (None, "", args.region)):
        return None
    revision = file_revision(path)
    if revision is None:
        return None
    return path, {**scope_for(args), "baseUrl": url, "apiKeySource": "config", "credentialRevision": revision}


def native_binding(args, path):
    if args.key_scope is None:
        return None
    try:
        scope = json.loads(args.key_scope.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(scope, dict) or any(scope.get(k) != v for k, v in scope_for(args).items()):
        return None
    commands = bl("--introspect")["commands"]
    if not isinstance(commands, list) or not all(isinstance(c, dict) and isinstance(c.get("path"), list) for c in commands):
        raise ValueError("无法识别本机命令目录。")
    if not any(c["path"] == path for c in commands):
        return None
    current = current_config_binding(args)
    if current is not None and all(scope.get(k) == v for k, v in current[1].items()):
        return current[0], current[1]["credentialRevision"]
    return None


def native_read(binding, *command):
    if file_revision(binding[0]) != binding[1]:
        raise IncompleteReceipt("已验证的模型 Key 配置版本发生变化。")
    result = bl(*command)
    if file_revision(binding[0]) != binding[1]:
        raise IncompleteReceipt("本次查询期间模型 Key 配置版本发生变化。")
    return result

def integer(value):
    return type(value) is int and value >= 0


def string(value):
    return isinstance(value, str) and bool(value.strip())


def instance(args, native):
    if native:
        obj = native_read(native, "finetune", "mtu", "instances", "get", "--instance-id", args.instance_id,
                 "--config", args.config, "--output", "json")
    else:
        obj = console(args, "mtu/instances/detail", {"instanceId": args.instance_id})
    if not (isinstance(obj, dict) and obj.get("workspaceId") == args.workspace_id
            and obj.get("instanceId") == args.instance_id and integer(obj.get("availableCapacity"))
            and string(obj.get("status")) and (string(obj.get("expireTime")) or
                 (integer(obj.get("expireTime")) and obj["expireTime"] > 0))):
        raise IncompleteReceipt("实例详情的原空间、实例 ID、状态、可用容量或有效期无法核实。")
    return obj


def records(args, native):
    size = 20
    page = 1
    expected = None
    selected = []
    seen = set()
    while True:
        if native:
            obj = native_read(native, "finetune", "mtu", "usage", "records", "--job-id", args.job_id,
                     "--charge-type", "mtu_postpaid", "--page", str(page), "--page-size", str(size),
                     "--config", args.config, "--output", "json")
            key, page_key, size_key = "items", "page_no", "page_size"
        else:
            obj = console(args, "mtu/usage-query", {"queryType": "records", "jobId": args.job_id,
                          "workspaceId": args.workspace_id, "chargeType": "mtu_postpaid",
                          "pageNo": page, "pageSize": size})
            key, page_key, size_key = "records", "pageNo", "pageSize"
        if not isinstance(obj, dict) or not integer(obj.get("total")):
            raise IncompleteReceipt("用量回执缺少有效总数。")
        if expected is None:
            expected = obj["total"]
        rows = obj.get(key)
        if (not isinstance(rows, list) or obj["total"] != expected
                or ((native or page_key in obj) and (not integer(obj.get(page_key)) or obj[page_key] != page))
                or ((native or size_key in obj) and (not integer(obj.get(size_key)) or obj[size_key] != size))
                or len(rows) != min(size, expected - (page - 1) * size)):
            raise IncompleteReceipt("用量分页缺失或总数发生变化。")
        for row in rows:
            if not isinstance(row, dict) or not all(string(row.get(k)) for k in ("workspaceId", "jobId", "chargeType")):
                raise IncompleteReceipt("用量记录缺少作用域或计费标识。")
            if native and row["workspaceId"] != args.workspace_id:
                raise IncompleteReceipt("原生用量含其他空间的数据。")
            row_id = row.get("recordId")
            if string(row_id) or integer(row_id):
                identity = ("id", str(row_id))
            else:
                if native and expected > size:
                    raise IncompleteReceipt("跨页用量记录缺少唯一标识。")
                # Older receipts may omit recordId. Identical rows cannot prove distinct usage.
                identity = ("row", json.dumps(row, sort_keys=True, ensure_ascii=False))
            if identity in seen:
                raise IncompleteReceipt("用量记录出现重复，完整性待核。")
            seen.add(identity)
            if (row["workspaceId"], row["jobId"], row["chargeType"]) == (args.workspace_id, args.job_id, "mtu_postpaid"):
                if native and not string(row.get("billingInstanceId")):
                    raise IncompleteReceipt("缺少账单实例关联。")
                selected.append(row)
        if page * size >= expected:
            break
        page += 1
    if native and not selected:
        raise IncompleteReceipt("原生明细缺少原任务、原空间的记录。")
    return {"records": selected, "total": len(selected), "queriedTotal": expected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("config", "site", "region", "workspace-id"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--switch-agent", type=int)
    parser.add_argument("--key-scope", type=Path, help="non-secret receipt of the current model key's verified scope")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--record-binding", action="store_true", help="snapshot an independently verified profile key")
    target.add_argument("--instance-id")
    target.add_argument("--job-id")
    args = parser.parse_args()
    if not all(map(string, (args.config, args.site, args.region, args.workspace_id))):
        parser.error("请带上已核实的原空间。")
    if args.record_binding:
        current = current_config_binding(args)
        if current is None:
            raise ValueError("无法记录当前配置 Key 的绑定，请用原空间 Console。")
        return current[1]
    if not string(args.instance_id or args.job_id):
        parser.error("缺少资源标识。")
    read, leaf = (instance, ["instances", "get"]) if args.instance_id else (records, ["usage", "records"])
    binding = native_binding(args, ["finetune", "mtu", *leaf])
    if binding:
        try:
            return read(args, binding)
        except IncompleteReceipt as error:
            print(f"{error} 正在用原空间 Console 重新查询。", file=sys.stderr)
    return read(args, None)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
