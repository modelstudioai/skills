---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/create
---

# 创建评估器

创建一个自定义评估器并生成首个版本。

<a id="接口"></a>

<a id="h-evo-evaluators-create-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/create`

创建评估器组。普通创建会发布首个版本并生成下一草稿，可按返回的组 ID 查询版本。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-evaluators-create-body"></a>

## 请求体

`name`string必填

评估器名称，最多 128 字符。

`description`string可选

评估器描述，最多 512 字符。

`versionDescription`string可选

首个版本描述，最多 512 字符。

`type`string必填

LLM 或 Code。

`source`string必填

CUSTOM 或 TEMPLATE。

`templateKey`string可选

source=TEMPLATE 时提供，最长 64 字符。

`templateSource`string可选

模板来源，最长 64 字符，模板创建时默认 openjudge。

`resultType`string可选

Number、Classification、Boolean 或 Text，默认 Number。

`config`string必填

评估器配置的 JSON 字符串，详见 EvaluatorConfig。

`inputSchema`object

输入定义。根 key 为 params，dataType 为 Object。Code 须声明至少一个输入字段。LLM 可省略 inputSchema，由 prompt 中的变量生成字符串字段。显式提供时，字段名须与变量一致。

`resultType`string

结果类型及作为评分结果的输出字段。

`resultKey`string

结果类型及作为评分结果的输出字段。

`valueConfig`string

结果类型对应的 JSON 字符串。Number 类型可配置 min、max、passThreshold。

`code`string

Code 类型必填。示例为 Python evaluate(params) 函数，返回包含结果字段的对象。

`prompt`string

LLM 提示词须含变量，例如 `${reference}`。model 填模型 ID。试运行时 inputs 的每项按变量名提供值。

`model`string

LLM 提示词须含变量，例如 `${reference}`。model 填模型 ID。试运行时 inputs 的每项按变量名提供值。

`dependencies`array<string>

依赖包列表。

`timeout`integer

超时时间，单位为秒。省略或传非正数时请求字段缺省值为 60 秒，但当前未作为执行超时配置。

`memorySize`integer

内存大小。当前未用于设置执行内存，调用方可省略。

`paramsSamples`array<object>可选

样例数据，最多 100 项。

<a id="请求示例"></a>

<a id="h-evo-evaluators-create-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/create" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "name": "参考答案检查",
  "type": "Code",
  "source": "CUSTOM",
  "resultType": "Number",
  "config": "{\"code\":\"def evaluate(params):\\n    return {'\''score'\'': 1.0 if params.get('\''reference'\'') else 0.0, '\''reason'\'': '\''reference present'\''}\\n\",\"language\":\"python\",\"inputSchema\":{\"key\":\"params\",\"dataType\":\"Object\",\"required\":true,\"itemFieldSchemas\":[{\"key\":\"reference\",\"dataType\":\"String\",\"required\":true}]},\"resultType\":\"Number\",\"resultKey\":\"score\",\"valueConfig\":\"{\\\"passThreshold\\\":0.5,\\\"min\\\":0,\\\"max\\\":1}\"}",
  "paramsSamples": [
    {
      "reference": "2"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-create-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`string

评估器组 ID，可用于按 graderGroupId 查询。

<a id="响应示例"></a>

<a id="h-evo-evaluators-create-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": "egg_0123456789abcdef",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-create-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderGroupNameDuplicated | 业务空间内存在同名评估器。 |
| 403 | Eval.RequestForbidden | 当前调用不允许该操作。 |
