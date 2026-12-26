---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/create-empty
---

# 创建空评测集

创建评测集和初始草稿版本，通过返回的版本 ID 写入样本。

<a id="接口"></a>

<a id="h-evo-datasets-create-empty-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/create-empty`

创建评测集和初始草稿版本。通过返回的 versionId 写入样本。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-datasets-create-empty-body"></a>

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

<a id="请求示例"></a>

<a id="h-evo-datasets-create-empty-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/create-empty" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "name": "问答评测集",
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
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-create-empty-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`evalSetId`string

评测集 ID。

`versionId`string

初始草稿版本 ID。

<a id="响应示例"></a>

<a id="h-evo-datasets-create-empty-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "evalSetId": "es_0123456789abcdef",
    "versionId": "esv_0123456789abcdef"
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-create-empty-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetNameDuplicated | 当前空间已存在同名评测集。 |
