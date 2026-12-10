---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-create
---

# 创建 Dynamic Workflow

创建动态工作流并发布版本 1。请求体包含名称、描述、JavaScript 脚本和可选输入 Schema。

<a id="前提"></a>

<a id="h-dwc-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwc-endpoint"></a>

## 接口

POST`/dynamic_workflows`

<a id="请求体"></a>

<a id="h-dwc-req"></a>

## 请求体

`name`string必填

工作流名称，非空，最多 128 个字符

`description`string可选

工作流用途说明

`script`string必填

完整 JavaScript。第一条语句为静态的 `export const meta`，正文从 `args` 读取输入并 `return` JSON 对象

`input_schema`object / null可选

输入约束，描述工作流的 `args` 对象。不传、`null` 或 `{}` 均保存为 `{}`；声明根 `type` 时必须为 `object`。服务端不转换参数类型，也不自动填充 `default`

<a id="请求示例"></a>

<a id="h-dwc-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'EOF'
{
  "name": "sum-workflow",
  "description": "两个整数求和",
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }"
}
EOF
```

返回 `200` 与完整资源，`version=1`。创建成功即已发布，服务端生成 `id`，请求体不传资源 ID。

<a id="响应字段"></a>

<a id="h-dwc-dto"></a>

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

发布版本号，创建后为 1

`script / input_schema`string / object

完整脚本与输入 Schema

`created_at / updated_at`string

创建 / 最近修改时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwc-resp"></a>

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
  "version": 1,
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }",
  "input_schema": {},
  "created_at": "2026-11-19T01:00:00Z",
  "updated_at": "2026-11-19T01:00:00Z",
  "request_id": "req_example"
}
```
