---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide
---

# 知识库 API 指南

使用 API Key 和业务空间 ID 直接检索已有知识库，或用 Python、cURL、Node.js 从上传文件开始建库。

使用百炼 API Key 和业务空间 ID，您可以上传文件、创建文档搜索类知识库，并直接检索其中的文本切片。本文使用华北 2（北京）地域的 [Knowledge API](../../../../application-api-reference/rag-api/rag-api-overview.md)，通过 DashScope 网关发送 HTTP 请求。

-   如果**已有文档搜索类知识库**，用知识库 ID 直接[检索单个知识库](#fa1aa9ede9zck)。参数与返回字段见[单库检索（Retrieve）](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)。
-   **从零开始**，运行 [Python、cURL 或 Node.js 完整示例](#complete-examples)，用一份虚构的商品资料验证检索结果。
-   如果项目使用 **AccessKey 签名**，请运行[阿里云 OpenAPI SDK 示例](../../../../_short/rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#complete-examples)。两套接口都有 `Retrieve`，可按[请求路径和参数](../../../../application-api-reference/rag-api/rag-api-overview.md#h-ragapi-overview-openapi)区分。

<a id="准备环境"></a>

<a id="71fcfbd434agq"></a>

## 准备环境

1.  在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)复制北京地域的业务空间 ID，在同一空间的 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取密钥。RAM 用户需先[加入该业务空间](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)并获得[调用权限](../../../../application-api-reference/rag-api/rag-api-authentication.md)。
2.  在 macOS 或 Linux 终端中将以下占位符替换为实际值。已有这两个环境变量时可直接使用。

<a id="code-block"></a>

```bash
export WORKSPACE_ID="YOUR_WORKSPACE_ID"
export DASHSCOPE_API_KEY="YOUR_API_KEY"
```

业务空间 ID 决定请求发往哪个空间，API Key 用于鉴权。请在服务端读取密钥，避免写入源代码或日志。

<a id="检索已有知识库"></a>

<a id="fa1aa9ede9zck"></a>

## 检索已有知识库

将 `YOUR_INDEX_ID` 替换为当前业务空间内索引已就绪的文档搜索类知识库 ID，根据文档内容修改 `query`。单库检索无需发布检索服务。

请只选一种方式。Python 需安装 requests（`python3 -m pip install requests`）。cURL 示例使用 Bash，Node.js 示例使用内置 `fetch`，请保存为 `.mjs` 文件并用 `node` 运行。

`rerank_top_n` 限制最终返回的切片数。下面的请求最多返回 2 条。要确认参数生效，可先用能命中多条切片的问题检索，再将该值改为 1，对比 `data.nodes` 的长度。

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
import requests

url = f"https://{os.environ['WORKSPACE_ID']}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve"
r = requests.post(url, headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
                  json={"index_id": "YOUR_INDEX_ID", "query": "星野A17手机的价格是多少？", "rerank_top_n": 2},
                  timeout=45, allow_redirects=False)
r.raise_for_status()
print(r.json())
```

<a id="fig-code-group-curl-tab"></a>

cURL

<a id="code-code-group-curl"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -fsS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{"index_id":"YOUR_INDEX_ID","query":"星野A17手机的价格是多少？","rerank_top_n":2}'
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
const { WORKSPACE_ID, DASHSCOPE_API_KEY } = process.env;
const url = "https://" + WORKSPACE_ID + ".cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve";
const r = await fetch(url, {
  method: "POST", redirect: "error", signal: AbortSignal.timeout(45000),
  headers: { Authorization: "Bearer " + DASHSCOPE_API_KEY, "Content-Type": "application/json" },
  body: JSON.stringify({ index_id: "YOUR_INDEX_ID", query: "星野A17手机的价格是多少？", rerank_top_n: 2 })
});
if (!r.ok) throw Error("HTTP " + r.status);
console.log(JSON.stringify(await r.json()));
```

先检查 HTTP 状态。响应中如有[业务错误](../../../../application-api-reference/rag-api/rag-api-errors.md#parse-error)，根据 `code` 和 `message` 排查。请求成功但 `data.nodes` 为空时，检查[文档状态](../data-connection-overview/documents.md#h-ragdoc-status)，再用文档中的原句重试。

响应的 `data.nodes` 包含命中的切片。用 `text` 读取文本，用 `metadata.doc_id` 对照[库内文档列表](../../../../application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)核对来源。需要跨库检索时，先[发布检索服务](../service/rag-knowledge-retrieval.md)，再用服务的 `agent_id` 调用 [Search](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)。

<a id="完整示例"></a>

<a id="complete-examples"></a>

## 完整示例

从下表选择一种方式，在终端中设置好[环境变量](#71fcfbd434agq)，再将对应页签的完整代码保存到本地。三个脚本分别独立运行。

| 方式 | 保存为 | 运行环境 |
| --- | --- | --- |
| Python | `kb_demo.py` | Python 3 和 requests |
| cURL | `kb_demo.sh` | Bash、curl、jq 1.6 或更高版本、OpenSSL |
| Node.js | `kb_demo.mjs` | Node.js 22 或更高版本，使用内置 fetch |

示例将 `embeddingModelName` 设为 `text-embedding-v4`。在控制台建库时，可以按[知识库配置](../data-connection-overview/rag-knowledge-base.md)选择向量模型。

> **说明**
>
> 每次运行会上传虚构的商品资料，创建一个名称随机的测试知识库，结束时尝试删除本次创建的库和文件。运行会产生[相关费用](#7ea6dace3ej4u)。如果只想检索已有库，请使用[只读示例](#fa1aa9ede9zck)。

<a id="保存脚本"></a>

<a id="example-create"></a>

### 保存脚本

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import hashlib
import json
import sys
import os
import time
import uuid
import requests

BASE = f"https://{os.environ['WORKSPACE_ID']}.cn-beijing.maas.aliyuncs.com"
AUTH = {"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]}
FILES = "/api/v1/connector/dash/"
KB = "/api/v1/indices/rag/index/"

SAMPLE = "星野A17手机官方售价2399元，电池容量为五千毫安时。此段为虚构的产品资料，仅用于测试。"
REVISION = "星野A17手机现价2199元，新增薄荷绿色版本。此段为虚构的产品资料，仅用于测试。"
QUESTION = "星野A17手机的价格是多少？"
EXTRA = "星野A17手机的保修期为自购机日起十二个月。"
REVISED = "星野A17手机的保修期为自购机日起二十四个月。"
PROMPT = "从资料中提取 A17 手机的价格，返回 JSON 对象，字段 price 为以元为单位的整数。"

def api(path, payload, method="POST"):
    args = {"params": payload} if method == "GET" else {"json": payload}
    r = requests.request(method, BASE + path, headers=AUTH, timeout=45,
                         allow_redirects=False, **args)
    if (path == KB + "delete" and r.status_code == 400
            and r.json().get("code") == "Index.IndexStatusError"):
        return False
    r.raise_for_status()
    body = r.json()
    status = str(body.get("status_code", body.get("status", 200)))
    if (status not in ("200", "SUCCESS") or body.get("success") is False
            or body.get("code") not in (None, "Success", "SUCCESS", 200, "200")):
        raise RuntimeError((path, body.get("code"), body.get("request_id", body.get("requestId"))))
    return body.get("data", body)

def wait_for(check, seconds=300):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = check()
        if result:
            return result
        time.sleep(3)
    raise TimeoutError("Check the resource status before retrying.")

def upload(name, data):
    lease = api(FILES + "applyFileUploadLease", {
        "category": "default", "fileName": name, "sizeBytes": str(len(data)),
        "contentMd5": hashlib.md5(data).hexdigest()
    })
    p = lease["param"]
    try:
        r = requests.put(p["url"], data=data, headers=p["headers"],
                         timeout=60, allow_redirects=False)
    except requests.RequestException:
        raise RuntimeError("Upload failed") from None
    if not 200 <= r.status_code < 300:
        raise RuntimeError(("Upload failed", r.status_code))
    file = api(FILES + "addFile", {"leaseId": lease["leaseId"],
               "category": "default", "parser": "AUTO_SELECT"})
    return file["fileId"]

def parsed(fid):
    state = api(FILES + "describeFile", {"fileId": fid})["status"]
    if state == "FAIL":
        raise RuntimeError(("Parse failed", fid))
    return state == "PARSE_SUCCESS"

def create(name, fid):
    return api(KB + "create_v2", {
        "name": name, "structureType": "unstructured", "sinkType": "BUILT_IN",
        "sourceType": "DATA_CENTER_FILE", "docIds": [fid],
        "embeddingModelName": "text-embedding-v4", "chunkSize": 600
    })

def finished(index_id, job_id, fid):
    job = api("/api/v1/indices/rag/index_job/status",
              {"index_id": index_id, "job_id": job_id}, "GET")
    state = job["ingestion_status"]
    if state in ("PENDING", "RUNNING"):
        return False
    if state != "COMPLETED" or not any(
        row["doc_id"] == fid and row["status"] == "FINISH" for row in job["rows"]
    ):
        raise RuntimeError(("Import failed", job_id))
    return True

def retrieve(index_id, query):
    return api(KB + "retrieve", {"index_id": index_id, "query": query, "rerank_top_n": 2})["nodes"]

def answer(nodes):
    context = "\n".join(n["text"] for n in nodes)
    r = requests.post(BASE + "/compatible-mode/v1/chat/completions",
        headers=AUTH, timeout=60, allow_redirects=False, json={
            "model": "qwen-plus", "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": context}
            ]
        })
    r.raise_for_status()
    return json.loads(r.json()["choices"][0]["message"]["content"])

def upload_ready(suffix, text):
    fid = upload(name + suffix + ".txt", text.encode("utf-8"))
    files.append(fid)
    print("File:", fid, flush=True)
    wait_for(lambda: parsed(fid))
    return fid

def search(fid, price):
    def match():
        nodes = retrieve(index_id, QUESTION)
        return [n for n in nodes if n["metadata"]["doc_id"] == fid and price in n["text"]]
    nodes = wait_for(match)
    print("Retrieved:", nodes[0]["text"], flush=True)
    return nodes

def replace_file(old_id):
    fid = upload_ready("-v2", REVISION)
    job = api(KB + "job/create", {"indexId": index_id,
              "sourceType": "DATA_CENTER_FILE", "docIds": [fid]})
    print("Job:", job["ingestionId"])
    wait_for(lambda: finished(index_id, job["ingestionId"], fid))
    search(fid, "2199")
    api(KB + "delete_file", {"index_id": index_id, "doc_ids": [old_id]})
    def only_new():
        data = api(KB + "files", {"index_id": index_id, "page_number": 1,
                   "page_size": 20}, "GET")
        return [item["doc_id"] for item in data["rows"]] == [fid]
    wait_for(only_new)
    print("Updated")
    return fid

def manage_chunks(fid):
    def read():
        data = api(KB + "chunklist", {"indexId": index_id, "docId": fid,
                   "pageNum": 1, "pageSize": 10})
        return {n["metadata"]["_id"]: n["text"] for n in data["nodes"]
                if n["metadata"]["doc_id"] == fid}
    before = wait_for(read)
    payload = {"pipelineId": index_id, "dataId": fid}
    api(KB + "chunk/create", {**payload, "field": {"content": EXTRA}})
    def added():
        ids = [k for k, v in read().items() if k not in before and EXTRA in v]
        return ids[0] if len(ids) == 1 else None
    cid = wait_for(added)
    api(KB + "chunk/update", {**payload, "chunkId": cid, "content": REVISED,
                              "isDisplayedChunkContent": True})
    wait_for(lambda: REVISED in read().get(cid, ""))
    api(KB + "chunk/delete", {"pipelineId": index_id, "chunkIds": [cid]})
    wait_for(lambda: read() == before)
    print("Chunks verified")

def lookup():
    data = api(KB + "list", {"pipeline_name": name, "page_number": 1,
               "page_size": 20}, "GET")
    return [r["id"] for r in data["rows"] if r["name"] == name]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "basic"
    if mode not in ("basic", "json", "update", "chunks", "all"):
        raise SystemExit("Use basic, json, update, chunks or all")
    name = "kb" + uuid.uuid4().hex[:12]
    files, index_id = [], None
    print("Demo:", name, flush=True)
    try:
        fid = upload_ready("", SAMPLE)
        result = create(name, fid)
        index_id = result["pipelineId"]
        print("Index:", index_id, "Job:", result["ingestionId"], flush=True)
        wait_for(lambda: finished(index_id, result["ingestionId"], fid))
        nodes = search(fid, "2399")
        if mode in ("json", "all"):
            print("Price:", answer(nodes)["price"])
        if mode in ("update", "all"):
            fid = replace_file(fid)
        if mode in ("chunks", "all"):
            manage_chunks(fid)
    finally:
        if index_id:
            def delete_test_index():
                if lookup() != [index_id]:
                    raise RuntimeError("Check the test ID before cleanup")
                return api(KB + "delete", {"index_id": index_id}) is not False

            wait_for(delete_test_index)
            wait_for(lambda: not lookup())
        for fid in files:
            api(FILES + "deleteFile", {"fileId": fid})
        print("Cleaned up")
```

<a id="fig-code-group-2-curl-tab"></a>

cURL

<a id="code-code-group-2-curl"></a>

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${WORKSPACE_ID:?Set WORKSPACE_ID}" "${DASHSCOPE_API_KEY:?Set DASHSCOPE_API_KEY}"
base="https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com"
files=/api/v1/connector/dash/
kb=/api/v1/indices/rag/index/
mode=${1:-basic}
case "$mode" in basic|json|update|chunks|all) ;; *) echo "Unknown mode" >&2; exit 1 ;; esac
name="kb$(openssl rand -hex 6)"
index_id=""
first=""
second=""
SAMPLE='星野A17手机官方售价2399元，电池容量为五千毫安时。此段为虚构的产品资料，仅用于测试。'
REVISION='星野A17手机现价2199元，新增薄荷绿色版本。此段为虚构的产品资料，仅用于测试。'
QUESTION='星野A17手机的价格是多少？'
EXTRA='星野A17手机的保修期为自购机日起十二个月。'
REVISED='星野A17手机的保修期为自购机日起二十四个月。'
PROMPT='从资料中提取 A17 手机的价格，返回 JSON 对象，字段 price 为以元为单位的整数。'

api() {
  local path=$1
  shift
  printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
    curl -q -fsS --max-time 60 -H @- -H 'Content-Type: application/json' "$base$path" "$@" |
    jq -ce '
      if ((.status_code // .status // 200 | tostring) | IN("200","SUCCESS"))
         and .success != false and ((.code // "Success" | tostring) | IN("Success","SUCCESS","200"))
      then .data // .
      else error([.code, .request_id // .requestId] | tostring) end'
}

post() { api "$1" --data-binary "$2"; }
field() { jq -er "$1 | select(type == \"string\" and length > 0)"; }

poll() {
  local deadline=$((SECONDS + 300)) state
  while (( SECONDS < deadline )); do
    state=$("$@") || return 1
    case "$state" in
      ready) return 0 ;;
      wait) sleep 3 ;;
      *) echo "Failed: $1" >&2; return 1 ;;
    esac
  done
  echo "Timed out: $1" >&2
  return 1
}

upload() {
  local text=$2 bytes md5 lease
  bytes=$(printf %s "$text" | wc -c | tr -d ' ')
  md5=$(printf %s "$text" | openssl dgst -md5 -r | awk '{print $1}')
  lease=$(post "${files}applyFileUploadLease" "$(jq -nc --arg f "$1" --arg s "$bytes" --arg m "$md5" \
    '{category:"default",fileName:$f,sizeBytes:$s,contentMd5:$m}')") || return 1
  printf %s "$lease" | jq -r '
    "url = " + (.param.url | @json),
    (.param.headers | to_entries[] | "header = " + ((.key + ": " + .value) | @json))' |
    curl -q -fsS --max-time 60 --config - -X PUT --data-binary "$text" -o /dev/null || return 1
  post "${files}addFile" "$(jq -c '{leaseId,category:"default",parser:"AUTO_SELECT"}' <<<"$lease")" |
    field '.fileId'
}

parsed() {
  post "${files}describeFile" "$(jq -nc --arg f "$1" '{fileId:$f}')" |
    jq -r 'if .status=="PARSE_SUCCESS" then "ready" elif .status=="FAIL" then "failed" else "wait" end'
}

imported() {
  api /api/v1/indices/rag/index_job/status -G --data-urlencode "index_id=$index_id" \
    --data-urlencode "job_id=$1" | jq -r --arg f "$2" '
      if .ingestion_status=="COMPLETED" and any(.rows[]; .doc_id==$f and .status=="FINISH")
      then "ready" elif (.ingestion_status | IN("PENDING","RUNNING")) then "wait" else "failed" end'
}

retrieve() {
  post "${kb}retrieve" "$(jq -nc --arg i "$index_id" --arg q "$QUESTION" \
    '{index_id:$i,query:$q,rerank_top_n:2}')" |
    jq -r --arg f "$1" --arg price "$2" \
    '[.nodes[] | select(.metadata.doc_id==$f and (.text | contains($price))) | .text] | join("\n")'
}

search() {
  local text
  text=$(retrieve "$1" "$2") || return 1
  if [[ -n "$text" ]]; then echo ready; else echo wait; fi
}

answer() {
  post /compatible-mode/v1/chat/completions "$(jq -nc --arg p "$PROMPT" --arg t "$1" \
    '{model:"qwen-plus",response_format:{type:"json_object"},
      messages:[{role:"system",content:$p},{role:"user",content:$t}]}')" |
    jq -er '"Price: " + (.choices[0].message.content | fromjson | .price | tostring)'
}

only_new() {
  api "${kb}files" -G --data-urlencode "index_id=$index_id" -d page_number=1 -d page_size=20 |
    jq -r --arg f "$second" 'if [.rows[].doc_id]==[$f] then "ready" else "wait" end'
}

read_chunks() {
  post "${kb}chunklist" "$(jq -nc --arg i "$index_id" --arg f "$active" \
    '{indexId:$i,docId:$f,pageNum:1,pageSize:10}')" |
    jq -c --arg f "$active" '[.nodes[] | select(.metadata.doc_id==$f) |
      {key:.metadata._id,value:.text}] | from_entries'
}

added() {
  read_chunks | jq -r --argjson before "$before" --arg text "$EXTRA" '
    [to_entries[] | select(.key as $k | ($before | has($k) | not)) | select(.value | contains($text))]
    | if length==1 then "ready" else "wait" end'
}

edited() {
  read_chunks | jq -r --arg id "$cid" --arg text "$REVISED" \
    'if (.[$id] // "" | contains($text)) then "ready" else "wait" end'
}

restored() {
  read_chunks | jq -r --argjson before "$before" 'if .==$before then "ready" else "wait" end'
}

lookup() {
  api "${kb}list" -G --data-urlencode "pipeline_name=$name" -d page_number=1 -d page_size=20 |
    jq -c --arg n "$name" '[.rows[] | select(.name==$n) | .id]'
}

gone() { lookup | jq -r 'if length==0 then "ready" else "wait" end'; }

delete_test_index() {
  local response status payload
  lookup | jq -e --arg i "$index_id" '.==[$i]' >/dev/null || { echo "Check the test ID" >&2; return 1; }
  payload=$(jq -nc --arg i "$index_id" '{index_id:$i}') || return 1
  response=$(printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
    curl -q -sS --max-time 60 -H @- -H 'Content-Type: application/json' -w '\n%{http_code}' \
      "$base${kb}delete" --data-binary "$payload") || return 1
  status=${response##*$'\n'}
  jq -er --arg http "$status" '
    if $http=="400" and .code=="Index.IndexStatusError" then "wait"
    elif $http=="200" and .success==true and .code=="Success" then "ready"
    else error([$http, .code, .request_id] | tostring) end' <<< "${response%$'\n'*}"
}

cleanup() {
  if [[ -n "$index_id" ]]; then
    poll delete_test_index || exit 1
    poll gone || exit 1
  fi
  for f in "$first" "$second"; do
    if [[ -n "$f" ]]; then
      post "${files}deleteFile" "$(jq -nc --arg f "$f" '{fileId:$f}')" >/dev/null
    fi
  done
  echo "Cleaned up"
}

trap cleanup EXIT
echo "Demo: $name"
first=$(upload "$name.txt" "$SAMPLE")
echo "File: $first"
poll parsed "$first"
result=$(post "${kb}create_v2" "$(jq -nc --arg n "$name" --arg f "$first" \
  '{name:$n,structureType:"unstructured",sinkType:"BUILT_IN",sourceType:"DATA_CENTER_FILE",
    docIds:[$f],embeddingModelName:"text-embedding-v4",chunkSize:600}')")
index_id=$(field '.pipelineId' <<<"$result")
job=$(field '.ingestionId' <<<"$result")
echo "Index: $index_id Job: $job"
poll imported "$job" "$first"
poll search "$first" 2399
hits=$(retrieve "$first" 2399)
echo "Retrieved: $hits"
if [[ "$mode" == json || "$mode" == all ]]; then answer "$hits"; fi

active=$first
if [[ "$mode" == update || "$mode" == all ]]; then
  second=$(upload "$name-v2.txt" "$REVISION")
  echo "File: $second"
  poll parsed "$second"
  job=$(post "${kb}job/create" "$(jq -nc --arg i "$index_id" --arg f "$second" \
    '{indexId:$i,sourceType:"DATA_CENTER_FILE",docIds:[$f]}')" | field '.ingestionId')
  echo "Job: $job"
  poll imported "$job" "$second"
  poll search "$second" 2199
  post "${kb}delete_file" "$(jq -nc --arg i "$index_id" --arg f "$first" \
    '{index_id:$i,doc_ids:[$f]}')" >/dev/null
  poll only_new
  active=$second
  echo "Updated"
fi

if [[ "$mode" == chunks || "$mode" == all ]]; then
  before=$(read_chunks)
  params=$(jq -nc --arg i "$index_id" --arg f "$active" '{pipelineId:$i,dataId:$f}')
  post "${kb}chunk/create" "$(jq -c --arg t "$EXTRA" '.field={content:$t}' <<<"$params")" >/dev/null
  poll added
  cid=$(read_chunks | jq -er --argjson before "$before" --arg t "$EXTRA" '
    [to_entries[] | select(.key as $k | ($before | has($k) | not)) | select(.value | contains($t))]
    | if length==1 then .[0].key else error("Check the new chunk") end')
  post "${kb}chunk/update" "$(jq -c --arg c "$cid" --arg t "$REVISED" \
    '. + {chunkId:$c,content:$t,isDisplayedChunkContent:true}' <<<"$params")" >/dev/null
  poll edited
  post "${kb}chunk/delete" "$(jq -nc --arg i "$index_id" --arg c "$cid" \
    '{pipelineId:$i,chunkIds:[$c]}')" >/dev/null
  poll restored
  echo "Chunks verified"
fi
```

<a id="fig-code-group-2-node-js-tab"></a>

Node.js

<a id="code-code-group-2-node-js"></a>

```javascript
import { createHash, randomUUID } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";

const { WORKSPACE_ID, DASHSCOPE_API_KEY } = process.env;
if (!WORKSPACE_ID || !DASHSCOPE_API_KEY) throw Error("Check environment variables");
const base = "https://" + WORKSPACE_ID + ".cn-beijing.maas.aliyuncs.com";
const files = "/api/v1/connector/dash/";
const kb = "/api/v1/indices/rag/index/";
const name = "kb" + randomUUID().replaceAll("-", "").slice(0, 12);
const fileIds = [];
let indexId;
const SAMPLE = "星野A17手机官方售价2399元，电池容量为五千毫安时。此段为虚构的产品资料，仅用于测试。";
const REVISION = "星野A17手机现价2199元，新增薄荷绿色版本。此段为虚构的产品资料，仅用于测试。";
const QUESTION = "星野A17手机的价格是多少？";
const EXTRA = "星野A17手机的保修期为自购机日起十二个月。";
const REVISED = "星野A17手机的保修期为自购机日起二十四个月。";
const PROMPT = "从资料中提取 A17 手机的价格，返回 JSON 对象，字段 price 为以元为单位的整数。";

async function api(path, params, method = "POST") {
  const url = new URL(base + path);
  const headers = { Authorization: "Bearer " + DASHSCOPE_API_KEY };
  const options = { method, headers, redirect: "error", signal: AbortSignal.timeout(60000) };
  if (method === "GET") {
    url.search = new URLSearchParams(params).toString();
  } else {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(params);
  }
  const r = await fetch(url, options);
  if (path === kb + "delete" && r.status === 400 &&
      (await r.json()).code === "Index.IndexStatusError") return false;
  if (!r.ok) throw Error(path + " HTTP " + r.status);
  const b = await r.json();
  const status = String(b.status_code ?? b.status ?? 200);
  if (!["200", "SUCCESS"].includes(status) || b.success === false ||
      !["Success", "SUCCESS", "200"].includes(String(b.code ?? "Success"))) {
    throw Error([path, b.code, b.request_id ?? b.requestId].join(" "));
  }
  return b.data ?? b;
}

async function waitFor(check) {
  const end = Date.now() + 300000;
  while (Date.now() < end) {
    const result = await check();
    if (result) return result;
    await sleep(3000);
  }
  throw Error("Timeout. Check the resource status before retrying.");
}

async function upload(suffix, text) {
  const bytes = Buffer.from(text);
  const { leaseId, param } = await api(files + "applyFileUploadLease", {
    category: "default", fileName: name + suffix + ".txt", sizeBytes: String(bytes.length),
    contentMd5: createHash("md5").update(bytes).digest("hex")
  });
  const r = await fetch(param.url, {
    method: "PUT", headers: param.headers, body: bytes,
    redirect: "error", signal: AbortSignal.timeout(60000)
  }).catch(() => { throw Error("Upload failed"); });
  if (!r.ok) throw Error("Upload failed: " + r.status);
  const { fileId } = await api(files + "addFile", {
    category: "default", parser: "AUTO_SELECT", leaseId
  });
  fileIds.push(fileId);
  console.log("File:", fileId);
  await waitFor(async () => {
    const { status } = await api(files + "describeFile", { fileId });
    if (status === "FAIL") throw Error("Parsing failed");
    return status === "PARSE_SUCCESS";
  });
  return fileId;
}

async function waitForJob(jobId, fileId) {
  console.log("Job:", jobId);
  await waitFor(async () => {
    const job = await api("/api/v1/indices/rag/index_job/status",
      { index_id: indexId, job_id: jobId }, "GET");
    if (["PENDING", "RUNNING"].includes(job.ingestion_status)) return false;
    if (job.ingestion_status !== "COMPLETED" ||
        !job.rows.some(r => r.doc_id === fileId && r.status === "FINISH")) {
      throw Error("Import failed: " + jobId);
    }
    return true;
  });
}

async function search(fileId, price) {
  const hits = await waitFor(async () => {
    const { nodes } = await api(kb + "retrieve", { index_id: indexId, query: QUESTION, rerank_top_n: 2 });
    const found = nodes.filter(n => n.metadata.doc_id === fileId && n.text.includes(price));
    return found.length && found;
  });
  console.log("Retrieved:", hits[0].text);
  return hits;
}

async function answer(hits) {
  const reply = await api("/compatible-mode/v1/chat/completions", {
    model: "qwen-plus", response_format: { type: "json_object" },
    messages: [
      { role: "system", content: PROMPT },
      { role: "user", content: hits.map(n => n.text).join("\n") }
    ]
  });
  console.log("Price:", JSON.parse(reply.choices[0].message.content).price);
}

async function replaceFile(oldId) {
  const id = await upload("-v2", REVISION);
  const job = await api(kb + "job/create", {
    indexId, sourceType: "DATA_CENTER_FILE", docIds: [id]
  });
  await waitForJob(job.ingestionId, id);
  await search(id, "2199");
  await api(kb + "delete_file", { index_id: indexId, doc_ids: [oldId] });
  await waitFor(async () => {
    const { rows } = await api(kb + "files",
      { index_id: indexId, page_number: 1, page_size: 20 }, "GET");
    return rows.length === 1 && rows[0].doc_id === id;
  });
  console.log("Updated");
  return id;
}

async function manageChunks(id) {
  async function read() {
    const { nodes } = await api(kb + "chunklist", {
      indexId, docId: id, pageNum: 1, pageSize: 10
    });
    return new Map(nodes.filter(n => n.metadata.doc_id === id).map(n => [n.metadata._id, n.text]));
  }
  const before = await read();
  const params = { pipelineId: indexId, dataId: id };
  await api(kb + "chunk/create", { ...params, field: { content: EXTRA } });
  const chunkId = await waitFor(async () => {
    const added = [...await read()].filter(([k, v]) => !before.has(k) && v.includes(EXTRA));
    return added.length === 1 && added[0][0];
  });
  await api(kb + "chunk/update", {
    ...params, chunkId, content: REVISED, isDisplayedChunkContent: true
  });
  await waitFor(async () => (await read()).get(chunkId)?.includes(REVISED));
  await api(kb + "chunk/delete", { pipelineId: indexId, chunkIds: [chunkId] });
  await waitFor(async () => {
    const now = await read();
    return now.size === before.size && [...before].every(([k, v]) => now.get(k) === v);
  });
  console.log("Chunks verified");
}

async function lookup() {
  const { rows } = await api(kb + "list",
    { pipeline_name: name, page_number: 1, page_size: 20 }, "GET");
  return rows.filter(r => r.name === name).map(r => r.id);
}

const mode = process.argv[2] ?? "basic";
if (!["basic", "json", "update", "chunks", "all"].includes(mode)) throw Error("Unknown mode");
console.log("Demo:", name);
try {
  let id = await upload("", SAMPLE);
  const result = await api(kb + "create_v2", {
    name, structureType: "unstructured", sinkType: "BUILT_IN",
    sourceType: "DATA_CENTER_FILE", docIds: [id],
    embeddingModelName: "text-embedding-v4", chunkSize: 600
  });
  indexId = result.pipelineId;
  console.log("Index:", indexId);
  await waitForJob(result.ingestionId, id);
  const hits = await search(id, "2399");
  if (["json", "all"].includes(mode)) await answer(hits);
  if (["update", "all"].includes(mode)) id = await replaceFile(id);
  if (["chunks", "all"].includes(mode)) await manageChunks(id);
} finally {
  if (indexId) {
    await waitFor(async () => {
      const ids = await lookup();
      if (ids.length !== 1 || ids[0] !== indexId) throw Error("Check the test ID before cleanup");
      return (await api(kb + "delete", { index_id: indexId })) !== false;
    });
    await waitFor(async () => (await lookup()).length === 0);
  }
  for (const fileId of fileIds) await api(files + "deleteFile", { fileId });
  console.log("Cleaned up");
}
```

<a id="运行并核对首次检索"></a>

<a id="example-retrieve"></a>

### 运行并核对首次检索

在脚本所在目录执行对应命令。`basic` 模式上传文件、等待导入、检索并清理，终端应显示包含 `2399` 的商品资料和 `Cleaned up`。请保留输出的资源 ID，便于中断后复查。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```bash
python3 kb_demo.py basic
```

<a id="fig-code-group-3-curl-tab"></a>

cURL

<a id="code-code-group-3-curl"></a>

```bash
bash kb_demo.sh basic
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```bash
node kb_demo.mjs basic
```

<a id="一次运行全部操作"></a>

<a id="run-all"></a>

### 一次运行全部操作

`all` 模式在同一个测试库中依次完成首次检索、[提取价格](#h2-structured-output)、[更新文档](#f75fa46eb7r1i)、[管理切片](#b8d3f0g52n9rl)和[清理资源](#3fb0970bd7enw)。成功时还会输出 `Price: 2399`、`Updated` 和 `Chunks verified`。已执行 `all` 时，后面的单项命令可跳过。

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```bash
python3 kb_demo.py all
```

<a id="fig-code-group-4-curl-tab"></a>

cURL

<a id="code-code-group-4-curl"></a>

```bash
bash kb_demo.sh all
```

<a id="fig-code-group-4-node-js-tab"></a>

Node.js

<a id="code-code-group-4-node-js"></a>

```bash
node kb_demo.mjs all
```

<a id="创建知识库的步骤"></a>

<a id="f5b417e92ajyd"></a>

## 创建知识库的步骤

<a id="设置请求地址"></a>

<a id="a8ce8e7788gmh"></a>

### 设置请求地址

示例中的 `BASE` 或 `base` 只包含业务空间域名。数据中心接口使用 `/api/v1/connector/dash/`，知识库接口使用 `/api/v1/indices/`。调用模型时再拼接 `/compatible-mode/v1`。`api` 函数同时检查 HTTP 状态和响应体中的业务状态。

<a id="上传文件"></a>

<a id="4b4a1236aalno"></a>

### 上传文件

如果使用[自有 OSS 存储](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md#kb-in-fileConnectorConfig--storeType)，先用数据集的 `connectorId` [创建类目](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md#kb-in-connectorId)。将示例中申请租约和注册文件两处的 `category` 从 `default` 改为返回的 `categoryId`。文件存储在自有 Bucket 中，知识库索引仍可使用内置存储（`sinkType` 为 `BUILT_IN`）。

1.  <a id="30d77d8d0a9n1"></a>
    
    [申请上传租约](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。根据同一份文件内容计算 MD5 和字节数，将 `sizeBytes` 作为字符串传入。
2.  <a id="b02222f5a73qq"></a>
    
    向 `param.url` 发送 PUT 请求，使用 `param.headers` 和文件原始字节。预签名 URL 仅供本次上传使用，切勿向存储地址转发百炼 API Key。
3.  <a id="50a3954544lxk"></a>
    
    PUT 成功后，用 `leaseId` [注册文件](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)。两次请求使用同一类目，本例使用 `default`。保存返回的 `fileId`。
4.  <a id="42b2686d1d0jz"></a>
    
    用 `fileId` [查询解析状态](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)。等待 `PARSE_SUCCESS` 后再导入。若返回 `FAIL`，请检查文件格式和解析器。

<a id="创建并导入"></a>

<a id="64381d8463c79"></a>

### 创建并导入

<a id="8b13d5395ftzn"></a>

调用 [create\_v2](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)，一次提交建库和导入任务。指定 `sourceType` 为 `DATA_CENTER_FILE`，只在 `docIds` 中传入待导入的文件 ID。

<a id="80bd94fddaky3"></a>

保存返回的 `data.pipelineId` 和 `data.ingestionId`，分别作为知识库 ID 和本次导入任务 ID。无需再提交一次创建任务。

<a id="等待导入完成"></a>

<a id="d10e2d1ab03wa"></a>

### 等待导入完成

同时传入 `index_id` 和 `job_id` [查询任务状态](../../../../application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。当 `ingestion_status` 为 `COMPLETED` 时，还需检查目标文件的 `rows[].status` 是否为 `FINISH`。示例每次等待最多约 5 分钟。超时后先用已记录的 ID 复查，避免重复创建。

<a id="用检索结果生成-json"></a>

<a id="h2-structured-output"></a>

## 用检索结果生成 JSON

<a id="提取商品价格"></a>

<a id="h3-structured-output-example"></a>

### 提取商品价格

运行[已保存的脚本](#example-create)并指定 `json`。脚本将检索文本传给 qwen-plus，在模型请求中设置 `response_format`，沿用同一 API Key。模型调用单独计费。预期结果为 `Price: 2399`。

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```bash
python3 kb_demo.py json
```

<a id="fig-code-group-5-curl-tab"></a>

cURL

<a id="code-code-group-5-curl"></a>

```bash
bash kb_demo.sh json
```

<a id="fig-code-group-5-node-js-tab"></a>

Node.js

<a id="code-code-group-5-node-js"></a>

```bash
node kb_demo.mjs json
```

<a id="更新知识库"></a>

<a id="f75fa46eb7r1i"></a>

## 更新知识库

<a id="上传新版本"></a>

<a id="8e00a8be1860o"></a>

### 上传新版本

<a id="example-update"></a>

`update` 模式在新建的测试库中将手机价格从 2399 元更新为 2199 元。它先上传并解析新文件，等新内容可以检索后再移除旧文档。

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```bash
python3 kb_demo.py update
```

<a id="fig-code-group-6-curl-tab"></a>

cURL

<a id="code-code-group-6-curl"></a>

```bash
bash kb_demo.sh update
```

<a id="fig-code-group-6-node-js-tab"></a>

Node.js

<a id="code-code-group-6-node-js"></a>

```bash
node kb_demo.mjs update
```

<a id="追加并验证新文件"></a>

<a id="f78d5993d3uig"></a>

### 追加并验证新文件

<a id="ca254fff3dtxo"></a>

[提交导入任务](../../../../application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)时，显式指定 `sourceType` 为 `DATA_CENTER_FILE`，用 `docIds` 指定新文件。省略 `sourceType` 时，系统会按建库时的数据源配置重新导入。

<a id="92c470208d1dy"></a>

用新的 `ingestionId` 查询追加任务。两份文件可能同时命中，脚本按 `metadata.doc_id` 筛选结果，确认新文件中包含 `2199` 后再继续。

<a id="从知识库移除旧文档"></a>

<a id="ac0f070aafg2y"></a>

### 从知识库移除旧文档

[删除文档](../../../../application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)会移除该文档在知识库中的切片。脚本通过[文档列表](../../../../application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)确认只剩新版本后输出 `Updated`。此处使用 `index_id` 和 `doc_ids`，与追加时的 `indexId` 和 `docIds` 写法不同。

<a id="管理切片"></a>

<a id="b8d3f0g52n9rl"></a>

## 管理切片

<a id="查询文档的切片"></a>

<a id="i5k0m7n29u6ys"></a>

### 查询文档的切片

<a id="example-chunks"></a>

`chunks` 模式用初始文档验证切片操作，`all` 模式使用更新后的文档。[查询切片列表](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)时用 `docId` 指定文件，保存 `metadata._id` 和切片文本。本例只读取第一页，处理较长文档时请翻页。

<a id="fig-code-group-7"></a>

<a id="fig-code-group-7-python-tab"></a>

Python

<a id="code-code-group-7-python"></a>

```bash
python3 kb_demo.py chunks
```

<a id="fig-code-group-7-curl-tab"></a>

cURL

<a id="code-code-group-7-curl"></a>

```bash
bash kb_demo.sh chunks
```

<a id="fig-code-group-7-node-js-tab"></a>

Node.js

<a id="code-code-group-7-node-js"></a>

```bash
node kb_demo.mjs chunks
```

<a id="新增保修信息"></a>

<a id="add-chunk"></a>

### 新增保修信息

用文件 ID 作为 `dataId` [新增切片](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)。脚本对比操作前后的列表，按新增 ID 和文本定位本次添加的切片。

<a id="修改保修期"></a>

<a id="u3w8y5z07g4ke"></a>

### 修改保修期

[更新切片](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md)时，内容长度应为 10 至 6000 个字符，且不超过建库时设置的最大分段长度。脚本将保修期从 12 个月改为 24 个月，回读确认内容已更新。

<a id="删除新增的切片"></a>

<a id="i3k8m5n07u4ys"></a>

### 删除新增的切片

[删除切片](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)不可撤销。脚本只删除本次新增的切片，确认列表恢复到新增前的状态后输出 `Chunks verified`。

<a id="管理知识库"></a>

<a id="52dedfee39zza"></a>

## 管理知识库

<a id="按名称查找测试库"></a>

<a id="33ab40c8b7zdy"></a>

### 按名称查找测试库

<a id="example-manage"></a>

[查询知识库列表](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)支持名称模糊搜索。各模式清理前都在第一页中按完整名称匹配，并核对唯一结果与本次建库返回的 ID。核对失败时停止删除，请根据输出的 ID 手动确认。

<a id="清理测试资源"></a>

<a id="3fb0970bd7enw"></a>

### 清理测试资源

刚能检索到切片时，知识库可能还不能删除。删除请求返回 HTTP 400 和 `Index.IndexStatusError` 时，脚本每隔 3 秒核对一次库名和 ID，再尝试删除。轮询时限为 5 分钟。其他错误请先检查响应，避免重复创建测试库。

> **警告**
>
> [删除知识库](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)会永久删除库中的文档、切片和索引。[删除数据中心文件](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)是另一项操作。请勿将脚本中的测试资源 ID 替换为业务资源 ID。

每次运行结束时，脚本先删除测试库，查不到该库后再删除本次上传的文件。若进程中断、请求超时或清理失败，请按输出的名称和 ID 复查并清理剩余资源。用 [describeFile](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) 按文件 ID 复查。使用 [listFile](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) 按名称复查时，请先获取[实际类目 ID](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)，并从 `fileName` 中去掉扩展名。

<a id="api-参考"></a>

<a id="edab6f57121zt"></a>

## API 参考

-   [Knowledge API 接口清单](../../../../application-api-reference/rag-api/rag-api-overview.md)和[限流规则](../../../../application-api-reference/rag-api/rag-api-rate-limits.md)
-   [OpenAPI SDK 示例](../../../../_short/rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#complete-examples)（AccessKey 鉴权）

<a id="常见问题"></a>

<a id="cc11fcfa1479f"></a>

## 常见问题

**为什么能调用模型，却无法检索知识库？** 检查业务空间、API Key 和知识库是否匹配，并确认知识库请求路径从 `/api/v1/` 开始。单库检索使用 `index_id`，已发布的检索服务使用 `agent_id`。

**为什么任务已完成，仍然没有命中？** 检查导入任务中目标文件的状态和错误信息，再按文件 ID 查询切片内容。更新后请用新的查询结果验证，先前的检索结果不会自动刷新。

<a id="计费说明"></a>

<a id="7ea6dace3ej4u"></a>

## 计费说明

创建和使用知识库可能产生费用。请查看[知识库费用构成](../../../agent-billing/billing-for-knowledge-base.md)和[模型调用计费](../../../../model-user-guide/test-1/model-pricing.md)，测试后及时删除不再需要的资源。

<a id="错误码"></a>

<a id="890d73dcdfn92"></a>

## 错误码

HTTP 200 也可能包含业务错误。请保留错误码和请求 ID，参见 [Knowledge API 错误码](../../../../application-api-reference/rag-api/rag-api-errors.md)。不要将 API Key 或上传租约中的临时 URL 写入日志。
