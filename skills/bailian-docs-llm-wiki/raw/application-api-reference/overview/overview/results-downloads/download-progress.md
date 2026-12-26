---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/download-progress
---

# 查询评测结果下载进度

使用提交时的账号、业务空间和任务 ID 查询。

<a id="接口"></a>

<a id="h-evo-tasks-download-progress-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaltasks/{taskId}/downloads/{asyncTaskId}`

使用提交时的账号、业务空间和任务 ID 查询。轮询不会延长链接有效期，过期后请重新提交下载。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-tasks-download-progress-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或任务列表的 evalTaskId。

`asyncTaskId`string必填

提交接口返回的顶层 asyncTaskId，格式为 UUID。

<a id="请求示例"></a>

<a id="h-evo-tasks-download-progress-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X GET "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/{taskId}/downloads/{asyncTaskId}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-download-progress-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`asyncTaskId`string

异步任务 ID，位于响应顶层。

`asyncTaskStatus`string

Running 表示处理中，Complete 表示完成，Failed 表示执行失败。

`data`string

完成后返回临时下载链接，自文件生成时起有效 5 分钟。请勿公开分享。

<a id="响应示例"></a>

<a id="h-evo-tasks-download-progress-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "asyncTaskId": "550e8400-e29b-41d4-a716-446655440000",
  "asyncTaskStatus": "Complete",
  "success": true,
  "statusCode": 200,
  "data": "https://example-bucket.oss-cn-hangzhou.aliyuncs.com/evalRecord/export/example.xlsx",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-download-progress-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.AsyncTaskNotExist | 任务不存在、已过期，或与提交时的账号、业务空间或接口不匹配。 |
| 400 | Eval.InvalidParams | 参数组合、格式或取值不合法。 |
| 400 | Eval.EvalTaskNotExist | 评测任务不存在或不可见。 |
| 400 | Eval.EvalRecordNotExist | 指定目标暂无可下载的评测记录。 |
| 429 | Eval.EvalRecordDownloadTaskBusy | 同一评测任务正在生成下载文件。 |
| 429 | Eval.EvalRecordDownloadGlobalBusy | 下载队列繁忙，请稍后重试。 |
| 400 | Eval.OssError | 无法取得文件地址。 |
| 400 | Eval.SetExportIncomplete | 导出记录不完整。 |
| 400 | Eval.SetExportValueTooLarge | 单元格内容过大，请尝试 JSONL 格式。 |
| 400 | Eval.SetExportColumnsInvalid | 导出列配置无效。 |
