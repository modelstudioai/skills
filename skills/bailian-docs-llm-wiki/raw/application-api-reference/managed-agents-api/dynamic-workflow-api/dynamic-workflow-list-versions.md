---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions
---

# 列出 Dynamic Workflow 版本

分页查询指定动态工作流的已发布版本，按版本号倒序返回。

<a id="前提"></a>

<a id="h-dwv-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwv-endpoint"></a>

## 接口

GET`/dynamic_workflows/{workflow_id}/versions`

<a id="路径参数"></a>

<a id="h-dwv-path"></a>

## 路径参数

`workflow_id`string必填

工作流 ID，格式 `wf_<ULID>`

<a id="query-参数"></a>

<a id="h-dwv-query"></a>

## Query 参数

`limit`int可选

单页条数，范围 1～100，默认 20

`page`string可选

分页游标。首次不传，后续传上一次响应的 `next_page`

<a id="请求示例"></a>

<a id="h-dwv-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-dwv-dto"></a>

## 响应字段

`data`array

已发布版本摘要列表，按版本号倒序。每项包含 `id`、`type`、`name`、`description`、`status`、`archived`、`version`、`created_at`、`updated_at`；`script` 与 `input_schema` 固定为 `null`

`next_page`string / null

下一页游标，为上一页最后一个公开版本号的字符串；`null` 表示已到末页

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwv-resp"></a>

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
      "version": 3,
      "script": null,
      "input_schema": null,
      "created_at": "2026-11-19T01:00:00Z",
      "updated_at": "2026-11-21T10:15:00Z"
    }
  ],
  "next_page": "2",
  "request_id": "req_example"
}
```
