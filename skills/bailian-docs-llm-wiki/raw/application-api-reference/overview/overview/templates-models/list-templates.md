---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/list-templates
---

# 查询评估器模板

查询系统预置评估器模板。

<a id="接口"></a>

<a id="h-evo-evaluators-list-templates-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaluators/templates`

查询系统预置评估器模板，可按模板 key 筛选。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="查询参数"></a>

<a id="h-evo-evaluators-list-templates-query"></a>

## 查询参数

`templateKey`string可选

模板唯一标识。

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过条数 0–1000，默认 0。翻页时固定 maxResults，skip 从 0 开始按一个页大小递增。

<a id="请求示例"></a>

<a id="h-evo-evaluators-list-templates-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/templates?maxResults=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-list-templates-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`totalCount`integer

命中总数。

`maxResults`integer

本次页大小。

`list`array<EvaluatorTemplate>

本页数据。无数据时按空列表处理。

`templateKey`string

模板唯一标识和来源。

`source`string

模板唯一标识和来源。

`name`string

名称和描述。

`description`string

名称和描述。

`type`string

评估器类型和子类型。

`subType`string

评估器类型和子类型。

`category`string

分类和子分类。

`subCategory`string

分类和子分类。

`resultType`string

结果类型，可见 Number、Classification、Boolean、Text。

`config`string

JSON 字符串，结构取决于 type。

`targets`array<string>

适用对象及标签。

`labels`array<string>

适用对象及标签。

`paramsSamples`array<object>

输入样例。

`tags`object

模板标签的键值信息。

<a id="响应示例"></a>

<a id="h-evo-evaluators-list-templates-response-example"></a>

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
        "templateKey": "example_answer_quality",
        "name": "回答质量",
        "type": "LLM",
        "source": "openjudge",
        "resultType": "Number"
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-list-templates-6"></a>

## 错误码

参见[公共错误码](../../errors-3b1e494e17877f95.md)。
