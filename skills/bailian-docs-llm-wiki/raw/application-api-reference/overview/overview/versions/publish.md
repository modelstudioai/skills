---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/publish
---

# 发布评测集版本

发布评测集草稿版本并生成新版本。

<a id="接口"></a>

<a id="h-evo-datasets-publish-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/publish`

以草稿中的样本创建新版本。草稿须有样本，且没有待处理的导入任务。用回执里的新版本 ID 查询发布任务。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-publish-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

`versionId`string必填

待发布的草稿版本 ID。

<a id="请求体"></a>

<a id="h-evo-datasets-publish-body"></a>

## 请求体

`description`string可选

新版本说明，最多 512 字符。请求体整体可省略。

<a id="请求示例"></a>

<a id="h-evo-datasets-publish-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef/versions/esv_0123456789abcdef/publish" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "description": "首批样本发布"
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-publish-response"></a>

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

<a id="h-evo-datasets-publish-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 202,
  "data": {
    "evalSetId": "es_0123456789abcdef",
    "evalSetVersionId": "esv_abcdef0123456789",
    "taskId": "est_0123456789abcdef0123456789abcdef"
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-publish-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前工作空间。 |
| 400 | Eval.SetVersionNotDraft | 该操作要求草稿版本。 |
| 400 | Eval.EvalSetPublishUnsupported | 当前存在待处理的导入任务或不满足发布条件。 |
