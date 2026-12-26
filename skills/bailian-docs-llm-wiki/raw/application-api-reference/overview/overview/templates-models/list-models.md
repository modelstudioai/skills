---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/list-models
---

# 查询可用评估模型

查询当前业务空间可用于 LLM 评估器的模型。

<a id="接口"></a>

<a id="h-evo-evaluators-list-models-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaluators/models`

查询当前业务空间可用于 LLM 评估器的模型。使用账号付费调用时，列表仅包含有调用权限的模型。无需分页。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求示例"></a>

<a id="h-evo-evaluators-list-models-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X GET "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/models" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-list-models-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`array<object>

可用模型列表。实际可用范围以当前响应为准。

`modelId`string

可用模型 ID。创建自定义 LLM 评估器时写入 config 内的 model。直接引用预置 LLM 模板时，可写入评测任务的 graders\[\].modelId。自定义版本和 Code 模板请省略 modelId。

`multimodalEnabled`boolean / string

是否启用多模态及使用的协议。

`mediaProtocol`boolean / string

是否启用多模态及使用的协议。

`supportedModalities`array

支持的模态和组合。null 表示未在本服务指定限制。

`supportedModalCombinations`array

支持的模态和组合。null 表示未在本服务指定限制。

`mediaLimits`object / array / boolean

各模态限制、允许的请求参数及是否要求流式请求。

`allowedMediaParameters`object / array / boolean

各模态限制、允许的请求参数及是否要求流式请求。

`mediaStreamRequired`object / array / boolean

各模态限制、允许的请求参数及是否要求流式请求。

<a id="响应示例"></a>

<a id="h-evo-evaluators-list-models-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": [
    {
      "modelId": "qwen4-max",
      "multimodalEnabled": true,
      "mediaProtocol": "DASHSCOPE_NATIVE",
      "supportedModalities": null,
      "supportedModalCombinations": null,
      "mediaLimits": null,
      "allowedMediaParameters": null,
      "mediaStreamRequired": true
    }
  ],
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-list-models-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.IllegalWorkspace | 校验模型调用权限时未查到业务空间信息，或空间归属与当前账号不符。请核对 API Key 和专属域名是否属于同一业务空间。 |
| 503 | Eval.GraderModelAuthorizationUnavailable | 暂时无法查询模型权限，请稍后重试。 |
