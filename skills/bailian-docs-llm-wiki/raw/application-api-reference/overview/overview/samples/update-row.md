---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/update-row
---

# 更新草稿样本

按草稿字段定义替换整行。

<a id="接口"></a>

<a id="h-evo-datasets-update-row-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/rows/{itemId}/update`

按草稿字段定义替换整行。请先查询样本，保留仍需使用的字段。遗漏的可选字段不会保留原值。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-datasets-update-row-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建结果或评测集列表。

`versionId`string必填

当前评测集的草稿版本 ID。

`itemId`string必填

草稿样本 ID，取自添加样本的返回值或样本列表的 itemId。

<a id="请求体"></a>

<a id="h-h-evo-datasets-update-row-body"></a>

## 请求体

`fields`array<Field>必填

非空数组，提供完整的样本字段。字段 key 不能重复，必填字段须有值。

<a id="请求示例"></a>

<a id="h-evo-datasets-update-row-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/rows/{itemId}/update" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "fields": [
    {
      "key": "input",
      "value": "2 + 2"
    },
    {
      "key": "reference",
      "value": "4"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-update-row-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

更新草稿样本成功。

<a id="响应示例"></a>

<a id="h-evo-datasets-update-row-response-example"></a>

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

<a id="h-evo-datasets-update-row-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、已删除或与评测集及业务空间不匹配。 |
| 400 | Eval.SetVersionNotDraft | 只能编辑草稿版本中的样本。 |
| 400 | Eval.EvalSetItemNotExist | 在指定草稿中找不到该样本。 |
| 400 | Eval.InvalidParams | 字段为空、重复、缺失必填值或类型不匹配。 |
| 400 | Eval.TrajectorySizeLimit | 轨迹超出大小限制。 |
| 400 | Eval.EvalSetItemUpdateFailed | 写入失败。请先查询样本，再决定是否重试。 |
