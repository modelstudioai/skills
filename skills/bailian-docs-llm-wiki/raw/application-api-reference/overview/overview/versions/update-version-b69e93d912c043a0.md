---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/update-version
---

# 更新评估器版本

更新评估器草稿版本的描述和配置。

<a id="接口"></a>

<a id="h-evo-evaluators-update-version-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/versions/{graderId}/update`

更新版本描述或样例。修改 config 时版本须为草稿。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-evaluators-update-version-path"></a>

## 路径参数

`graderId`string必填

填写 GET /evaluators/versions 返回的版本记录 ID graderId。修改配置时，用 graderGroupId 和 status=DRAFT 查询草稿，再填入该草稿的 graderId。列表里的 version 字段是版本号。

<a id="请求体"></a>

<a id="h-evo-evaluators-update-version-body"></a>

## 请求体

`description`string可选

版本描述，最多 512 字符。

`config`string可选

评估器配置的 JSON 字符串。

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

评估器输入样例，最多 100 项。每项须为非空对象，不能为 null 或 {}。省略该字段时保留原样例，传 `[]` 清空样例。

<a id="请求示例"></a>

<a id="h-evo-evaluators-update-version-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/versions/eg_0123456789abcdef0123456789abcdef/update" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "description": "补充测试样例",
  "paramsSamples": [
    {
      "reference": "2"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-update-version-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

更新成功。

<a id="响应示例"></a>

<a id="h-evo-evaluators-update-version-response-example"></a>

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

<a id="h-evo-evaluators-update-version-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderNotExist | 评估器版本不存在或不在当前工作空间。 |
| 400 | Eval.GraderDraftChanged | 草稿状态已变化，请重新查询版本。 |
