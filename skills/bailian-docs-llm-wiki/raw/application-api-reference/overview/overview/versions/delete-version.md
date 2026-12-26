---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/delete-version
---

# 删除评测集版本

仅可删除已发布版本。

<a id="接口"></a>

<a id="h-evo-datasets-delete-version-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/delete`

仅可删除已发布版本。草稿和发布中的版本不能删除。无需请求体。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-datasets-delete-version-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建结果或评测集列表。

`versionId`string必填

已发布版本 ID，取自评测集详情中状态为 Published 的版本。

<a id="请求示例"></a>

<a id="h-evo-datasets-delete-version-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/delete" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-delete-version-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

删除评测集版本成功。

<a id="响应示例"></a>

<a id="h-evo-datasets-delete-version-response-example"></a>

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

<a id="h-evo-datasets-delete-version-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、已删除或与评测集及业务空间不匹配。 |
| 400 | Eval.InvalidParams | 版本状态须为 Published。请核对版本 ID 和发布状态。 |
