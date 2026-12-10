---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-get
---

# 获取 Dynamic Workflow

获取指定动态工作流的最新发布版本。已归档资源支持只读查询。

<a id="前提"></a>

<a id="h-dwg-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwg-endpoint"></a>

## 接口

GET`/dynamic_workflows/{workflow_id}`

<a id="路径参数"></a>

<a id="h-dwg-path"></a>

## 路径参数

`workflow_id`string必填

工作流 ID，格式 `wf_<ULID>`

<a id="请求示例"></a>

<a id="h-dwg-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-dwg-dto"></a>

## 响应字段

`id`string

工作流 ID，格式 `wf_<ULID>`

`type`string

固定为 `dynamic_workflow`

`name / description`string

名称与描述

`status / archived`string / bool

`status` 固定为 `published`；`archived` 表示是否已归档

`version`int

最新发布版本号

`script / input_schema`string / object

完整脚本与输入 Schema

`created_at / updated_at`string

创建 / 最近修改时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwg-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE",
  "type": "dynamic_workflow",
  "name": "sum-workflow",
  "description": "两个整数求和",
  "status": "published",
  "archived": false,
  "version": 2,
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }",
  "input_schema": {},
  "created_at": "2026-11-19T01:00:00Z",
  "updated_at": "2026-11-20T08:30:00Z",
  "request_id": "req_example"
}
```
