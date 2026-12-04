---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get
---

# 获取 Artifact

查询单个不可变产物版本的元数据。

<a id="接口"></a>

<a id="h-oa-artifact-get-api"></a>

## 接口

返回指定 Artifact 的元数据。成功返回 `200`，不返回文件正文。

GET`/agents/sessions/{session_id}/artifacts/{artifact_id}`

<a id="路径参数"></a>

<a id="h-oa-artifact-get-params"></a>

## 路径参数

`session_id`string必填

Artifact 所属 Session

`artifact_id`string必填

列表返回的 Artifact 版本 ID，不是 `file_id` 或快照 ID

无请求体。

<a id="请求示例"></a>

<a id="h-oa-artifact-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS "$BASE_URL/agents/sessions/sess_xxx/artifacts/artifact_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

artifact = client.beta.agents.sessions.artifacts.retrieve(
    "artifact_xxx",
    session_id="sess_xxx",
)
print(artifact.id, artifact.path, artifact.size_bytes)
```

<a id="响应字段"></a>

<a id="h-oa-artifact-get-response"></a>

## 响应字段

`id`string

Artifact 版本 ID，不是 `file_id`

`object`string

Artifact 对象类型，固定为 `agent.session.artifact`

`session_id`string

所属 Session

`environment_id`string

发布来源环境

`turn_id`string

发布来源 Turn

`path`string

产物生成时的沙箱完整路径

`size_bytes`integer

文件大小，单位字节

`created_at`integer

创建时间，Unix 秒

详情不返回底层存储标识、签名下载地址或凭据。

<a id="响应示例"></a>

<a id="h-oa-artifact-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "artifact_xxx",
  "object": "agent.session.artifact",
  "session_id": "sess_xxx",
  "environment_id": "ccarenv_xxx",
  "turn_id": "turn_xxx",
  "path": "/workspace/outputs/report.txt",
  "size_bytes": 19,
  "created_at": 1793941200
}
```

<a id="错误码"></a>

<a id="h-oa-artifact-get-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | 使用当前工作空间中存在且未删除的 Artifact ID |

错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误可能使用不同结构。
