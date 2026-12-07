"""Upload a reviewed ChatML dataset or an Excel file of existing predictions."""

import argparse
import hashlib
import http.client
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
import zipfile


POLICY_API = "zeldaEasy.broadscope-platform.modelConfig.getUploadFilePolicy"
PREDICTIONS_POLICY_API = "zeldaEasy.bmp.ossRpcService.getOssPostPolicy"
EXCEL_MAX_SIZE = 2 * 1024 * 1024
MIME_TYPES = {".jsonl": "application/jsonl", ".xls": "application/vnd.ms-excel",
              ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}


def freeze_file(path, snapshot, expected_count, expected_hash):
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as source:
        for count, line in enumerate(source, 1):
            try:
                item = json.loads(line.decode("utf-8"))
                messages = item["messages"]
                if (not isinstance(messages, list) or len(messages) < 2
                        or not all(isinstance(m, dict) for m in messages)
                        or not any(m.get("role") == "user" for m in messages[:-1])
                        or messages[-1].get("role") != "assistant"
                        or not isinstance(messages[-1].get("content"), str)
                        or not messages[-1]["content"].strip()):
                    raise ValueError
            except (TypeError, KeyError, UnicodeError, ValueError) as exc:
                raise ValueError(f"第 {count} 行缺少有效的 ChatML 输入和末条 assistant 参考答案。") from exc
            digest.update(line)
            snapshot.write(line)
    if not count or (expected_count is not None and expected_count != count):
        raise ValueError("评测集为空或条数与已确认值不符。")
    checksum = digest.hexdigest()
    if expected_hash is not None and expected_hash.lower() != checksum:
        raise ValueError("评测文件内容与确认的 SHA-256 不符。")
    size = snapshot.tell()
    snapshot.seek(0)
    return count, checksum, size


def freeze_predictions(path, snapshot, expected_count, expected_hash):
    suffix = path.suffix.lower()
    if suffix not in (".xls", ".xlsx"):
        raise ValueError("推理结果集需要 .xls 或 .xlsx 文件。")
    if expected_count is not None and expected_count < 1:
        raise ValueError("人工核对的样本数须为正数。")
    with path.open("rb") as source:
        content = source.read(EXCEL_MAX_SIZE + 1)
    if not content or len(content) > EXCEL_MAX_SIZE:
        raise ValueError("推理结果集为空或超过 2 MiB。")
    digest = hashlib.sha256(content).hexdigest()
    if not expected_hash or digest != expected_hash.lower():
        raise ValueError("推理结果集须与已确认的 SHA-256 一致。")
    snapshot.write(content)
    if suffix == ".xlsx":
        try:
            with zipfile.ZipFile(snapshot) as workbook:
                names = set(workbook.namelist())
                valid = {"[Content_Types].xml", "xl/workbook.xml"} <= names and any(
                    name.startswith("xl/worksheets/") and name.endswith(".xml") for name in names)
        except zipfile.BadZipFile:
            valid = False
    else:
        valid = content.startswith(bytes.fromhex("D0CF11E0A1B11AE1")) and any(
            stream.encode("utf-16le") in content for stream in ("Workbook\0", "Book\0"))
    if not valid:
        raise ValueError("文件容器与 Excel 扩展名不符。")
    snapshot.seek(0)
    return digest, len(content)


def gateway_ok(layer):
    if not isinstance(layer, dict):
        return False
    ret = layer.get("ret")
    return (layer.get("success") is not False and layer.get("successResponse") is not False
            and layer.get("failed") is not True and layer.get("errorCode") in (None, "", 0, "0", 200, "200")
            and (ret is None or isinstance(ret, list) and all(
                isinstance(msg, str) and msg.startswith("SUCCESS::") for msg in ret)))


def business_ok(layer):
    if not isinstance(layer, dict) or layer.get("success") is not True:
        return False
    code = layer.get("code")
    return (not isinstance(code, bool) and code in (None, "", 0, "0", 200, "200", "SUCCESS")
            and layer.get("codeEnum") in (None, "", "SUCCESS"))


def request_policy(options):
    predictions = options.format == "predictions"
    api = PREDICTIONS_POLICY_API if predictions else POLICY_API
    command = ["bl", "console", "call", "--api", api, "--data", "{}",
               "--config", options.config, "--workspace-id", options.workspace_id,
               "--console-region", options.console_region, "--console-site", options.console_site,
               "--console-switch-agent", str(options.console_switch_agent), "--timeout", "90", "--output", "json"]
    result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=100)
    if result.returncode:
        raise ValueError("未取得上传授权，请核对原 Console 身份和空间。")
    try:
        envelope = json.loads(result.stdout)
        gateway = envelope["data"]
        version = gateway["DataV2"]
        business = version["data"]
        if not all(gateway_ok(layer) for layer in (envelope, gateway, version, business)):
            raise ValueError
        policy = business["data"]
        if not business_ok(business) or not isinstance(policy, dict):
            raise ValueError
        if predictions:
            # The public Excel widget uses importdir when available, otherwise
            # appends model_evaluate/ to the policy's tenant directory.
            directory = policy.get("importdir")
            if not directory:
                if not isinstance(policy.get("dir"), str) or not policy["dir"].endswith("/"):
                    raise ValueError
                directory = policy["dir"] + "model_evaluate/"
            if not isinstance(directory, str) or not directory.strip("/") or policy.get("formData"):
                raise ValueError
            if policy.get("stsSecurityToken") and not policy.get("securityToken"):
                raise ValueError
            policy = {**policy, "dir": directory.rstrip("/") + "/",
                      "accessid": policy.get("accessid") or policy.get("accessId"),
                      "stsSecurityToken": policy.get("securityToken")}
        for field in ("host", "dir", "accessid", "policy", "signature"):
            if not isinstance(policy.get(field), str) or not policy[field]:
                raise ValueError
        return policy
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError("Console 未返回完整的上传授权。") from exc


def upload(snapshot, size, policy, suffix=".jsonl"):
    host = policy["host"]
    try:
        endpoint = urlsplit("https:" + host if host.startswith("//") else host)
    except ValueError as exc:
        raise ValueError("上传授权中的 OSS 地址无效。") from exc
    # Restrict the signed form to the bucket's own HTTPS OSS endpoint.
    match = re.fullmatch(r"([a-z0-9][a-z0-9-]*[a-z0-9])\.oss-[a-z0-9-]+\.aliyuncs\.com", endpoint.netloc)
    if (endpoint.scheme != "https" or not match or endpoint.path not in ("", "/")
            or endpoint.query or endpoint.fragment):
        raise ValueError("上传授权中的目标不是受支持的 HTTPS OSS 桶地址。")
    directory = policy["dir"]
    if directory.startswith("/") or any(c in directory for c in "\r\n?#\\:"):
        raise ValueError("上传授权中的对象前缀无效。")
    key = directory + "eval-" + secrets.token_hex(16) + suffix
    fields = {"key": key, "OSSAccessKeyId": policy["accessid"], "policy": policy["policy"],
              "Signature": policy["signature"], "success_action_status": "200"}
    if policy.get("stsSecurityToken"):
        fields["x-oss-security-token"] = policy["stsSecurityToken"]
    if any(not isinstance(value, str) or "\r" in value or "\n" in value for value in fields.values()):
        raise ValueError("上传授权中的表单字段无效。")
    boundary = "bailian-" + secrets.token_hex(16)
    prefix = "".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'
                     for name, value in fields.items())
    prefix += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="evaluation{suffix}"\r\n'
               f'Content-Type: {MIME_TYPES[suffix]}\r\n\r\n')
    head = prefix.encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    connection = http.client.HTTPSConnection(endpoint.netloc, timeout=90)
    try:
        connection.putrequest("POST", "/")
        connection.putheader("Content-Type", "multipart/form-data; boundary=" + boundary)
        connection.putheader("Content-Length", str(len(head) + size + len(tail)))
        connection.endheaders(head)
        while chunk := snapshot.read(64 * 1024):
            connection.send(chunk)
        connection.send(tail)
        with connection.getresponse() as response:
            # The signed form requests 200 with an empty body. A proxy may
            # return a login or error page with status 200 after receiving it.
            if response.status != 200 or response.length not in (0, None) or response.read(1):
                raise RuntimeError(f"OSS 返回 HTTP {response.status}，未取得约定的空正文 200 回执。"
                                   f"请在原空间核对本次对象 {match[1]}/{key}。")
    except (OSError, http.client.HTTPException) as exc:
        raise RuntimeError(f"OSS 上传回执未知，请先核对原对象 {match[1]}/{key}。") from exc
    finally:
        connection.close()
    return {"bucket": match[1], "fileKey": key}


def switch_agent_id(value):
    if not re.fullmatch(r"[0-9]{1,16}", value) or not 0 < int(value) <= 2**53 - 1:
        raise argparse.ArgumentTypeError("请提供本次已验证的正安全整数代理 UID。")
    return int(value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--format", choices=("chatml", "predictions"), default="chatml")
    parser.add_argument("--config", required=True)
    parser.add_argument("--console-site", choices=("domestic", "international"), required=True)
    parser.add_argument("--console-region", required=True)
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--console-switch-agent", type=switch_agent_id, required=True)
    parser.add_argument("--expected-count", type=int)
    parser.add_argument("--expected-sha256")
    options = parser.parse_args(argv)
    try:
        with tempfile.TemporaryFile() as snapshot:
            if options.format == "predictions":
                checksum, size = freeze_predictions(options.file, snapshot, options.expected_count, options.expected_sha256)
                suffix = options.file.suffix.lower()
                counts = {"reviewedCount": options.expected_count} if options.expected_count is not None else {}
            else:
                count, checksum, size = freeze_file(options.file, snapshot, options.expected_count, options.expected_sha256)
                suffix = ".jsonl"
                counts = {"count": count}
            receipt = upload(snapshot, size, request_policy(options), suffix)
    except (RuntimeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, subprocess.TimeoutExpired):
        print("文件或 bl 无法访问，或取得上传授权超时。请核对本地输入和 Console 身份。", file=sys.stderr)
        return 1
    print(json.dumps({**receipt, "fileName": options.file.name, **counts, "sha256": checksum}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
