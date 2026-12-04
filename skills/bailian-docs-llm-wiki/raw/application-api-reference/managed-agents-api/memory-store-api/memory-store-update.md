---
source_url: https://help.aliyun.com/zh/model-studio/memory-store-update
---

# 更新 Memory Store

更新记忆库的名称、描述与元数据。

<a id="前提"></a>

<a id="h-update-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-update-endpoint"></a>

## 接口

POST`/memory_stores/{memory_store_id}`

<a id="路径参数"></a>

<a id="h-update-path"></a>

## 路径参数

`memory_store_id`string必填

记忆库 ID

<a id="请求体"></a>

<a id="h-update-req"></a>

## 请求体

`name`string可选

新的名称，1-255 字符

`description`string可选

新的用途说明

`metadata`object可选

新的业务自定义键值对元数据

<a id="请求示例"></a>

<a id="h-update-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库","description": "项目约定与决策记录"}'
```

<a id="响应字段"></a>

<a id="h-update-dto"></a>

## 响应字段

`id`string

记忆库 ID，格式 memstore\_xxx

`type`string

固定为 memory\_store

`name`string

记忆库名称，1-255 字符

`description`string

用途说明；未填写时为空字符串

`metadata`object

业务自定义键值对元数据

`archived_at`string | null

归档时间，未归档时省略或为 null

`created_at`string

创建时间，ISO 8601 UTC

`updated_at`string

最近更新时间，ISO 8601 UTC

<a id="响应示例"></a>

<a id="h-update-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "memstore_xxx",
  "type": "memory_store",
  "name": "项目知识库",
  "description": "项目约定与决策记录",
  "metadata": {
    "team": "data"
  },
  "created_at": "2026-09-17T08:00:00Z",
  "updated_at": "2026-09-17T08:00:00Z"
}
```

<a id="错误码"></a>

<a id="h-update-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或对已归档记忆库写入 |
