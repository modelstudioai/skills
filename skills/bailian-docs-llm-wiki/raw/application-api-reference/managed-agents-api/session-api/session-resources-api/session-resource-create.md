---
source_url: https://help.aliyun.com/zh/model-studio/session-resource-create
---

# 运行时挂载文件

在会话运行期间动态挂载一个文件。服务端会将文件复制一份内部副本，并把挂载路径加上 /mnt/session/uploads/ 前缀。此操作不产生会话事件。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

> **说明**
>
> 仅文件支持运行时挂载；Git 仓库和记忆库只能在创建会话时绑定。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/sessions/{session_id}/resources`

<a id="路径参数"></a>

<a id="h-create-path"></a>

## 路径参数

`session_id`string必填

会话 ID，格式 sesn\_<ULID>

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`type`string必填

资源类型，固定为 file

`file_id`string必填

已上传的文件 ID

`mount_path`string必填

挂载路径，以 /uploads 开头

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/resources" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "file",
    "file_id": "file_xxx",
    "mount_path": "/uploads/workspace/late.csv"
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

## 响应字段

`id`string

资源 ID，格式 sesrsc\_<ULID>

`type`string

资源类型，固定为 file

`file_id`string

内部副本的文件 ID，与请求中的 file\_id 不同

`mount_path`string

会话内的完整挂载路径

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-create-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sesrsc_xxx",
  "type": "file",
  "file_id": "file_xxx",
  "mount_path": "/mnt/session/uploads/workspace/late.csv",
  "created_at": "2026-05-28T08:25:00Z",
  "updated_at": "2026-05-28T08:25:00Z",
  "request_id": "xxx"
}
```

<a id="错误码"></a>

<a id="h-create-err"></a>

## 错误码

错误码见 [Managed Agent API 错误码](../../managed-agents-api-errors.md)。
