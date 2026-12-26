---
source_url: https://help.aliyun.com/zh/model-studio/session-resource-get
---

# 查询会话资源详情

查询会话中单个已挂载资源的详情。

<a id="前提"></a>

<a id="h-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-get-endpoint"></a>

## 接口

GET`/sessions/{session_id}/resources/{resource_id}`

<a id="路径参数"></a>

<a id="h-get-path"></a>

## 路径参数

`session_id`string必填

会话 ID，格式 sesn\_<ULID>

`resource_id`string必填

资源 ID，格式 sesrsc\_<ULID>

<a id="请求示例"></a>

<a id="h-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/sessions/sesn_xxx/resources/sesrsc_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-get-dto"></a>

## 响应字段

`id`string

资源 ID，格式 sesrsc\_<ULID>

`type`string

资源类型：`file` / `memory_store` / `git_repository`

`file_id`string

文件资源返回内部副本 ID；记忆库资源为 `null`

`memory_store_id / name / access / instructions`string

记忆库资源的元数据与挂载配置

`url`string

Git 仓库的 HTTPS 地址，不含凭据

`mount_path`string

挂载路径。文件带 `/mnt/session/uploads` 前缀；Git 仓库为实际检出路径，例如 `/workspace/project`

`checkout`object / null

Git 仓库创建时指定的检出目标，包含 `type` 与 `name`（分支）或 `sha`（提交）；省略时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sesrsc_xxx",
  "type": "file",
  "file_id": "file_xxx",
  "mount_path": "/mnt/session/uploads/data.csv",
  "created_at": "2026-05-28T08:23:11Z",
  "updated_at": "2026-05-28T08:23:11Z",
  "request_id": "xxx"
}
```

Git 仓库资源：

<a id="code-block-2"></a>

```json
{
  "id": "sesrsc_zzz",
  "type": "git_repository",
  "url": "https://gitlab.com/group/project",
  "mount_path": "/workspace/project",
  "checkout": {"type": "branch", "name": "main"},
  "created_at": "2026-11-28T02:00:55Z",
  "updated_at": "2026-11-28T02:00:55Z",
  "request_id": "xxx"
}
```

<a id="错误码"></a>

<a id="h-get-err"></a>

## 错误码

错误码见 [Managed Agent API 错误码](../../managed-agents-api-errors.md)。
