#!/usr/bin/env python3
"""论文全文入库脚本（stdlib only，每篇论文独立知识库）。
API 链（官方文档样例）：applyFileUploadLease → OSS PUT → addFile → create_v2 → 轮询 index_job/status。
用法：python3 ingest.py <file.md> [kb_name]
凭据：环境变量 DASHSCOPE_API_KEY；空间：WORKSPACE_ID（或 BAILIAN_WORKSPACE_ID）。
输出：就绪的 index_id（写入 paper-state.json 用）。
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request


def _req(url, payload=None, method="POST"):
    headers = {"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"],
               "Content-Type": "application/json"}
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    name = sys.argv[2] if len(
        sys.argv) > 2 else "paper-" + os.path.basename(path)
    ws = os.environ.get("WORKSPACE_ID") or os.environ.get(
        "BAILIAN_WORKSPACE_ID")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,62}", ws or ""):
        sys.exit("ERROR: 需提供有效的 WORKSPACE_ID 或 BAILIAN_WORKSPACE_ID")
    if not os.environ.get("DASHSCOPE_API_KEY"):
        sys.exit("ERROR: 需环境变量 DASHSCOPE_API_KEY")
    base = "https://%s.cn-beijing.maas.aliyuncs.com" % ws

    content = open(path, "rb").read()
    lease = _req(base + "/api/v1/connector/dash/applyFileUploadLease", {
        "category": "default", "fileName": os.path.basename(path),
        "sizeBytes": str(len(content)),
        "contentMd5": hashlib.md5(content).hexdigest()})["data"]
    upload = lease["param"]
    if urllib.parse.urlsplit(upload["url"]).scheme != "https":
        sys.exit("ERROR: 上传地址必须使用 HTTPS")
    upload_request = urllib.request.Request(
        upload["url"], data=content, headers=upload["headers"], method="PUT"
    )
    with urllib.request.urlopen(upload_request, timeout=120) as response:
        response.read()
    file_id = _req(base + "/api/v1/connector/dash/addFile", {
        "leaseId": lease["leaseId"], "category": "default",
        "categoryType": "UNSTRUCTURED", "parser": "AUTO_SELECT"})["data"]["fileId"]

    data = _req(base + "/api/v1/indices/rag/index/create_v2", {
        "name": name[:20], "structureType": "unstructured", "sinkType": "DEFAULT",
        "sourceType": "DATA_CENTER_FILE", "embeddingModelName": "text-embedding-v4",
        "chunkSize": 600, "docIds": [file_id],
        "dataSources": [{"sourceType": "DATA_CENTER_FILE"}]})["data"]
    kb_id, job_id = data["pipelineId"], data["ingestionId"]

    while True:
        st = _req(base + "/api/v1/indices/rag/index_job/status?index_id=%s&job_id=%s"
                  % (kb_id, job_id), method="GET")["data"]["ingestion_status"]
        if st == "COMPLETED":
            break
        if st in ("FAILED", "CANCELLED"):
            sys.exit("ERROR: 导入失败 %s" % st)
        time.sleep(3)
    print(kb_id)


if __name__ == "__main__":
    main()
