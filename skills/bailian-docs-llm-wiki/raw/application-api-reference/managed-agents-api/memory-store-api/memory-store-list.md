---
source_url: https://help.aliyun.com/zh/model-studio/memory-store-list
---

# 列出 Memory Store

分页列出当前工作空间的记忆库，按创建时间倒序。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-endpoint"></a>

## 接口

GET`/memory_stores`

<a id="查询参数"></a>

<a id="h-list-query"></a>

## 查询参数

`include_archived`boolean可选

默认 false 只返回未归档；true 同时返回未归档与已归档

`limit`integer可选

单页条数，1-100，默认 20

`page`string可选

分页游标。首次不传，后续传上一次响应的 next\_page 翻下一页

<a id="请求示例"></a>

<a id="h-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-dto"></a>

## 响应字段

`data`array<object>

记忆库数组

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

`next_page`string | null

下一页游标；响应不含该字段或为 null 时表示末页

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "memstore_xxx",
      "type": "memory_store",
      "name": "项目知识库",
      "description": "项目约定、决策记录与排查笔记",
      "metadata": {
        "team": "data"
      },
      "created_at": "2026-09-17T08:00:00Z",
      "updated_at": "2026-09-17T08:00:00Z"
    }
  ],
  "next_page": null
}
```

<a id="错误码"></a>

<a id="h-list-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
