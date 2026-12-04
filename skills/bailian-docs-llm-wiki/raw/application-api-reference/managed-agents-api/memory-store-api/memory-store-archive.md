---
source_url: https://help.aliyun.com/zh/model-studio/memory-store-archive
---

# 归档 Memory Store

归档记忆库。

<a id="前提"></a>

<a id="h-archive-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-archive-endpoint"></a>

## 接口

POST`/memory_stores/{memory_store_id}/archive`

<a id="路径参数"></a>

<a id="h-archive-path"></a>

## 路径参数

`memory_store_id`string必填

记忆库 ID

<a id="请求示例"></a>

<a id="h-archive-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-archive-dto"></a>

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

<a id="h-archive-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "memstore_xxx",
  "type": "memory_store",
  "name": "项目知识库",
  "description": "项目约定、决策记录与排查笔记",
  "metadata": {
    "team": "data"
  },
  "created_at": "2026-09-17T08:00:00Z",
  "updated_at": "2026-09-17T09:00:00Z",
  "archived_at": "2026-09-17T09:00:00Z"
}
```

<a id="错误码"></a>

<a id="h-archive-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
