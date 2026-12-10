---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-list
---

# 列出 Dynamic Workflow

分页查询工作空间下的动态工作流，默认只返回未归档记录。

<a id="前提"></a>

<a id="h-dwl-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwl-endpoint"></a>

## 接口

GET`/dynamic_workflows`

<a id="query-参数"></a>

<a id="h-dwl-query"></a>

## Query 参数

`limit`int可选

单页条数，范围 1～100，默认 20

`page`string可选

分页游标。首次不传，后续传上一次响应的 `next_page` 翻下一页

`include_archived`bool可选

是否包含已归档工作流，默认 `false`

<a id="请求示例"></a>

<a id="h-dwl-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-dwl-dto"></a>

## 响应字段

`data`array

工作流摘要列表，按工作流 ID 倒序。每项包含 `id`、`type`、`name`、`description`、`status`、`archived`、`version`、`created_at`、`updated_at`；`script` 与 `input_schema` 固定为 `null`

`next_page`string / null

下一页游标；`null` 表示已到末页

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwl-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE",
      "type": "dynamic_workflow",
      "name": "sum-workflow",
      "description": "两个整数求和",
      "status": "published",
      "archived": false,
      "version": 2,
      "script": null,
      "input_schema": null,
      "created_at": "2026-11-19T01:00:00Z",
      "updated_at": "2026-11-20T08:30:00Z"
    }
  ],
  "next_page": null,
  "request_id": "req_example"
}
```
