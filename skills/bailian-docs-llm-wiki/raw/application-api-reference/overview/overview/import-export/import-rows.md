---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/import-rows
---

# 追加导入评测集样本

将已上传文件中的样本追加到指定草稿。

<a id="接口"></a>

<a id="h-evo-datasets-import-rows-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/imports`

将已上传文件中的样本追加到指定草稿，按任务 ID 轮询导入结果。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-import-rows-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

`versionId`string必填

待写入的草稿版本 ID。

<a id="请求体"></a>

<a id="h-evo-datasets-import-rows-body"></a>

## 请求体

`fileKeys`array<string>必填

每次导入 1–10 个文件。填写上传凭证返回的 OSS key，文件须已上传。文件数量上限在异步导入时校验。

`fileFieldMappings`array<FileFieldMapping>可选

列映射。不同于目标字段 key 的表头应显式配置。

`fileName`string

必填，上传凭证返回的完整 OSS key。

`columnIndex`integer

必填。列索引从 0 开始，取值为 0 到文件实际列数减 1。

`columnName`string

可选，填写源文件对应列的表头名称。提供时，名称须与该列实际表头一致。

`targetKey`string

必填，目标字段 key。

`type`string

必填。Original 绑定现有字段，Added 新增字段。

`targetSchema`FieldSchema

Added 时必填，key 须和 targetKey 一致。

<a id="请求示例"></a>

<a id="h-evo-datasets-import-rows-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef/versions/esv_0123456789abcdef/imports" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "fileKeys": [
    "evalSetImportFile/20261209/0123456789abcdef0123456789abcdef/ws-example123456789/123e4567-e89b-12d3-a456-426614174000.csv"
  ],
  "fileFieldMappings": [
    {
      "fileName": "evalSetImportFile/20261209/0123456789abcdef0123456789abcdef/ws-example123456789/123e4567-e89b-12d3-a456-426614174000.csv",
      "columnIndex": 0,
      "columnName": "input",
      "targetKey": "input",
      "type": "Original"
    },
    {
      "fileName": "evalSetImportFile/20261209/0123456789abcdef0123456789abcdef/ws-example123456789/123e4567-e89b-12d3-a456-426614174000.csv",
      "columnIndex": 1,
      "columnName": "reference",
      "targetKey": "reference",
      "type": "Original"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-import-rows-response"></a>

## 响应字段

HTTP 202。公共响应字段见[概览](../../api-overview.md)。

`data`string

导入任务 ID。

<a id="响应示例"></a>

<a id="h-evo-datasets-import-rows-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 202,
  "data": "est_0123456789abcdef0123456789abcdef",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-import-rows-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前工作空间。 |
| 400 | Eval.SetVersionNotDraft | 该操作要求草稿版本。 |
| 400 | Eval.SetFileInvalid | 文件类型、OSS key 或文件内容不符合要求。 |
| 400 | Eval.SetFieldMappingInvalid | 列映射与文件或目标字段定义不一致。 |
