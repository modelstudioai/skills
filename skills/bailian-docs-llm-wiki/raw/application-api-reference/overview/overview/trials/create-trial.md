---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/create-trial
---

# 试运行评估器

选择一种来源并传入 inputs。

<a id="接口"></a>

<a id="h-evo-evaluators-create-trial-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/trials`

选择一种来源并传入 inputs。可使用已有版本 graderId、预置模板 templateKey，或同时提供 type 和 config。试运行不会创建评估器版本。若返回 Running，请使用 GetGraderTrial 查询，避免重复提交。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-h-evo-evaluators-create-trial-body"></a>

## 请求体

`graderId`string条件必填

已有评估器的版本 ID，取自评估器版本列表。

`templateKey`string条件必填

可见且启用的预置模板标识。

`type`string条件必填

临时试运行时与 config 同传。支持 LLM、Code。

`config`string条件必填

与 type 对应的配置，传入序列化后的 JSON 字符串。

`inputs`array<object>必填

1–100 组非空输入。每组字段应与所选评估器的输入定义一致。

<a id="请求示例"></a>

<a id="h-evo-evaluators-create-trial-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/trials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "graderId": "eg_0123456789abcdef0123456789abcdef",
  "inputs": [
    {
      "reference": "2"
    }
  ]
}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-create-trial-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`asyncTaskId`string

异步任务 ID，位于响应顶层。

`asyncTaskStatus`string

Running 表示处理中，Complete 表示完成，Failed 表示执行失败。

`data`object

包含以下子字段：

`results`array<object>

完成时按 inputs 顺序返回。单条失败不影响其余输入，请逐条检查 errorCode。

`numberResult`number / string / boolean / string

按评估器类型返回数值、文本、是否通过及原因。

`requestId`string / object

该条请求标识与用量信息，按实际执行情况返回。

`errorCode`string

单条错误码与说明，例如 Eval.CodeExecuteError、Eval.GraderModelRequestFailed 或 Eval.GraderModelModalityUnsupported。

`textResult`number / string / boolean / string

按评估器类型返回数值、文本、是否通过及原因。

`passed`number / string / boolean / string

按评估器类型返回数值、文本、是否通过及原因。

`reason`number / string / boolean / string

按评估器类型返回数值、文本、是否通过及原因。

`usage`string / object

该条请求标识与用量信息，按实际执行情况返回。

`error`string

单条错误码与说明，例如 Eval.CodeExecuteError、Eval.GraderModelRequestFailed 或 Eval.GraderModelModalityUnsupported。

<a id="响应示例"></a>

<a id="h-evo-evaluators-create-trial-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "asyncTaskId": "550e8400-e29b-41d4-a716-446655440000",
  "asyncTaskStatus": "Complete",
  "success": true,
  "statusCode": 200,
  "data": {
    "results": [
      {
        "numberResult": 1.0,
        "textResult": null,
        "passed": true,
        "reason": "reference present",
        "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
        "usage": null,
        "errorCode": null,
        "error": null
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-create-trial-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.InvalidParams | 参数组合、格式或取值不合法。 |
| 400 | Eval.GraderNotExist | 评估器版本或模板不可用。 |
| 400 | Eval.GraderGroupNotExist | 评估器组不可用。 |
| 400 | Eval.InnerCodingPresetOnly | 不支持通过此接口试运行内部评估器。 |
| 400 | Eval.GraderModelNotAllowed | 模型不在评估模型列表中。 |
| 400 | Eval.IllegalWorkspace | 校验模型调用权限时未查到业务空间信息，或空间归属与当前账号不符。请核对 API Key 和专属域名是否属于同一业务空间。 |
| 403 | Eval.GraderModelNotAuthorized | 当前业务空间未开通该模型的调用权限。 |
| 503 | Eval.GraderModelAuthorizationUnavailable | 暂时无法查询模型权限，请稍后重试。 |
