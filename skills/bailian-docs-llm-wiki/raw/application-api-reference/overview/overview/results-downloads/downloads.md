---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/downloads
---

# 下载评测结果

生成指定评测目标的记录文件。

<a id="接口"></a>

<a id="h-evo-tasks-downloads-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaltasks/{taskId}/downloads`

生成指定评测目标的记录文件。若返回 Running，请保留 taskId 和 asyncTaskId，调用 GetEvalRecordDownload 查询进度。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-tasks-downloads-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或任务列表的 evalTaskId。

<a id="请求体"></a>

<a id="h-h-evo-tasks-downloads-body"></a>

## 请求体

`evalTargetId`string可选

可省略，默认下载该任务唯一评测对象的结果。显式指定时，须填写该任务详情中的 data.taskConfig.evalTargets\[0\].evalTargetId。

`fileType`string可选

EXCEL（默认，.xlsx）或 JSONL（.jsonl）。（待发布）Excel 表头优先使用列名，列名为空时使用字段 key。

<a id="请求示例"></a>

<a id="h-evo-tasks-downloads-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/{taskId}/downloads" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "evalTargetId": "system",
  "fileType": "JSONL"
}'
```

<a id="响应字段"></a>

<a id="h-evo-tasks-downloads-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`asyncTaskId`string

异步任务 ID，位于响应顶层。

`asyncTaskStatus`string

Running 表示处理中，Complete 表示完成，Failed 表示执行失败。

`data`string

完成后返回临时下载链接，自文件生成时起有效 5 分钟。请勿公开分享。

<a id="响应示例"></a>

<a id="h-evo-tasks-downloads-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "asyncTaskId": "550e8400-e29b-41d4-a716-446655440000",
  "asyncTaskStatus": "Running",
  "success": true,
  "statusCode": 200,
  "data": null,
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-downloads-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.InvalidParams | 参数组合、格式或取值不合法。 |
| 400 | Eval.EvalTaskNotExist | 评测任务不存在或不可见。 |
| 400 | Eval.EvalRecordNotExist | 指定目标暂无可下载的评测记录。 |
| 429 | Eval.EvalRecordDownloadTaskBusy | 同一评测任务正在生成下载文件。 |
| 429 | Eval.EvalRecordDownloadGlobalBusy | 下载队列繁忙，请稍后重试。 |
| 400 | Eval.OssError | 无法取得文件地址。 |
| 400 | Eval.SetExportIncomplete | 导出记录不完整。 |
| 400 | Eval.SetExportValueTooLarge | 单元格内容过大，请尝试 JSONL 格式。 |
| 400 | Eval.SetExportColumnsInvalid | 导出列配置无效。 |
