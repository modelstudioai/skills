---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/update-version
---

# 编辑评测集版本

至少传入 description 或 fieldSchemas 之一。

<a id="接口"></a>

<a id="h-evo-datasets-update-version-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/update`

至少传入 description 或 fieldSchemas 之一。可修改版本描述，只有草稿可更新字段结构。省略的字段保持不变。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-datasets-update-version-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID。

`versionId`string必填

该评测集下的版本 ID，可从评测集详情获取。

<a id="请求体"></a>

<a id="h-h-evo-datasets-update-version-body"></a>

## 请求体

`description`string可选

版本描述，最多 512 个字符。传空字符串清空描述。

`fieldSchemas`array<FieldSchema>可选

完整字段列表，不能为空。结构同创建评测集时的 FieldSchema。传入后整体替换草稿字段定义。

<a id="请求示例"></a>

<a id="h-evo-datasets-update-version-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/update" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "description": "updated version description"
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-update-version-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

编辑评测集版本成功。

<a id="响应示例"></a>

<a id="h-evo-datasets-update-version-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": null,
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-update-version-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.InvalidParams | 参数组合、格式或取值不合法。 |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前业务空间。 |
| 400 | Eval.SetVersionNotDraft | 对非草稿版本更新字段结构。 |
