---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/publish-version
---

# 发布评估器版本

发布评估器版本并生成下一草稿版本。

<a id="接口"></a>

<a id="h-evo-evaluators-publish-version-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/versions/{graderId}/publish`

发布指定草稿并生成下一草稿。创建评测任务时使用已发布的 graderId。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-evaluators-publish-version-path"></a>

## 路径参数

`graderId`string必填

评估器版本 ID。可通过 GET /evaluators/versions 获取。

<a id="请求体"></a>

<a id="h-evo-evaluators-publish-version-body"></a>

## 请求体

`description`string可选

发布说明，最多 512 字符。请求体整体可省略。

<a id="请求示例"></a>

<a id="h-evo-evaluators-publish-version-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/versions/eg_0123456789abcdef0123456789abcdef/publish" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "description": "发布参考答案检查"
}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-publish-version-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`string

发布后生成的下一草稿 graderId。

<a id="响应示例"></a>

<a id="h-evo-evaluators-publish-version-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": "eg_abcdef0123456789abcdef0123456789",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-publish-version-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderNotExist | 评估器版本不存在或不在当前工作空间。 |
| 400 | Eval.GraderAlreadyPublished | 该版本已发布。请查询版本状态后再继续。 |
| 400 | Eval.GraderPublishFailed | 当前有其他发布操作进行中，请稍后查询版本状态后重试。 |
