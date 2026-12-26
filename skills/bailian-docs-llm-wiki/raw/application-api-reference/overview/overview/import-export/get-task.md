---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/get-task
---

# 查询评测集导入或发布任务

查询评测集导入、发布异步任务的状态和结果。

<a id="接口"></a>

<a id="h-evo-datasets-get-task-endpoint"></a>

## 接口

GET`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/tasks/{taskId}`

查询异步任务。发布时使用发布回执中的新版本 ID。导出时使用提交时的版本 ID 和返回的任务 ID。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-get-task-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

`versionId`string必填

版本 ID，取自评测集详情或异步回执。

`taskId`string必填

创建并导入、追加导入或发布返回的任务 ID。

<a id="请求示例"></a>

<a id="h-evo-datasets-get-task-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef/versions/esv_abcdef0123456789/tasks/est_0123456789abcdef0123456789abcdef" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-datasets-get-task-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`evalSetId`string

评测集 ID。

`evalSetVersionId`string

版本 ID。

`taskId`string

任务 ID。

`type`string

导入和发布均返回 Import。导出返回 Export。

`status`string

WAITING、RUNNING、SUCCESS、FAILED。

`result`object

任务运行结果，含 errorCode、error 和按任务类型返回的 detail。

`detail`object

任务详情。

`downloadUrl`string

仅导出任务成功时返回的临时下载链接，每次查询重新签发，有效期 5 分钟。

`scannedCount`integer

导入时扫描的样本数，不含表头。

`importedCount`integer

实际写入草稿的样本数。发布前与预期新增条数核对。

`failedCount`integer

导入失败的条数。任务状态为 SUCCESS 也可能有失败行。

`skippedCount`integer

跳过的条数。与 failedCount 分开统计。

`errors`array<object>

按文件查看 fileName、status 和各项计数。有失败或跳过时，检查对应文件明细。

`downloadUrl`string

有错误文件时从任务查询结果获取临时链接。请及时下载，勿转发签名链接。

`errorCode`string

任务失败时的错误码。

`gmtCreate`integer

创建时间，Unix 毫秒。

`gmtModified`integer

更新时间，Unix 毫秒。

<a id="响应示例"></a>

<a id="h-evo-datasets-get-task-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "evalSetId": "es_0123456789abcdef",
    "evalSetVersionId": "esv_abcdef0123456789",
    "taskId": "est_0123456789abcdef0123456789abcdef",
    "type": "Import",
    "status": "SUCCESS",
    "result": {
      "errorCode": null,
      "error": null
    }
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-get-task-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前工作空间。 |
| 400 | Eval.EvalSetTaskNotExist | 任务不存在或与评测集、版本不匹配。 |
| 400 | Eval.SetExportIncomplete | 导出结果缺少有效的文件信息。 |
| 400 | Eval.OssError | 无法生成导出文件的下载链接。 |
