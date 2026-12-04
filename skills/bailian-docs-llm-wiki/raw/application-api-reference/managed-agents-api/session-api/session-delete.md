---
source_url: https://help.aliyun.com/zh/model-studio/session-delete
---

# 删除 Session

硬删除：会话元数据、事件历史、内部拷贝的资源、Git 仓库配置与凭据引用一并清除，不可恢复。若需保留事件历史请改用归档接口。

<a id="前提"></a>

<a id="h-sd-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-sd-endpoint"></a>

## 接口

DELETE`/sessions/{session_id}`

<a id="路径参数"></a>

<a id="h-sd-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="响应字段"></a>

<a id="h-sd-dto"></a>

## 响应字段

`id`string

被删除的会话 ID

`type`string

固定为 `session_deleted`，标识删除成功

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-sd-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/sessions/sesn_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.sessions.delete("sesn_xxx")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.sessions().delete("sesn_xxx");
```

<a id="响应示例"></a>

<a id="h-sd-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sesn_xxx",
  "type": "session_deleted",
  "request_id": "xxx"
}
```
