---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/create-from-file
---

# 创建并导入评测集

使用已上传的文件创建评测集并异步导入到草稿。

<a id="接口"></a>

<a id="h-evo-datasets-create-from-file-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/create-from-file`

使用已上传的文件创建评测集并异步导入到草稿，导入完成后可单独发布。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-datasets-create-from-file-body"></a>

## 请求体

`name`string必填

评测集名称，最多 128 字符。例 问答评测集。

`type`string必填

通用评测集使用 Common。

`fieldSchemas`array<FieldSchema>必填

字段定义。

`key`string

必填。key 为字段标识。dataType 支持 String、Number、Boolean、Object、Array、MultiPart、Trajectory。

`dataType`string

必填。key 为字段标识。dataType 支持 String、Number、Boolean、Object、Array、MultiPart、Trajectory。

`name`string

可选。展示名称和字段说明。

`description`string

可选。展示名称和字段说明。

`required`boolean

是否要求每条样本提供该字段，默认 false。

`itemDataType`string

Array 的元素类型。

`itemFieldSchemas`array<FieldSchema>

Object 或 Object 数组的子字段定义。

`defaultValue`string

可选。用字符串承载默认值的 JSON 表示。

`description`string可选

评测集描述，最多 512 字符。

`fileImport`object必填

待导入文件及列映射。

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

<a id="h-evo-datasets-create-from-file-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/create-from-file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "name": "从文件创建的评测集",
  "type": "Common",
  "description": "用于问答评测",
  "fieldSchemas": [
    {
      "key": "input",
      "name": "输入",
      "dataType": "String",
      "required": true
    },
    {
      "key": "reference",
      "name": "参考答案",
      "dataType": "String",
      "required": true
    }
  ],
  "fileImport": {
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
  }
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-create-from-file-response"></a>

## 响应字段

HTTP 202。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`evalSetId`string

评测集 ID。

`evalSetVersionId`string

版本 ID。

`taskId`string

任务 ID。

<a id="响应示例"></a>

<a id="h-evo-datasets-create-from-file-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 202,
  "data": {
    "evalSetId": "es_fedcba9876543210",
    "evalSetVersionId": "esv_0123456789abcdef",
    "taskId": "est_0123456789abcdef0123456789abcdef"
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-create-from-file-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetNameDuplicated | 当前空间已存在同名评测集。 |
| 400 | Eval.SetFileInvalid | 文件类型、OSS key 或文件内容不符合要求。 |
| 400 | Eval.SetFieldMappingInvalid | 列映射与文件或目标字段定义不一致。 |
