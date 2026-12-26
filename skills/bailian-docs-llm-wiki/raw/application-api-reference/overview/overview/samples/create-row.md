---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/create-row
---

# 添加评测集样本

向评测集草稿版本追加一条样本。

<a id="接口"></a>

<a id="h-evo-datasets-create-row-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/rows`

向草稿版本写入一条样本。字段 key 和类型须匹配草稿 Schema。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-create-row-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

`versionId`string必填

版本 ID，取自评测集详情或异步回执。

<a id="请求体"></a>

<a id="h-evo-datasets-create-row-body"></a>

## 请求体

`fields`array<Field>必填

单条样本的字段列表。

`key`string

字段 key，须匹配 Schema。

`value`string

字段值。复杂值按 Schema 使用对应 JSON 字符串。

`mediaSources`array<object>

轨迹导入附带的媒体来源信息，普通写入无需传入。

<a id="请求示例"></a>

<a id="h-evo-datasets-create-row-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef/versions/esv_0123456789abcdef/rows" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "fields": [
    {
      "key": "input",
      "value": "1 + 1"
    },
    {
      "key": "reference",
      "value": "2"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-create-row-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`string

新样本 ID。

<a id="响应示例"></a>

<a id="h-evo-datasets-create-row-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": "esi_0123456789abcdef",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-create-row-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前工作空间。 |
| 400 | Eval.SetVersionNotDraft | 该操作要求草稿版本。 |
