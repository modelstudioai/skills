---
source_url: https://help.aliyun.com/zh/model-studio/session-resource-delete
---

# 卸载会话文件

从会话中卸载指定资源，同时清除其内部副本。此操作不可恢复。

<a id="前提"></a>

<a id="h-delete-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

> **说明**
>
> 仅文件支持单独卸载；Git 仓库和记忆库不能单独卸载。归档后仍可查询资源信息，删除会话时一并清除。

<a id="接口"></a>

<a id="h-delete-endpoint"></a>

## 接口

DELETE`/sessions/{session_id}/resources/{resource_id}`

<a id="路径参数"></a>

<a id="h-delete-path"></a>

## 路径参数

`session_id`string必填

会话 ID，格式 sesn\_<ULID>

`resource_id`string必填

资源 ID，格式 sesrsc\_<ULID>

<a id="请求示例"></a>

<a id="h-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/sessions/sesn_xxx/resources/sesrsc_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-delete-dto"></a>

## 响应字段

`id`string

被卸载的资源 ID

`type`string

固定为 session\_resource\_deleted，标识卸载成功

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-delete-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sesrsc_xxx",
  "type": "session_resource_deleted",
  "request_id": "xxx"
}
```

<a id="错误码"></a>

<a id="h-delete-err"></a>

## 错误码

错误码见 [Managed Agent API 错误码](../../managed-agents-api-errors.md)。
