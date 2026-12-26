---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/cancel
---

# 取消评测任务

取消运行中或评分中的评测任务。

<a id="接口"></a>

<a id="h-evo-tasks-cancel-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaltasks/{taskId}/cancel`

请求取消运行中或评分中的任务。已受理后通过详情接口检查 ABORTED。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-tasks-cancel-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或列表的 evalTaskId。

<a id="请求示例"></a>

<a id="h-evo-tasks-cancel-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/et_0123456789abcdef0123456789abcdef/cancel" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-cancel-response"></a>

## 响应字段

HTTP 202。公共响应字段见[概览](../../api-overview.md)。

`data`null

取消请求已受理。

<a id="响应示例"></a>

<a id="h-evo-tasks-cancel-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 202,
  "data": null,
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-cancel-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalTaskNotExist | 任务不存在或不在当前工作空间。 |
| 400 | Eval.EvalTaskAbortUnsupported | 初始化中或已结束的任务不支持取消。 |
