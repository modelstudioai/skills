---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/list-groups
---

# 查询评估器组列表

按名称分页查询可见的评估器组。

<a id="接口"></a>

<a id="h-evo-evaluators-list-groups-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaluators/groups`

按名称分页查询可见的评估器组。每组返回一条记录，版本明细请使用 ListEvaluatorVersions。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="查询参数"></a>

<a id="h-h-evo-evaluators-list-groups-query"></a>

## 查询参数

`name`string可选

按名称模糊匹配。

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过 0–1000 条，默认 0。

<a id="请求示例"></a>

<a id="h-evo-evaluators-list-groups-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X GET "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/groups" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-list-groups-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

包含以下子字段：

`totalCount`integer

匹配的组数。

`maxResults`integer

每页条数。

`list`array<object>

每项字段见 GetEvaluatorGroup 的 data，无匹配结果时返回 \[\]。

<a id="响应示例"></a>

<a id="h-evo-evaluators-list-groups-response-example"></a>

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
        "graderGroupId": "egg_0123456789abcdef",
        "name": "doc-grader",
        "description": null,
        "type": "Code",
        "resultType": "Number",
        "source": "CUSTOM",
        "latestVersion": "V1",
        "gmtCreate": 1790000000000,
        "gmtModified": 1790000000000
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-list-groups-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.InvalidParams | 请核对分页参数的类型和范围。 |
