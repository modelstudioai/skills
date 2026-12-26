---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/list-rows
---

# 查询评测集样本

分页查询指定评测集版本的样本。

<a id="接口"></a>

<a id="h-evo-datasets-list-rows-endpoint"></a>

## 接口

GET`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/rows`

读取指定版本的样本。评测集与版本须匹配。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-list-rows-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

`versionId`string必填

版本 ID，取自评测集详情或异步回执。

<a id="查询参数"></a>

<a id="h-evo-datasets-list-rows-query"></a>

## 查询参数

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过条数 0–1000，默认 0。翻页时固定 maxResults，skip 从 0 开始按一个页大小递增。

<a id="请求示例"></a>

<a id="h-evo-datasets-list-rows-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef/versions/esv_0123456789abcdef/rows?maxResults=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-datasets-list-rows-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

分页结果。

`totalCount`integer

命中总数。

`maxResults`integer

本次页大小。

`list`array<EvalSetRow>

当前页数据。无数据时按空列表处理。

`evalSetId`string

评测集、版本和样本 ID。

`versionId`string

评测集、版本和样本 ID。

`itemId`string

评测集、版本和样本 ID。

`fields`array<Field>

样本字段。

<a id="响应示例"></a>

<a id="h-evo-datasets-list-rows-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "totalCount": 1,
    "maxResults": 10,
    "list": [
      {
        "evalSetId": "es_0123456789abcdef",
        "versionId": "esv_0123456789abcdef",
        "itemId": "esi_0123456789abcdef",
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
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-list-rows-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前工作空间。 |
