---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive
---

# 归档 Dynamic Workflow

归档动态工作流定义。归档不改变状态和版本，归档后支持只读查询。

<a id="前提"></a>

<a id="h-dwa-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwa-endpoint"></a>

## 接口

POST`/dynamic_workflows/{workflow_id}/archive`

<a id="语义"></a>

<a id="h-dwa-semantic"></a>

## 语义

归档不新增发布版本，不修改 `status` 或 `version`，由 `archived` 字段表示归档状态。归档后仍可只读查询，但不能编辑或发起新的执行；历史 Run 和执行结果保留。

<a id="路径参数"></a>

<a id="h-dwa-path"></a>

## 路径参数

`workflow_id`string必填

工作流 ID，格式 `wf_<ULID>`

<a id="请求示例"></a>

<a id="h-dwa-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-dwa-dto"></a>

## 响应字段

`id`string

工作流 ID

`type`string

固定为 `dynamic_workflow`

`name / description`string

名称与描述

`status / archived`string / bool

`status` 保持 `published`；归档后 `archived` 为 `true`

`version`int

归档前的发布版本号

`script / input_schema`string / object

完整脚本与输入 Schema

`created_at / updated_at`string

创建 / 最近修改时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-dwa-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE",
  "type": "dynamic_workflow",
  "name": "sum-workflow",
  "description": "两个整数求和",
  "status": "published",
  "archived": true,
  "version": 3,
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }",
  "input_schema": {},
  "created_at": "2026-11-19T01:00:00Z",
  "updated_at": "2026-11-21T10:30:00Z",
  "request_id": "req_example"
}
```
