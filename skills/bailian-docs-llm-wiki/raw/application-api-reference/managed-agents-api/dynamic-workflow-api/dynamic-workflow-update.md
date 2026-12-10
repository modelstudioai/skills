---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-update
---

# 更新 Dynamic Workflow

部分更新动态工作流并发布下一版本。省略的字段保持原值，请求体为 {} 时不升版。

<a id="前提"></a>

<a id="h-dwu-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwu-endpoint"></a>

## 接口

POST`/dynamic_workflows/{workflow_id}`

<a id="路径参数"></a>

<a id="h-dwu-path"></a>

## 路径参数

`workflow_id`string必填

工作流 ID，格式 `wf_<ULID>`

<a id="请求体"></a>

<a id="h-dwu-req"></a>

## 请求体

`name`string可选

名称。提供时须非空且不超过 128 个字符；不允许清空

`description`string / null可选

描述，可清空

`script`string可选

完整 JavaScript。提供时须为有效脚本；不允许清空

`input_schema`object / null可选

输入 JSON Schema。省略保持原值；`null` 或 `{}` 清空为 `{}`；声明根 `type` 时必须为 `object`。服务端不转换参数类型，也不自动填充 `default`

<a id="请求示例"></a>

<a id="h-dwu-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description":"更新后的说明"}'
```

返回 `200` 与本次写入的固定版本资源。有字段更新时生成并发布递增版本；请求体 `{}` 直接返回当前资源，不升版。并发编辑冲突返回 `409`。

<a id="响应字段"></a>

<a id="h-dwu-dto"></a>

## 响应字段

`id`string

工作流 ID

`type`string

固定为 `dynamic_workflow`

`name / description`string

名称与描述

`status / archived`string / bool

`status` 固定为 `published`；`archived` 表示是否已归档

`version`int

本次写入的发布版本号

`script / input_schema`string / object

完整脚本与输入 Schema

`created_at / updated_at`string

创建 / 最近修改时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwu-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE",
  "type": "dynamic_workflow",
  "name": "sum-workflow",
  "description": "更新后的说明",
  "status": "published",
  "archived": false,
  "version": 3,
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }",
  "input_schema": {},
  "created_at": "2026-11-19T01:00:00Z",
  "updated_at": "2026-11-21T10:15:00Z",
  "request_id": "req_example"
}
```
