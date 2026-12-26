---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/list-versions
---

# 查询评估器版本

按评估器组和状态查询评估器版本。

<a id="接口"></a>

<a id="h-evo-evaluators-list-versions-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaluators/versions`

查询当前工作空间中的评估器版本，可按评估器组和发布状态过滤。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="查询参数"></a>

<a id="h-evo-evaluators-list-versions-query"></a>

## 查询参数

`graderGroupId`string可选

评估器组 ID，来自创建接口。

`status`string可选

DRAFT 或 PUBLISHED。

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过条数 0–1000，默认 0。翻页时固定 maxResults，skip 从 0 开始按一个页大小递增。

<a id="请求示例"></a>

<a id="h-evo-evaluators-list-versions-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/versions?graderGroupId=egg_0123456789abcdef&status=DRAFT" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-list-versions-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`totalCount`integer

命中总数。

`maxResults`integer

本次页大小。

`list`array<EvaluatorVersion>

本页数据。无数据时按空列表处理。

`graderId`string

版本 ID 和评估器组 ID。

`graderGroupId`string

版本 ID 和评估器组 ID。

`version`string

版本号；状态为 DRAFT 或 PUBLISHED。

`status`string

版本号；状态为 DRAFT 或 PUBLISHED。

`gmtCreate`integer

对应时刻，Unix 毫秒。

`gmtModified`integer

对应时刻，Unix 毫秒。

`publishTime`integer

对应时刻，Unix 毫秒。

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

`consoleSource`string

若有，表示来源。

<a id="响应示例"></a>

<a id="h-evo-evaluators-list-versions-response-example"></a>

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
        "graderId": "eg_0123456789abcdef0123456789abcdef",
        "name": "参考答案检查",
        "type": "Code",
        "status": "DRAFT",
        "resultType": "Number",
        "config": "{\"code\":\"def evaluate(params):\\n    return {'score': 1.0 if params.get('reference') else 0.0, 'reason': 'reference present'}\\n\",\"language\":\"python\",\"inputSchema\":{\"key\":\"params\",\"dataType\":\"Object\",\"required\":true,\"itemFieldSchemas\":[{\"key\":\"reference\",\"dataType\":\"String\",\"required\":true}]},\"resultType\":\"Number\",\"resultKey\":\"score\",\"valueConfig\":\"{\\\"passThreshold\\\":0.5,\\\"min\\\":0,\\\"max\\\":1}\"}"
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-list-versions-6"></a>

## 错误码

参见[公共错误码](../../errors-3b1e494e17877f95.md)。
