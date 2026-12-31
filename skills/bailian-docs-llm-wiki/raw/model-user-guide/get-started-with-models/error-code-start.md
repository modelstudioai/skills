---
source_url: https://help.aliyun.com/zh/model-studio/error-code-start
---

# 错误码

本文介绍使用阿里云百炼服务可能出现的错误信息及解决方案。

<a id="error-code-search-react"></a>

搜索错误码

<a id="error-code-search-input"></a>

<a id="error-code-search-submit"></a>

搜索

常见问题欠费免费额度400429403

<a id="error-code-search-status"></a>

<a id="error-code-search-results"></a>

<a id="快速排障"></a>

<a id="error-code-page-search"></a>

## 快速排障

调用失败时，可根据下表查找常见问题，再对照响应中的错误码和错误消息查看具体原因及解决方案。

<a id="1-查找错误原因"></a>

### 1\. 查找错误原因

| 常见问题 | 错误详情 | 排查与处理 |
| --- | --- | --- |
| **401：鉴权失败** | [InvalidApiKey/invalid\_api\_key](#f0a70479b3nre) | 检查 API Key 是否有效，以及 API Key、地域和 Base URL 是否匹配。修正后重新调用。 |
| **403：访问被拒绝** | [AccessDenied/access\_denied](#f6436bf1edmmz) | 根据错误消息检查访问权限、服务开通状态，以及接口支持的同步或异步调用方式。消息涉及欠费时，参见 [Arrearage](#083013fdf2buo)。 |
| **404：模型、资源或接口路径不存在** | [ModelNotFound](#8f3300113cbrz)、[NotFound](#d9beba50faz5m) | 检查模型名、部署名或资源 ID 是否正确，目标模型是否在该地域可用，以及请求路径和调用方式是否符合接口要求。 |
| **429：触发限流或额度限制** | [Throttling.RateQuota](#5ed5532c85ckv)、[Throttling.AllocationQuota/insufficient\_quota](#02f52a91cb53j) | 根据错误消息确认具体限制。触发限流时，降低请求频率、并发数或单位时间内的 Token 用量；免费额度耗尽或资源数量达到上限时，按对应条目处理后再调用。 |
| **400：请求有误** | [InvalidParameter](#9270b004a1e1p) | 根据错误消息检查具体参数、请求格式及接口要求，修正后重新调用。 |
| **5xx：服务处理失败** | [InternalError](#bd2637cca0gx8)、[ServiceUnavailable](#16863964ceyeb) | 根据对应错误条目的解决方案处理：需要修正输入或配置的，修正后重新调用；建议稍后重试的，等待后重试。 |
| **没有 HTTP 响应：连接失败或超时** | [客户端连接错误](#4fbf7d70ffjab) | 根据客户端异常信息检查网络连通性、代理和超时配置。提交任务或创建资源后发生超时的处理方式见下文。 |

<a id="2-恢复调用"></a>

### 2\. 恢复调用

-   **参数、鉴权、权限或额度问题**：完成相应修正后，先发起一次请求，确认返回结果正常。
-   **限流或可重试的临时错误**：限流时降低请求频率或并发。重试时逐步延长间隔，并设置最大重试次数和总耗时；达到任一上限后停止重试。
-   **执行状态不明的请求**：创建资源、提交任务等操作超时或连接中断时，若接口支持查询，请先查询执行结果（如使用已返回的任务 ID），再决定是否重新提交。无法确认执行状态时，联系技术支持，以免重复创建资源或执行任务。
-   **恢复业务调用**：确认请求结果正常后，逐步恢复调用量，并观察是否再次出现相同错误。异步任务需确认最终状态和输出结果。

<a id="3-联系技术支持"></a>

### 3\. 联系技术支持

按上述方法处理后问题仍未解决，或无法确认请求的执行状态时，请停止自动重试，并联系技术支持。请提供以下信息：

-   **报错信息**：HTTP 状态码、错误码、错误消息，以及响应中的 [Request ID](#request-id-faq-title)（如有）。使用 Python Requests 时，响应信息的读取方法见 [Bad Request for url](#a54eec659cape)。
-   **发生时间与调用环境**：发生时间及其时区、地域、模型或部署名称、请求的端点与路径、SDK 或客户端版本，以及是否使用流式或异步调用。
-   **客户端异常**：未收到 HTTP 响应时，提供异常类型、异常发生的调用阶段及相关日志。
-   **已采取的措施**：已修改的配置、重试情况及处理后的结果。

提交前请移除 API Key、访问令牌、Authorization 认证信息和 URL 中的签名参数，并对日志、请求与响应中的业务数据脱敏。

<a id="使用阿里云-ai-助理"></a>

<a id="14aad410332ik"></a>

## 使用阿里云 AI 助理

推荐使用[阿里云 AI 助理](https://www.aliyun.com/ai-assistant/)，其知识库整合了阿里云官方帮助文档，输入错误信息即可获取解决方案。

示例问题：

<a id="code-block"></a>

```text
报错信息：'code': 'Arrearage', 'param': None, 'message': 'Access denied, please make sure your account is in good standing.', 'type': 'Arrearage'}帮我看下什么原因
```

示例分析结果：

分析结果表明账号因欠费导致访问被拒绝，可能原因包括账号欠费、余额不足或充值延迟。建议登录阿里云控制台进入**费用与成本**页面检查账户状态，完成充值后等待几分钟让系统更新即可恢复正常访问。

<a id="如何获取-request-id"></a>

<a id="request-id-faq-title"></a>

## 如何获取 Request ID？

Request ID 格式为 UUID（例如 `649b2bbc-c541-9e16-9845-db7fe4fe5b2d`），包含在 API 响应的 Header 或 Body 中，建议在调用失败时记录该值，便于自助排查或提交工单时提供。

若未记录 Request ID，可登录**模型监控**页面，在目标模型的**日志**页签查询调用记录（含 Request ID、状态码、错误码、请求和响应内容等）。

前置条件：

-   需由主账号或已授权的子账号先开通推理日志。
-   仅支持华北2（北京）、新加坡、美国（弗吉尼亚）地域的部分模型。
-   数据存在分钟级延迟，开通前的历史调用记录不可追溯。

详情请参见[模型监控](../model-monitoring/model-telemetry.md)文档。

<a id="200-控制台访问受限"></a>

<a id="http-200"></a>

<a id="200"></a>

## 200 控制台访问受限

<a id="控制台访问受限"></a>

<a id="部分功能使用受限"></a>

<a id="2d753c201eeyp"></a>

<a id="200-bailiangateway-workspace-notauthorised"></a>

<a id="bailiangateway-workspace-notauthorised"></a>

#### 控制台访问受限

BailianGateway.Workspace.NotAuthorised部分功能使用受限

**解决方案：**请重新访问百炼控制台首页，再导航到目标页面。

-   **如果可以正常使用：** 原链接可能含有特殊字符或格式不规范，导致业务空间授权验证失败。请更新保存的链接。
-   **如果仍提示受限：** 如果使用 RAM 子账号，请联系主账号或管理员，核对并开通该业务空间的访问权限。

<a id="ram-用户没有访问该团队的权限"></a>

<a id="bailian_team_notauth_h2"></a>

<a id="200-bailiangateway-team-notauthorised"></a>

<a id="bailiangateway-team-notauthorised"></a>

#### RAM 用户没有访问该团队的权限

BailianGateway.Team.NotAuthorised

**原因：**当前 RAM 子账号没有所访问团队（组织）的权限。当 RAM 子账号访问其未被授权的团队（组织）资源时，网关的团队级授权校验未通过，返回此报错。

**解决方案：**请主账号或具有管理员权限的 RAM 账号在权限管理中，将该 RAM 子账号添加至对应团队（组织）并授予相应权限。

<a id="400-请求有误"></a>

<a id="http-400"></a>

<a id="400"></a>

## 400 请求有误

<a id="使用非流式输出方式调用了思考模式模型"></a>

<a id="enable-thinking-only-for-streaming"></a>

<a id="parameter-enable-thinking-must-be-set-to-false-for-non-streaming-calls-parameter-enable-thinking-only-support-stream-call"></a>

<a id="9270b004a1e1p"></a>

<a id="400-invalidparameter"></a>

<a id="invalidparameter"></a>

#### 使用非流式输出方式调用了思考模式模型

InvalidParameterparameter.enable\_thinking must be set to false for non-streaming calls/ parameter.enable\_thinking only support stream call

**解决方案：**

-   **保留思考模式**时，请改用[流式输出](#stream-only-model)。若需要一次展示完整回复，可在接收完所有数据块后再显示正文。
-   **保留非流式调用**时，若模型支持[关闭思考模式](../model-experience/text-generation-model/deep-thinking.md)，请设置 `"enable_thinking": false`。使用 OpenAI Python SDK 时，将该参数放入 `extra_body`。使用 DashScope HTTP 接口时，将该参数放入 `parameters`。若模型仅支持流式调用，请换用支持非流式调用的模型。

<a id="thinking-budget-参数不在可选值范围内"></a>

<a id="8626bba5afbgz"></a>

<a id="the-thinking-budget-parameter-must-be-a-positive-integer-and-not-greater-than-xxx"></a>

#### `thinking_budget` 参数不在可选值范围内

InvalidParameterThe thinking\_budget parameter must be a positive integer and not greater than xxx

**解决方案：** 将 `thinking_budget` 设为正整数，且不超过报错中 `not greater than` 后的数值。使用 OpenAI Python SDK 时，在 `extra_body` 中设置该参数。使用 DashScope HTTP 接口时，在 `parameters` 中设置。示例请参见[限制思考长度](../model-experience/text-generation-model/deep-thinking.md#e7c0002fe4meu)。

<a id="当前模型仅支持流式输出"></a>

<a id="stream-only-model"></a>

<a id="this-model-only-support-stream-mode-please-enable-the-stream-parameter-to-access-the-model-current-user-api-does-not-support-http-call"></a>

#### 当前模型仅支持流式输出

InvalidParameterThis model only support stream mode, please enable the stream parameter to access the model. / current user api does not support http call.

**解决方案：** 开启[流式输出](../model-experience/text-generation-model/stream.md)，并将读取完整响应的代码改为逐段读取。

-   使用 **OpenAI 兼容的 Chat Completions 接口**时，在请求体中设置 `"stream": true`，仅在 `choices` 非空时读取 `choices[0].delta.content`，按顺序拼接非空正文。若启用了 `stream_options.include_usage`，最后一个数据块的 `choices` 为空数组，请直接读取 `usage`。
-   使用 **DashScope HTTP 接口**时，添加请求头 `X-DashScope-SSE: enable`，逐个读取 SSE 事件。

<a id="当前模型不支持联网搜索"></a>

<a id="d86ef92f928in"></a>

<a id="this-model-does-not-support-enable-search"></a>

#### 当前模型不支持联网搜索

InvalidParameterThis model does not support enable\_search.

**原因：** 当前模型不支持[联网搜索](../model-experience/text-generation-model/tool-calls/web-search.md)能力，但指定了`enable_search`参数为`true`。

**解决方案：** 请调用支持联网搜索能力的模型。

<a id="qwen-mt-的源语言或目标语言设置无效"></a>

<a id="fc465a0e45f4a"></a>

<a id="暂时不支持当前设置的语种"></a>

#### Qwen-MT 的源语言或目标语言设置无效

InvalidParameter暂时不支持当前设置的语种！

**解决方案：** 在 `translation_options` 中分别检查原文语言 `source_lang` 和译文语言 `target_lang`。对照[支持的语言](../model-experience/text-generation-model/specialized-models/machine-translation.md#038d2865bbydc)填写英文名称或语种编码。例如，中译英可设置 `"translation_options": {"source_lang": "Chinese", "target_lang": "English"}`。若需自动识别原文语言，将 `source_lang` 设为 `"auto"`。

<a id="思考模式要求增量流式输出-但请求未启用增量输出"></a>

<a id="cabf71f55e154"></a>

<a id="the-incremental-output-parameter-must-be-true-when-enable-thinking-is-true"></a>

#### 思考模式要求增量流式输出，但请求未启用增量输出

InvalidParameterThe incremental\_output parameter must be "true" when enable\_thinking is true

**解决方案：** 保留思考模式时，启用[流式输出](../model-experience/text-generation-model/stream.md)，并将 `incremental_output` 设为 `true`。例如，使用 DashScope HTTP 接口时，添加请求头 `X-DashScope-SSE: enable`，在请求体的 `parameters` 中设置 `"incremental_output": true`。接收时按顺序分别拼接思考内容和回答正文。

<a id="模型仅支持增量流式输出-未将incremental-output参数设置为true"></a>

<a id="bad5900569uaz"></a>

<a id="the-incremental-output-parameter-of-this-model-cannot-be-set-to-false"></a>

#### 模型仅支持增量流式输出，未将`incremental_output`参数设置为`true`

InvalidParameterThe incremental\_output parameter of this model cannot be set to False.

**解决方案：** 把 `incremental_output` 从 `false` 改为 `true`。使用 DashScope HTTP 接口时，在请求体的 `parameters` 中修改。每次返回的是新增内容，请将其追加到已接收的文本末尾，避免只显示最后一段。

<a id="调用模型时输入内容长度超过模型上限"></a>

<a id="81221bf732m4b"></a>

<a id="range-of-input-length-should-be-1-xxx-internalerror-algo-invalidparameter"></a>

#### 调用模型时输入内容长度超过模型上限

InvalidParameterRange of input length should be \[1, xxx\]（InternalError.Algo.InvalidParameter）

**解决方案：** 以报错中方括号内的第二个数为本次输入的 Token 上限。

-   **通过 API 调用时**，检查实际发送的完整 `messages` 数组，包括历史对话。删去无关消息，或把长文分段处理，确保每次输入至少有 1 个 Token 且不超过上限。多轮对话可在发送前按 Token 数裁剪历史记录。
-   **使用百炼控制台或 Chatbox 等客户端时**，新建对话，只带上本次提问需要的背景信息，再发送问题。

<a id="max-tokens-参数设置未在-1-模型最大输出-token-数-的范围内"></a>

<a id="cc5c90b6db061"></a>

<a id="range-of-max-tokens-should-be-1-xxx"></a>

#### `max_tokens` 参数设置未在 \[1, 模型最大输出 Token 数\]的范围内

InvalidParameterRange of max\_tokens should be \[1, xxx\]

**解决方案：** 将 `max_tokens` 设为报错中方括号指定范围内的整数。例如，若范围为 `[1, 4096]`，可设置 `"max_tokens": 1024`。更换模型时，请在新模型的详情页核对最大输出长度。

<a id="temperature参数设置不在-0-0-2-0-范围"></a>

<a id="00b2e620e2k3l"></a>

<a id="temperature-should-be-in-0-0-2-0-temperature-must-be-float"></a>

#### temperature参数设置不在\[0.0, 2.0)范围

InvalidParameterTemperature should be in \[0.0, 2.0)/'temperature' must be Float

**解决方案：** 将temperature参数设置为大于等于0，小于2的数字。

<a id="top-p参数设置不在-0-0-1-0-范围"></a>

<a id="6ad42985bchwz"></a>

<a id="range-of-top-p-should-be-0-0-1-0-top-p-must-be-float"></a>

#### top\_p参数设置不在`(0.0, 1.0]`范围

InvalidParameterRange of top\_p should be (0.0, 1.0\]/'top\_p' must be Float

**解决方案：** 将`top_p`参数设置为大于0，小于等于1的数字。

<a id="top-k参数设置为小于0的数字"></a>

<a id="a7daaec3ee60a"></a>

<a id="parameter-top-k-be-greater-than-or-equal-to-0"></a>

#### `top_k`参数设置为小于0的数字

InvalidParameterParameter top\_k be greater than or equal to 0

**解决方案：** 将`top_k`参数设置为大于等于0的数字。

<a id="repetition-penalty参数设置为小于等于0的数字"></a>

<a id="19c77b8f69k4j"></a>

<a id="repetition-penalty-should-be-greater-than-0-0"></a>

#### `repetition_penalty`参数设置为小于等于0的数字

InvalidParameterRepetition\_penalty should be greater than 0.0

**解决方案：** 将`repetition_penalty`参数设置为大于0的数字。

<a id="presence-penalty参数不在-2-0-2-0-区间"></a>

<a id="d2f56c0b9a5hl"></a>

<a id="presence-penalty-should-be-in-2-0-2-0"></a>

#### `presence_penalty`参数不在`[-2.0,2.0]`区间

InvalidParameterPresence\_penalty should be in \[-2.0, 2.0\]

**解决方案：** 将`presence_penalty`参数设置在`[-2.0,2.0]`区间。

<a id="n-参数设置未在-1-4-的范围内"></a>

<a id="e7b6b3d88dqzg"></a>

<a id="range-of-n-should-be-1-4"></a>

#### n 参数设置未在 \[1, 4\]的范围内

InvalidParameterRange of n should be \[1, 4\]

**解决方案：** 只需一条回复时，设置 `"n": 1`。需要多个候选回复时，请先确认当前模型和调用方式支持多条回复，再将 `n` 设为整数 `2`、`3` 或 `4`。使用 OpenAI 兼容的 Chat Completions 接口并传入 `tools` 时，请将 `n` 设为 `1`。

<a id="dashscope-协议的-seed-参数超出-0-9223372036854775807-范围"></a>

<a id="9d2c556870a3n"></a>

<a id="range-of-seed-should-be-0-9223372036854775807"></a>

#### DashScope 协议的 `seed` 参数超出 \[0, 9223372036854775807\] 范围

InvalidParameterRange of seed should be \[0, 9223372036854775807\]

**解决方案：** 将`seed`参数设置在 \[0, 9223372036854775807\]的范围内。

<a id="当前接口不支持-get-请求方法"></a>

<a id="cfc43a9cb3nq4"></a>

<a id="request-method-get-is-not-supported"></a>

#### 当前接口不支持 `GET` 请求方法

InvalidParameterRequest method 'GET' is not supported.

**解决方案：** 请查阅接口文档，使用该接口支持的请求方法（如 `POST` 等）重新发起请求。

<a id="在工具调用时没有向-messages-数组添加-assistant-message"></a>

<a id="a938d59de521i"></a>

<a id="messages-with-role-tool-must-be-a-response-to-a-preceeding-message-with-tool-calls"></a>

#### 在工具调用时没有向 messages 数组添加 Assistant Message

InvalidParametermessages with role "tool" must be a response to a preceeding message with "tool\_calls"

**解决方案：** 检查下一轮请求的 `messages` 顺序。先追加模型返回的完整 `assistant` 消息，保留其中的 `tool_calls`，再逐一追加 `role` 为 `tool` 的执行结果。每条结果的 `tool_call_id` 要与对应的 `tool_calls` 元素的 `id` 一致。若清理了对话历史，请确认工具调用与结果成对保留。参见[工具调用示例](../model-experience/text-generation-model/tool-calls/qwen-function-calling.md#dd5a3dca390k9)。

<a id="工具调用后缺少对应的工具响应消息"></a>

<a id="assistant-tool-calls-followed-by-tool"></a>

<a id="an-assistant-message-with-tool-calls-must-be-followed-by-tool-messages-responding-to-each-tool-call-id"></a>

#### 工具调用后缺少对应的工具响应消息

InvalidParameterAn assistant message with "tool\_calls" must be followed by tool messages responding to each "tool\_call\_id"

**原因：** assistant 消息包含 tool\_calls 时，后续必须跟随 tool 角色消息来响应每个 tool\_call\_id。常见于使用工具调用百炼 API 时消息序列格式不正确，例如在带 tool\_calls 的 assistant 消息之后直接追加 user 消息。

**解决方案：** 在带 tool\_calls 的 assistant 消息之后、发送下一个 user 消息之前，插入对应的 tool 角色消息（每条包含匹配的 tool\_call\_id 和该工具的执行结果）。assistant 消息中的每个 tool\_call\_id 都必须有且仅有一条 tool 消息与之对应。

<a id="请求体-body-格式不符合接口要求"></a>

<a id="f56634b51dv6e"></a>

<a id="required-body-invalid-please-check-the-request-body-format"></a>

#### 请求体（body）格式不符合接口要求

InvalidParameterRequired body invalid, please check the request body format.

**解决方案：** 请检查请求体，确保为标准的JSON字符串。常见问题有：多了`,`、括号未闭合、引号未闭合等。

错误示例（`text` 字段缺少闭合引号，导致请求体不是合法 JSON）：

<a id="code-block-2"></a>

```json
{"model":"qwen-image-3.0-pro","input":{"messages":[{"role":"user","content":[{"image":"https://example.com/img.png"},{"text":"请将图片背景改为蓝色}]}]}}
```

正确示例：

<a id="code-block-3"></a>

```json
{"model":"qwen-image-3.0-pro","input":{"messages":[{"role":"user","content":[{"image":"https://example.com/img.png"},{"text":"请将图片背景改为蓝色"}]}]}}
```

提交请求前可使用 jsonlint.com 等 JSON 校验工具检查请求体语法。也可借助阿里云AI助理帮助修复请求体格式。

<a id="纯文本模型要求-messages-中的-content-为字符串"></a>

<a id="3117787756d0w"></a>

<a id="input-content-must-be-a-string"></a>

#### 纯文本模型要求 `messages` 中的 `content` 为字符串

InvalidParameterinput content must be a string.

**解决方案：** 保留 `messages` 数组和消息的 `role`，只把文本消息中的 `content` 改为字符串。

-   修改前 `"content": [{"type": "text", "text": "你是谁？"}]`
-   修改后 `"content": "你是谁？"`

若消息还包含需要模型理解的图片，请改用支持[图像输入](../model-experience/text-generation-model/vision.md)的模型。

<a id="请求中缺少-content-参数"></a>

<a id="0359e401062qi"></a>

<a id="the-content-field-is-a-required-field"></a>

#### 请求中缺少 `content` 参数

InvalidParameterThe content field is a required field.

**原因：** 发起请求时，未指定`content`参数，如`{"role": "user"}`。

**解决方案：** 请指定`content`参数。如`{"role": "user","content": "你是谁"}`。

<a id="请求中缺少有效的-messages-或-prompt-参数"></a>

<a id="199fba0265wum"></a>

<a id="either-prompt-or-messages-must-exist-and-cannot-both-be-none"></a>

#### 请求中缺少有效的 `messages` 或 `prompt` 参数

InvalidParameterEither "prompt" or "messages" must exist and cannot both be none

**解决方案：** 检查实际发送的请求体中是否有非空的 `messages` 数组。若仍在使用旧参数 `prompt`，建议改用 `messages`。如果已传入 `messages` 但仍报错，请按[文本生成 API](../../model-api-reference/qwen-api-reference.md)核对字段层级。

-   使用 **OpenAI 兼容的 Chat Completions 接口**时，将 `messages` 与 `model` 放在请求体的同一层。
-   使用 **DashScope HTTP 文本生成接口**时，将 `messages` 放在 `input` 对象中，即 `input.messages`。

<a id="使用结构化输出时-提示词中不包含-json-关键词"></a>

<a id="4b2b7bcaefr8i"></a>

<a id="messages-must-contain-the-word-json-in-some-form-to-use-response-format-of-type-json-object"></a>

#### 使用结构化输出时，提示词中不包含 `json` 关键词

InvalidParameter'messages' must contain the word 'json' in some form, to use 'response\_format' of type 'json\_object'.

**解决方案：** 在提示词中加入`json`（不区分大小写），如：“请以json格式输出”。

**相关文档：** [结构化输出](../model-experience/text-generation-model/qwen-structured-output.md)

<a id="使用结构化输出时开启了模型的思考模式"></a>

<a id="ccffa8d337loe"></a>

<a id="json-mode-response-is-not-supported-when-enable-thinking-is-true"></a>

#### 使用结构化输出时开启了模型的思考模式

InvalidParameterJson mode response is not supported when enable\_thinking is true

**解决方案：** 请在使用结构化输出时，将`enable_thinking`设为`false`关闭思考模式。哪些模型仅在非思考模式下支持结构化输出，请参见[支持的模型](../model-experience/text-generation-model/qwen-structured-output.md#7a8e438e89xeq)。

**相关文档：** [结构化输出](../model-experience/text-generation-model/qwen-structured-output.md)

<a id="工具名称无法设置为search"></a>

<a id="04d5652789r0r"></a>

<a id="tool-names-are-not-allowed-to-be-search"></a>

#### 工具名称无法设置为`search`

InvalidParameterTool names are not allowed to be \[search\]

**解决方案：** 如果收到此报错，请将工具名 `search` 改为其他名称，例如 `search_docs`。如果程序按名称调用工具，请同步更新程序中的工具名。

<a id="指定的response-format参数不符合规定"></a>

<a id="d08defd0e7kbk"></a>

<a id="unknown-format-of-response-format-response-format-should-be-a-dict-includes-type-and-an-optional-key-json-schema-the-response-format-type-from-user-is-xxx"></a>

#### 指定的`response_format`参数不符合规定

InvalidParameterUnknown format of response\_format, response\_format should be a dict, includes 'type' and an optional key 'json\_schema'. The response\_format type from user is xxx.

**解决方案：** 检查 `response_format` 是否为包含 `type` 的对象。若只要求返回 JSON 对象，设置 `"response_format": {"type": "json_object"}`，并在提示词中明确要求以 JSON 格式输出。若还需指定字段和类型，请确认模型支持 [JSON Schema 模式](../model-experience/text-generation-model/qwen-structured-output.md#a4f5d7108anxd)，将 `type` 设为 `"json_schema"`，并按示例填写 `json_schema` 对象。

<a id="部分模型-如-qwen3-8-2-4t-a95b-不支持将-enable-thinking-设为-false"></a>

<a id="9c16fdf75fnn1"></a>

<a id="the-value-of-the-enable-thinking-parameter-is-restricted-to-true"></a>

#### 部分模型（如 `qwen3.8-2.4t-a95b`）不支持将 `enable_thinking` 设为 `false`

InvalidParameterThe value of the enable\_thinking parameter is restricted to True.

**解决方案：**

-   若通过第三方工具调用（如 Cherry Studio），请打开输入框的思考开关。
-   若通过代码调用，请将`enable_thinking`设为`true`。

<a id="请求输出音频-但未开启流式输出"></a>

<a id="913e991f8ccxl"></a>

<a id="audio-output-only-support-with-stream-true"></a>

#### 请求输出音频，但未开启流式输出

InvalidParameter'audio' output only support with stream=true

**解决方案：** 在请求中设置 `"stream": true`，按顺序接收返回的音频片段。

<a id="发起-function-calling-时指定的-tool-choice-参数有误"></a>

<a id="5f69577806hre"></a>

<a id="tool-choice-is-one-of-the-strings-that-should-be-none-auto"></a>

#### 发起 Function Calling 时指定的 `tool_choice` 参数有误

InvalidParametertool\_choice is one of the strings that should be \["none", "auto"\]

**解决方案：** 请指定为 "auto"（由大模型自主选择工具）或 "none"（强制不使用工具）。

<a id="设置的model参数不存在或格式不正确"></a>

<a id="281b1fd57cuwp"></a>

<a id="model-not-exist"></a>

#### 设置的`model`参数不存在或格式不正确

InvalidParameterModel not exist.

**解决方案：**

-   **检查模型名称格式：**确认`model`参数大小写是否正确，是否存在多余的空格。
-   **使用正确的模型名称：**请对照[模型列表](models.md)中的模型名称，检查输入的`model`是否正确。请勿混用开源社区的模型名与百炼模型ID，如应该使用`qwen3.7-plus`，而非`Qwen/Qwen3.7-Plus`。

<a id="尚未开通所调用的模型服务"></a>

<a id="product-not-activated-h3"></a>

<a id="the-product-is-not-activated-please-confirm-that-you-have-activated-products-and-try-again-after-activation"></a>

#### 尚未开通所调用的模型服务

InvalidParameterThe product is not activated, please confirm that you have activated products and try again after activation.

**原因：** 所调用的模型服务未开通（未激活）。通过 OpenAI 兼容接口调用时，若目标模型未在模型市场开通，网关会返回该错误，错误码为 `invalid_parameter_error`。

**解决方案：**

-   在[**模型广场**](https://bailian.console.aliyun.com/cn-beijing/model/market)确认目标模型（如 `kimi-k3`）已开通，再调用模型。
-   **开通百炼服务：**若尚未开通百炼，请使用阿里云主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录[百炼控制台](https://bailian.console.aliyun.com/)，满足使用条件后由系统自动开通，再重试调用。

<a id="调用思考模式模型-result-format参数未设置为-message"></a>

<a id="03c89b9446uke"></a>

<a id="the-result-format-parameter-must-be-message-when-enable-thinking-is-true"></a>

#### 调用思考模式模型，`result_format`参数未设置为`"message"`

InvalidParameterThe result\_format parameter must be "message" when enable\_thinking is true

**解决方案：** 将`result_format`参数设置为`"message"`。

<a id="输入音频时间过短-导致采样点不足"></a>

<a id="16cccdf4c2hxn"></a>

<a id="the-audio-is-empty"></a>

#### 输入音频时间过短，导致采样点不足

InvalidParameterThe audio is empty

**解决方案：** 请增加音频的时间。

<a id="使用-qwen-long-模型时-文件未完成解析"></a>

<a id="8ebe1b1599e7l"></a>

<a id="file-parsing-in-progress-please-try-again-later"></a>

#### 使用 Qwen-Long 模型时，文件未完成解析

InvalidParameterFile parsing in progress, please try again later.

**解决方案：**请等待文件解析完成后再重试。

<a id="stop-参数不符合-str-list-str-list-int-或-list-list-int-格式"></a>

<a id="ef8ea2018dmcj"></a>

<a id="the-stop-parameter-must-be-of-type-str-list-str-list-int-or-list-list-int-and-all-elements-within-the-list-must-be-of-the-same-type"></a>

#### `stop` 参数不符合 `str`、`list[str]`、`list[int]` 或 `list[list[int]]` 格式

InvalidParameterThe "stop" parameter must be of type "str", "list\[str\]", "list\[int\]", or "list\[list\[int\]\]", and all elements within the list must be of the same type.

**解决方案：** 指定一个停止词时可传字符串，如 `"stop": "结束"`。指定多个停止词时可传字符串数组，如 `"stop": ["结束", "完毕"]`。使用 Token ID 时，可传入整数数组或由整数数组组成的数组。同一数组中的元素类型必须一致，请勿混用字符串和 Token ID。使用 [DashScope HTTP 文本生成接口](../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)时，在 `parameters` 中设置 `stop`。

<a id="调用-embedding-模型时-文本数量超过模型上限"></a>

<a id="a6c6e3b337tyh"></a>

<a id="value-error-batch-size-is-invalid-it-should-not-be-larger-than-xxx"></a>

#### 调用 Embedding 模型时，文本数量超过模型上限

InvalidParameterValue error, batch size is invalid, it should not be larger than xxx.

**解决方案：** 参考[Embedding](../model-experience/embedding-rerank-model/embedding.md)文档中模型的**批次大小**信息，控制传入文本的数量。

<a id="文件-id-无效或不属于当前账号"></a>

<a id="d34b1f4f88ev2"></a>

<a id="invalid-file-id-file-fe"></a>

#### 文件 ID 无效或不属于当前账号

InvalidParameterInvalid file \[id:file-fe-\*\*\*\*\*\*\*\*\*\*\].

**原因：**提供的 file-id 无效。例如输入错误、使用了不属于当前阿里云账号的 file-id。

**解决方案：**通过[OpenAI兼容-File](../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)确认file-id是否有效，或重新[OpenAI兼容-File](../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)来获取新的file\_id后进行调用。

<a id="输入的messages为空数组"></a>

<a id="431ed59dd7buy"></a>

<a id="is-too-short"></a>

#### 输入的messages为空数组

InvalidParameter\[\] is too short

**解决方案：** 把空数组 `"messages": []` 改为至少包含一条消息的数组，例如 `"messages": [{"role": "user", "content": "你好"}]`。如果程序会清空历史记录，请在清空后加入本次提问再发送。

<a id="使用的模型不支持传入tools参数"></a>

<a id="0a08c660173rp"></a>

<a id="the-tool-call-is-not-supported"></a>

#### 使用的模型不支持传入tools参数

InvalidParameterThe tool call is not supported.

**解决方案：** 本次请求无需调用工具时，移除 `tools` 及相关工具配置。需要调用工具时，请选择[支持工具调用的模型](https://help.aliyun.com/zh/model-studio/function-calling)。

<a id="连续多轮重复调用同一工具且参数相同"></a>

<a id="ie-algo-ip-rtc-h3"></a>

<a id="repetitive-tool-calls-detected-in-the-conversation-history-the-same-tool-call-with-identical-name-and-arguments-has-been-repeated-across-multiple-consecutive-rounds-please-modify-your-request-or-adjust-the-tool-call-arguments-to-avoid-infinite-loops"></a>

#### 连续多轮重复调用同一工具且参数相同

InvalidParameterRepetitive tool calls detected in the conversation history. The same tool call with identical name and arguments has been repeated across multiple consecutive rounds. Please modify your request or adjust the tool call arguments to avoid infinite loops.

**原因：** 在对话历史中检测到重复的工具调用：名称和参数完全相同的工具调用在多个连续轮次中重复出现，模型可能已陷入循环。该错误对应的 HTTP 状态码为 400，错误码为`InternalError.Algo.InvalidParameter`。

**解决方案：**

-   在每轮工具调用后，将工具的执行结果以 Tool Message 形式追加到`messages`数组中，再发起下一轮请求，便于模型据此推进而非重复发起相同调用。
-   检查工具是否正常返回结果；若工具持续返回相同或无效结果，建议在应用侧增加工具调用次数上限或终止逻辑，避免无限循环。
-   必要时优化提示词，明确任务完成的条件，避免模型反复发起同一工具调用。

<a id="消息的-content-包含不支持的元素类型"></a>

<a id="ie-algo-ip-uit-h3"></a>

<a id="the-provided-messages-input-is-invalid-the-error-info-is-unexpected-item-type-in-content-input-should-be-a-valid-string-input-should-be-a-valid-dictionary-or-instance-of-input-messages-x-content"></a>

#### 消息的 `content` 包含不支持的元素类型

InvalidParameterThe provided messages input is invalid. The error info is \[Unexpected item type in content\] / Input should be a valid string / Input should be a valid dictionary or instance of ... (input.messages.x.content...)

**原因：** `messages` 中某条消息的 `content` 含有当前模型或接口不支持的元素。此时可能返回 HTTP 400 和 `InternalError.Algo.InvalidParameter`，部分客户端会提示“模型服务商返回空内容”。

**解决方案：** 检查本轮输入和历史对话。若报错中包含 `input.messages.x.content`，可按其中的下标定位对应消息。移除误传的数字、布尔值或嵌套数组，再按调用方式调整格式。

-   **使用 qwen3.7-max 等纯文本模型时**，请移除历史消息中的图片等多模态内容，将文本 `content` [改为字符串](#3117787756d0w)。需要保留图片时，请改用支持图像输入的模型，如 Qwen3-VL 系列。
-   **使用多模态模型时**，请按接口检查 `content` 数组。对于 OpenAI 兼容的 Chat Completions 接口，逐项检查内容对象的 `type` 和对应字段，例如 `{"type": "text", "text": "请描述这张图片"}`。使用 DashScope 多模态接口时，按[对应的消息格式](#2e18d98a0djz7)传入 `text`、`image` 等字段。

<a id="接口调用参数不合法"></a>

<a id="1ad29d0a9bu04"></a>

<a id="required-parameter-xxx-missing-or-invalid-please-check-the-request-parameters"></a>

#### 接口调用参数不合法

InvalidParameterRequired parameter(xxx) missing or invalid, please check the request parameters.

**解决方案：** 如果报错的括号中给出了参数名，先确认实际发出的请求包含该参数，再对照当前接口的请求示例，核对参数所在的层级、数据类型和取值范围。若未给出参数名，请逐项检查必填参数。

当报错信息中参数名称为`data_sources`时，通常是因为调用 CreateIndex 接口时未指定必传参数`SourceType`导致后续 SubmitIndexJob 接口报错。基于给定文档创建知识库时，此参数需传入`DATA_CENTER_FILE`；基于给定类目创建知识库时，此参数需传入`DATA_CENTER_CATEGORY`。详见[CreateIndex](../../_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)文档。

<a id="paraformer-录音文件识别请求未指定-file-urls"></a>

<a id="27d6c2a728jia"></a>

<a id="input-must-contain-file-urls"></a>

#### Paraformer 录音文件识别请求未指定 `file_urls`

InvalidParameterinput must contain file\_urls

**原因：** 使用语音识别（Paraformer）的录音文件识别时，未对请求参数`file_urls`赋值。

**解决方案：** 请在请求中包含`file_urls`参数并为其赋值。

<a id="媒体文件的-url-或本地路径无效"></a>

<a id="6136acf455ur2"></a>

<a id="the-provided-url-does-not-appear-to-be-valid-ensure-it-is-correctly-formatted"></a>

#### 媒体文件的 URL 或本地路径无效

InvalidParameterThe provided URL does not appear to be valid. Ensure it is correctly formatted.

**原因：** 当使用视觉理解、全模态或音频理解模型时，传入数据的 URL 或本地路径无效或不符合要求。

**解决方案：**

-   **传入 URL** ：需要以 `http://`、 `https://`、`data:`开头。若以`data:`开头, 在 Base64 编码数据前需要包含`"base64"`。
    
-   **传入本地路径**：需要以`file://`开头。
    
-   **传入临时URL**：
    
    -   通过 HTTP 调用，需确保请求的 Header 中添加了参数 `X-DashScope-OssResourceResolve: enable`。
    -   通过 SDK 调用：仅支持 DashScope SDK调用，请勿使用 OpenAI SDK。

<a id="messages-字段结构有误"></a>

<a id="ce18c49a88v5c"></a>

<a id="input-should-be-a-valid-dictionary-or-instance-of-gpt3message"></a>

#### `messages` 字段结构有误

InvalidParameterInput should be a valid dictionary or instance of GPT3Message

**解决方案：** 检查 `messages` 的 JSON 结构。外层应为数组，每条消息应为对象。例如，一条用户消息可写为 `"messages": [{"role": "user", "content": "你好"}]`。若由程序拼装请求，请检查序列化后的内容，确保消息对象没有被转成字符串或多套一层数组。

<a id="使用-embedding-模型时-输入不是字符串也不是字符串数组"></a>

<a id="7e89870921vrc"></a>

<a id="value-error-contents-is-neither-str-nor-list-of-str-input-contents"></a>

#### 使用 Embedding 模型时，输入不是字符串也不是字符串数组

InvalidParameterValue error, contents is neither str nor list of str. : input.contents

**解决方案：** 请修改输入格式为字符串或字符串列表。

<a id="后端服务暂时不可用"></a>

<a id="no-backend-server-available-2"></a>

<a id="no-backend-server-available"></a>

#### 后端服务暂时不可用

InvalidParameterNo backend server available

**原因：** 百炼平台后端服务暂时不可用，可能由服务更新、扩容、资源调度或临时故障导致。

**解决方案：**

1.  前往阿里云控制台的[费用与成本](https://usercenter2.aliyun.com/home)页面，确认账号不存在欠费。已欠费请及时充值，充值后等待几分钟生效。
2.  使用 `curl` 或 `ping` 测试本地网络到 `dashscope.aliyuncs.com` 的连通性，排除网络或防火墙拦截。
3.  登录阿里云百炼控制台，查看所调用服务的状态是否正常。
4.  确认账号与网络均正常后，等待几分钟重新调用 API。

<a id="qwen-long-不支持图片或扫描文档"></a>

<a id="0ab4677a2fcii"></a>

<a id="file-id-file-fe-xxx-format-is-not-supported"></a>

#### Qwen-Long 不支持图片或扫描文档

InvalidParameterFile \[id:file-fe-xxx\] format is not supported.

**原因：** Qwen-Long模型仅限于处理纯文本格式文件（TXT、DOCX、PDF、EPUB、MOBI、MD），不支持图片或扫描文档。

**解决方案：** 如需对图片内容进行文本提取、分析和总结，可使用千问VL模型。

<a id="qwen-long-对话请求发出后过早删除了文件"></a>

<a id="2903f3bb13wai"></a>

<a id="file-id-file-fe-cannot-be-found"></a>

#### Qwen-Long 对话请求发出后过早删除了文件

InvalidParameterFile \[id:file-fe-\*\*\*\*\*\*\*\*\*\*\] cannot be found.

**原因：** 仅在Qwen-Long模型的对话场景中，在发起对话请求后的极短时间内调用OpenAI文件兼容接口删除相关文件时才会出现。

**解决方案：** 请等待模型完成对话后再删除相关文件。

<a id="提供的file-id数量超限"></a>

<a id="6dd16086bckk1"></a>

<a id="too-many-files-provided"></a>

#### 提供的file-id数量超限

InvalidParameterToo many files provided.

**解决方案：** 请统计本次 Qwen-Long 请求引用的不同文件 ID 数量。如果达到 100 个，请分批提交，每批引用少于 100 个文件。

<a id="文件大小超出限制"></a>

<a id="02821fafe6pl4"></a>

<a id="file-id-file-fe-exceeds-size-limit"></a>

#### 文件大小超出限制

InvalidParameterFile \[id:file-fe-\*\*\*\*\*\*\*\*\*\*\] exceeds size limit.

**解决方案：** 请核对 [Qwen-Long 的文件大小限制](../model-experience/text-generation-model/specialized-models/long-context-qwen-long.md#4798ba361eox3)。图片最大为 20 MB，其他支持的文件最大为 150 MB。请压缩图片或拆分文档，重新上传后使用新的文件 ID。

<a id="文件页数超出限制"></a>

<a id="3a432b04d5xbx"></a>

<a id="file-id-file-fe-exceeds-page-limits-15000-pages"></a>

#### 文件页数超出限制

InvalidParameterFile \[id:file-fe-\*\*\*\*\*\*\*\*\*\*\] exceeds page limits (15000 pages).

**解决方案：** 确保文件页数少于15000页。

<a id="文件内容为空"></a>

<a id="437b8b12bd4n5"></a>

<a id="file-id-file-fe-content-blank"></a>

#### 文件内容为空

InvalidParameterFile \[id:file-fe-\*\*\*\*\*\*\*\*\*\*\] content blank.

**解决方案：** 打开原文件，检查能否选中并复制正文。重新上传含有正文的文件。如果文件中只有扫描图片，可使用[视觉理解](../model-experience/text-generation-model/vision.md)提取文字。

<a id="输入总长度超过了10-000-000-token"></a>

<a id="a81cc451ab2hm"></a>

<a id="total-message-token-length-exceed-model-limit-10000000-tokens"></a>

#### 输入总长度超过了10,000,000 Token

InvalidParameterTotal message token length exceed model limit (10000000 tokens).

**解决方案：** 删去无关的历史消息和引用文件，或拆成多次请求，使每次输入的总量不超过报错中给出的 10,000,000 Token。

<a id="使用千问-vl-模型以图像列表方式输入视频时-图像数量不符合要求"></a>

<a id="7b6863668blat"></a>

<a id="the-video-modality-input-does-not-meet-the-requirements-because-the-range-of-sequence-images-shoule-be-4-512-4-80"></a>

#### 使用千问 VL 模型以图像列表方式输入视频时，图像数量不符合要求

InvalidParameterThe video modality input does not meet the requirements because: the range of sequence images shoule be (4, 512)./(4,80).

**解决方案：** 检查视频帧列表中的图片数量。帧数不足时，请从原视频中补取画面。帧数过多时，可增大抽帧间隔，确保抽取的画面仍覆盖整段视频。

-   **使用公网 URL 列表时**，按[视频限制](../model-experience/text-generation-model/vision.md#8211ccbe85avh)核对当前模型的帧数范围。例如，Qwen2.5-VL 系列支持 4 至 512 帧，qwen3-vl-plus 系列支持 4 至 2000 帧。若报错提示 `(4,80)`，请将本次输入调整为 4 至 80 帧。
-   **使用 Base64 编码列表时**，最多传入 250 帧，同时检查[请求体大小](regions.md#request-body-size)。

<a id="向多模态模型-qwen-vl-qvq-qwen-omni-传入的本地图像或视频超出大小限制"></a>

<a id="82de1c8dc2mdr"></a>

<a id="exceeded-limit-on-max-bytes-per-data-uri-item-10485760-multimodal-file-size-is-too-large"></a>

#### 向多模态模型（Qwen-VL、QVQ、Qwen-Omni）传入的本地图像或视频超出大小限制

InvalidParameterExceeded limit on max bytes per data-uri item : 10485760'. / Multimodal file size is too large

**解决方案：** 先确认传入的是 Base64 字符串、本地路径还是公网 URL。三种方式检查的大小不同。

-   **传入 Base64 字符串时**，若报错包含 `max bytes per data-uri item : 10485760`，请检查每个文件编码后的 Data URI 长度，压缩原文件再编码，使每项不超过 10485760 字节。多文件请求还要检查[请求体总大小](regions.md#request-body-size)。
-   **使用 DashScope SDK 传入本地路径时**，检查原始文件大小。例如，使用千问视觉理解模型时，本地视频文件不超过 100 MB。文件较大时，可压缩视频或改用公网 URL。
-   **传入公网 URL 时**，按模型和文件类型核对[视觉理解输入限制](../model-experience/text-generation-model/vision.md#8211ccbe85avh)或[全模态输入限制](../model-experience/omni-modal/qwen-omni.md#h2-single-modal-input)。例如，Qwen3-VL 系列单张图片不超过 200 MiB，单个视频不超过 2 GB。若超限，请[压缩文件](../model-experience/text-generation-model/vision.md#95d7e9d177vuh)后重新上传并更新 URL。

<a id="使用qwen-omni或qwen-tts-时voice参数指定错误"></a>

<a id="b976cdf3760zy"></a>

<a id="input-should-be-cherry-serena-ethan-or-chelsie-parameters-audio-voice"></a>

#### 使用Qwen-Omni或Qwen-TTS 时`voice`参数指定错误

InvalidParameterInput should be 'Cherry', 'Serena', 'Ethan' or 'Chelsie': parameters.audio.voice

**解决方案：** 请从当前模型支持的音色列表中选择 `voice` 的值，注意大小写。

<a id="传入千问vl模型的图像尺寸-长度和宽度-不符合模型的要求"></a>

<a id="8f428a371bom3"></a>

<a id="the-image-length-and-width-do-not-meet-the-model-restrictions"></a>

#### 传入千问VL模型的图像尺寸（长度和宽度）不符合模型的要求

InvalidParameterThe image length and width do not meet the model restrictions.

**解决方案：** 在图片属性中查看宽和高（单位为像素）。按[千问视觉模型的输入要求](../model-experience/text-generation-model/vision.md#8211ccbe85avh)，建议选用宽、高均大于 10 像素的原图。将长边除以短边，若结果大于 200，请裁去长边两端的空白或在短边方向补边。若程序会缩放图片，还要检查缩放后的长短边之比是否超过 200:1。

<a id="图像解码失败"></a>

<a id="1d27ef1d1byyp"></a>

<a id="failed-to-decode-the-image-during-the-data-inspection"></a>

#### 图像解码失败

InvalidParameterFailed to decode the image during the data inspection.

**解决方案：** 打开请求实际发送的图片。使用公网 URL 时，下载该地址返回的文件。使用 Base64 时，先将编码内容还原为图片。若无法打开，请用完整的原图重新上传或编码。若能打开，请核对[支持的图像格式](../model-experience/text-generation-model/vision.md#8211ccbe85avh)，必要时重新导出图片。

<a id="无法支持的文件格式或文件无法打开"></a>

<a id="56bec83894di6"></a>

<a id="the-file-format-is-illegal-and-cannot-be-opened-the-audio-format-is-illegal-and-cannot-be-opened-the-media-format-is-not-supported-or-incorrect-for-the-data-inspection"></a>

#### 无法支持的文件格式或文件无法打开

InvalidParameterThe file format is illegal and cannot be opened. / The audio format is illegal and cannot be opened. / The media format is not supported or incorrect for the data inspection.

**解决方案：** 在本地打开或播放请求中的文件。若无法完整读取，请从源文件重新导出并上传。若可以读取，请核对实际格式、扩展名和当前模型支持的格式。格式不受支持时，用图片编辑器或音视频转码工具转换格式，仅修改扩展名不会改变文件编码。

<a id="缺少用户消息或工作流起始参数传递有误"></a>

<a id="a7763649f7vn6"></a>

<a id="the-input-messages-do-not-contain-elements-with-the-role-of-user"></a>

#### 缺少用户消息或工作流起始参数传递有误

InvalidParameterThe input messages do not contain elements with the role of user.

**解决方案：**

-   **直接调用模型时**，检查实际发送的 `messages`，确保包含本次用户提问，例如 `{"role": "user", "content": "你好"}`。如果只保留了系统消息或历史回复，请补上用户消息再发送。
-   **通过 API 调用百炼工作流应用时**，检查开始节点需要的自定义参数，将它们通过 `biz_params` 传递。若原先放在 `user_prompt_params` 中，请移至 `biz_params`。

<a id="服务端无法从指定-url-下载媒体文件"></a>

<a id="download_error"></a>

<a id="failed-to-download-multimodal-content-download-the-media-resource-timed-out-during-the-data-inspection-process-unable-to-download-the-media-resource-during-the-data-inspection-process"></a>

#### 服务端无法从指定 URL 下载媒体文件

InvalidParameterFailed to download multimodal content. / Download the media resource timed out during the data inspection process. / Unable to download the media resource during the data inspection process.

**解决方案：** 若使用百炼生成的 `oss://` 临时 URL，请[检查临时文件的有效期和调用配置](#d3dc2298f58xl)。若使用 HTTP 或 HTTPS 地址，请在未登录的浏览器窗口中打开该地址，确认能否直接下载完整文件。

-   **无法下载或需要登录时**，检查文件是否仍存在。使用[阿里云对象存储 OSS](https://www.aliyun.com/product/oss) 时，请将带 `-internal` 的内网地址换成公网地址。私有文件可使用有效的[签名 URL](#3ba5afbd70phx)。
-   **下载缓慢或时常中断时**，检查源站是否稳定。若存在跨地域传输，可改用与模型服务同地域的 OSS。
-   **浏览器能下载但模型仍报错时**，检查源站访问日志，确认是否拦截了 User-Agent 中含 `DashScopeUserBot` 的下载请求。若确认被拦截，可改用下方的本地文件传入方式，或请源站管理员核对该文件的访问策略。使用千问视觉模型时，还需检查响应头中的 [Content-Type](#065e89dd58uf2) 和 [Content-Length](#1cdd8405c6l7m)。

若公网 URL 下载不稳定，可参考下表改用[本地路径或 Base64 编码](../model-experience/text-generation-model/vision.md#d987f8de5395x)。表中大小仅用于选择传输方式，具体限制请按[视觉理解](../model-experience/text-generation-model/vision.md#8211ccbe85avh)或[全模态](../model-experience/omni-modal/qwen-omni.md#h2-single-modal-input)的要求核对。

<table><thead><tr><th><p><strong>文件类型</strong></p></th><th><p><strong>原始文件大小</strong></p></th><th><p><strong>DashScope SDK（Python、Java）</strong></p></th><th><p><strong>OpenAI 兼容 / DashScope HTTP</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p>图像</p></td><td><p>不超过 10 MB</p></td><td><p>传入本地路径</p></td><td><p>公网 URL 或 Base64 编码</p></td></tr><tr><td><p>超过 10 MB</p></td><td><p>公网 URL</p></td><td><p>公网 URL 或 Base64 编码，先核对模型限制</p></td></tr><tr><td rowspan="3"><p>视频</p></td><td><p>大于 100 MB</p></td><td><p>公网 URL</p></td><td><p>公网 URL</p></td></tr><tr><td><p>7 MB 至 100 MB</p></td><td><p>传入本地路径</p></td><td><p>公网 URL</p></td></tr><tr><td><p>小于 7 MB</p></td><td><p>传入本地路径</p></td><td><p>Base64 编码</p></td></tr><tr><td rowspan="3"><p>音频</p></td><td><p>大于 10 MB</p></td><td><p>公网 URL</p></td><td><p>公网 URL</p></td></tr><tr><td><p>7 MB 至 10 MB</p></td><td><p>传入本地路径</p></td><td><p>公网 URL</p></td></tr><tr><td><p>小于 7 MB</p></td><td><p>传入本地路径</p></td><td><p>Base64 编码</p></td></tr></tbody></table>

Base64 编码会增加数据体积。发送前请核对编码后的单个文件大小和[整个请求体的大小](regions.md#request-body-size)。

<a id="传入的资源url无效或无法访问"></a>

<a id="6fccfc0574up1"></a>

<a id="failed-to-find-the-requested-media-resource-during-the-data-inspection-process"></a>

#### 传入的资源URL无效或无法访问

InvalidParameterFailed to find the requested media resource during the data inspection process.

**解决方案：**

-   确认URL格式正确且可访问
-   确认资源文件未被删除或移动
-   确认URL未过期（如使用OSS签名URL，需检查有效期）

<a id="模型与调用接口不匹配或-sdk-版本过低"></a>

<a id="error_url"></a>

<a id="url-error-please-check-url"></a>

#### 模型与调用接口不匹配或 SDK 版本过低

InvalidParameterurl error, please check url！

**原因一：** 模型名称与API 端点不匹配：例如调用纯文本模型时使用了多模态接口，或者调用多模态模型时使用了纯文本接口。

**解决方案：**

1.  通过DashScope使用qwen3.7-plus、qwen3-vl-plus、qwen3.8-max、qwen3.8-flash等**多模态模型**时：需使用client.multimodal.chat.create() 或multimodal-generation端点，具体参考[图像与视频理解](../model-experience/text-generation-model/vision.md)。从纯文本模型（如qwen3.7-max）切换为多模态模型（如qwen3.8-max）时，需将调用方式从client.chat.completions.create() 改为client.multimodal.chat.create()，否则会返回url error。
    
    > 若使用 spring-ai-alibaba 框架，请确认是否设置多模态参数[withMultiModel](https://github.com/spring-ai-alibaba/examples/blob/c66ffdec789defe4adf86b34bac0084df3b71e92/spring-ai-alibaba-multi-model-example/dashscope-multi-model/src/main/java/com/alibaba/cloud/ai/example/multi/controller/MultiModelController.java#L82)。
    
2.  通过DashScope使用qwen3.7-max、qwen-plus、deepseek-v4-pro等**纯文本模型**时，需使用client.chat.completions.create() 或 text-generation 端点，具体参考[概述](../model-experience/text-generation-model/text-generation.md)。
    
3.  通过DashScope使用CosyVoice**声音复刻**接口时：该接口包含 `model` 与 `target_model` 参数：需将 `model` 设置为 `voice-enrollment`， `target_model` 设置为具体的 CosyVoice 模型，具体参考[CosyVoice声音复刻/设计API](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)。
    

**原因二：**DashScope SDK 版本过低：调用图像/视频生成模型时，旧版SDK无法识别正确的服务端地址；

**解决方案：**[升级 SDK 版本](../../model-api-reference/preparations/install-sdk.md)

<a id="调用模型时-传入的oss中带签名的文件url已经过期"></a>

<a id="3ba5afbd70phx"></a>

<a id="dont-have-authorization-to-access-the-media-resource-during-the-data-inspection-process"></a>

#### 调用模型时，传入的OSS中带签名的文件URL已经过期

InvalidParameterDon't have authorization to access the media resource during the data inspection process.

**解决方案：** 为同一文件重新生成 OSS 公网签名 URL，完整保留 `?` 后的签名参数。用新链接替换请求中的旧链接，在未登录的浏览器窗口中确认能下载文件后再提交。若请求需要排队，请让签名有效期覆盖排队和文件下载所需的时间。

<a id="多模态请求的-content-数组包含无效的键"></a>

<a id="2e18d98a0djz7"></a>

<a id="the-item-of-content-should-be-a-message-of-a-certain-modal"></a>

#### 多模态请求的 `content` 数组包含无效的键

InvalidParameterThe item of content should be a message of a certain modal.

**解决方案：** 使用 DashScope 多模态接口时，将 `content` 写成数组，每个对象只包含一种内容。根据模型支持的输入类型，使用 `image`、`video`、`audio` 或 `text`。例如，图文输入可写为 `[{"image": "https://example.com/photo.jpg"}, {"text": "请描述这张图片"}]`。请将示例地址替换为实际图片 URL，避免混用 OpenAI 兼容接口的 `image_url` 写法。

<a id="传入的视频文件无效"></a>

<a id="43da9d83ef2dz"></a>

<a id="invalid-video-file"></a>

#### 传入的视频文件无效

InvalidParameterInvalid video file.

**解决方案：** 检查请求中的视频能否完整播放。若使用公网 URL，请先下载该地址返回的文件。若播放中断，请重新导出并上传完整文件。若播放正常，请按所用模型支持的格式重新核对。例如，使用千问视觉模型理解视频时，可在[输入文件限制](../model-experience/text-generation-model/vision.md#8211ccbe85avh)的“视频限制”中核对格式、大小和时长。

<a id="传入千问vl模型或者qwen-omni-模型的视频时长超过限制"></a>

<a id="4789f1ff21nlu"></a>

<a id="the-video-modality-input-does-not-meet-the-requirements-because-the-video-file-is-too-long"></a>

#### 传入千问VL模型或者Qwen-Omni 模型的视频时长超过限制

InvalidParameterThe video modality input does not meet the requirements because: The video file is too long.

**解决方案：** 先查看实际传入的视频时长。若超出模型上限，请截取需要分析的片段，或将视频分段后分别提交。

-   **使用千问视觉理解模型时**，在[输入文件限制](../model-experience/text-generation-model/vision.md#8211ccbe85avh)中查看“视频限制”。例如，qwen3-vl-plus 系列支持 2 秒至 1 小时，其他 Qwen3-VL 开源系列支持 2 秒至 20 分钟，Qwen2.5-VL 开源系列支持 2 秒至 10 分钟。
-   **使用 Qwen-Omni 系列时**，请按具体型号核对[视频时长限制](../model-experience/omni-modal/qwen-omni.md#omni-video-input)。旧版 Qwen-Omni-Turbo 的范围为 2 秒至 40 秒，该型号已[下线](../../product-updates/release-notes/model-depreciation.md#cc9001)。

<a id="缺少入参"></a>

<a id="936d0ca16e2wm"></a>

<a id="field-required-xxx"></a>

#### 缺少入参

InvalidParameterField required: xxx

**解决方案：** 请根据错误提示`xxx`补充对应的参数。

<a id="缺少入参-或入参格式错误"></a>

<a id="cb2ec4543be2h"></a>

<a id="the-request-is-missing-required-parameters-or-in-a-wrong-format-please-check-the-parameters-that-you-send"></a>

#### 缺少入参，或入参格式错误

InvalidParameterThe request is missing required parameters or in a wrong format, please check the parameters that you send.

**解决方案：** 请检查请求参数是否完整且格式正确。

<a id="参数错误-缺少参数或者参数格式问题等"></a>

<a id="3443400d5aoxp"></a>

<a id="missing-training-files"></a>

#### 参数错误，缺少参数或者参数格式问题等

InvalidParameterMissing training files.

<a id="style不在枚举范围内"></a>

<a id="a92e9d7b84avs"></a>

<a id="the-style-is-invalid"></a>

#### style不在枚举范围内

InvalidParameterThe style is invalid.

**解决方案：** 请检查`style`参数的取值是否正确。

<a id="style-level不在枚举范围内"></a>

<a id="39a57aedebi9f"></a>

<a id="the-style-level-is-invalid"></a>

#### style\_level不在枚举范围内

InvalidParameterThe style\_level is invalid.

**解决方案：** 详情参见[EMO 视频生成](https://help.aliyun.com/zh/model-studio/emo-api)。

<a id="video-ratio-入参只能为-9-16-或-3-4"></a>

<a id="d147c86a163yl"></a>

<a id="parameters-video-ratio-must-be-9-16-or-3-4"></a>

#### video\_ratio 入参只能为 9:16 或 3:4

InvalidParameterparameters.video\_ratio must be 9:16 or 3:4.

**解决方案：** 请修改`video_ratio`参数为 "9:16" 或 "3:4"。

<a id="输入参数超出范围"></a>

<a id="f78e96731aa4l"></a>

<a id="the-xxx-parm-is-invalid"></a>

#### 输入参数超出范围

InvalidParameterthe xxx parm is invalid!

**解决方案：** 详情参见[视频风格重绘](../../model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)。

<a id="输入json错误"></a>

<a id="f74242572fvns"></a>

<a id="input-json-error"></a>

#### 输入JSON错误

InvalidParameterinput json error.

**解决方案：** 请检查请求的JSON格式是否正确。

<a id="读取图像失败"></a>

<a id="3aa64fea0bu40"></a>

<a id="read-image-error"></a>

#### 读取图像失败

InvalidParameterread image error.

**解决方案：** 先打开原图，确认文件完整、格式受当前模型支持。若使用公网 URL，再下载该地址返回的文件并打开。原图正常但下载结果打不开时，先[检查下载链接](#download_error)。原图也打不开时，请换用完整的原图。

<a id="输入参数值超出范围"></a>

<a id="d2c213820br34"></a>

<a id="the-parameters-must-conform-to-the-specification-xxx"></a>

#### 输入参数值超出范围

InvalidParameterthe parameters must conform to the specification: xxx.

**解决方案：** 请根据错误提示`xxx`检查并修正参数值。

<a id="coarse-image分辨率和person-image不一致"></a>

<a id="7e3ee4babdgjw"></a>

<a id="the-size-of-person-image-and-coarse-image-are-not-the-same"></a>

#### coarse\_image分辨率和person\_image不一致

InvalidParameterThe size of person image and coarse\_image are not the same.

**解决方案：** 请确保`coarse_image`和`person_image`的分辨率一致。

<a id="缺少必要的接口调用参数或参数越界"></a>

<a id="4801e93aceyx4"></a>

<a id="the-request-is-missing-required-parameters-or-the-parameters-are-out-of-the-specified-range-please-check-the-parameters-that-you-send"></a>

#### 缺少必要的接口调用参数或参数越界

InvalidParameterThe request is missing required parameters or the parameters are out of the specified range, please check the parameters that you send.

**解决方案：** 请检查并修正请求参数。

<a id="图片格式错误"></a>

<a id="02fbd65b8914g"></a>

<a id="image-format-error"></a>

#### 图片格式错误

InvalidParameterimage format error

**解决方案：** 检查图片字段的实际值。传入网址时，使用能直接下载图片的 URL。传入 Base64 字符串时，按接口要求填写前缀。例如，[千问图像编辑](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)的 JPEG 图片以 `data:image/jpeg;base64,` 开头，逗号后紧接图片的完整编码。

<a id="请求参数中需要有messages字段"></a>

<a id="c44c41e120xr0"></a>

<a id="no-messages-found-in-input"></a>

#### 请求参数中需要有messages字段

InvalidParameterNo messages found in input

**解决方案：** 调用[千问图像编辑 HTTP 接口](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md#45d1fa2260zn6)时，在请求体的 `input` 对象中添加 `messages` 数组。如果已传入 `messages`，请检查它是否误放在了与 `model` 同级的位置。数组中放一条包含原图和编辑要求的用户消息。

<a id="输入图片格式错误或文件损坏"></a>

<a id="942bf3bd8bsz2"></a>

<a id="invalid-image-format-or-corrupted-file"></a>

#### 输入图片格式错误或文件损坏

InvalidParameterInvalid image format or corrupted file

**解决方案：** 先在本地打开原图。若图片损坏或格式不受支持，请从源文件重新导出为当前模型支持的格式。若使用公网 URL，请确认下载到的是完整图片。若下载到的是网页或登录页，请改用图片直链。

<a id="图片不能下载"></a>

<a id="1356a14c63oq9"></a>

<a id="download-image-failed"></a>

#### 图片不能下载

InvalidParameterdownload image failed

**解决方案：** 若使用百炼生成的 `oss://` 临时 URL，请[检查临时文件的有效期和调用配置](#d3dc2298f58xl)。若使用公网 URL，请在未登录的浏览器窗口中打开链接。链接已过期或需要登录时，请换用有效的签名 URL。若能直接下载图片，请继续[排查下载超时和源站拦截](#download_error)。

<a id="messages数组长度仅支持-1"></a>

<a id="913b3852abn4n"></a>

<a id="messages-length-only-support-1"></a>

#### messages数组长度仅支持 1

InvalidParametermessages length only support 1

**解决方案：** 调用[千问图像编辑 HTTP 接口](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md#45d1fa2260zn6)时，在 `input.messages` 中只传一条 `user` 消息，将原图和本次编辑要求放入这条消息的 `content` 数组。若客户端自动附带了历史消息，请在发送本次请求时排除这些消息。

<a id="content数组长度仅支持为2"></a>

<a id="23cf5fcc0dc3m"></a>

<a id="content-length-only-support-2"></a>

#### content数组长度仅支持为2

InvalidParametercontent length only support 2

**解决方案：** 收到此报错时，将 `content` 调整为只包含两个对象的数组，一个对象用 `image` 指定原图，另一个用 `text` 指定编辑要求。若要同时编辑多张图，请先核对[所用模型支持的图片数量](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md#45d1fa2260zn6)。

<a id="请求参数缺少image或text字段"></a>

<a id="20bab1af67gld"></a>

<a id="lack-of-image-or-text"></a>

#### 请求参数缺少image或text字段

InvalidParameterlack of image or text

**解决方案：** 调用[千问图像编辑 HTTP 接口](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md#45d1fa2260zn6)时，在 `input.messages[0].content` 中同时提供原图和编辑要求。例如，单图编辑可传入 `[{"image": "https://example.com/photo.jpg"}, {"text": "把背景改为白色"}]`。请将示例地址替换为可直接下载原图的 URL。

<a id="请求参数不合法-参数n-生成图片数量-只能设置为1"></a>

<a id="802dc15665v51"></a>

<a id="num-images-per-prompt-must-be-1"></a>

#### 请求参数不合法，参数`n`（生成图片数量）只能设置为1

InvalidParameternum\_images\_per\_prompt must be 1.

**解决方案：** 将本次请求的出图数量设为 `1`。例如，使用[千问图像编辑 HTTP 接口](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)时，在 `parameters` 中设置 `"n": 1`。如需多张图，请先核对所用模型支持的出图数量。

<a id="音频-图片格式不符合要求"></a>

<a id="a5b8a6b1beq55"></a>

<a id="input-files-format-not-supported"></a>

#### 音频、图片格式不符合要求

InvalidParameterInput files format not supported.

**解决方案：** 音频支持格式mp3, wav, aac，图片支持格式jpg, jpeg, png, bmp, webp。详情参见[LivePortrait 视频生成](https://help.aliyun.com/zh/model-studio/liveportrait-api)。

<a id="输入文件下载失败"></a>

<a id="27d828761enyc"></a>

<a id="failed-to-download-input-files"></a>

#### 输入文件下载失败

InvalidParameterFailed to download input files.

**解决方案：** 请检查文件URL是否可访问，网络是否通畅。

<a id="输入图像下载失败"></a>

<a id="d3dc2298f58xl"></a>

<a id="oss-download-error"></a>

#### 输入图像下载失败

InvalidParameteross download error.

**解决方案：**

-   **使用 OSS 公网 URL 时**，核对 Bucket 名称和文件路径。若图片为私有文件，请重新生成[签名 URL](#3ba5afbd70phx)。在未登录的浏览器窗口中确认能直接打开图片后，再替换请求中的原链接。
-   **使用百炼生成的 `oss://` 临时 URL 时**，确认上传文件和调用模型时指定的模型相同，使用的 API Key 同属一个阿里云主账号。若上传已超过 48 小时，请重新上传并替换临时 URL。[通过 HTTP 调用](../../model-api-reference/more-about-models/get-temporary-file-url.md#d6a1cb0f01h5k)时，还需添加请求头 `X-DashScope-OssResourceResolve: enable`。

<a id="图像内容不合规"></a>

<a id="2df01b4b59aj3"></a>

<a id="the-image-content-does-not-comply-with-green-network-verification"></a>

#### 图像内容不合规

InvalidParameterThe image content does not comply with green network verification.

**解决方案：** 请更换符合内容安全规范的图像。

<a id="读取视频失败"></a>

<a id="5ee56eeaa09re"></a>

<a id="read-video-error"></a>

#### 读取视频失败

InvalidParameterread video error.

**解决方案：** 请检查视频文件是否损坏或格式不受支持。

<a id="输入图像的尺寸过小或者过大"></a>

<a id="53168a7affchp"></a>

<a id="the-size-of-input-image-is-too-small-or-too-large"></a>

#### 输入图像的尺寸过小或者过大

InvalidParameterthe size of input image is too small or too large.

**解决方案：** 在图片属性中查看宽和高（单位为像素），对照当前模型 API 参考中的**输入图片**要求。例如，`480×1280` 的图片长边为 1280 像素，短边为 480 像素，总像素数为 614400。

-   [图像擦除补全](../../model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md#66a778d4fbfub)要求原图和掩码图尺寸一致，宽、高均为 512 至 4096 像素。上例中图片宽度不足 512 像素，请换用分辨率更高的原图。调整原图尺寸后，请同步调整掩码图。
-   [万相 2.7 图像编辑](../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-h5-body)要求输入图片的宽、高均为 240 至 8000 像素，宽高比在 1:8 到 8:1 之间。若长边过长，可等比缩小后再检查短边。若宽高比超限，请裁剪或补边。

<a id="服装类型或画幅参数可能无效"></a>

<a id="b985256a56crq"></a>

<a id="the-request-parameter-is-invalid-please-check-the-request-parameter"></a>

#### 服装类型或画幅参数可能无效

InvalidParameterThe request parameter is invalid, please check the request parameter.

**解决方案：** 根据请求中的 `model` 找到对应接口的请求示例，逐项核对参数所在层级、类型和可选值。若刚更换模型，请检查是否沿用了旧模型的参数。

以下两个模型均已[下线](../../product-updates/release-notes/model-depreciation.md#cc9001)。排查旧代码时，请区分服饰类型和画幅。

-   **AI 试衣图片分割**使用 aitryon-parsing-v1，`parameters.clothes_type` 指定要分割的服饰类型，例如 `["upper"]` 表示上装。
-   **悦动人像检测**使用 emo-detect-v1，`parameters.ratio` 指定检测画幅，头像用 `"1:1"`，半身像用 `"3:4"`。

<a id="参数类型或值不符合要求"></a>

<a id="424c936759loo"></a>

<a id="the-type-or-value-of-parameter-is-out-of-definition"></a>

#### 参数类型或值不符合要求

InvalidParameterThe type or value of {parameter} is out of definition.

**解决方案：** 详情参见[LivePortrait 视频生成](https://help.aliyun.com/zh/model-studio/liveportrait-api)。

<a id="语音服务超过-23-秒未收到数据"></a>

<a id="7b9f15725drh2"></a>

<a id="request-timeout-after-23-seconds"></a>

#### 语音服务超过 23 秒未收到数据

InvalidParameterrequest timeout after 23 seconds.

**原因：** 超过23秒未向服务发送数据。该报错信息在使用[实时语音合成（Sambert）](../../_short/sambert-speech-synthesis-32c5c56b36543707.md)、[语音识别（Paraformer）](../../_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)和[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)时产生。

**解决方案：** 请检查为什么长时间未向服务器发送数据。如果长时间（超过23秒）不向服务端发送消息，请及时结束任务。

<a id="实时语音合成可能未收到待合成文本"></a>

<a id="dc047c34e6lzk"></a>

<a id="please-ensure-input-text-is-valid"></a>

#### 实时语音合成可能未收到待合成文本

InvalidParameterPlease ensure input text is valid.

**原因：** 若您使用[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)，此错误通常是由于未发送待合成文本引起的。可能原因包括：参数遗漏（未为 `text` 参数赋值）或代码异常（导致对 `text` 参数的赋值失败）。

**解决方案：** 请排查代码，确保 `text` 参数被正确赋值并发送。

<a id="websocket-事件缺少必填参数或调用顺序有误"></a>

<a id="2672a27f04522"></a>

<a id="missing-required-parameter-xxx-please-follow-the-protocol"></a>

#### WebSocket 事件缺少必填参数或调用顺序有误

InvalidParameterMissing required parameter 'xxx'! Please follow the protocol!

**错误示例：**

-   Missing required parameter 'payload.model'! Please follow the protocol!
-   Missing required parameter 'payload.task\_group'! Please follow the protocol!

**原因：**

1.  WebSocket 事件 JSON 格式有误（通用原因）。
    
    使用 WebSocket 协议调用模型时，发送的 JSON 格式不正确，常见问题包括：
    
    -   JSON 结构层级错误，参数没有放在正确的嵌套层级下。
    -   参数名拼写错误，例如 `task_group` 写成 `taskgroup`。
    -   参数值为空或未正确赋值。
2.  stop 后未重新调用 call 方法（特定场景）。
    
    仅适用于以下场景：使用 Fun-ASR 或 Paraformer 实时语音识别的DashScope Java SDK。
    
    调用 `stop()` 方法结束本次识别后，没有重新调用 `call()` 方法就继续发送数据，导致会话状态异常，触发该报错。
    
    **SDK 用户与 WebSocket 用户的区别：**"Missing required parameter"是服务端返回的协议层错误，仅在直接使用 WebSocket 协议时出现。如果使用 DashScope Java SDK 的 Recognition 类，SDK 会在客户端拦截此类操作，抛出"状态无效：预期的识别状态应为已启动，但当前为空闲状态"（Invalid state）异常，而非返回"Missing required parameter"错误。
    

**解决方案：**

1.  针对原因1，检查 JSON 格式与参数。
2.  针对原因2，确保每次调用 `stop()` 之后，下一轮识别前必须重新调用 `call()` 方法。如果使用 DashScope Java SDK，请留意客户端抛出的"状态无效"（Invalid state）异常；如果直接使用 WebSocket 协议，则会收到"Missing required parameter"错误。

<a id="实时语音合成的音色无效或与模型不匹配"></a>

<a id="4f506a938a4qe"></a>

<a id="tts-engine-return-error-code-418"></a>

#### 实时语音合成的音色无效或与模型不匹配

InvalidParameter\[tts:\]Engine return error code: 418

**原因：** 使用[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)，请求参数 `voice`（音色）不正确，或 `model`（模型）与 `voice`（音色）版本不匹配。

**解决方案：**

1.  **检查** `voice` **参数赋值**：
    
    -   如果使用的是默认音色，请对照[Python SDK](../../_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md)中的“voice参数”进行确认。
    -   如果使用的是声音复刻音色，请通过[CosyVoice声音复刻/设计API](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)接口确认音色状态为“OK”，并确保音色归属账号与调用账号一致。
2.  **检查版本匹配**：v2模型只能使用v2的音色，v1模型只能使用v1的音色，两者不可混用。
    

<a id="实时语音合成可能未指定音色"></a>

<a id="a4600d0262hc3"></a>

<a id="request-voice-is-invalid"></a>

#### 实时语音合成可能未指定音色

InvalidParameterRequest voice is invalid!

**原因：** 若您使用[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)，此错误通常是因为未设置音色。

**解决方案：** 请检查是否对`voice`参数赋值。若您使用[WebSocket API参考](../../_short/cosyvoice-websocket-api-5929268331632771.md)，请参照API文档按照正确JSON格式配置参数。

<a id="多图参考的两个参数数组长度不一致"></a>

<a id="237cb9c9eecp3"></a>

<a id="ref-images-url-and-obj-or-bg-must-be-the-same-length"></a>

#### 多图参考的两个参数数组长度不一致

InvalidParameterref\_images\_url and obj\_or\_bg must be the same length.

**原因：** 使用[万相-视频编辑（2.1）](../../model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)的多图参考功能时，`ref_images_url`和`obj_or_bg`的数组长度不一致。

**解决方案：** 请确保`ref_images_url`和`obj_or_bg`的数组长度一致。

<a id="输入参数不满足入参要求"></a>

<a id="1a67cab97bzx3"></a>

<a id="check-input-data-style"></a>

#### 输入参数不满足入参要求

InvalidParametercheck input data style.

**解决方案：** 请检查并修正输入参数。

<a id="传入了错误格式的-content-字段"></a>

<a id="6aea77ceaelrp"></a>

<a id="an-error-during-model-pre-process"></a>

#### 传入了错误格式的 content 字段

InvalidParameterAn error during model pre-process.

**解决方案：**

-   **通过代码调用要求字符串输入的纯文本模型时**，检查每条消息的 `content`，包括历史消息。将 `[{"type": "text", "text": "你是谁？"}]` 改为 `"你是谁？"`，保留外层的 `messages` 数组。参见[修改前后对照](#3117787756d0w)。
-   若使用 [Cline](../../token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) ，请在设置界面单击`MODEL CONFIGURATION`，并勾选 **Enable R1 messages format**。

<a id="输入图像尺寸或输出图像文件大小超限"></a>

<a id="80fd826206ngp"></a>

<a id="the-image-size-is-not-supported-for-the-data-inspection"></a>

#### 输入图像尺寸或输出图像文件大小超限

InvalidParameterThe image size is not supported for the data inspection.

**解决方案：** 按本次调用检查图片的像素尺寸或文件大小。

-   **使用千问视觉模型识别图片时**，建议选用宽、高均大于 10 像素的图片。按[图像尺寸要求](#8f428a371bom3)检查原图和缩放后的图片，确保长边不超过短边的 200 倍。
-   **生成的图片超过 10 MB 时**，在当前模型支持的范围内调低输出分辨率。例如，调用[千问图像编辑 HTTP 接口](../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md#45d1fa2260zn6)的 qwen-image-2.0 系列模型时，可将 `parameters.size` 从 `"2048*2048"` 调小为 `"1024*1024"`，重新生成后检查文件大小。

<a id="图像-url-返回的-content-type-不正确"></a>

<a id="065e89dd58uf2"></a>

<a id="wrong-content-type-of-multimodal-url"></a>

#### 图像 URL 返回的 `Content-Type` 不正确

InvalidParameterWrong Content-Type of multimodal url

**解决方案：** 检查图片 URL 返回的 `Content-Type` 是否与文件实际格式一致。例如，JPEG 图片应返回 `image/jpeg`，PNG 图片应返回 `image/png`。若返回 `text/html`，请检查是否下载到了登录页或错误页。若能下载图片但类型错误，请修改源站或 OSS 文件的 `Content-Type`，再次访问确认响应头已更新。图片格式还需符合[当前模型的输入要求](../model-experience/text-generation-model/vision.md#8211ccbe85avh)。

<a id="accordion-查看-content-type-字段"></a>

查看 Content-Type 字段

1.  在 Chrome 浏览器中打开开发者工具，单击**网络**（Network）。
2.  在浏览器地址栏中输入图片 URL，按回车键。
3.  在请求列表中单击图片请求，选择**标头**（Headers），在**响应标头**（Response Headers）中查找 `Content-Type`。

<a id="缺少入参image-url"></a>

<a id="068dee94174u6"></a>

<a id="field-required-image-url"></a>

#### 缺少入参`image_url`

InvalidParameterField required: image\_url

**解决方案：** 请参考[Emoji 视频生成](https://help.aliyun.com/zh/model-studio/emoji-api)，传入`image_url`参数。

<a id="缺少入参driven-id"></a>

<a id="e204d0079324i"></a>

<a id="field-required-driven-id"></a>

#### 缺少入参`driven_id`

InvalidParameterField required: driven\_id

**解决方案：** 请参考[Emoji 视频生成](https://help.aliyun.com/zh/model-studio/emoji-api)，传入`driven_id`参数。

<a id="输入ext-bbox参数无效"></a>

<a id="6b8ba11ceeyae"></a>

<a id="invalid-ext-bbox"></a>

#### 输入`ext_bbox`参数无效

InvalidParameterInvalid ext\_bbox

**解决方案：** 请参考[Emoji 视频生成](https://help.aliyun.com/zh/model-studio/emoji-api)，传入正确的`ext_bbox`。

<a id="输入driven-id不存在"></a>

<a id="ed5667fb76b8l"></a>

<a id="driven-not-exist-driven-id"></a>

#### 输入`driven_id`不存在

InvalidParameterDriven not exist: driven\_id

**解决方案：** 请参考[Emoji 视频生成](https://help.aliyun.com/zh/model-studio/emoji-api)，传入正确的`driven_id`。

<a id="启用-ssml-后多次发送了-continue-task-指令"></a>

<a id="fc77e3fcbfax3"></a>

<a id="text-request-limit-violated-expected-1"></a>

#### 启用 SSML 后多次发送了 `continue-task` 指令

InvalidParameterText request limit violated, expected 1.

**原因：**在调用CosyVoice语音合成的[WebSocket API参考](../../_short/cosyvoice-websocket-api-5929268331632771.md)时，将`enable_ssml`设为`true`后多次发送continue-task指令。

**解决方案：** `enable_ssml`设为`true`后，只允许发送一次continue-task指令。

<a id="cosyvoice-模型或音色不支持-ssml-或未正确启用-ssml"></a>

<a id="01c99b4504lv5"></a>

<a id="ssml-text-is-not-supported-at-the-moment"></a>

#### CosyVoice 模型或音色不支持 SSML，或未正确启用 SSML

InvalidParameterSSML text is not supported at the moment!

**原因：**使用CosyVoice语音合成功能时，当前模型或音色不支持 SSML，或未正确启用 SSML 功能。

**解决方案：**请根据[限制与约束](https://help.aliyun.com/zh/model-studio/introduction-to-cosyvoice-ssml-markup-language)进行排查

<a id="cosyvoice-语音合成的-instruction-参数无效"></a>

<a id="17aa73b94884d"></a>

<a id="tts-engine-return-error-code-428"></a>

#### CosyVoice 语音合成的 `instruction` 参数无效

InvalidParameter\[tts:\]Engine return error code: 428

**原因：**CosyVoice语音合成`instruction` 参数使用有误，具体可能包括以下情况

-   **长度超限**：`instruction` 不可超过 100 字符（汉字按 2 个字符计算，其余字符按 1 个字符计算）
    
-   **格式有误**或**语言有误**：仅以下 CosyVoice 模型支持 `instruction`，且规则各不相同：
    
    -   cosyvoice-v3.5-flash、cosyvoice-v3.5-plus：可自由输入任意指令（如情感、语速等）
        
    -   cosyvoice-v3-flash：
        
        -   须按固定格式编写
        -   仅支持中文 `instruction`
        -   不同音色支持的 `instruction` 不同，详情请参见[CosyVoice音色列表](../model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)

**解决方案：**

-   检查 `instruction` 字符长度是否超过 100
-   确认所用模型是否支持 `instruction` 参数
-   使用 cosyvoice-v3-flash 时，确保 `instruction` 为中文且符合对应音色的固定格式

<a id="使用fun-music模型时-请求中未提供lyrics或prompt参数"></a>

<a id="a3b7e2c4f1m8k"></a>

<a id="at-least-one-of-lyrics-or-prompt-must-be-provided"></a>

#### 使用Fun-Music模型时，请求中未提供`lyrics`或`prompt`参数

InvalidParameterAt least one of 'lyrics' or 'prompt' must be provided.

**解决方案：** 请在请求中至少提供`lyrics`或`prompt`参数之一。

<a id="使用fun-music模型时-歌词内容检测未通过-可能包含侵权内容"></a>

<a id="b0c4d1e5f2t5r"></a>

<a id="lyrics-content-is-illegal-and-cannot-be-used-for-music-generation"></a>

#### 使用Fun-Music模型时，歌词内容检测未通过，可能包含侵权内容

InvalidParameterLyrics content is illegal and cannot be used for music generation.

**解决方案：** 请修改歌词内容，确保不包含侵权或违规内容后重试。

<a id="使用-openai-兼容协议时-seed-参数设置未在-0-2³¹-1-的范围内"></a>

<a id="ac2f420bc14i2"></a>

<a id="1-is-lesser-than-the-minimum-of-0-seed-seed-must-be-integer"></a>

<a id="c79a10f70ad2j"></a>

<a id="400-invalid-request-error-invalid-value"></a>

<a id="invalid-request-error-invalid-value"></a>

#### 使用 OpenAI 兼容协议时，`seed` 参数设置未在 \[0, 2³¹-1\]的范围内

invalid\_request\_error-invalid\_value\-1 is lesser than the minimum of 0 - 'seed'/'seed' must be Integer

**解决方案：** 使用 OpenAI 兼容接口时，将 `seed` 设为 0 至 2147483647 之间的整数，包含两个端点。例如，将 `"seed": -1` 改为 `"seed": 42`。检查序列化后的值，确保数字没有加引号。

<a id="请求时没有提供-model-参数"></a>

<a id="3a92c18ee560a"></a>

<a id="you-must-provide-a-model-parameter"></a>

<a id="43282c028ar0z"></a>

<a id="400-invalid-request-error"></a>

<a id="invalid-request-error"></a>

#### 请求时没有提供 `model` 参数

invalid\_request\_erroryou must provide a model parameter.

**解决方案：** 在请求体中添加 `model` 字段。请在[选择模型](models.md)页面找到目标模型，进入详情页核对适用地域和模型 ID。若已设置 `model`，请检查变量是否为空，以及实际发送的 JSON 中是否包含该字段。

<a id="当前使用的模型不支持设定参数-enable-thinking"></a>

<a id="50ea597fd7awl"></a>

<a id="the-model-xxx-does-not-support-enable-thinking"></a>

<a id="8185ed2587vjd"></a>

<a id="400-invalidparameter-notsupportenablethinking"></a>

<a id="invalidparameter-notsupportenablethinking"></a>

#### 当前使用的模型不支持设定参数 `enable_thinking`

InvalidParameter.NotSupportEnableThinkingThe model xxx does not support enable\_thinking.

**解决方案：** 请求时去掉`enable_thinking`参数，或使用支持思考模式的模型。

<a id="qwen-tts-合成模型与复刻音色使用的模型不一致"></a>

<a id="29219324c410f"></a>

<a id="the-requested-voice-xxx-is-not-supported"></a>

<a id="a49d5136b1e1c"></a>

<a id="400-invalid-value"></a>

<a id="invalid-value"></a>

#### Qwen-TTS 合成模型与复刻音色使用的模型不一致

invalid\_valueThe requested voice 'xxx' is not supported.

**原因：** 在进行Qwen-TTS实时语音合成时，选用的音色是通过Qwen-TTS声音复刻功能生成的，但二者使用的模型不同。

**解决方案：** 请检查声音复刻时的请求参数`target_model`和语音合成时的请求参数`model`是否一致。

<a id="api-key-所属的阿里云账号存在欠费-导致访问被拒绝"></a>

<a id="overdue_payment"></a>

<a id="access-denied-please-make-sure-your-account-is-in-good-standing"></a>

<a id="083013fdf2buo"></a>

<a id="400-arrearage"></a>

<a id="arrearage"></a>

#### API Key 所属的阿里云账号存在欠费，导致访问被拒绝

ArrearageAccess denied, please make sure your account is in good standing.

**解决方案：**前往[费用与成本](https://usercenter2.aliyun.com/home)查看是否欠费：

-   未欠费：请确认该 API Key 是否属于当前账号。如果账号不存在欠费的情况，可能账户出现异常，详情请联系客服进一步排查。
-   欠费：请及时充值。充值后，系统余额可能存在延迟，请稍等后重试。

> **说明**
>
> Q：购买了资源包，且只调用了资源包内的模型，为什么会欠费？
>
> A：请核对资源包的可抵扣范围。以qwen-plus/qwen-plus-latest系列资源包为例：
>
> 资源包仅可抵扣qwen-plus、qwen-plus-latest模型input tokens和output tokens费用，且仅支持抵扣单次请求输入在0<Token≤128K阶梯范围内产生的实时推理费用（非思考模式）
>
> 不支持抵扣的费用包括：
>
> -   单次请求输入在Token>128K阶梯范围产生的费用。
> -   Batch调用、上下文缓存、模型调优、模型部署产生的费用。

<a id="账号欠费或余额不足-第三方客户端提示计费错误"></a>

<a id="openclaw-billing-error"></a>

<a id="api-provider-returned-a-billing-error-your-api-key-has-run-out-of-credits-or-has-an-insufficient-balance-check-your-providers-billing-dashboard-and-top-up-or-switch-to-a-different-api-key"></a>

#### 账号欠费或余额不足，第三方客户端提示计费错误

ArrearageAPI provider returned a billing error — your API key has run out of credits or has an insufficient balance. Check your provider's billing dashboard and top up or switch to a different API key.

**原因：** 通过 OpenClaw 等第三方客户端调用百炼时，若底层账号欠费或余额不足，客户端会将服务端返回的计费类错误聚合为此英文提示。其底层对应的百炼服务端错误码为 Arrearage（即上文 **Access denied, please make sure your account is in good standing.**），并非客户端本身的计费问题。

**解决方案：** 前往[费用与成本](https://usercenter2.aliyun.com/home)查看账号是否欠费：欠费请及时充值（充值后系统余额可能存在延迟，请稍候后重试）；未欠费请确认调用所用的 API Key 是否属于当前账号。

<a id="账号余额不足导致服务暂停"></a>

<a id="isv-out-of-service-2"></a>

<a id="isv-out-of-service"></a>

#### 账号余额不足导致服务暂停

Arrearageisv.OUT\_OF\_SERVICE

**原因：** 阿里云账户余额不足，导致服务被暂停。其底层原因与本节的 Arrearage（`Access denied, please make sure your account is in good standing.`）一致，均为账户欠费。

**解决方案：** 前往[费用与成本](https://usercenter2.aliyun.com/home)为阿里云账户充值，余额充足后服务自动恢复。

<a id="阿里云账号被限制下单"></a>

<a id="contain-forbidden-create-order-label-2"></a>

<a id="contain-forbidden-create-order-label"></a>

<a id="forbidden-label-h2"></a>

<a id="400-contain-forbidden-label-error"></a>

<a id="contain-forbidden-label-error"></a>

#### 阿里云账号被限制下单

Contain.Forbidden.Label.Errorcontain forbidden create order label

**原因：** 阿里云账号存在禁止下单的标签，本次下单请求被拦截，无法下单。

**解决方案：** 通过[错误码诊断](https://api.aliyun.com/troubleshoot?q=Contain.Forbidden.Label.Error)查看该错误码的诊断结果；并联系客服确认该标签的添加原因并申请解除，解除后重新下单。

<a id="输入或者输出包含疑似敏感内容被绿网拦截"></a>

<a id="inappropriate_content"></a>

<a id="inappropriate-content"></a>

<a id="input-or-output-data-may-contain-inappropriate-content-input-data-may-contain-inappropriate-content-output-data-may-contain-inappropriate-content"></a>

<a id="f836121381tv2"></a>

<a id="400-datainspectionfailed-data-inspection-failed"></a>

<a id="datainspectionfailed-data-inspection-failed"></a>

#### 输入或者输出包含疑似敏感内容被绿网拦截

DataInspectionFailed/data\_inspection\_failedInput or output data may contain inappropriate content. / Input data may contain inappropriate content. / Output data may contain inappropriate content.

**解决方案：** 根据错误消息确定排查范围。

-   `Input data` 表示输入被拦截。检查实际发送的提示词、历史消息和附件，修改或替换不合规的内容。
-   `Output data` 表示输出被拦截。检查提示词中对生成内容的要求，调整后再提交。
-   若提示 `Input or output data`，先检查输入内容，再检查生成要求。

如需申请内容加白，请联系客户经理。

<a id="输入数据-如提示词或图像-可能包含敏感内容"></a>

<a id="63fcebbe0960k"></a>

<a id="input-xxx-data-may-contain-inappropriate-content"></a>

#### 输入数据（如提示词或图像）可能包含敏感内容

DataInspectionFailed/data\_inspection\_failedInput xxx data may contain inappropriate content.

**解决方案：** 查看报错中 `Input` 后标明的内容类型。若为文本，请检查提示词和随请求发送的历史消息。若为图片，请打开请求中实际传入的图片。修改或替换不合规的内容后重试。

<a id="输入图片未通过推理前的内容安全检测"></a>

<a id="qwen_img_prefilter_h3"></a>

<a id="qwen-rejected-the-input-image-before-model-inference-no-actual-ad-porn-ocr-result-was-produced"></a>

#### 输入图片未通过推理前的内容安全检测

DataInspectionFailed/data\_inspection\_failedQwen rejected the input image before model inference; no actual ad/porn/OCR result was produced.

**原因：** 输入图片在进入模型推理前，被内容安全前置检测（绿网）判定为疑似包含敏感或违规内容而拦截。模型未对该图片进行推理，因此不会返回任何识别、OCR 或分析结果。此为对多模态输入图片的安全合规前置校验，与上文输入内容被绿网拦截属同一内容安全机制。

**解决方案：** 请更换或修改输入图片后重试；若确认图片内容合规仍被持续拦截，可提交工单进一步核实。

<a id="paraformer-无法下载待识别的录音文件"></a>

<a id="9e997f8c55374"></a>

<a id="the-audio-file-cannot-be-downloaded"></a>

<a id="c04b23ec0bugz"></a>

<a id="400-invalidfile-downloadfailed"></a>

<a id="invalidfile-downloadfailed"></a>

#### Paraformer 无法下载待识别的录音文件

InvalidFile.DownloadFailedThe audio file cannot be downloaded.

**原因：** 使用[语音识别（Paraformer）](../../_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)录音文件识别，待识别文件下载失败。

**解决方案：** 请检查待识别音频文件URL是否可通过公网访问。

<a id="音频长度不符合要求"></a>

<a id="76b72eb9880df"></a>

<a id="audio-length-must-be-between-1s-and-300s"></a>

<a id="208735a309uny"></a>

<a id="400-invalidfile-audiolengtherror"></a>

<a id="invalidfile-audiolengtherror"></a>

#### 音频长度不符合要求

InvalidFile.AudioLengthErrorAudio length must be between 1s and 300s.

**解决方案：** 请确保音频时长在\[1, 300\]秒范围内

<a id="音频长度不符合要求-2"></a>

<a id="e507f88361jnq"></a>

<a id="audio-length-must-be-between-1s-and-180s"></a>

#### 音频长度不符合要求

InvalidFile.AudioLengthErrorAudio length must be between 1s and 180s.

**解决方案：** 请确保音频时长在\[1, 180\]秒范围内。

<a id="输入图片中没有人或未检测到人脸"></a>

<a id="7e27bbf8cfu8u"></a>

<a id="the-input-image-has-no-human-body-please-upload-other-image-with-single-person"></a>

<a id="8ef7e181d1yp6"></a>

<a id="400-invalidfile-nohuman"></a>

<a id="invalidfile-nohuman"></a>

#### 输入图片中没有人或未检测到人脸

InvalidFile.NoHumanThe input image has no human body. Please upload other image with single person.

**解决方案：** 选择只有一人、面部和身体轮廓清晰可见的照片。若原图中人物过小，可裁去多余背景。若人物被遮挡或身体被截断，请换一张照片再上传。

<a id="上传图片中人物占比不符合要求"></a>

<a id="87bd5233266g8"></a>

<a id="the-proportion-of-the-detected-person-in-the-picture-is-too-large-or-too-small-please-upload-other-image"></a>

<a id="1c86f01821u2j"></a>

<a id="400-invalidfile-bodyproportion"></a>

<a id="invalidfile-bodyproportion"></a>

#### 上传图片中人物占比不符合要求

InvalidFile.BodyProportionThe proportion of the detected person in the picture is too large or too small, please upload other image.

**解决方案：** 对照模型要求的取景范围，检查人物在原图中的位置。等比缩放整张照片不会改变人物占比。

-   **人物过小**时，可裁去四周多余的背景，保留模型要求显示的身体部位。
-   **人物过大**时，请换用取景更远的原图。例如，模型要求全身照时，确保画面包含头顶和双脚。

再次提交前，请确认裁剪后的图片仍满足模型的尺寸要求。

<a id="上传图片中的面部可见度或朝向不符合要求"></a>

<a id="fb4858cfbfoew"></a>

<a id="the-pose-of-the-detected-face-is-invalid-please-upload-other-image-with-whole-face-and-expected-orientation"></a>

<a id="da7af1d9bezun"></a>

<a id="400-invalidfile-facepose"></a>

<a id="invalidfile-facepose"></a>

#### 上传图片中的面部可见度或朝向不符合要求

InvalidFile.FacePoseThe pose of the detected face is invalid, please upload other image with whole face and expected orientation.

**解决方案：** 检查照片中整张脸是否可见，尤其是眼睛、鼻子和嘴部。若脸部被遮挡或超出画面，请换一张面部完整的照片。若人物明显侧头、仰头或低头，请使用面向镜头的照片。

<a id="上传图片中的面部朝向不符合要求"></a>

<a id="3102c08fc7hva"></a>

<a id="the-pose-of-the-detected-face-is-invalid-please-upload-other-image-with-the-expected-oriention"></a>

#### 上传图片中的面部朝向不符合要求

InvalidFile.FacePoseThe pose of the detected face is invalid, please upload other image with the expected oriention.

**原因：** 上传图片中人物面部姿态不符合要求（要求面部朝向无严重偏移）。

**解决方案：** 请确保图片中人脸朝向无偏斜。

<a id="上传图片中的面部朝向不符合要求-2"></a>

<a id="6fa52f885c6wt"></a>

<a id="the-pose-of-the-detected-face-is-invalid-please-upload-other-image-with-the-expected-orientation"></a>

#### 上传图片中的面部朝向不符合要求

InvalidFile.FacePoseThe pose of the detected face is invalid, please upload other image with the expected orientation.

**原因：** 上传图片中人物面部姿态不符合要求（要求面部朝向无严重偏移）。

**解决方案：** 请确保图片中人脸朝向无偏斜。

<a id="上传图像大小不符合要求"></a>

<a id="94964bec92mt0"></a>

<a id="the-image-resolution-is-invalid-please-make-sure-that-the-largest-length-of-image-is-smaller-than-7000-and-the-smallest-length-of-image-is-larger-than-400"></a>

<a id="048b4ab769qb4"></a>

<a id="400-invalidfile-resolution"></a>

<a id="invalidfile-resolution"></a>

#### 上传图像大小不符合要求

InvalidFile.ResolutionThe image resolution is invalid, please make sure that the largest length of image is smaller than 7000, and the smallest length of image is larger than 400.

**解决方案：** 在图片属性中查看像素宽度和高度。按报错提示，将短边调整到大于 400 像素、长边调整到小于 7000 像素。例如，`800×1200` 满足这两个条件。若长边过长，可等比缩小，缩小后再检查短边。

<a id="上传图像大小不符合要求-2"></a>

<a id="636ef70d9f1rm"></a>

<a id="the-image-resolution-is-invalid-please-make-sure-that-the-largest-length-of-image-is-smaller-than-4096-and-the-smallest-length-of-image-is-larger-than-224"></a>

#### 上传图像大小不符合要求

InvalidFile.ResolutionThe image resolution is invalid, please make sure that the largest length of image is smaller than 4096, and the smallest length of image is larger than 224.

**解决方案：** 检查图片的像素尺寸，短边应大于 224 像素，长边应小于 4096 像素。例如，`3000×4500` 的图片可等比缩小为 `2000×3000` 后再上传。

<a id="上传图像大小不符合要求-3"></a>

<a id="adbdd0f2c6812"></a>

<a id="the-image-resolution-is-invalid-please-make-sure-that-the-largest-length-of-image-is-smaller-than-xxx-and-the-smallest-length-of-image-is-larger-than-yyy"></a>

#### 上传图像大小不符合要求

InvalidFile.ResolutionThe image resolution is invalid, please make sure that the largest length of image is smaller than xxx, and the smallest length of image is larger than yyy.

**解决方案：** 从实际报错中读取两个像素值。长边须小于 `smaller than` 后的数值，短边须大于 `larger than` 后的数值。长边过长时可等比缩小，短边过短时请换用分辨率更高的原图。调整后再核对两条边。

<a id="上传图像大小不符合要求-4"></a>

<a id="b256644e8cyfl"></a>

<a id="the-image-resolution-is-invalid-please-make-sure-that-the-aspect-ratio-is-smaller-than-xxx-and-largest-length-of-image-is-smaller-than-yyy"></a>

#### 上传图像大小不符合要求

InvalidFile.ResolutionThe image resolution is invalid, please make sure that the aspect ratio is smaller than xxx, and largest length of image is smaller than yyy.

**解决方案：** 先检查 `aspect ratio` 后的比例上限。若图片过长或过宽，裁去多余部分或补边，使长宽比小于该上限。再检查 `largest length` 后的像素上限，若长边仍达到或超过该值，等比缩小图片后再上传。

<a id="视频分辨率不符合要求"></a>

<a id="c8f1246b25q5n"></a>

<a id="invalid-video-resolution-the-height-or-width-of-video-must-be-xxx-yyy"></a>

#### 视频分辨率不符合要求

InvalidFile.ResolutionInvalid video resolution. The height or width of video must be xxx ~ yyy.

**解决方案：** 视频边长需介于xxx-yyy之间。

<a id="视频帧率不符合要求"></a>

<a id="cbbafc57a4001"></a>

<a id="invalid-video-fps-the-video-fps-must-be-15-60"></a>

<a id="104e267043a8j"></a>

<a id="400-invalidfile-fps"></a>

<a id="invalidfile-fps"></a>

#### 视频帧率不符合要求

InvalidFile.FPSInvalid video FPS. The video FPS must be 15 ~ 60.

**解决方案：** 视频帧率需介于15-60fps之间。

<a id="上传图片过暗不符合要求"></a>

<a id="ebdb21093e7al"></a>

<a id="the-value-of-the-image-is-invalid-please-upload-other-clearer-image"></a>

<a id="6735522da8j2d"></a>

<a id="400-invalidfile-value"></a>

<a id="invalidfile-value"></a>

#### 上传图片过暗不符合要求

InvalidFile.ValueThe value of the image is invalid, please upload other clearer image.

**解决方案：** 检查原图能否看清人物的面部细节。若人物逆光、脸部处于阴影中，请从正面补光后重新拍摄，或换一张光线充足、人脸清晰的照片。

<a id="上传图片中人物背身不符合要求"></a>

<a id="2213529c64gtn"></a>

<a id="the-pose-of-the-detected-person-is-invalid-please-upload-other-image-with-the-front-view"></a>

<a id="d9dd15789e2l9"></a>

<a id="400-invalidfile-frontbody"></a>

<a id="invalidfile-frontbody"></a>

#### 上传图片中人物背身不符合要求

InvalidFile.FrontBodyThe pose of the detected person is invalid, please upload other image with the front view.

**解决方案：** 请确保图片中人物正面朝向镜头。

<a id="上传图片中人物面部姿态不符合要求-要求面部可见"></a>

<a id="262d646c5flkd"></a>

<a id="the-pose-of-the-detected-face-is-invalid-please-upload-other-image-with-whole-face"></a>

<a id="5c57e01c37qyg"></a>

<a id="400-invalidfile-fullface"></a>

<a id="invalidfile-fullface"></a>

#### 上传图片中人物面部姿态不符合要求（要求面部可见）

InvalidFile.FullFaceThe pose of the detected face is invalid, please upload other image with whole face.

**解决方案：** 请确保图片中人脸完整无遮挡。

<a id="参考图与视频人脸匹配失败"></a>

<a id="765d5ba07a38c"></a>

<a id="there-are-no-matched-face-in-the-video-with-the-provided-reference-image"></a>

<a id="397748d6e8lfa"></a>

<a id="400-invalidfile-facenotmatch"></a>

<a id="invalidfile-facenotmatch"></a>

#### 参考图与视频人脸匹配失败

InvalidFile.FaceNotMatchThere are no matched face in the video with the provided reference image.

**解决方案：** 详情参见[VideoRetalk视频生成](../../model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)。

<a id="视频首帧需要有人"></a>

<a id="e97b87da99znx"></a>

<a id="the-first-frame-of-input-video-has-no-human-body-please-choose-another-clip"></a>

<a id="6f331f83624zg"></a>

<a id="400-invalidfile-content"></a>

<a id="invalidfile-content"></a>

#### 视频首帧需要有人

InvalidFile.ContentThe first frame of input video has no human body. Please choose another clip.

**解决方案：** 请选择包含人体的视频片段。

<a id="视频首帧人物过小"></a>

<a id="37ab82df6b93t"></a>

<a id="the-human-is-too-small-in-the-first-frame-of-input-video-please-choose-another-clip"></a>

#### 视频首帧人物过小

InvalidFile.ContentThe human is too small in the first frame of input video. Please choose another clip.

**解决方案：** 请选择首帧人物占比较大的视频。

<a id="视频首帧人物不清晰"></a>

<a id="58d5a3815c80m"></a>

<a id="the-human-is-not-clear-in-the-first-frame-of-input-video-please-choose-another-clip"></a>

#### 视频首帧人物不清晰

InvalidFile.ContentThe human is not clear in the first frame of input video. Please choose another clip.

**解决方案：** 请选择首帧人物清晰的视频。

<a id="输入图片中没有人或有多人"></a>

<a id="a8391a22eeeke"></a>

<a id="the-input-image-has-no-human-body-or-multi-human-bodies-please-upload-other-image-with-single-person"></a>

#### 输入图片中没有人或有多人

InvalidFile.ContentThe input image has no human body or multi human bodies. Please upload other image with single person.

**解决方案：** 请上传单人照。

<a id="输入图片中人体不完整或者没有人体"></a>

<a id="fdb1b081b9f1o"></a>

<a id="the-input-image-has-no-human-body-or-has-unclear-human-body-please-upload-other-image"></a>

#### 输入图片中人体不完整或者没有人体

InvalidFile.ContentThe input image has no human body or has unclear human body. Please upload other image.

**解决方案：** 请上传包含完整清晰人体的图片。

<a id="输入图片中有多人"></a>

<a id="da5ece1a709al"></a>

<a id="the-input-image-has-multi-human-bodies-please-upload-other-image-with-single-person"></a>

#### 输入图片中有多人

InvalidFile.ContentThe input image has multi human bodies. Please upload other image with single person.

**解决方案：** 请上传单人照。

<a id="视频首帧人物不完整"></a>

<a id="62189d4fb6k0l"></a>

<a id="the-human-is-not-fullbody-in-the-first-frame-of-input-video-please-choose-another-clip"></a>

<a id="bbfbd885d0p6c"></a>

<a id="400-invalidfile-fullbody"></a>

<a id="invalidfile-fullbody"></a>

#### 视频首帧人物不完整

InvalidFile.FullBodyThe human is not fullbody in the first frame of input video. Please choose another clip.

**解决方案：** 需露出人物全身。

<a id="上传图片中人物姿态不符合要求"></a>

<a id="7503c2a8c0z1t"></a>

<a id="the-pose-of-the-detected-person-is-invalid-please-upload-other-image-with-whole-body-or-change-the-ratio-parameter-to-1-1"></a>

#### 上传图片中人物姿态不符合要求

InvalidFile.FullBodyThe pose of the detected person is invalid, please upload other image with whole body, or change the ratio parameter to 1:1。

**解决方案：** 若使用头像照，请确保整个头部都在画面内。若使用半身照，请确保髋部以上完整可见。身体已被裁掉时，换用取景更远的照片。若排查的是旧版悦动人像检测请求，头像对应的[画幅参数](#b985256a56crq)为 `"ratio": "1:1"`。

<a id="单人的动作不符合要求"></a>

<a id="3f30131d38q7f"></a>

<a id="the-pose-of-the-detected-person-is-invalid-please-upload-other-image-with-whole-body-and-expected-orientation"></a>

<a id="2ce6e57817o4k"></a>

<a id="400-invalidfile-bodypose"></a>

<a id="invalidfile-bodypose"></a>

#### 单人的动作不符合要求

InvalidFile.BodyPoseThe pose of the detected person is invalid, please upload other image with whole body and expected orientation.

**解决方案：** 请上传符合要求的图片，要求肩膀及踝部可见，非背身，非坐姿，人物朝向无严重偏移。

<a id="文件大小不符合要求"></a>

<a id="4b7c2916d83vc"></a>

<a id="invalid-file-size-the-video-file-size-must-be-less-than-200mb-and-the-audio-file-size-must-be-less-than-15mb"></a>

<a id="e53052d41anfw"></a>

<a id="400-invalidfile-size"></a>

<a id="invalidfile-size"></a>

#### 文件大小不符合要求

InvalidFile.SizeInvalid file size. The video file size must be less than 200MB, and the audio file size must be less than 15MB.

**解决方案：** 视频文件必须小于200MB，音频文件必须小于15MB。

<a id="文件大小不符合要求-2"></a>

<a id="5b8149a42b93h"></a>

<a id="invalid-file-size-the-image-file-size-must-be-smaller-than-5mb"></a>

#### 文件大小不符合要求

InvalidFile.SizeInvalid file size, The image file size must be smaller than 5MB.

**解决方案：** 图片文件必须小于5MB。

<a id="文件大小不符合要求-3"></a>

<a id="a2b831c2b8o2v"></a>

<a id="invalid-file-size-the-video-audio-image-file-size-must-be-less-than-xxxmb"></a>

#### 文件大小不符合要求

InvalidFile.SizeInvalid file size. The video/audio/image file size must be less than xxxMB.

**解决方案：** 视频/音频/图像文件必须小于指定的MB数。

<a id="文件时长不符合要求"></a>

<a id="ebc928f216l5i"></a>

<a id="invalid-file-duration-the-file-duration-must-be-xxx-s-yyy-s"></a>

<a id="df386c98dciny"></a>

<a id="400-invalidfile-duration"></a>

<a id="invalidfile-duration"></a>

#### 文件时长不符合要求

InvalidFile.DurationInvalid file duration. The file duration must be xxx s ~ yyy s.

**解决方案：** 视频/音频文件时长需要介于xxx-yyy s之间。

<a id="图片大小超出限制"></a>

<a id="98ea2009d8sdg"></a>

<a id="the-size-of-image-is-beyond-limit"></a>

<a id="3ab6be1e3adqm"></a>

<a id="400-invalidfile-imagesize"></a>

<a id="invalidfile-imagesize"></a>

#### 图片大小超出限制

InvalidFile.ImageSizeThe size of image is beyond limit.

**解决方案：** 要求图片长宽比例不大于2，且最长边不大于4096。

<a id="文件长宽比不符合要求"></a>

<a id="4d0d0408e845g"></a>

<a id="invalid-file-ratio-the-file-aspect-ratio-height-width-must-be-between-3-1-and-1-3"></a>

<a id="181c889a02m9p"></a>

<a id="400-invalidfile-aspectratio"></a>

<a id="invalidfile-aspectratio"></a>

#### 文件长宽比不符合要求

InvalidFile.AspectRatioInvalid file ratio. The file aspect ratio (height/width) must be between 3:1 and 1:3.

**解决方案：** 视频文件长宽比需要介于3:1到1:3之间。

<a id="文件长宽比不符合要求-2"></a>

<a id="b4a6a8102a6wn"></a>

<a id="invalid-file-ratio-the-file-aspect-ratio-height-width-must-be-between-2-0-and-0-5"></a>

#### 文件长宽比不符合要求

InvalidFile.AspectRatioInvalid file ratio. The file aspect ratio (height/width) must be between 2.0 and 0.5.

**解决方案：** 用图片高度除以宽度，结果应在 0.5 到 2.0 之间。例如，宽 600 像素、高 1800 像素的图片，高宽比为 3。可裁去上下多余的背景，调整为宽 600 像素、高 900 像素，此时高宽比为 1.5。

<a id="文件无法打开"></a>

<a id="c0d6116868i8o"></a>

<a id="invalid-file-cannot-open-file-as-video-audio-image"></a>

<a id="d6971254e81pc"></a>

<a id="400-invalidfile-openerror"></a>

<a id="invalidfile-openerror"></a>

#### 文件无法打开

InvalidFile.OpenerrorInvalid file, cannot open file as video/audio/image.

**解决方案：** 请检查文件是否损坏或格式是否正确。

<a id="动作模板无权限-或模板内容不符合要求"></a>

<a id="65f25520806kx"></a>

<a id="invalid-template-content"></a>

<a id="62a45cdad8i6s"></a>

<a id="400-invalidfile-template-content"></a>

<a id="invalidfile-template-content"></a>

#### 动作模板无权限，或模板内容不符合要求

InvalidFile.Template.ContentInvalid template content.

**解决方案：** 请检查模板权限和内容。

<a id="文件格式不符合要求"></a>

<a id="fd5eef38d117o"></a>

<a id="invalid-file-format-the-request-file-format-is-one-of-the-following-types-mp4-avi-mov-mp3-wav-aac-jpeg-jpg-png-bmp-and-webp"></a>

<a id="372f5717b4znd"></a>

<a id="400-invalidfile-format"></a>

<a id="invalidfile-format"></a>

#### 文件格式不符合要求

InvalidFile.FormatInvalid file format，the request file format is one of the following types: MP4, AVI, MOV, MP3, WAV, AAC, JPEG, JPG, PNG, BMP, and WEBP.

**解决方案：** 使用符合要求的文件：视频支持mp4、avi、mov；音频支持mp3, wav, aac；图片支持jpg, jpeg, png, bmp, webp。

<a id="输入图片中有多人-2"></a>

<a id="9a8a70f4bcbps"></a>

<a id="the-input-image-has-multi-human-bodies-please-upload-other-image-with-single-person-2"></a>

<a id="a27060735151p"></a>

<a id="400-invalidfile-multihuman"></a>

<a id="invalidfile-multihuman"></a>

#### 输入图片中有多人

InvalidFile.MultiHumanThe input image has multi human bodies. Please upload other image with single person.

**解决方案：** 请上传单人照。

<a id="输入图片中没有人或有多人-2"></a>

<a id="d33020a7ddrt7"></a>

<a id="the-input-image-has-no-human-body-or-multi-human-bodies-please-upload-other-image-with-single-person-2"></a>

<a id="b1ad131e29lnf"></a>

<a id="400-invalidperson"></a>

<a id="invalidperson"></a>

#### 输入图片中没有人或有多人

InvalidPersonThe input image has no human body or multi human bodies. Please upload other image with single person.

**解决方案：** 请上传单人照。

<a id="下载图片或音频文件超时"></a>

<a id="84c05e90a3oca"></a>

<a id="unable-to-download-the-media-resource-during-the-data-inspection-process"></a>

<a id="d4def69268vky"></a>

<a id="400-invalidparameter-datainspection"></a>

<a id="invalidparameter-datainspection"></a>

#### 下载图片或音频文件超时

InvalidParameter.DataInspectionUnable to download the media resource during the data inspection process.

**解决方案：** 若使用公网 URL，请在未登录的浏览器窗口中确认能直接下载图片或音频。若从境外发起调用，跨境传输不稳定可能导致超时。调用境内地域的模型时，可将文件存放到同地域的 [OSS](https://help.aliyun.com/zh/oss/user-guide/what-is-oss)，再使用新的公网链接调用。测试时，若接口支持，也可[上传到临时存储空间](../../model-api-reference/more-about-models/get-temporary-file-url.md)，在 48 小时有效期内使用临时 URL。若已使用 `oss://` 临时 URL，请[核对上传时指定的模型、账号和调用配置](#d3dc2298f58xl)。

<a id="流程未发布"></a>

<a id="fa397bf3bew1f"></a>

<a id="flow-has-not-published-yet-please-publish-flow-and-try-again"></a>

<a id="b4a60a2ce4ijj"></a>

<a id="400-flownotpublished"></a>

<a id="flownotpublished"></a>

#### 流程未发布

FlowNotPublishedFlow has not published yet, please publish flow and try again.

**解决方案：** 请发布流程后再重试。

<a id="图片大小超出限制-2"></a>

<a id="0ffbb8b288vfv"></a>

<a id="the-size-of-image-is-beyond-limit-2"></a>

<a id="75fa690829fh5"></a>

<a id="400-invalidimage-imagesize"></a>

<a id="invalidimage-imagesize"></a>

#### 图片大小超出限制

InvalidImage.ImageSizeThe size of image is beyond limit.

**解决方案：** 要求图片长宽比例不大于2，且最长边不大于4096。

<a id="未检测到人脸-仅生成任务异步查询接口"></a>

<a id="d63b398504doi"></a>

<a id="no-human-face-detected"></a>

<a id="007e368c9dy6c"></a>

<a id="400-invalidimage-nohumanface"></a>

<a id="invalidimage-nohumanface"></a>

#### 未检测到人脸（仅生成任务异步查询接口）

InvalidImage.NoHumanFaceNo human face detected.

**解决方案：** 请上传包含清晰人脸的图片。

<a id="输入图像分辨率过大或过小"></a>

<a id="f4214add372tj"></a>

<a id="the-input-image-resolution-is-too-large-or-small"></a>

<a id="da01c607ada0h"></a>

<a id="400-invalidimageresolution"></a>

<a id="invalidimageresolution"></a>

#### 输入图像分辨率过大或过小

InvalidImageResolutionThe input image resolution is too large or small.

**解决方案：** 先核对所用模型和报错图片对应的字段。即使错误消息相同，不同模型对输入图片的要求也可能不同。

-   [人像风格重绘](../../model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md#66a778d4fbfub)的输入图和风格参考图分辨率均应在 256×256 至 5760×3240 像素之间。
-   [虚拟模特](../../model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md#66a778d4fbfub)的 `base_image_url` 对应图片分辨率为 256×256 至 4096×4096 像素，`mask_image_url` 对应的掩码图尺寸需与原图一致。

若同时传入多张图片，请逐一核对。调整图片后，更新对应的 URL 再提交任务。

<a id="图片格式不符合要求"></a>

<a id="388af0747dzhh"></a>

<a id="the-input-image-is-in-invalid-format"></a>

<a id="a0b7a16bd8exe"></a>

<a id="400-invalidimageformat"></a>

<a id="invalidimageformat"></a>

#### 图片格式不符合要求

InvalidImageFormatThe input image is in invalid format.

**解决方案：** 使用JPEG、PNG、JPG、BMP、WEBP格式的图片。

<a id="url-无效"></a>

<a id="8ea4253ce5572"></a>

<a id="invalid-url-provided-in-your-request"></a>

<a id="64d6eb0868hn9"></a>

<a id="400-invalidurl"></a>

<a id="invalidurl"></a>

#### URL 无效

InvalidURLInvalid URL provided in your request.

**解决方案：** 使用有效的 URL。

<a id="输入的url无效或缺失"></a>

<a id="59f5db978fluc"></a>

<a id="required-url-is-missing-or-invalid-please-check-the-request-url"></a>

#### 输入的URL无效或缺失

InvalidURLRequired URL is missing or invalid, please check the request URL.

**解决方案：** 请提供正确的URL。

<a id="输入的url无效"></a>

<a id="3035971634vfv"></a>

<a id="the-request-url-is-invalid-make-sure-the-url-is-correct-and-is-an-image"></a>

#### 输入的URL无效

InvalidURLThe request URL is invalid, make sure the url is correct and is an image.

**解决方案：** 在未登录的浏览器窗口中打开请求里的 URL。若看到的是网页，请复制图片本身的地址。若出现登录页或权限提示，请使用有效的签名 URL。确认新地址能直接打开图片后，替换请求中的 URL。

<a id="输入的音频文件超过最大时长xx秒"></a>

<a id="c8689491ecuie"></a>

<a id="the-input-audio-is-longer-than-xxs"></a>

#### 输入的音频文件超过最大时长xx秒

InvalidURLThe input audio is longer than xxs.

**解决方案：** 请将音频文件裁剪至xx秒以内。

<a id="输入的音频文件超过最大限制15mb"></a>

<a id="1a22d3f4d29ur"></a>

<a id="file-size-is-larger-than-15mb"></a>

#### 输入的音频文件超过最大限制15MB

InvalidURLFile size is larger than 15MB.

**解决方案：** 请将音频文件压缩至15MB以内。

<a id="输入的音频格式不合规"></a>

<a id="c86c120a0frab"></a>

<a id="file-type-is-not-supported-allowed-types-are-wav-mp3"></a>

#### 输入的音频格式不合规

InvalidURLFile type is not supported. Allowed types are: .wav, .mp3.

**解决方案：** 当前仅支持wav、mp3格式。

<a id="图片不可访问或下载的文件格式不支持"></a>

<a id="734be871d520e"></a>

<a id="the-request-url-is-invalid-please-check-the-request-url-is-available-and-the-request-image-format-is-one-of-the-following-types-jpeg-jpg-png-bmp-and-webp"></a>

#### 图片不可访问或下载的文件格式不支持

InvalidURLThe request URL is invalid, please check the request URL is available and the request image format is one of the following types: JPEG, JPG, PNG, BMP, and WEBP.

**解决方案：** 先用请求中的 URL 下载图片。若下载失败，请[检查公网访问和签名有效期](#download_error)。若能下载，请核对实际文件格式是否为 JPEG、JPG、PNG、BMP 或 WEBP。其他格式请重新导出为支持的格式，上传后用新 URL 重试。

<a id="图片文件格式不支持"></a>

<a id="f3dc8c3193wbb"></a>

<a id="invalid-image-type-please-ensure-the-uploaded-file-is-a-valid-image"></a>

<a id="acc5e024f7a00"></a>

<a id="400-invalidimage-fileformat"></a>

<a id="invalidimage-fileformat"></a>

#### 图片文件格式不支持

InvalidImage.FileFormatInvalid image type. Please ensure the uploaded file is a valid image.

**解决方案：**使用JPG、JPEG、PNG、BMP、WEBP格式的图片。

<a id="下载被拒绝"></a>

<a id="fd88361112wqo"></a>

<a id="connection-to-xxx-refused-please-provide-available-url"></a>

<a id="c40e7ac503gmh"></a>

<a id="400-invalidurl-connectionrefused"></a>

<a id="invalidurl-connectionrefused"></a>

#### 下载被拒绝

InvalidURL.ConnectionRefusedConnection to xxx refused, please provide available URL.

**解决方案：** 请提供可用的URL。

<a id="下载超时"></a>

<a id="75bc34df2dszq"></a>

<a id="download-xxx-timeout-please-check-network-connection"></a>

<a id="8f0e4cd147p0r"></a>

<a id="400-invalidurl-timeout"></a>

<a id="invalidurl-timeout"></a>

#### 下载超时

InvalidURL.TimeoutDownload xxx timeout, please check network connection.

**解决方案：** 请检查网络连接。

<a id="qwen-long-不支持上传的文件类型"></a>

<a id="7b97d99dbeuxq"></a>

<a id="invalid-part-type"></a>

<a id="81d08f6decqm0"></a>

<a id="400-badrequestexception"></a>

<a id="badrequestexception"></a>

#### Qwen-Long 不支持上传的文件类型

BadRequestExceptionInvalid part type.

**原因：** 仅在Qwen-Long模型的对话场景中，用户上传了Qwen-Long模型暂不支持的文件类型。

**解决方案：** 按 [Qwen-Long 支持的文件类型](../model-experience/text-generation-model/specialized-models/long-context-qwen-long.md)重新导出文件，上传后使用新的文件 ID。如果需要处理扫描图片，可使用[视觉理解](../model-experience/text-generation-model/vision.md)。

<a id="请求时未添加input参数"></a>

<a id="8d5e1083c4nze"></a>

<a id="required-input-parameter-missing-from-request"></a>

<a id="14f7cc8b18l2j"></a>

<a id="400-badrequest-emptyinput"></a>

<a id="badrequest-emptyinput"></a>

#### 请求时未添加`input`参数

BadRequest.EmptyInputRequired input parameter missing from request.

**解决方案：** 请在请求中添加`input`参数。

<a id="请求时未添加-parameters参数"></a>

<a id="7a2724f009rnk"></a>

<a id="required-parameter-parameters-missing-from-request"></a>

<a id="0472622e59c9i"></a>

<a id="400-badrequest-emptyparameters"></a>

<a id="badrequest-emptyparameters"></a>

#### 请求时未添加 `parameters`参数

BadRequest.EmptyParametersRequired parameter "parameters" missing from request.

**解决方案：** 请在请求中添加`parameters`参数。

<a id="请求时未提供-model参数"></a>

<a id="3ec94aebe8a2e"></a>

<a id="required-parameter-model-missing-from-request"></a>

<a id="ab1cc34f69650"></a>

<a id="400-badrequest-emptymodel"></a>

<a id="badrequest-emptymodel"></a>

#### 请求时未提供 `model`参数

BadRequest.EmptyModelRequired parameter "model" missing from request.

**解决方案：** 请在请求中添加`model`参数。

<a id="入参格式不符合api要求的json格式"></a>

<a id="e201b8e74dvxo"></a>

<a id="the-input-parameter-requires-json-format"></a>

<a id="9f736f4a4bkoq"></a>

<a id="400-badrequest-illegalinput"></a>

<a id="badrequest-illegalinput"></a>

#### 入参格式不符合API要求的JSON格式

BadRequest.IllegalInputThe input parameter requires json format.

**解决方案：** 请检查入参数格式，确保为标准的JSON。

<a id="输入文件下载失败-可能超时或文件过大"></a>

<a id="4748fd9658fsz"></a>

<a id="failed-to-download-the-input-file-xxx"></a>

<a id="28733eb69earp"></a>

<a id="400-badrequest-inputdownloadfailed"></a>

<a id="badrequest-inputdownloadfailed"></a>

#### 输入文件下载失败，可能超时或文件过大

BadRequest.InputDownloadFailedFailed to download the input file: xxx.

**原因：** 下载输入文件失败，可能是由于下载超时、下载失败或者文件超过限额大小。

**解决方案：** 请根据详细错误信息`xxx`排查。

<a id="使用qwen-tts声音复刻时-服务器下载待复刻音频失败"></a>

<a id="4c3178c4d5v4c"></a>

<a id="failed-to-download-the-input-file"></a>

#### 使用Qwen-TTS声音复刻时，服务器下载待复刻音频失败

BadRequest.InputDownloadFailedFailed to download the input file.

**解决方案：** 请检查音频文件是否可以正常下载，若能下载，请检查音频文件大小是否超出限制（超过10MB）。

<a id="cosyvoice声音复刻时-上传的音频格式不符合模型要求"></a>

<a id="db79516063t8d"></a>

<a id="file-format-unsupported"></a>

<a id="4f0a6b6d0670t"></a>

<a id="400-badrequest-unsupportedfileformat"></a>

<a id="badrequest-unsupportedfileformat"></a>

#### CosyVoice声音复刻时，上传的音频格式不符合模型要求

BadRequest.UnsupportedFileFormatFile format unsupported.

**解决方案：** 音频格式需为 WAV（16bit）、MP3 或 M4A。需要注意的是，不能仅凭文件后缀名判断格式，例如，后缀名为 `.mp3` 的文件可能是其他格式（如 Opus）。建议通过工具（如ffprobe、mediainfo）或命令（如Linux/macOS的file命令）确认音频文件的实际编码格式，以确保符合要求。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="输入文件的格式不受支持"></a>

<a id="1f26623bb0inl"></a>

<a id="input-file-format-is-not-supported"></a>

#### 输入文件的格式不受支持

BadRequest.UnsupportedFileFormatInput file format is not supported.

**解决方案：** 请使用支持的文件格式。

<a id="文件大小超出限制-2"></a>

<a id="e12d1bf5aew1s"></a>

<a id="payload-too-large"></a>

<a id="f0a69d648ddl2"></a>

<a id="400-badrequest-toolarge"></a>

<a id="badrequest-toolarge"></a>

#### 文件大小超出限制

BadRequest.TooLargePayload Too Large.

**解决方案：**

-   “purpose”参数为“file-extract”时文档不能超150MB、图片不能超20MB。
-   “purpose”参数为“batch”时，文件不能超500MB。 请拆分并分批[上传文件](../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。

<a id="指定的复刻音色或定制热词资源不存在"></a>

<a id="03edbbe6e2hwp"></a>

<a id="the-required-resource-not-exist"></a>

<a id="224fcd129860o"></a>

<a id="400-badrequest-resourcenotexist"></a>

<a id="badrequest-resourcenotexist"></a>

#### 指定的复刻音色或定制热词资源不存在

BadRequest.ResourceNotExistThe Required resource not exist.

**原因：**

-   [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)更新、查询或删除接口调用时，对应音色不存在。
-   使用[定制热词（Paraformer）](../../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md)时，更新、查询或删除接口调用的热词资源不存在。

<a id="cosyvoice声音复刻音色数量已达限额"></a>

<a id="48615f838ets9"></a>

<a id="您当前的配额为xxx"></a>

<a id="8d3476833aqht"></a>

<a id="400-throttling-allocationquota"></a>

<a id="throttling-allocationquota"></a>

#### CosyVoice声音复刻音色数量已达限额

Throttling.AllocationQuota您当前的配额为xxx

**解决方案：** [删除](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)部分音色。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="使用定制热词-paraformer-时-账号下的热词列表数量已达到上限"></a>

<a id="e1ff62776chpa"></a>

<a id="free-allocated-quota-exceeded"></a>

#### 使用定制热词（Paraformer）时，账号下的热词列表数量已达到上限

Throttling.AllocationQuotaFree allocated quota exceeded.

**解决方案：** 删除不再使用的热词列表。

<a id="使用qwen-tts声音复刻时-超过主账号可用的音色数目上限"></a>

<a id="69b7568d28b1h"></a>

<a id="maximum-voice-storage-limit-exceeded-please-delete-existing-voices"></a>

#### 使用Qwen-TTS声音复刻时，超过主账号可用的音色数目上限

Throttling.AllocationQuotaMaximum voice storage limit exceeded, please delete existing voices.

**解决方案：** 请[删除](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-cloning)一部分音色。

<a id="缺少服饰图片"></a>

<a id="94b477f7a5l08"></a>

<a id="missing-clothing-image-please-input-at-least-one-top-garment-or-bottom-garment-image"></a>

<a id="27a38648fcg0s"></a>

<a id="400-invalidgarment"></a>

<a id="invalidgarment"></a>

#### 缺少服饰图片

InvalidGarmentMissing clothing image.Please input at least one top garment or bottom garment image.

**解决方案：** 排查旧版 AI 试衣请求时，检查 `input.top_garment_url`（上装）和 `input.bottom_garment_url`（下装）。两者至少需要一个有效的图片 URL。aitryon 和 aitryon-plus 均已[下线](../../product-updates/release-notes/model-depreciation.md#cc9001)，迁移时请按所选模型的图片输入格式修改请求。

<a id="未输入数据库schema信息"></a>

<a id="a5cbdd7535fgy"></a>

<a id="database-schema-is-invalid-for-text2sql"></a>

<a id="811b3cc8ccmjl"></a>

<a id="400-invalidschema"></a>

<a id="invalidschema"></a>

#### 未输入数据库Schema信息

InvalidSchemaDatabase schema is invalid for text2sql.

**解决方案：** 请输入数据库Schema信息。

<a id="schema-格式无效"></a>

<a id="agent-message-400-invalidschema-parsex"></a>

<a id="the-schema-format-is-invalid"></a>

#### Schema 格式无效

InvalidSchemaThe schema format is invalid.

**适用范围：** ParseX API

**处理建议：** 对照[抽取 Schema 示例](../../application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md)核对字段名、类型和嵌套结构。可先保留一个要抽取的字段，验证成功后再逐项添加。

<a id="输入数据表信息格式异常"></a>

<a id="5c1fb3a453w3m"></a>

<a id="database-schema-format-is-invalid-for-text2sql"></a>

<a id="976b4820377b0"></a>

<a id="400-invalidschemaformat"></a>

<a id="invalidschemaformat"></a>

#### 输入数据表信息格式异常

InvalidSchemaFormatDatabase schema format is invalid for text2sql.

**解决方案：** 请检查并修正数据表信息的格式。

<a id="用于cosyvoice声音复刻的音频有效时长过短"></a>

<a id="3b50830f4bwj4"></a>

<a id="valid-audio-too-short"></a>

<a id="ebfd0b9f8aa9v"></a>

<a id="400-audio-audioshorterror"></a>

<a id="audio-audioshorterror"></a>

#### 用于CosyVoice声音复刻的音频有效时长过短

Audio. AudioShortErrorvalid audio too short!

**解决方案：**音频时长应尽量控制在 10~15 秒之间。录音时请确保朗读连贯，并包含至少一段超过 5 秒的连续语音。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="cosyvoice声音复刻音频文件为静音或非静音长度过短"></a>

<a id="c3a2b1a77cg2c"></a>

<a id="silent-audio-error"></a>

<a id="d1d58f394fe4f"></a>

<a id="400-audio-audiosilenterror"></a>

<a id="audio-audiosilenterror"></a>

#### CosyVoice声音复刻音频文件为静音或非静音长度过短

Audio. AudioSilentErrorsilent audio error.

**解决方案：** 用于声音复刻的音频时长应尽量控制在 10~15 秒之间，并包含至少一段超过 5 秒的连续语音。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="图片尺寸或文件大小不符合要求"></a>

<a id="07b6d245976bc"></a>

<a id="the-image-resolution-is-invalid-please-make-sure-that-the-largest-length-of-image-is-smaller-than-4096-and-the-smallest-length-of-image-is-larger-than-150-and-the-size-of-image-ranges-from-5kb-to-5mb"></a>

<a id="68d090b4b0m6x"></a>

<a id="400-invalidinputlength"></a>

<a id="invalidinputlength"></a>

#### 图片尺寸或文件大小不符合要求

InvalidInputLengthThe image resolution is invalid, please make sure that the largest length of image is smaller than 4096, and the smallest length of image is larger than 150. and the size of image ranges from 5KB to 5MB.

**解决方案：** 将图片最长边调整为小于 4096 像素、最短边调整为大于 150 像素，文件大小控制在 5 KB 至 5 MB，再重试。

<a id="命中faq规则干预模块"></a>

<a id="1874e51c40d5d"></a>

<a id="input-or-output-data-is-blocked-by-faq-rule"></a>

<a id="9075c1fa28p7h"></a>

<a id="400-faqruleblocked"></a>

<a id="faqruleblocked"></a>

#### 命中FAQ规则干预模块

FaqRuleBlockedInput or output data is blocked by faq rule.

<a id="任务完成前客户端已断开连接"></a>

<a id="client-disconnected"></a>

<a id="client-disconnected-before-task-finished"></a>

<a id="a8f7c2a7a4zi6"></a>

<a id="400-clientdisconnect"></a>

<a id="clientdisconnect"></a>

#### 任务完成前客户端已断开连接

ClientDisconnectClient disconnected before task finished!

**原因：** 任务结束前，客户端主动断开了连接。该报错信息在使用语音合成或识别相关服务时产生。

**解决方案：** 请检查代码，不要在任务结束前断开和服务端的连接。

<a id="输入内容长度为0或role不正确"></a>

<a id="35c9c8e907hba"></a>

<a id="role-must-be-user-or-assistant-and-content-length-must-be-greater-than-0"></a>

<a id="8ce8a1037fy7j"></a>

<a id="400-serviceunavailableerror"></a>

<a id="serviceunavailableerror"></a>

#### 输入内容长度为0或`role`不正确

ServiceUnavailableErrorRole must be user or assistant and Content length must be greater than 0.

**解决方案：** 逐条检查本次提交的消息，包括从历史记录中读取的消息。将 `role` 设为 `user` 或 `assistant`，并确保 `content` 非空。例如，用户提问可写为 `{"role": "user", "content": "你好"}`。发送前请滤除没有内容的占位消息。

<a id="输入数据-如提示词或图像-涉嫌知识产权侵权"></a>

<a id="b130546d6alnn"></a>

<a id="input-data-is-suspected-of-being-involved-in-ip-infringement"></a>

<a id="b0108ae3a2juf"></a>

<a id="400-ipinfringementsuspect"></a>

<a id="ipinfringementsuspect"></a>

#### 输入数据（如提示词或图像）涉嫌知识产权侵权

IPInfringementSuspectInput data is suspected of being involved in IP infringement.

**解决方案：** 检查提示词、参考图片等输入内容，移除可能引发侵权风险的部分，或替换为自己创作或已获使用授权的素材后重试。

<a id="关联的对象不支持该操作"></a>

<a id="2761c10d0aond"></a>

<a id="the-operation-is-unsupported-on-the-referee-object"></a>

<a id="d91dc0bf42k4t"></a>

<a id="400-unsupportedoperation"></a>

<a id="unsupportedoperation"></a>

#### 关联的对象不支持该操作

UnsupportedOperationThe operation is unsupported on the referee object.

**解决方案：** 请检查操作对象和操作类型是否匹配。

<a id="无法删除该微调任务-因为其状态已是-成功-失败-或-已取消"></a>

<a id="55b762964bdft"></a>

<a id="the-fine-tune-job-can-not-be-deleted-because-it-is-succeeded-failed-or-canceled"></a>

#### 无法删除该微调任务，因为其状态已是“成功”、“失败”或“已取消”

UnsupportedOperationThe fine-tune job can not be deleted because it is succeeded,failed or canceled.

**解决方案：** 只有处于特定状态的任务才能被删除，请勿删除已终结状态的任务。

<a id="请求或响应内容没有通过自定义策略"></a>

<a id="1f1f7f148cjvl"></a>

<a id="input-or-output-data-may-contain-inappropriate-content-with-custom-rule"></a>

<a id="46a93eb6dfugb"></a>

<a id="400-customroleblocked"></a>

<a id="customroleblocked"></a>

#### 请求或响应内容没有通过自定义策略

CustomRoleBlockedInput or output data may contain inappropriate content with custom rule.

**解决方案：** 请与策略管理员核对当前生效的自定义审核规则。若请求内容触发规则，请检查提示词和附件。若生成结果触发规则，请检查提示词中对输出内容的要求。修改后用相同的规则验证。若规则与预期不符，请由管理员核实策略配置。

<a id="qwen-tts-声音复刻的音频预处理失败"></a>

<a id="7b6494d724paq"></a>

<a id="audio-preprocess-error"></a>

<a id="4d74bd62ffoo8"></a>

<a id="400-audio-preprocesserror"></a>

<a id="audio-preprocesserror"></a>

#### Qwen-TTS 声音复刻的音频预处理失败

Audio.PreprocessErrorAudio preprocess error.

**原因：** 使用Qwen-TTS声音复刻时，待复刻音频预处理异常，可能的原因为：`text`参数内容与音频文本差别过大、有效人声过短、无声音等。

**解决方案：** 请调整`text`参数的内容，若调整后无效，请参照录音操作指南重新录制音频。

<a id="使用qwen-tts声音复刻时-待复刻音频有效人声过短"></a>

<a id="7f01f842c1dh3"></a>

<a id="no-segments-meet-minimum-duration-requirement"></a>

#### 使用Qwen-TTS声音复刻时，待复刻音频有效人声过短

Audio.PreprocessErrorNo segments meet minimum duration requirement

**解决方案：** 请参照录音操作指南重新录制音频。

<a id="使用qwen-tts声音复刻时-调用删除音色接口时-音色已删除或音色不存在"></a>

<a id="989e84042cby0"></a>

<a id="voice-s-not-found"></a>

<a id="aceb2ac118nqs"></a>

<a id="400-badrequest-voicenotfound"></a>

<a id="badrequest-voicenotfound"></a>

#### 使用Qwen-TTS声音复刻时，调用删除音色接口时，音色已删除或音色不存在

BadRequest.VoiceNotFoundVoice '%s' not found.

**解决方案：** 请检查传入的`voice`参数是否正确。

<a id="qwen-tts-或-cosyvoice-声音复刻的音频解码失败"></a>

<a id="b4e9f6a4a4ndh"></a>

<a id="decoder-audio-file-failed"></a>

<a id="ae4ceecf7fbuw"></a>

<a id="400-audio-decodererror"></a>

<a id="audio-decodererror"></a>

#### Qwen-TTS 或 CosyVoice 声音复刻的音频解码失败

Audio.DecoderErrorDecoder audio file failed.

**原因：** 使用Qwen-TTS声音复刻时，待复刻音频解码失败。/ CosyVoice声音复刻音频文件解码失败。

**解决方案：** 请检查音频文件是否损坏，并确保音频满足音频文件格式要求（如Qwen-TTS）或为 WAV（16bit）、MP3 或 M4A（如CosyVoice）。

<a id="qwen-tts-或-cosyvoice-复刻音频的采样率不符合要求"></a>

<a id="925daf562ffvt"></a>

<a id="file-sample-rate-unsupported"></a>

<a id="aea44d3ed5rzi"></a>

<a id="400-audio-audiorateerror"></a>

<a id="audio-audiorateerror"></a>

#### Qwen-TTS 或 CosyVoice 复刻音频的采样率不符合要求

Audio.AudioRateErrorFile sample rate unsupported.

**原因：** 使用Qwen-TTS声音复刻或CosyVoice声音复刻时，待复刻音频采样率不符合要求。

**解决方案：** 采样率需大于等于24000 Hz。

<a id="使用qwen-tts声音复刻时-待复刻音频过长"></a>

<a id="118cb1977au4e"></a>

<a id="audio-duration-exceeds-maximum-allowed-limit"></a>

<a id="6b20b432bb15i"></a>

<a id="400-audio-durationlimiterror"></a>

<a id="audio-durationlimiterror"></a>

#### 使用Qwen-TTS声音复刻时，待复刻音频过长

Audio.DurationLimitErrorAudio duration exceeds maximum allowed limit.

**解决方案：** 音频不得超过60秒。

<a id="参数校验失败-message-给出具体原因"></a>

<a id="agent-error-400-400"></a>

<a id="error-modules-400-400"></a>

<a id="error-400-400-managed-agents"></a>

<a id="agent-message-400-400-managed-agents"></a>

<a id="error-400-400-security"></a>

<a id="agent-message-400-400-security"></a>

<a id="400-2"></a>

#### 参数校验失败，`message` 给出具体原因

400

**适用范围：** Managed Agents API、Security API

**解决方案：** 查看响应中的 `error.message`，找到参数名和校验要求，按所调接口检查该参数的位置、类型和取值。

例如，使用 Security API [查询告警列表](../../application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md#h-secapi-alerts-params)时，若提示 `page_size` 类型错误，请将 URL 中的 `page_size=abc` 改为 `page_size=20`，确保参数值为整数，重新查询并确认返回告警列表。

<a id="工作空间路由无效-网关层"></a>

<a id="agent-error-400-badrequest-illegalendpoint"></a>

<a id="error-modules-400-badrequest-illegalendpoint"></a>

<a id="error-400-badrequest-illegalendpoint-managed-agents"></a>

<a id="error-400-badrequest-illegalendpoint-security"></a>

<a id="badrequest-illegalendpoint"></a>

#### 工作空间路由无效（网关层）

BadRequest.IllegalEndpoint

**适用范围：** Managed Agents API、Security API

**解决方案：** 在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中核对北京地域的业务空间 ID，用它替换请求域名开头的 `{workspace_id}`。按调用的接口核对程序实际发出的 URL。

-   **Security API** 的路径以 `/api/v1/agentstudio/security` 开头。例如，[查询告警列表](../../application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md#h-secapi-alerts-eg)使用 `GET https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security/agent_logs`。
-   **Managed Agents API** 的路径以 `/api/v1/agentstudio` 开头。例如，[查询智能体列表](../../application-api-reference/managed-agents-api/agent-api/agent-list.md#h-list-eg)使用 `GET https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agents`。

修正后重新查询。若返回 `Endpoint.AccessDenied`，请继续[检查业务空间和访问权限](#error-403-endpoint-accessdenied-security)。

<a id="source-只支持-sandbox-template"></a>

<a id="agent-error-400-100005"></a>

<a id="100005"></a>

#### `source` 只支持 `sandbox_template`

100005

**适用范围：** Sandbox API

<a id="文件不是沙箱模版来源"></a>

<a id="agent-error-400-11900024"></a>

<a id="11900024"></a>

#### 文件不是沙箱模版来源

11900024

**适用范围：** Sandbox API

<a id="参数缺失或格式错误"></a>

<a id="agent-error-400-invalid-parameter"></a>

<a id="agent-message-400-invalid-parameter-rag"></a>

<a id="invalid-parameter"></a>

#### 参数缺失或格式错误

INVALID\_PARAMETER

**适用范围：** RAG API

**处理建议：** 查看 `message` 中的校验要求。如果响应包含 `error` 对象，请查看 `error.message`。若还返回了 `error.param`，请检查它指出的字段是否缺失、类型是否正确。参见 [RAG API 错误响应](../../application-api-reference/rag-api/rag-api-errors.md#parse-error)。

<a id="biz-id-不存在"></a>

<a id="agent-message-400-notexistbizid-parsex"></a>

<a id="the-bizid-not-exist"></a>

<a id="agent-error-400-notexistbizid"></a>

<a id="notexistbizid"></a>

#### biz ID 不存在

NotExistBizIdThe bizId not exist.

**适用范围：** ParseX API

**处理建议：** 从提交任务的响应中复制 `biz_id`。在线任务使用 `data.biz_id`。离线批量解析时，使用 `data.biz_id_list` 中对应子任务的 `biz_id`，不要填入自定义的 `file_id`。参见[提交解析任务](../../application-api-reference/api-overview/document-parsing/parse-submit.md)。

<a id="文件下载失败-不可重试"></a>

<a id="agent-message-400-filedownloadfailed-parsex"></a>

<a id="file-download-failed"></a>

<a id="agent-error-400-filedownloadfailed"></a>

<a id="filedownloadfailed"></a>

#### 文件下载失败，不可重试

FileDownloadFailedFile download failed.

**适用范围：** ParseX API

**处理建议：** `FileDownloadFailed` 标记为不可重试；请先修复文件 URL 或访问条件。`FileDownloadTimeout` 标记为可重试。

<a id="文件下载超时-可重试"></a>

<a id="agent-message-400-filedownloadtimeout-parsex"></a>

<a id="file-download-timed-out"></a>

<a id="agent-error-400-filedownloadtimeout"></a>

<a id="filedownloadtimeout"></a>

#### 文件下载超时，可重试

FileDownloadTimeoutFile download timed out.

**适用范围：** ParseX API

**处理建议：** 确认可以从公网下载源文件后，重新提交任务。如果反复超时，请检查下载速度，或改用与服务同地域的文件地址。参见[文件下载处理建议](../../application-api-reference/api-overview/errors.md)。

<a id="不支持的文件格式"></a>

<a id="agent-message-400-fileformatnotsupported-parsex"></a>

<a id="unsupported-file-formats"></a>

<a id="agent-error-400-fileformatnotsupported"></a>

<a id="fileformatnotsupported"></a>

#### 不支持的文件格式

FileFormatNotSupportedUnsupported file formats

**适用范围：** ParseX API

**处理建议：** 对照 [ParseX 文件要求](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)核对当前任务支持的格式。将原文件重新导出为支持的格式，再提交导出的文件。

<a id="文件大小超过限制"></a>

<a id="agent-message-400-filesizeexceeded-parsex"></a>

<a id="file-size-exceeds-limit"></a>

<a id="agent-error-400-filesizeexceeded"></a>

<a id="filesizeexceeded"></a>

#### 文件大小超过限制

FileSizeExceededFile size exceeds limit

**适用范围：** ParseX API

**处理建议：** 在 [ParseX 文件要求](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)中查看对应文件类型的大小上限。压缩文件，或按章节拆分后分别提交。

<a id="url-不合法或不可访问"></a>

<a id="agent-message-400-invalidfileurl-parsex"></a>

<a id="url-is-invalid-or-inaccessible"></a>

<a id="agent-error-400-invalidfileurl"></a>

<a id="invalidfileurl"></a>

#### URL 不合法或不可访问

InvalidFileUrlURL is invalid or inaccessible

**适用范围：** ParseX API

**处理建议：** 在无痕窗口中打开文件 URL，确认能直接下载原文件。对于私有文件，可使用签名 URL，并确保任务下载文件时签名仍然有效。

<a id="解析结果已过期"></a>

<a id="agent-message-400-parseresultexpired-parsex"></a>

<a id="the-parseresult-has-exceeded-the-30-day-retention-period"></a>

<a id="agent-error-400-parseresultexpired"></a>

<a id="parseresultexpired"></a>

<a id="解析结果已过期-超过-30-天保留期"></a>

#### 解析结果已过期

ParseResultExpiredThe ParseResult has exceeded the 7-day retention period. / The ParseResult has exceeded the 30-day retention period.

**适用范围：** ParseX API

**处理建议：** 任务记录保存 30 天，API 可查询的解析结果保留 7 天，图文解析结果可复用 7 天，结果下载链接有效期为 36 小时。解析结果过期后，请[重新提交解析任务](../../application-api-reference/api-overview/document-parsing/parse-submit.md)，使用新的 `biz_id` [查询结果](../../application-api-reference/api-overview/document-parsing/parse-result.md)。参见 [ParseX 常见问题](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md)。

<a id="页数超过限制"></a>

<a id="agent-message-400-pagecountexceeded-parsex"></a>

<a id="the-page-count-exceeds-the-limit"></a>

<a id="agent-error-400-pagecountexceeded"></a>

<a id="pagecountexceeded"></a>

#### 页数超过限制

PageCountExceededThe page count exceeds the limit.

**适用范围：** ParseX API

**处理建议：** 对照[提交解析任务的文件要求](../../application-api-reference/api-overview/document-parsing/parse-submit.md)核对单个文档的页数上限。只需部分页面时，可指定目标页码。如果文件本身超过上限，请按页拆分后分别提交。

<a id="页码范围无效"></a>

<a id="agent-message-400-pagerangeinvalid-parsex"></a>

<a id="the-page-range-is-invalid"></a>

<a id="agent-error-400-pagerangeinvalid"></a>

<a id="pagerangeinvalid"></a>

#### 页码范围无效

PageRangeInvalidThe page range is invalid.

**适用范围：** ParseX API

**处理建议：** 打开原文件核对总页数。按[解析任务参数](../../application-api-reference/api-overview/document-parsing/parse-submit.md)填写 `processing.doc_processing_config.page_index`，例如 `1-10`。起始页不能晚于结束页，结束页不能超过文档总页数。

<a id="解析结果不可复用"></a>

<a id="agent-message-400-parseresultnotreusable-parsex"></a>

<a id="the-parseresult-is-not-reusable-because-the-input-is-audio-video-or-the-type-does-not-match"></a>

<a id="agent-error-400-parseresultnotreusable"></a>

<a id="parseresultnotreusable"></a>

#### 解析结果不可复用

ParseResultNotReusableThe ParseResult is not reusable because the input is audio/video or the type does not match.

**适用范围：** ParseX API

**处理建议：** 先确认原文件类型。抽取不支持音视频。对于其他文件，请确认输入类型与原解析任务一致，并检查 `parsed_file_biz_id` 是否仍在 [7 天复用期](../../application-api-reference/api-overview/errors.md)内。超出复用期后，请重新解析文件并使用新的任务 ID。

<a id="抽取不支持音视频输入"></a>

<a id="agent-message-400-unsupportedfiletype-parsex"></a>

<a id="extract-does-not-support-audio-video-input"></a>

<a id="agent-error-400-unsupportedfiletype"></a>

<a id="unsupportedfiletype"></a>

#### 抽取不支持音视频输入

UnsupportedFileTypeExtract does not support audio/video input.

**适用范围：** ParseX API

**处理建议：** 请使用[抽取支持的文件类型](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。如果需要从录音中提取信息，可先将语音转写为文字，再将文字保存为支持的文档格式。

<a id="401-鉴权失败"></a>

<a id="http-401"></a>

<a id="401"></a>

## 401 鉴权失败

<a id="api-key-填写错误"></a>

<a id="apikey_error"></a>

<a id="invalid-api-key-provided-incorrect-api-key-provided"></a>

<a id="f0a70479b3nre"></a>

<a id="401-invalidapikey-invalid-api-key"></a>

<a id="error-modules-401-invalidapikey"></a>

<a id="invalidapikey-invalid-api-key"></a>

#### API Key 填写错误

InvalidApiKey/invalid\_api\_keyInvalid API-key provided. / Incorrect API key provided.

> **说明**
>
> <a id="error-401-invalidapikey-managed-agents"></a>
>
> <a id="error-401-invalidapikey-security"></a>
>
> 在 Managed Agents API 和 Security API 中，`InvalidApiKey` 由网关返回，表示未携带 API Key 或 API Key 无效。
>
> 调用 [Security API](../../application-api-reference/security-api-guide/security-api-authentication.md) 时，请先确认运行进程已读取北京地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，并在请求头 `Authorization` 中使用 `Bearer` 加一个空格和实际密钥。若沿用告警查询示例，请检查环境变量 `BAILIAN_API_KEY` 是否已设置。排查时请勿打印密钥或完整请求头。

<a id="error-401-invalidapikey-model-apis"></a>

**解决方案：** 常见错误原因及修正方式如下：

-   **读取错误的环境变量**
    -   **错误写法**：`api_key=os.getenv("sk-xxx")`，系统将尝试读取名为 `sk-xxx` 的环境变量，而非将 `sk-xxx` 当作密钥。
        
    -   **正确写法：**
        -   **若已配置环境变量：**请写为`api_key=os.getenv("DASHSCOPE_API_KEY")`；
            
            > 确保运行前已设置`DASHSCOPE_API_KEY`环境变量。
            
        -   **若未配置环境变量**：请写为`api_key = "sk-xxx"`。
            
            > 此方式便于调试，请勿用于生产环境。
            
-   **填写错误**：阿里云百炼的 API Key 以 `sk-` 开头，请确认未误填其他模型提供商的密钥，且复制时未包含多余空格或换行符。
    
-   **套餐专属 API Key（Coding Plan / Token Plan 团队版）**：Coding Plan 与 Token Plan 团队版均提供以 `sk-sp-` 开头的专属 API Key，**必须配合各自的专属 Base URL 使用**，不可与通用 API Key/Base URL 混用（混用会返回本鉴权错误）。其中 Coding Plan 的专属地址为 [](https://coding.dashscope.aliyuncs.com/v1)[https://coding.dashscope.aliyuncs.com/v1](https://coding.dashscope.aliyuncs.com/v1)；Token Plan 团队版的专属 Base URL 可在控制台**我的订阅**的 API Key 区域查看。请确认同时更新了 API Key 和 Base URL，具体配置方法请分别参见接入AI工具与[快速开始](../../token-plan-user-guide/token-plan-guide/token-plan-overview.md)。
    
-   **地域不匹配**：API Key 和 Base URL 属于不同的地域，例如使用了华北2（北京）地域的 API Key 和新加坡地域的 Base URL。请确认您使用的 API Key 位于[北京](https://bailian.console.aliyun.com/settings/api-key)地域页面或[新加坡](https://bailian.console.aliyun.com/ap-southeast-1/model/settings/api-key)地域页面，或[美国](https://bailian.console.aliyun.com/us-east-1/model/settings/api-key)地域页面。各地域对应的 Base URL 如下：
    
    | 地域 | OpenAI兼容 | DashScope |
    | --- | --- | --- |
    | 华北2（北京） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `https://dashscope.aliyuncs.com/api/v1` |
    | 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1` |
    | 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1` |
    
    > **重要**
    >
    > 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，**能够为推理请求提供卓越的性能和更高的稳定性**，建议迁移至新域名：
    >
    > -   华北2（北京）地域：从 `https://dashscope.aliyuncs.com` 迁移至 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
    > -   新加坡地域：从 `https://dashscope-intl.aliyuncs.com` 迁移至 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
    >
    > 其中 `{WorkspaceId}` 为您的业务空间 ID，可在阿里云百炼控制台的**业务空间详情**页面查看。现有域名仍可正常使用。
    
-   **工具适配问题**：第三方工具未正确适配（如 Dify 最新版本插件不稳定导致报错，可尝试安装旧版本千问插件；旧版本[Cline](../../token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)调用模型时**API Provider**选择了**Alibaba Qwen**，应选择**OpenAI兼容**）。
    

若以上均不符合，可能是 API Key 被删除，请重新获取并发起调用。

<a id="业务空间-id-成员权限或接入地址有误"></a>

<a id="45c72b5db8rqa"></a>

<a id="access-denied-either-you-are-not-authorized-to-access-this-workspace-or-the-workspace-does-not-exist-please-nverify-the-workspace-configuration-ncheck-your-api-endpoint-settings-ensure-you-are-targeting-the-correct-environment"></a>

<a id="f9c2421d8953a"></a>

<a id="401-not-authorized"></a>

<a id="not-authorized"></a>

#### 业务空间 ID、成员权限或接入地址有误

NOT AUTHORIZEDAccess denied: Either you are not authorized to access this workspace, or the workspace does not exist. Please:\\nVerify the workspace configuration.\\nCheck your API endpoint settings. Ensure you are targeting the correct environment.

**原因：**

-   {WorkspaceId}值无效，或当前账号不是该业务空间的成员。
-   或者请求的接入地址（服务接入点）有误。

**解决方案：**

-   请确认{WorkspaceId}值无误且账号已是该业务空间的成员后，再调用接口。
-   中国站用户请使用**华北2（北京）地域的接入地址；国际站用户请使用新加坡**地域的接入地址。使用[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/CreateIndex)时，确认服务地址正确。

<a id="token-plan-可能误用了-coding-plan-或其他套餐的-base-url"></a>

<a id="b4e8c3d9f2tokenmsg"></a>

<a id="invalid-access-token-or-token-expired-2-2"></a>

<a id="invalid-access-token-or-token-expired-2"></a>

<a id="a3f7b2c8d1token"></a>

<a id="401-invalid-access-token-or-token-expired"></a>

<a id="invalid-access-token-or-token-expired"></a>

#### Token Plan 可能误用了 Coding Plan 或其他套餐的 Base URL

invalid access token or token expiredinvalid access token or token expired.

**解决方案：** 请使用 Token Plan 专属的 Base URL：

-   Anthropic 兼容端点：`https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`
-   OpenAI 兼容端点：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`

<a id="api-key-缺失或无效"></a>

<a id="agent-error-401-unauthorized"></a>

<a id="unauthorized"></a>

#### API Key 缺失或无效

UNAUTHORIZED

**适用范围：** RAG API

**处理建议：** 确认程序运行时能读取百炼 API Key，检查实际请求是否携带 `Authorization: Bearer <API Key>` 鉴权头。若仍报错，请按 [API Key 排查步骤](#apikey_error)核对密钥和接入地域。

<a id="403-访问被拒绝"></a>

<a id="http-403"></a>

<a id="403"></a>

## 403 访问被拒绝

<a id="接口不支持异步调用"></a>

<a id="65b6af3dafigq"></a>

<a id="current-user-api-does-not-support-asynchronous-calls"></a>

<a id="f6436bf1edmmz"></a>

<a id="403-accessdenied-access-denied"></a>

<a id="accessdenied-access-denied"></a>

#### 接口不支持异步调用

AccessDenied/access\_deniedCurrent user api does not support asynchronous calls.

**解决方案：** 请移除请求头中的 `X-DashScope-Async`，或将其值设为 `disable`。

<a id="接口不支持同步调用"></a>

<a id="e1b9c181334xz"></a>

<a id="current-user-api-does-not-support-synchronous-calls"></a>

#### 接口不支持同步调用

AccessDenied/access\_deniedcurrent user api does not support synchronous calls.

**解决方案：** 请在请求头中设置 `X-DashScope-Async: enable`。

<a id="在获取临时公网url时-文件上传凭证已经过期"></a>

<a id="aa6297294cqip"></a>

<a id="invalid-according-to-policy-policy-expired"></a>

#### 在获取临时公网URL时，文件上传凭证已经过期

AccessDenied/access\_deniedInvalid according to Policy: Policy expired.

**解决方案：** 请重新调用[文件上传凭证接口](../../model-api-reference/more-about-models/get-temporary-file-url.md#32db94982cllx)生成新凭证。

<a id="无权访问当前模型"></a>

<a id="access_denied"></a>

<a id="access-denied"></a>

#### 无权访问当前模型

AccessDenied/access\_deniedAccess denied.

模型需要申请访问权限

**解决方案：** 请前往阿里云百炼控制台，在[模型广场](https://bailian.console.aliyun.com/model/market)的对应模型卡片下方单击**立即申请**发起测试申请。或改用其他模型，例如千问或万相的文生图模型替代 Flux。

模型免费额度已耗尽且不支持付费调用（如 `deepseek-r1-distill-llama-70b`）

**解决方案：** 请改用其他可用模型。

模型已下线

**解决方案：** 若该模型已下线，请在[模型下线机制说明](../../product-updates/release-notes/model-depreciation.md)中确认其下线状态，并改用该文档推荐的替代模型。

使用通用 API Key 调用 Token Plan 专属模型

Token Plan 专属模型（如 `qwen3.8-max-preview`）仅限 Token Plan 订阅用户使用专属 API Key（以 `sk-sp-` 开头）配合 Token Plan 专属 Base URL 调用。使用通用 API Key（以 `sk-` 开头）调用这些模型会返回 403 `access_denied` 错误。

**解决方案：** 请前往阿里云百炼控制台，在**我的订阅**的 API Key 区域获取 Token Plan 专属 API Key 与专属 Base URL，并确认同时更新了两者，具体配置方法请参见[快速开始](../../token-plan-user-guide/token-plan-guide/token-plan-overview.md)。若 API Key 与 Base URL 不匹配（例如专属 API Key 搭配通用 Base URL），将返回 401 鉴权错误，请参见本文档 [401 InvalidApiKey/invalid\_api\_key](#apikey_error)。

<a id="请求的模型不在-api-key-的授权范围内"></a>

<a id="apikey-model-scope-denied"></a>

<a id="access-denied-by-api-key-restrictions"></a>

#### 请求的模型不在 API Key 的授权范围内

AccessDenied/access\_deniedAccess denied by API-Key restrictions.

**原因：** 当前 API Key 配置了**访问模型范围**（自定义权限），请求的模型不在该 Key 允许调用的模型列表中，网关直接拒绝请求并返回 HTTP 403 `access_denied`。

**解决方案：**

-   前往百炼控制台的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 页面，编辑该 API Key 的权限：将**权限**改为**全部**，或在**自定义**权限下将目标模型加入**访问模型范围**的勾选列表。
-   也可以新建一个权限为**全部**的 API Key 后重试。
-   该限制对 OpenAI 兼容接口和 DashScope 原生接口均生效，更换 Base URL 无法绕过；请确认调用时使用的 API Key 具备目标模型的调用权限。

<a id="尚未开通阿里云百炼服务"></a>

<a id="service-not-enabled"></a>

<a id="access-to-model-denied-please-make-sure-you-are-eligible-for-using-the-model"></a>

<a id="d39f809e7ajgg"></a>

<a id="403-accessdenied-unpurchased"></a>

<a id="accessdenied-unpurchased"></a>

#### 尚未开通阿里云百炼服务

AccessDenied.UnpurchasedAccess to model denied. Please make sure you are eligible for using the model.

**原因：**

-   未开通阿里云百炼服务。

**解决方案：** 请参照以下流程开通阿里云百炼服务。

1.  **注册账号**：如果没有阿里云账号，您需要先[注册](https://account.aliyun.com/register/qr_register.htm?oauth_callback=https%3A%2F%2Fbailian.console.aliyun.com%2F%3FapiKey%3D1)阿里云账号。
    
2.  **登录控制台自动开通：**使用**阿里云主账号**或拥有 `AliyunBailianFullAccess` 权限的**RAM 账号**登录[阿里云百炼控制台](https://bailian.console.aliyun.com/)。满足实名认证等使用条件后，系统会自动开通服务，无需单击开通按钮或手动确认。RAM 账号没有开通权限时，请主账号按[阿里云百炼 RAM 权限](https://help.aliyun.com/zh/model-studio/bailian-ram-permission)授予所需权限，然后重新登录并重试调用。
    
    > 如果开通服务时提示“您尚未进行实名认证”，请先进行[实名认证](https://help.aliyun.com/zh/account/verify-your-identity-individual-account)。
    

<a id="无权限调用对应的标准模型或自定义模型"></a>

<a id="model-access-denied-2"></a>

<a id="model-access-denied"></a>

<a id="94a2e01649ylu"></a>

<a id="403-model-accessdenied"></a>

<a id="model-accessdenied"></a>

#### 无权限调用对应的标准模型或自定义模型

Model.AccessDeniedModel access denied.

**解决方案：**

-   **调用标准模型**：使用子业务空间的API-KEY调用标准模型（例如`qwen-plus`）时，子业务空间需具备该模型的调用权限。详见[模型调用授权](https://help.aliyun.com/zh/model-studio/use-workspace)。
-   **调用自定义模型**：自定义模型部署成功后，仅能用其所在业务空间的API-KEY调用，且无需模型调用授权。

<a id="无权限访问应用或者模型"></a>

<a id="a276721df6ze0"></a>

<a id="app-access-denied"></a>

<a id="d4270f908657q"></a>

<a id="403-app-accessdenied"></a>

<a id="app-accessdenied"></a>

#### 无权限访问应用或者模型

App.AccessDeniedApp access denied.

**解决方案：**

-   仔细确认对访问的业务空间和子账号做了访问授权。
-   仔细检查应用是否发布。
-   仔细核实传入的APP ID、API KEY是否正确。
-   如果是Claude Code报错，请使用默认业务空间的API Key。
-   若上述建议都正确，建议刷新数据重新发布再调用，或尝试重新创建智能体。

<a id="无权限访问业务空间的应用或者模型"></a>

<a id="a9c8f3d338mtf"></a>

<a id="workspace-access-denied"></a>

<a id="526f4a5439j5c"></a>

<a id="403-workspace-accessdenied"></a>

<a id="workspace-accessdenied"></a>

#### 无权限访问业务空间的应用或者模型

Workspace.AccessDeniedWorkspace access denied.

**解决方案：**

-   如果调用子业务空间的应用，请参考[业务空间](https://help.aliyun.com/zh/model-studio/call-rag-application-through-api-old#78c7ddbcca64f)。
-   如果调用子业务空间的模型，请参考[子业务空间的模型调用](../../model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。
-   也可改为使用主账号的API KEY，主账号具有所有业务空间的权限。

<a id="调用的模型可能已下线"></a>

<a id="endpoint-access-denied"></a>

<a id="workspace-endpoint-access-denied"></a>

<a id="endpoint-ad-h2"></a>

<a id="403-endpoint-accessdenied"></a>

<a id="error-modules-403-endpoint-accessdenied"></a>

<a id="endpoint-accessdenied"></a>

#### 调用的模型可能已下线

Endpoint.AccessDeniedWorkspace endpoint access denied.

> **说明**
>
> <a id="error-403-endpoint-accessdenied-managed-agents"></a>
>
> <a id="error-403-endpoint-accessdenied-security"></a>
>
> 在 Managed Agents API 和 Security API 中，`Endpoint.AccessDenied` 由网关返回，表示工作空间不存在或没有访问权限。
>
> 调用 Security API 时，先核对[请求域名中的业务空间 ID](#agent-error-400-badrequest-illegalendpoint)，再确认当前 API Key 所属的业务空间与目标空间一致。若在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中找不到该空间，请联系管理员确认空间是否存在及当前账号的访问权限。

<a id="error-403-endpoint-accessdenied-model-apis"></a>

**原因：** 可能调用了已下线的模型（例如`qwen-max-2025-01-25`等历史快照版本）。模型下线后，对应的调用端点不再提供服务，会返回该报错。

**解决方案：**

-   前往[模型下线机制说明](../../product-updates/release-notes/model-depreciation.md)确认所调用的模型是否已下线。
-   若模型已下线，请改用其推荐的替代模型重新调用。

<a id="免费额度已耗尽-无法继续调用模型"></a>

<a id="free-tier-exhausted"></a>

<a id="the-free-tier-of-the-model-has-been-exhausted-if-you-wish-to-continue-access-the-model-on-a-paid-basis-please-disable-the-use-free-tier-only-mode-in-the-management-console"></a>

<a id="a9d20b11c0obu"></a>

<a id="403-allocationquota-freetieronly"></a>

<a id="allocationquota-freetieronly"></a>

#### 免费额度已耗尽，无法继续调用模型

AllocationQuota.FreeTierOnlyThe free tier of the model has been exhausted. If you wish to continue access the model on a paid basis, please disable the "use free tier only" mode in the management console.

**原因一：**全新未认证用户免费额度用尽后发起请求。

**解决方案：**[认证](https://myaccount.console.aliyun.com/cert-info)并充值后再进行调用。

**原因二：**用户开启了[免费额度用完即停](../test-1/new-free-quota.md#d1cb80ac11i92)，且免费额度耗尽后发起请求。

> 控制台显示的免费额度为分钟级更新（需手动刷新页面）。

**解决方案：**

-   如需继续以付费方式调用，可随时关闭[免费额度用完即停](../test-1/new-free-quota.md#d1cb80ac11i92)开关，无需等到免费额度用完；关闭后即可按量付费继续调用。
-   若在使用 Coding Plan 时遇到此问题，通常是配置错误所致。Coding Plan 需要配置专属的 Base URL 和 [API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)，详情请参见[Coding Plan快速开始](https://help.aliyun.com/zh/model-studio/coding-plan-quickstart)。
-   关闭开关后仍报错，或控制台显示已有额度但调用仍被拒绝时，请检查 **API Key** 是否发生变动或失效，建议重置 API Key 或新建 Key 后重新测试。
-   若控制台的调用记录中没有对应请求，可能是请求未到达服务端，请检查客户端插件配置或本地网络连接是否正常。

<a id="文件不可下载"></a>

<a id="agent-error-403-11900007"></a>

<a id="11900007"></a>

#### 文件不可下载

11900007

**适用范围：** Sandbox API

<a id="无操作权限"></a>

<a id="agent-error-403-forbidden"></a>

<a id="forbidden"></a>

#### 无操作权限

FORBIDDEN

**适用范围：** RAG API

**处理建议：** 核对本次调用的业务空间、目标知识库和操作类型。如果能查询但不能修改，请管理员检查当前账号对目标资源的写入权限。

<a id="欠费停服"></a>

<a id="agent-message-403-accountoverdue-parsex"></a>

<a id="service-suspended-due-to-unpaid-fees"></a>

<a id="agent-error-403-accountoverdue"></a>

<a id="accountoverdue"></a>

#### 欠费停服

AccountOverdueService suspended due to unpaid fees

**适用范围：** ParseX API

**处理建议：** 使用本次调用所属的阿里云账号登录[费用与成本](https://usercenter2.aliyun.com/home)，结清欠费。如果账单已结清但仍提示停服，请提供缴费时间和请求 ID，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="404-资源未找到或不支持"></a>

<a id="http-404"></a>

<a id="404"></a>

## 404 资源未找到或不支持

<a id="当前模型暂不支持-batch-调用-或者可能存在模型名称拼写错误"></a>

<a id="6ef4755005yut"></a>

<a id="the-provided-model-xxx-is-not-supported-by-the-batch-api"></a>

<a id="8f3300113cbrz"></a>

<a id="404-modelnotfound-model-not-found"></a>

<a id="modelnotfound-model-not-found"></a>

#### 当前模型暂不支持 Batch 调用，或者可能存在模型名称拼写错误

ModelNotFound/ model\_not\_foundThe provided model xxx is not supported by the Batch API.

**解决方案：** 请参考[OpenAI兼容-Batch（文件输入）](../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)，确认支持 Batch调用的模型及其正确名称。

<a id="当前访问的模型不存在-或您还未开通阿里云百炼服务"></a>

<a id="30d9dfb7f82dh"></a>

<a id="model-can-not-be-found-the-model-xxx-does-not-exist-the-model-xxx-does-not-exist-or-you-do-not-have-access-to-it"></a>

#### 当前访问的模型不存在，或您还未开通阿里云百炼服务

ModelNotFound/ model\_not\_foundModel can not be found. / The model xxx does not exist. / The model xxx does not exist or you do not have access to it.

**解决方案：**

-   请对照[模型列表](models.md)中的模型名称，检查您输入的模型名称（参数`model`的取值）是否正确。
    
-   请前往[模型广场](https://bailian.console.aliyun.com/model/market)开通模型服务。
    
-   如果您通过国际站 API 端点（如 `{WorkspaceId}.us-east-1.maas.aliyuncs.com`）发起调用，请注意不同地域可用的模型列表不同。调用前请确认目标模型是否在该地域可用。
    
-   如果您使用**专属部署端点**调用模型，出现 ModelNotFound 时还需检查以下两点：
    
    1.  **确认使用部署名称**：专属部署端点的 `model` 参数应填写部署名称（model code），而非模型名称。部署名称可在百炼控制台的**专属部署**页面查看，格式类似 `qwen3.5-flash-2026-02-23-9439a8e1eafa`。使用模型名称调用专属部署端点，或在标准 API 端点上使用部署名称，均会返回 `model_not_found`。
    2.  **区分调用方式**：通用调用使用标准 API 端点和模型名称，专属部署调用使用专属部署端点 URL 和部署名称，两者不可混用。通用调用与专属部署调用的 API-KEY 也可能不同，混用会导致 `invalid_api_key` 认证错误。

<a id="当前模型不支持以-openai-兼容方式接入"></a>

<a id="fed580e231sl6"></a>

<a id="unsupported-model-xxx-for-openai-compatibility-mode"></a>

<a id="fc28915aee15i"></a>

<a id="404-model-not-supported"></a>

<a id="model-not-supported"></a>

#### 当前模型不支持以 OpenAI 兼容方式接入

model\_not\_supportedUnsupported model xxx for OpenAI compatibility mode.

**解决方案：** 按报错中的模型 ID 找到对应的 API 参考，使用 DashScope 原生接口的请求地址和请求体重新调用。例如，使用 [DashScope 文本生成接口](../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)时，将 `messages` 放入 `input` 对象。若客户端只支持 OpenAI 兼容接口，请换用支持该接口的模型。

<a id="工作空间不存在"></a>

<a id="e6f1849a80fct"></a>

<a id="workspace-can-not-be-found"></a>

<a id="f90c423862gfc"></a>

<a id="404-workspacenotfound"></a>

<a id="workspacenotfound"></a>

#### 工作空间不存在

WorkSpaceNotFoundWorkSpace can not be found.

**解决方案：**请确认 Base URL 中填写的 {WorkspaceId} 正确。{WorkspaceId} 为您的百炼业务空间 ID，可在[业务空间管理](https://bailian.console.aliyun.com/settings/workspace)页面查看。如仍报错，请确认您的账号是该业务空间的成员。

<a id="要查询或操作的资源不存在"></a>

<a id="8d96fac71dv3x"></a>

<a id="not-found"></a>

<a id="d9beba50faz5m"></a>

<a id="404-notfound"></a>

<a id="notfound"></a>

#### 要查询或操作的资源不存在

NotFoundNot found!

**原因：**

-   要查询/操作的资源不存在。
-   使用定制热词时，传入的热词ID无效或对应热词不存在。

**解决方案：**

-   请检查要查询/操作的资源ID是否错误。
-   检查热词ID是否正确并参照API文档按照正确的方式进行调用。

<a id="使用fun-music模型时-访问的服务地址不存在"></a>

<a id="e3f7a4b8c5w8u"></a>

<a id="request-path-not-found"></a>

#### 使用Fun-Music模型时，访问的服务地址不存在

NotFoundRequest path not found.

**解决方案：** 请检查接口路径是否正确及是否存在异常字符。

<a id="智能体不存在"></a>

<a id="agent-error-404-agent-001"></a>

<a id="agent-message-404-agent-001-managed-agents"></a>

<a id="agent-001"></a>

#### 智能体不存在

AGENT\_001

**适用范围：** Managed Agents API

<a id="文件不存在"></a>

<a id="agent-error-404-11900006"></a>

<a id="11900006"></a>

#### 文件不存在

11900006

**适用范围：** Sandbox API

<a id="文件不存在或正在内容校验-暂不可用"></a>

<a id="agent-error-404-11900023"></a>

<a id="11900023"></a>

#### 文件不存在或正在内容校验，暂不可用

11900023

**适用范围：** Sandbox API

<a id="知识库不存在"></a>

<a id="agent-error-404-kb-not-found"></a>

<a id="kb-not-found"></a>

#### 知识库不存在

KB\_NOT\_FOUND

**适用范围：** RAG API

**处理建议：** 在当前业务空间[查询知识库列表](../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)，复制目标知识库的 ID，替换请求中的值。如果列表中没有该知识库，请先核对业务空间。

<a id="文档不存在"></a>

<a id="agent-error-404-document-not-found"></a>

<a id="document-not-found"></a>

#### 文档不存在

DOCUMENT\_NOT\_FOUND

**适用范围：** RAG API

**处理建议：** 在目标知识库中[查询文档列表](../../application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)，核对请求中的文档 ID 是否属于该知识库。如果刚刚导入文档，请先[查询导入任务状态](../../application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。

<a id="数据源不存在"></a>

<a id="agent-error-404-data-source-not-found"></a>

<a id="data-source-not-found"></a>

#### 数据源不存在

DATA\_SOURCE\_NOT\_FOUND

**适用范围：** RAG API

**处理建议：** 在目标知识库中检查数据源是否仍然存在。如果已重新关联数据源，请核对同步任务中保存的 ID，将旧 ID 更新为当前数据源的 ID。

<a id="405-不支持的请求方法"></a>

<a id="http-405"></a>

## 405 不支持的请求方法

<a id="请求方法不支持"></a>

<a id="agent-error-405-405"></a>

<a id="agent-message-405-405-security"></a>

<a id="405-2"></a>

<a id="405"></a>

#### 请求方法不支持

405

**适用范围：** Security API

**解决方案：** 对照实际请求检查 HTTP 方法和路径。[查询告警列表](../../application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md#h-secapi-alerts-endpoint)使用 `GET /agent_logs`，[导出告警](../../application-api-reference/security-api-guide/security-api-policies/security-api-export.md)使用 `POST /export_agent_logs`。若在浏览器地址栏直接打开导出地址，发出的是 GET 请求，请按导出接口示例改用 POST，在请求体的 `params` 字段中传入序列化后的查询参数字符串。

<a id="409-资源冲突或结果未就绪"></a>

<a id="http-409"></a>

<a id="409"></a>

## 409 资源冲突或结果未就绪

<a id="已存在重名的部署实例"></a>

<a id="effbdef3f9p2u"></a>

<a id="model-instance-xxx-already-exists-please-specify-a-suffix"></a>

<a id="eb97278096enw"></a>

<a id="409-conflict"></a>

<a id="conflict"></a>

#### 已存在重名的部署实例

ConflictModel instance xxx already exists, please specify a suffix.

**解决方案：**为部署的模型指定不同的后缀名。

<a id="知识库名称已存在"></a>

<a id="agent-error-409-kb-name-conflict"></a>

<a id="kb-name-conflict"></a>

#### 知识库名称已存在

KB\_NAME\_CONFLICT

**适用范围：** RAG API

**处理建议：** 先[查询知识库列表](../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。如果要使用已有知识库，请直接使用它的 ID。如果要创建另一个知识库，请改用未被占用的名称。

<a id="任务未完成-结果尚未就绪"></a>

<a id="agent-message-409-resultnotready-parsex"></a>

<a id="retrieve-result-if-job-is-not-completed"></a>

<a id="agent-error-409-resultnotready"></a>

<a id="resultnotready"></a>

#### 任务未完成，结果尚未就绪

ResultNotReadyRetrieve result if job is not completed.

**适用范围：** ParseX API

**处理建议：** 收到 `ResultNotReady` 时，任务尚未完成。继续使用原 `biz_id` 调用对应的结果端点。

<a id="413-文件或请求体过大"></a>

<a id="http-413"></a>

<a id="413"></a>

## 413 文件或请求体过大

<a id="文件超过大小上限"></a>

<a id="agent-error-413-11900008"></a>

<a id="11900008"></a>

#### 文件超过大小上限

11900008

**适用范围：** Sandbox API

<a id="multipart-请求体超过-50-mb"></a>

<a id="agent-error-413-requestentitytoolarge"></a>

<a id="requestentitytoolarge"></a>

#### multipart 请求体超过 50 MB

RequestEntityTooLarge

**适用范围：** Sandbox API

<a id="415-不支持的媒体类型"></a>

<a id="http-415"></a>

<a id="415"></a>

## 415 不支持的媒体类型

Sandbox API 中，表示文件类型不支持，或请求体不是 `multipart/form-data`。

<a id="文件类型不被允许"></a>

<a id="agent-error-415-11900014"></a>

<a id="11900014"></a>

#### 文件类型不被允许

11900014

**适用范围：** Sandbox API

<a id="视频格式不支持"></a>

<a id="agent-error-415-11900019"></a>

<a id="11900019"></a>

#### 视频格式不支持

11900019

**适用范围：** Sandbox API

<a id="429-限流-额度或计费限制"></a>

<a id="http-429"></a>

<a id="429"></a>

## 429 限流、额度或计费限制

<a id="接口调用触发限流"></a>

<a id="86886acaa2hce"></a>

<a id="requests-throttling-triggered"></a>

<a id="5ca0afb383zeh"></a>

<a id="429-throttling"></a>

<a id="throttling"></a>

#### 接口调用触发限流

ThrottlingRequests throttling triggered.

**解决方案：** 请降低调用频率或稍后重试。

<a id="资源的创建触发平台限制"></a>

<a id="d2b66090a4yee"></a>

<a id="too-many-fine-tune-job-in-running-please-retry-later-only-20-fine-tune-job-in-running-or-succeeded-allowed-per-user"></a>

#### 资源的创建触发平台限制

ThrottlingToo many fine-tune job in running, please retry later. / Only 20 fine-tune job in running or succeeded allowed per user.

**解决方案：** 可以删除不再使用的模型。如需提高并发量或保留更多模型，请联系商务经理进行申请提额。

<a id="请求过多触发限流"></a>

<a id="f8f289b6f1f7t"></a>

<a id="too-many-requests-in-route-please-try-again-later"></a>

#### 请求过多触发限流

ThrottlingToo many requests in route. Please try again later.

**解决方案：**请稍后重试。

<a id="客户端可用的所有模型均触发限流"></a>

<a id="all-models-rate-limited"></a>

<a id="all-models-are-temporarily-rate-limited-please-try-again-in-a-few-minutes"></a>

#### 客户端可用的所有模型均触发限流

ThrottlingAll models are temporarily rate-limited. Please try again in a few minutes.

**原因：** 当使用 Coding Plan 等通过客户端（如 Claude Code）调用多个模型的场景时，若所有可用模型均触发 429 限流，客户端会聚合返回此提示。底层对应的百炼服务端错误码为 Throttling.RateQuota 或 Throttling.AllocationQuota。

**解决方案：**

-   等待数分钟后重试，限流会自动解除。
-   降低请求并发数，避免短时间内发送过多请求。
-   如需更高调用频率，可参考[限流](rate-limit.md)申请提额。

<a id="调用频率-rps-rpm-触发限流"></a>

<a id="rate_limit"></a>

<a id="you-have-exceeded-your-request-limit-requests-rate-limit-exceeded-please-try-again-later-you-exceeded-your-current-requests-list"></a>

<a id="5ed5532c85ckv"></a>

<a id="429-throttling-ratequota-limitrequests-limit-requests-resourceexhausted-too-many-requests"></a>

<a id="throttling-ratequota-limitrequests-limit-requests-resourceexhausted-too-many-requests"></a>

#### 调用频率（RPS/RPM）触发限流

Throttling.RateQuota/LimitRequests/limit\_requests/ResourceExhausted/Too many requestsYou have exceeded your request limit./Requests rate limit exceeded, please try again later. /You exceeded your current requests list.

**解决方案：** 请参考[限流](rate-limit.md)，控制调用频率。如需提升调用频率上限，请联系商务经理申请。

**说明：** 若单次调用即返回 429，请检查请求头是否设置了 `X-DashScope-Async: enable`。部分模型（如 `qwen-image-3.0-pro`）不支持异步调用，设置该请求头时即使单次请求也会返回 429。请移除 `X-DashScope-Async` 请求头，或将其值设为 `disable`，然后使用同步调用重试。详情请参见[不支持异步调用](#65b6af3dafigq)。

<a id="调用频率骤增触发系统稳定性保护"></a>

<a id="ab8a2d94ec57g"></a>

<a id="request-rate-increased-too-quickly-to-ensure-system-stability-please-adjust-your-client-logic-to-scale-requests-more-smoothly-over-time"></a>

<a id="6d23103c75skz"></a>

<a id="429-throttling-burstrate-limit-burst-rate"></a>

<a id="throttling-burstrate-limit-burst-rate"></a>

#### 调用频率骤增触发系统稳定性保护

Throttling.BurstRate/limit\_burst\_rateRequest rate increased too quickly. To ensure system stability, please adjust your client logic to scale requests more smoothly over time.

**原因：**在未达到限流条件时，调用频率骤增，触发系统稳定性保护机制。

**解决方案：**建议优化客户端调用逻辑，采用平滑请求策略（如匀速调度、指数退避或请求队列缓冲），将请求均匀分散在时间窗口内，避免瞬时高峰。如需提升调用频率上限，请联系商务经理申请。

<a id="每秒钟或每分钟消耗token数-tps-tpm-触发限流"></a>

<a id="token_limit"></a>

<a id="allocated-quota-exceeded-please-increase-your-quota-limit-you-exceeded-your-current-quota-please-check-your-plan-and-billing-details"></a>

<a id="02f52a91cb53j"></a>

<a id="429-throttling-allocationquota-insufficient-quota"></a>

<a id="throttling-allocationquota-insufficient-quota"></a>

#### 每秒钟或每分钟消耗Token数（TPS/TPM）触发限流

Throttling.AllocationQuota/insufficient\_quotaAllocated quota exceeded, please increase your quota limit./ You exceeded your current quota, please check your plan and billing details.

**解决方案：** 前往[限流](rate-limit.md)文档查看模型限流条件并调整调用策略；如果默认额度无法满足业务需求，请联系商务经理申请提额。

> 可参考[FAQ](rate-limit.md#d1688da3e3egs)避免触发限流。

<a id="batch请求过多触发限流"></a>

<a id="ad754f35c4dj2"></a>

<a id="too-many-requests-batch-requests-are-being-throttled-due-to-system-capacity-limits-please-try-again-later"></a>

#### Batch请求过多触发限流

Throttling.AllocationQuota/insufficient\_quotaToo many requests. Batch requests are being throttled due to system capacity limits. Please try again later.

**解决方案：**

-   **使用 Batch Chat 时**，稍后重试一条收到限流报错的请求。若请求成功，再分批重试其余被限流的请求。若仍触发限流，请延长重试间隔。
-   **使用 Batch File 时**，若已获得任务 ID，请先[查询原任务状态](../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md#260688ec05utl)，避免重复提交。若确认任务未受理，请稍后再提交。

<a id="免费额度已到期或耗尽-且该模型暂不支持按量计费"></a>

<a id="2c77a3ab9244i"></a>

<a id="free-allocated-quota-exceeded-2"></a>

#### 免费额度已到期或耗尽，且该模型暂不支持按量计费

Throttling.AllocationQuota/insufficient\_quotaFree allocated quota exceeded.

**解决方案：** 使用其它模型替换，例如：千问Audio模型额度耗尽，可使用[非实时（Qwen-Omni）](../model-experience/omni-modal/qwen-omni.md)模型。

<a id="使用qwen-tts声音复刻时-超过主账号可用的音色数目上限-2"></a>

<a id="fef6888787hzq"></a>

<a id="maximum-voice-clone-voice-limit-exceeded"></a>

#### 使用Qwen-TTS声音复刻时，超过主账号可用的音色数目上限

Throttling.AllocationQuota/insufficient\_quotaMaximum voice-clone voice limit exceeded.

**解决方案：** 请[删除](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-cloning)一部分音色。

<a id="当前并发请求数超出平台动态分配的上限"></a>

<a id="throttling-concurrency-h3"></a>

<a id="too-many-concurrent-requests"></a>

<a id="throttling-concurrency-h2"></a>

<a id="429-throttling-concurrency"></a>

<a id="throttling-concurrency"></a>

#### 当前并发请求数超出平台动态分配的上限

Throttling.ConcurrencyToo many concurrent requests.

**解决方案：** 等待片刻后重试即可。平台会根据整体资源负载动态调整并发上限，高峰时段可能触发此限制。如需提升并发请求数上限，请联系商务经理申请。

<a id="网络资源目前处于过载状态-暂时无法处理您的请求"></a>

<a id="throttling-service-overloaded-msg"></a>

<a id="internalerror-algo-an-error-occurred-in-model-serving-error-message-is-too-many-requests"></a>

<a id="throttling-service-overloaded"></a>

<a id="429-throttling-serviceoverloaded"></a>

<a id="throttling-serviceoverloaded"></a>

#### 网络资源目前处于过载状态，暂时无法处理您的请求

Throttling.ServiceOverloadedInternalError.Algo: An error occurred in model serving, error message is: \[Too many requests.\]

**解决方案：** 请稍后再试。

<a id="网络资源目前处于饱和状态-暂时无法处理您的请求"></a>

<a id="throttling-resource-exhausted-msg"></a>

<a id="internalerror-algo-an-error-occurred-in-model-serving-error-message-is-too-many-requests-2"></a>

<a id="throttling-resource-exhausted"></a>

<a id="429-throttling-resourceexhausted"></a>

<a id="throttling-resourceexhausted"></a>

#### 网络资源目前处于饱和状态，暂时无法处理您的请求

Throttling.ResourceExhaustedInternalError.Algo: An error occurred in model serving, error message is: \[Too many requests.\]

**解决方案：** 请稍后再试。

<a id="业务空间未订购"></a>

<a id="5b71f88164esm"></a>

<a id="commodity-has-not-purchased-yet"></a>

<a id="21660e7f18lo0"></a>

<a id="429-commoditynotpurchased"></a>

<a id="commoditynotpurchased"></a>

#### 业务空间未订购

CommodityNotPurchasedCommodity has not purchased yet.

**解决方案：** 请先订购业务空间服务。

<a id="业务空间预付费账单到期"></a>

<a id="4884b2a2c3xem"></a>

<a id="the-prepaid-bill-is-overdue"></a>

<a id="a6077d9e71ljf"></a>

<a id="429-prepaidbilloverdue"></a>

<a id="prepaidbilloverdue"></a>

#### 业务空间预付费账单到期

PrepaidBillOverdueThe prepaid bill is overdue.

<a id="模型推理商品已失效"></a>

<a id="23bb8a9992qix"></a>

<a id="the-postpaid-bill-is-overdue"></a>

<a id="187530dff3ojs"></a>

<a id="429-postpaidbilloverdue"></a>

<a id="postpaidbilloverdue"></a>

#### 模型推理商品已失效

PostpaidBillOverdueThe postpaid bill is overdue.

<a id="您在预算管理中设置的预算额度已用尽-且开启了-达预算即停"></a>

<a id="budget-exhausted-msg"></a>

<a id="the-budget-configured-in-budget-management-has-been-exhausted-you-will-be-unable-to-make-further-api-calls-until-the-budget-limit-is-increased-or-reset"></a>

<a id="budget-exhausted"></a>

<a id="429-budgetlimitexceeded"></a>

<a id="budgetlimitexceeded"></a>

#### 您在预算管理中设置的预算额度已用尽，且开启了“达预算即停”

BudgetLimitExceededThe budget configured in Budget Management has been exhausted. You will be unable to make further API calls until the budget limit is increased or reset.

**解决方案：** 在[预算管理](https://bailian.console.aliyun.com/cn-beijing/costing-balance/budget)页面提高预算额度或关闭“达预算即停”，即可恢复调用。

> **警告**
>
> 服务停止存在一定延迟，延迟时段内产生的费仍将正常收取。若已达预算阈值触发停机后，又发放了免费额度，停机不会自动恢复，需手动调整预算阈值。

**相关文档：** [预算管理](../test-1/budget-management.md)

<a id="超出租户配额"></a>

<a id="agent-error-429-quota-exceeded"></a>

<a id="quota-exceeded"></a>

#### 超出租户配额

QUOTA\_EXCEEDED

**适用范围：** RAG API

**处理建议：** 如果错误消息未指出哪项配额已用尽，请提供本次操作、接口名称和响应中的 `request_id`，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)核实具体配额和恢复方式。

<a id="接口限流"></a>

<a id="agent-error-429-rate-limited"></a>

<a id="rate-limited"></a>

#### 接口限流

RATE\_LIMITED

**适用范围：** RAG API

**处理建议：** 对照 [RAG API 限流规则](../../application-api-reference/rag-api/rag-api-rate-limits.md)检查本次调用的接口。管理或导入请求过于集中时，请分批发送。检索与问答并发达到上限时，请等已发出的请求完成后再补发。如果响应带有 `Retry-After`，请按该值等待。否则可依次间隔 1、2、4 秒重试。

<a id="430-音频文件异常"></a>

<a id="http-430"></a>

<a id="430"></a>

## 430 音频文件异常

<a id="cosyvoice声音复刻音频文件解码失败"></a>

<a id="a074390f8decc"></a>

<a id="decoder-audio-file-failed-2"></a>

<a id="af8063ee6cz1q"></a>

<a id="430-audio-decodererror"></a>

<a id="audio-decodererror-2"></a>

#### CosyVoice声音复刻音频文件解码失败

Audio.DecoderErrorDecoder audio file failed.

**解决方案：**建议通过工具（如ffprobe、mediainfo）或命令（如Linux/macOS的file命令）确认音频文件的实际编码格式，以确保符合要求。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="cosyvoice声音复刻音频文件大小超限"></a>

<a id="724c82d84eqig"></a>

<a id="file-too-large"></a>

<a id="33fbadd9e3lk0"></a>

<a id="430-audio-filesizeexceed"></a>

<a id="audio-filesizeexceed"></a>

#### CosyVoice声音复刻音频文件大小超限

Audio.FileSizeExceedFile too large

**解决方案：** 用于声音复刻的音频文件需10M以内。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="cosyvoice声音复刻音频文件采样率不支持"></a>

<a id="3ebbf2edc9tz5"></a>

<a id="file-sample-rate-unsupported-2"></a>

<a id="077dc8bd08klb"></a>

<a id="430-audio-audiorateerror"></a>

<a id="audio-audiorateerror-2"></a>

#### CosyVoice声音复刻音频文件采样率不支持

Audio.AudioRateErrorFile sample rate unsupported

**解决方案：** 采样率设置为16KHz及以上。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="cosyvoice声音复刻音频文件为静音或非静音长度过短-2"></a>

<a id="b5f7b12fd0ela"></a>

<a id="silent-file-unsupported"></a>

<a id="723c061282ofd"></a>

<a id="430-audio-audiosilenterror"></a>

<a id="audio-audiosilenterror-2"></a>

#### CosyVoice声音复刻音频文件为静音或非静音长度过短

Audio.AudioSilentErrorSilent file unsupported.

**解决方案：** 音频时长应尽量控制在 10~15 秒之间，并包含至少一段超过 5 秒的连续语音。

**相关文档：** [CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)

<a id="500-服务处理失败"></a>

<a id="http-500"></a>

<a id="500"></a>

## 500 服务处理失败

<a id="内部错误"></a>

<a id="6a5edac3397ed"></a>

<a id="an-internal-error-has-occured-please-try-again-later-or-contact-service-support"></a>

<a id="bd2637cca0gx8"></a>

<a id="500-internalerror-internal-error"></a>

<a id="internalerror-internal-error"></a>

#### 内部错误

InternalError/internal\_errorAn internal error has occured, please try again later or contact service support.

**解决方案：**

-   如果您使用[（Qwen-Omni）模型](../model-experience/omni-modal/qwen-omni.md)，且所用接口要求流式输出，请设置 `stream=true`。
    
-   如果您使用[CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)，则可能的原因是：
    
    -   音频文件不规范，比如声音本身有问题，有杂音或者声音忽高忽低。请参见[录音操作指南](https://help.aliyun.com/zh/model-studio/recording-guide)录音后重试。
    -   录音文件URL无法访问，请按照[CosyVoice声音复刻/设计API](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)中的说明操作后重试。
    -   录音文件时长过长。尽量选择10~15秒的录音。录音时请确保朗读连贯，并包含至少一段超过 5 秒的连续语音。

<a id="内部算法错误"></a>

<a id="070f11f6b8g7l"></a>

<a id="internal-server-error"></a>

#### 内部算法错误

InternalError/internal\_errorInternal server error!

**解决方案：** 请稍后重试。

<a id="cosyvoice-声音复刻的录音文件预处理失败"></a>

<a id="3c38cea088hsh"></a>

<a id="audio-preprocess-server-error"></a>

#### CosyVoice 声音复刻的录音文件预处理失败

InternalError/internal\_erroraudio preprocess server error

使用[CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)：

**原因：** 音频文件不规范，例如录音有杂音、音量忽高忽低或人声不清晰。

**解决方案：**请参见[录音操作指南](https://help.aliyun.com/zh/model-studio/recording-guide)录音后重试。

**原因：** 录音文件的 URL 无法访问。

**解决方案：**请按照[CosyVoice声音复刻/设计API](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)中的说明操作后重试。

**原因：** 录音时长过长。

**解决方案：**尽量选择10~15秒的录音。录音时请确保朗读连贯，并包含至少一段超过 5 秒的连续语音。

<a id="cosyvoice-复刻录音缺少有效人声或噪声过大"></a>

<a id="febd7a6a526lu"></a>

<a id="request-asr-failed"></a>

#### CosyVoice 复刻录音缺少有效人声或噪声过大

InternalError/internal\_errorrequest asr failed

**原因：**使用[CosyVoice声音复刻](https://help.aliyun.com/zh/model-studio/voice-replica-1)时，音频文件不规范，未包含有效人声或声音不清晰，杂音大。

**解决方案：**请参见[录音操作指南](https://help.aliyun.com/zh/model-studio/recording-guide)录音后重试。

<a id="语音合成中使用的音色不存在"></a>

<a id="b4e2a1c7d9rcs"></a>

<a id="remote-cancelled-grpc-stream"></a>

#### 语音合成中使用的音色不存在

InternalError/internal\_errorRemote cancelled grpc stream.

**解决方案：** 请检查`voice`参数，确保指定了正确的音色名称。可用音色请参见[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)。

<a id="内部错误-2"></a>

<a id="agent-message-500-internalerror-parsex"></a>

<a id="an-internal-error-has-occurred-please-try-again-later"></a>

#### 内部错误

InternalError/internal\_errorAn internal error has occurred, please try again later.

**适用范围：** ParseX API

**处理建议：** 如果已获得 `biz_id`，请先用它[查询原任务状态](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md)。若任务失败，请记录 `biz_id`、`request_id` 和报错时间，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="文件上传失败"></a>

<a id="db9bd442198tm"></a>

<a id="oss-upload-error"></a>

<a id="138a10424ew8f"></a>

<a id="500-internalerror-fileupload"></a>

<a id="internalerror-fileupload"></a>

#### 文件上传失败

InternalError.FileUploadoss upload error.

**解决方案：** 请检查OSS配置和网络。

<a id="生成结果上传失败"></a>

<a id="06735d277azf7"></a>

<a id="failed-to-upload-result"></a>

<a id="2121a68cf3myr"></a>

<a id="500-internalerror-upload"></a>

<a id="internalerror-upload"></a>

#### 生成结果上传失败

InternalError.UploadFailed to upload result.

**解决方案：** 请检查存储配置或稍后重试。

<a id="服务异常"></a>

<a id="6f02ee53cc185"></a>

<a id="inference-internal-error"></a>

<a id="67efd50170pur"></a>

<a id="500-internalerror-algo"></a>

<a id="internalerror-algo"></a>

#### 服务异常

InternalError.Algoinference internal error.

**解决方案：** 请先尝试重试，排除偶发情况。

<a id="模型生成的json数据不合法-无法正常发起工具调用"></a>

<a id="7701da53dex3y"></a>

<a id="expecting-delimiter-line-x-column-xxx-char-xxx"></a>

#### 模型生成的JSON数据不合法，无法正常发起工具调用

InternalError.AlgoExpecting ',' delimiter: line x column xxx (char xxx)

**解决方案：** 检查工具定义中的参数名、类型和必填项，在提示词中明确每个参数的来源。收到工具调用请求后，先确认参数能解析为 JSON，再执行工具。参见[工具调用示例](https://help.aliyun.com/zh/model-studio/function-calling)。

<a id="url请求的响应头信息缺失content-length字段"></a>

<a id="1cdd8405c6l7m"></a>

<a id="missing-content-length-of-multimodal-url"></a>

#### URL请求的响应头信息缺失`Content-Length`字段

InternalError.AlgoMissing Content-Length of multimodal url.

**解决方案：** 检查图片下载响应中是否包含 `Content-Length`。若缺失，请在源站配置中让服务器返回文件的实际字节数，或将图片上传到 OSS 后换用新的公网链接。重新访问该链接，确认响应头中已有 `Content-Length` 后再调用模型。

<a id="accordion-查看-content-length-字段"></a>

查看 Content-Length 字段

1.  在 Chrome 浏览器中打开开发者工具，单击**网络**（Network）。
2.  在浏览器地址栏中输入图片 URL，按回车键。
3.  在请求列表中单击图片请求，选择**标头**（Headers），在**响应标头**（Response Headers）中查找 `Content-Length`。

<a id="模型服务底层服务器出现错误"></a>

<a id="954d7ba104zwb"></a>

<a id="an-error-occurred-in-model-serving-error-message-is-request-rejected-by-inference-engine"></a>

#### 模型服务底层服务器出现错误

InternalError.AlgoAn error occurred in model serving, error message is: \[Request rejected by inference engine!\]

**解决方案：** 请稍后重试。

<a id="算法运行时发生错误"></a>

<a id="207c14c28c7ws"></a>

<a id="an-internal-error-has-occured-during-algorithm-execution"></a>

#### 算法运行时发生错误

InternalError.AlgoAn internal error has occured during algorithm execution.

**解决方案：** 请稍后重试。

<a id="推理发生错误"></a>

<a id="e3af31c4beikv"></a>

<a id="inference-error-inference-error"></a>

#### 推理发生错误

InternalError.AlgoInference error: Inference error.

**解决方案：** 请检查输入的图片文件是否有损坏或检查人物图片的质量（需包含完整清晰的人脸）。

<a id="在使用qwen-mt模型时-messages数组中包含了非-user角色的消息"></a>

<a id="2f8c7576afnj6"></a>

<a id="role-must-be-in-user-assistant"></a>

#### 在使用Qwen-MT模型时，messages数组中包含了非 `user`角色的消息

InternalError.AlgoRole must be in \[user, assistant\]

**解决方案：** 请确保messages数组中仅包含一个元素，且该元素必须是用户消息（User Message）。

<a id="图像或视频预处理出错"></a>

<a id="f8c84e45c65r1"></a>

<a id="embedding-pipeline-error-xxx"></a>

#### 图像或视频预处理出错

InternalError.AlgoEmbedding\_pipeline\_Error: xxx

**解决方案：** 请确认上传的图片或视频及请求代码符合要求后重试。

<a id="服务内部错误"></a>

<a id="a55b6c2005gf7"></a>

<a id="receive-batching-backend-response-failed"></a>

#### 服务内部错误

InternalError.AlgoReceive batching backend response failed!

**解决方案：** 请稍后重试。

<a id="使用fun-music模型时-服务超出并发限制"></a>

<a id="f0a4b1c5d2d5b"></a>

<a id="music-receive-batching-backend-response-failed"></a>

#### 使用Fun-Music模型时，服务超出并发限制

InternalError.Algo\[music\]Receive batching backend response failed!

**解决方案：** 请降低并发请求数量后重试。

<a id="使用fun-music模型时-系统内部未知异常"></a>

<a id="c3d7e4f8a5a8e"></a>

<a id="other-kinds-of-server-error"></a>

#### 使用Fun-Music模型时，系统内部未知异常

InternalError.AlgoOther kinds of server error.

**解决方案：** 建议提供请求ID给技术人员排查。

<a id="内部算法错误-2"></a>

<a id="9e36b3761e59v"></a>

<a id="an-internal-error-has-occured-during-execution-please-try-again-later-or-contact-service-support-algorithm-process-error-inference-error-an-internal-error-occurs-during-computation-please-try-this-model-later"></a>

#### 内部算法错误

InternalError.AlgoAn internal error has occured during execution, please try again later or contact service support. / algorithm process error. / inference error. / An internal error occurs during computation, please try this model later.

**解决方案：** 请稍后重试。

<a id="messages-数组最后一位需为-user-message"></a>

<a id="0e6937c788fpv"></a>

<a id="list-index-out-of-range"></a>

#### messages 数组最后一位需为 User Message

InternalError.Algolist index out of range

**解决方案：** 请调整`messages`数组的顺序，确保最后一个元素是 `{"role": "user", ...}`。

<a id="异步任务提交后-在3小时内未返回结果-导致超时"></a>

<a id="c5e29fcd28pep"></a>

<a id="an-internal-timeout-error-has-occured-during-execution-please-try-again-later-or-contact-service-support"></a>

<a id="1eb7e256d83v3"></a>

<a id="500-internalerror-timeout"></a>

<a id="internalerror-timeout"></a>

#### 异步任务提交后，在3小时内未返回结果，导致超时

InternalError.TimeoutAn internal timeout error has occured during execution, please try again later or contact service support.

**解决方案：** 请检查任务执行情况，或联系技术支持。

<a id="服务端配置异常"></a>

<a id="internal-configuration-h3"></a>

<a id="internal-configuration-error"></a>

<a id="internal-configuration-h2"></a>

<a id="500-internalerror-configuration"></a>

<a id="internalerror-configuration"></a>

#### 服务端配置异常

InternalError.ConfigurationInternal configuration error.

**解决方案：** 请稍后重试，或联系技术支持。

<a id="内容审核服务暂时不可用"></a>

<a id="internal-data-inspection-h3"></a>

<a id="content-moderation-service-unavailable"></a>

<a id="internal-data-inspection-h2"></a>

<a id="500-internalerror-datainspection"></a>

<a id="internalerror-datainspection"></a>

#### 内容审核服务暂时不可用

InternalError.DataInspectionContent moderation service unavailable.

**解决方案：** 内容审核服务暂时不可用。请稍后重试，避免连续发送相同请求。若仍报错，请记录调用的模型、报错时间和[请求 ID](#request-id-faq-title)，便于定位失败的请求。

<a id="翻译处理失败"></a>

<a id="internal-translation-failed-h3"></a>

<a id="translation-failed"></a>

<a id="internal-translation-failed-h2"></a>

<a id="500-internalerror-translationfailed"></a>

<a id="internalerror-translationfailed"></a>

#### 翻译处理失败

InternalError.TranslationFailedTranslation failed.

**解决方案：** 请稍后重试；如仍失败，请检查输入内容或联系技术支持。

<a id="系统错误"></a>

<a id="3e50e0f48doim"></a>

<a id="an-system-error-has-occured-please-try-again-later"></a>

<a id="50347c2acaf8t"></a>

<a id="500-systemerror"></a>

<a id="systemerror"></a>

#### 系统错误

SystemErrorAn system error has occured, please try again later.

**解决方案：** 请稍后重试。若您使用[调用百炼应用](../../application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)，请参照示例代码或说明文档，查看是否代码编写有误，若依然无法确定问题，加入[Spring AI Alibaba官网](https://java2ai.com/?spm=4347728f.638c0b20.0.0.23f87982NTcSMy)最下方提供的DING群，联系开发人员进行定位。

<a id="模型服务调用失败"></a>

<a id="387f609641g32"></a>

<a id="failed-to-request-model-service"></a>

<a id="2a0b5c68fe7wl"></a>

<a id="500-modelservicefailed"></a>

<a id="modelservicefailed"></a>

#### 模型服务调用失败

ModelServiceFailedFailed to request model service.

**解决方案：** 请稍后重试。

<a id="请求超时或语音识别长时间未收到有效音频"></a>

<a id="response-time-out"></a>

<a id="request-timed-out-please-try-again-later-response-timeout-i-o-error-on-post-request-for-https-dashscope-aliyuncs-com-compatible-mode-v1-chat-completions-timeout"></a>

<a id="4b8a2c0eddbn6"></a>

<a id="500-requesttimeout"></a>

<a id="requesttimeout"></a>

#### 请求超时或语音识别长时间未收到有效音频

RequestTimeOutRequest timed out, please try again later. / Response timeout! / I/O error on POST request for "[](https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions)[https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions](https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions)": timeout

**原因：**

-   调用大模型时请求超时，超时报错时间为300秒。
-   使用语音识别（Paraformer）时，长时间未向服务器发送音频或者长时间发送静音音频。
-   调用图像生成或编辑模型时，因图片尺寸较大或处理复杂度较高，处理时间超出限制。

**解决方案：**

-   通过流式输出方式发起请求，具体操作请参见[流式输出](../model-experience/text-generation-model/stream.md)。
-   将请求参数`heartbeat`设为`true`或及时结束识别任务。
-   调用图像模型时，可尝试降低图片分辨率、简化编辑需求，或稍后重试。

> 调用千问模型时，响应体中会将已生成的内容返回，不再报超时错误。详情请参见[文本生成](../model-experience/text-generation-model/text-generation.md#11241147efwpm)。

<a id="使用fun-music模型时-内部执行超时"></a>

<a id="c7d1e8f2a9a2y"></a>

<a id="response-stream-timeout"></a>

<a id="b6c0d7e1f8z1x"></a>

<a id="500-responsetimeout"></a>

<a id="responsetimeout"></a>

#### 使用Fun-Music模型时，内部执行超时

ResponseTimeoutResponse stream timeout

**解决方案：** 建议进行重试调用。

<a id="插件调用失败"></a>

<a id="fd04ab20262zm"></a>

<a id="failed-to-invoke-plugin"></a>

<a id="798a834394yx9"></a>

<a id="500-invokepluginfailed"></a>

<a id="invokepluginfailed"></a>

#### 插件调用失败

InvokePluginFailedFailed to invoke plugin.

**解决方案：** 请检查插件配置和可用性。

<a id="应用流程处理失败"></a>

<a id="9fe3b91164ads"></a>

<a id="failed-to-proceed-application-request"></a>

<a id="ec69a32d2bkut"></a>

<a id="500-appprocessfailed"></a>

<a id="appprocessfailed"></a>

#### 应用流程处理失败

AppProcessFailedFailed to proceed application request.

**解决方案：** 请检查应用配置和流程节点。

<a id="调用改写prompt的大模型失败"></a>

<a id="260bd75c37rnk"></a>

<a id="failed-to-rewrite-content-for-prompt"></a>

<a id="8bd8508b625me"></a>

<a id="500-rewritefailed"></a>

<a id="rewritefailed"></a>

#### 调用改写prompt的大模型失败

RewriteFailedFailed to rewrite content for prompt.

**解决方案：** 请稍后重试。

<a id="文档检索失败"></a>

<a id="51d8b6e392t7f"></a>

<a id="failed-to-retrieve-data-from-documents"></a>

<a id="24da98fcb7uil"></a>

<a id="500-retrivalfailed"></a>

<a id="retrivalfailed"></a>

#### 文档检索失败

RetrivalFailedFailed to retrieve data from documents.

**解决方案：** 在应用关联的知识库中用同一问题测试检索。如果检索失败，请检查文档是否导入成功、索引是否可用。如果能返回结果，请核对应用关联的知识库和检索条件。

<a id="文件上传失败-2"></a>

<a id="agent-error-500-11900001"></a>

<a id="11900001"></a>

#### 文件上传失败

11900001

**适用范围：** Sandbox API

<a id="嵌入服务异常"></a>

<a id="agent-error-500-embedding-failed"></a>

<a id="embedding-failed"></a>

#### 嵌入服务异常

EMBEDDING\_FAILED

**适用范围：** RAG API

**处理建议：** 导入文档时，请先[查看原任务状态](../../application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。查询类请求可按 [RAG API 重试策略](../../application-api-reference/rag-api/rag-api-errors.md#h-ragapi-errors-retry)重试。若仍失败，请提供知识库 ID 和 `request_id`，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="处理引擎内部错误"></a>

<a id="agent-message-500-processingfailed-parsex"></a>

<a id="an-internal-error-occurred-in-the-processing-engine"></a>

<a id="agent-error-500-processingfailed"></a>

<a id="processingfailed"></a>

#### 处理引擎内部错误

ProcessingFailedAn internal error occurred in the processing engine.

**适用范围：** ParseX API

**处理建议：** 如果已获得 `biz_id`，请先用它[查询原任务状态](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md)。若任务失败，请记录 `biz_id`、`request_id` 和报错时间，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="处理超时"></a>

<a id="agent-message-500-processingtimeout-parsex"></a>

<a id="the-processing-timed-out"></a>

<a id="agent-error-500-processingtimeout"></a>

<a id="processingtimeout"></a>

#### 处理超时

ProcessingTimeoutThe processing timed out.

**适用范围：** ParseX API

**处理建议：** 如果已获得 `biz_id`，请先用它[查询原任务状态](../../application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md)。若任务失败，请记录 `biz_id`、`request_id` 和报错时间，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="批量处理失败"></a>

<a id="agent-message-500-batchprocessingfailed-parsex"></a>

<a id="the-batch-processing-failed"></a>

<a id="agent-error-500-batchprocessingfailed"></a>

<a id="batchprocessingfailed"></a>

#### 批量处理失败

BatchProcessingFailedThe batch processing failed.

**适用范围：** ParseX API

**处理建议：** 核对[批量任务响应](../../application-api-reference/api-overview/document-parsing/parse-submit.md)中的 `data.biz_id_list`。用各子任务的 `biz_id` 查询结果，保留已成功的文件。对于未返回 `biz_id` 的文件，请根据该项的 `code` 和 `message` 排查后再单独提交。

<a id="写入客户-oss-失败"></a>

<a id="agent-message-500-customerosswritefailed-parsex"></a>

<a id="failed-to-write-to-the-customer-oss"></a>

<a id="agent-error-500-customerosswritefailed"></a>

<a id="customerosswritefailed"></a>

#### 写入客户 OSS 失败

CustomerOssWriteFailedFailed to write to the customer OSS.

**适用范围：** ParseX API

**处理建议：** 按 [ParseX 接入 OSS 的要求](../../application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md)核对目标 Bucket、存储路径和写入权限。修复后，请保留原任务 ID，联系技术支持确认能否重新写入结果。

<a id="网络资源目前处于饱和状态-暂时无法处理您的请求-2"></a>

<a id="system_limit"></a>

<a id="too-many-requests-your-requests-are-being-throttled-due-to-system-capacity-limits-please-try-again-later"></a>

<a id="16863964ceyeb"></a>

<a id="500-503-serviceunavailable"></a>

<a id="http-500-503"></a>

<a id="serviceunavailable"></a>

#### 网络资源目前处于饱和状态，暂时无法处理您的请求

ServiceUnavailableToo many requests. Your requests are being throttled due to system capacity limits. Please try again later.

**解决方案：** 请稍后再进行尝试。

<a id="502-上游服务异常"></a>

<a id="http-502"></a>

<a id="502"></a>

## 502 上游服务异常

<a id="数据源连接失败"></a>

<a id="agent-error-502-sync-source-unreachable"></a>

<a id="sync-source-unreachable"></a>

#### 数据源连接失败

SYNC\_SOURCE\_UNREACHABLE

**适用范围：** RAG API

**处理建议：** 检查数据源的连接地址和授权是否仍有效。修复连接后，先[查看原同步任务状态](../../application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)，确认哪些文档尚未同步，再补交这些文档。

<a id="503-服务不可用"></a>

<a id="http-503"></a>

<a id="503"></a>

## 503 服务不可用

<a id="网络资源目前处于饱和状态-暂时无法处理您的请求-3"></a>

<a id="503-system-limit"></a>

<a id="too-many-requests-your-requests-are-being-throttled-due-to-system-capacity-limits-please-try-again-later-2"></a>

<a id="503-serviceunavailable"></a>

<a id="serviceunavailable-2"></a>

#### 网络资源目前处于饱和状态，暂时无法处理您的请求

ServiceUnavailableToo many requests. Your requests are being throttled due to system capacity limits. Please try again later.

**解决方案：** 请稍后再进行尝试。

<a id="模型暂时无法提供服务"></a>

<a id="0f85dfe140sfm"></a>

<a id="model-is-unavailable-please-try-again-later"></a>

<a id="6ed2afd626wdv"></a>

<a id="503-modelunavailable"></a>

<a id="modelunavailable"></a>

#### 模型暂时无法提供服务

ModelUnavailableModel is unavailable, please try again later.

**解决方案：** 请稍后重试。

<a id="服务配额耗尽"></a>

<a id="agent-message-503-servicequotaexhausted-parsex"></a>

<a id="the-service-quota-is-exhausted"></a>

<a id="agent-error-503-servicequotaexhausted"></a>

<a id="servicequotaexhausted"></a>

#### 服务配额耗尽

ServiceQuotaExhaustedThe service quota is exhausted.

**适用范围：** ParseX API

**处理建议：** 记录使用的 ParseX 接口、报错时间和 `request_id`，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)确认哪项服务配额已用尽。

<a id="云安全服务异常"></a>

<a id="agent-error-503-12000093"></a>

<a id="12000093"></a>

#### 云安全服务异常

12000093

**适用范围：** Security API

**处理建议：** 云安全服务暂时不可用，请稍后重试。若仍报错，请记录接口路径、报错时间和响应中的 `request_id`。

<a id="告警查询失败"></a>

<a id="agent-error-503-12000094"></a>

<a id="12000094"></a>

#### 告警查询失败

12000094

**适用范围：** Security API

**处理建议：** 稍后按相同的筛选条件重新查询告警。若仍失败，请记录查询条件和响应中的 `request_id`。

<a id="504-网关超时"></a>

<a id="http-504"></a>

<a id="504"></a>

## 504 网关超时

<a id="服务端下载-fileurl-指向的输入文件超时"></a>

<a id="gateway-timeout-input-download-h3"></a>

<a id="input-file-download-timed-out"></a>

<a id="gateway-timeout-input-download-h2"></a>

<a id="504-gatewaytimeout-inputdownload"></a>

<a id="gatewaytimeout-inputdownload"></a>

#### 服务端下载 `fileUrl` 指向的输入文件超时

GatewayTimeout.InputDownloadInput file download timed out.

**解决方案：** 请检查 URL 可访问性、文件大小及所在服务的网络状况，或改用更稳定的下载地址后重试。

<a id="检索超时"></a>

<a id="agent-error-504-retrieval-timeout"></a>

<a id="retrieval-timeout"></a>

#### 检索超时

RETRIEVAL\_TIMEOUT

**适用范围：** RAG API

**处理建议：** [单库检索](../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md#kb-in-rerank_top_n)时，可先调小 `rerank_top_n`，并检查重排模型的响应时间。按 [RAG API 重试策略](../../application-api-reference/rag-api/rag-api-errors.md#h-ragapi-errors-retry)，504 超时最多重试 2 次。若仍超时，请提供知识库 ID 和 `request_id`，[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)。

<a id="sdk-连接与其他错误"></a>

<a id="http-status-unspecified"></a>

## SDK、连接与其他错误

以下按 SDK 异常、连接问题及其他调用场景列出错误信息。请匹配完整错误信息，并按对应条目排查；WebSocket 关闭码与 HTTP 状态码是不同的标识。

<a id="本地网络问题-通常是因为开启了代理"></a>

<a id="5c18c53576jsp"></a>

<a id="connection-error"></a>

<a id="4fbf7d70ffjab"></a>

<a id="apiconnectionerror-客户端网络异常-服务端未返回状态码"></a>

#### 本地网络问题，通常是因为开启了代理

APIConnectionError（客户端网络异常，服务端未返回状态码）Connection error.

**解决方案：** 请关闭或者重启代理。

<a id="客户端超时设置过短或网络波动可能导致请求中断"></a>

<a id="operation-canceled-connection-reset"></a>

<a id="the-operation-was-canceled-connection-reset"></a>

#### 客户端超时设置过短或网络波动可能导致请求中断

APIConnectionError（客户端网络异常，服务端未返回状态码）The operation was canceled. / Connection reset

**原因：** 客户端设置的超时时间过短或网络波动，可能导致请求被取消（如 `The operation was canceled`）或连接重置（如 `Connection reset`）。

**解决方案：**

-   适当放宽客户端超时配置（如调整至 50 秒以上）。
-   使用 `curl` 命令测试网络连通性，以排除本地网络问题。

<a id="使用dashscope-sdk-时未提供api-key"></a>

<a id="4b998b64d8vhc"></a>

<a id="error-authenticationerror-no-api-key-provided-you-can-set-by-dashscope-api-key-your-api-key-in-code-or-you-can-set-it-via-environment-variable-dashscope-api-key-your-api-key"></a>

<a id="5f63cd02d0ygl"></a>

<a id="sdk-报错"></a>

#### 使用DashScope SDK 时未提供API Key

SDK 报错error.AuthenticationError: No api key provided. You can set by dashscope.api\_key = your\_api\_key in code, or you can set it via environment variable DASHSCOPE\_API\_KEY= your\_api\_key.

**解决方案：** 具体配置API Key的方法，请参见[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。

<a id="使用-openai-sdk-时未传入-api-key"></a>

<a id="df212e38aaq4v"></a>

<a id="openai-openaierror-the-api-key-client-option-must-be-set-either-by-passing-api-key-to-the-client-or-by-setting-the-openai-api-key-environment-variable"></a>

#### 使用 OpenAI SDK 时未传入 API Key

SDK 报错openai.OpenAIError: The api\_key client option must be set either by passing api\_key to the client or by setting the OPENAI\_API\_KEY environment variable

**解决方案：**

-   **通过环境变量传入 API Key 来源（推荐）**
    
    将`DASHSCOPE_API_KEY`设为环境变量（参见[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)），初始化`client`时，通过`os.getenv`读取：
    
    `client = OpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),...)`
    
-   **明文传入 API Key（仅限测试）**
    
    直接将 API Key 传入`api_key`参数：
    
    `client = OpenAI(api_key="sk-...", ...)`
    
    **注意：**此方法存在安全风险，请勿用于生产环境。
    

<a id="raise-for-status-针对-http-错误响应抛出-httperror"></a>

<a id="a54eec659cape"></a>

<a id="bad-request-for-url-xxx"></a>

#### `raise_for_status()` 针对 HTTP 错误响应抛出 `HTTPError`

SDK 报错Bad Request for url:xxx

**原因：** 使用 Python Requests 库时，`response.raise_for_status()` 会针对 HTTP 错误响应抛出 `HTTPError`；异常仍保留 `response`，不会丢失服务端响应正文。

**解决方案：** 捕获 `HTTPError` 后，可从原 `response` 或异常的 `response` 读取 `status_code` 和 `text`。确认正文可解析为 JSON 后，再使用 `response.json()` 读取结构化错误信息。连接失败、超时等未取得 HTTP 响应的传输异常应单独处理，不能假定其具有可读取的服务端正文。

<a id="实时语音合成使用的-dashscope-sdk-版本过低"></a>

<a id="edb73511edpg7"></a>

<a id="cannot-resolve-symbol-ttsv2"></a>

#### 实时语音合成使用的 DashScope SDK 版本过低

SDK 报错Cannot resolve symbol 'ttsv2'

**原因：** 若您使用[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)，出现该问题的原因是DashScope SDK版本过低。

**解决方案：** 请[安装最新版 DashScope SDK](../../model-api-reference/preparations/install-sdk.md)。

<a id="环境变量配置没有生效"></a>

<a id="ab657028da885"></a>

<a id="noapikeyexception-can-not-find-api-key"></a>

#### 环境变量配置没有生效

SDK 报错NoApiKeyException: Can not find api-key.

**解决方案：** 您可以重启客户端或IDE后重试。更多情况请参考[常见问题](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。

<a id="本地网络环境存在异常"></a>

<a id="e986475cfddz0"></a>

<a id="connectexception-failed-to-connect-to-dashscope-aliyuncs-com"></a>

<a id="198e64a46ffuw"></a>

<a id="networkerror"></a>

#### 本地网络环境存在异常

NetworkErrorConnectException: Failed to connect to dashscope.aliyuncs.com

**解决方案：** 请检查本地网络，例如因证书问题导致无法访问 HTTPS，防火墙设置有误等情况。建议您更换网络环境或服务器进行测试。

<a id="实时语音合成未发送待合成文本"></a>

<a id="22f1d818d4oc4"></a>

<a id="inputrequiredexception-parameter-invalid-text-is-null"></a>

#### 实时语音合成未发送待合成文本

SDK 报错InputRequiredException: Parameter invalid: text is null

**原因：**使用[实时语音合成（Qwen-Audio-TTS/CosyVoice）](../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)时未发送待合成文本。

**解决方案：**调用语音合成接口时为 `text` 参数赋值。

<a id="当前使用的dashscope-sdk版本过低"></a>

<a id="79e0084c4fvqj"></a>

<a id="multimodalconversation-call-missing-1-required-positional-argument-messages"></a>

#### 当前使用的DashScope SDK版本过低

SDK 报错MultiModalConversation.call() missing 1 required positional argument: 'messages'

**解决方案：**请[安装最新版 DashScope SDK](../../model-api-reference/preparations/install-sdk.md)。

<a id="在单个-batch-任务中-所有请求都必须选用同一个模型"></a>

<a id="bbd5cd7d62gts"></a>

<a id="the-model-xxx-for-this-request-does-not-match-the-rest-of-the-batch-each-batch-must-contain-requests-for-a-single-model"></a>

<a id="9eaf6d38bdirx"></a>

<a id="mismatched-model"></a>

#### 在单个 Batch 任务中，所有请求都必须选用同一个模型

mismatched\_modelThe model 'xxx' for this request does not match the rest of the batch. Each batch must contain requests for a single model.

**解决方案：** 检查 [JSONL 输入文件](../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md#0214fa4f9dxb3)中每一行的 `body.model`。若误填了报错中的模型 ID，请改成与其他行相同的值。若确实需要调用多个模型，请按 `body.model` 拆分文件，每个文件单独创建一个 Batch 任务。提交前确认每个文件中只有一种模型 ID。

<a id="在单个-batch-任务中-每条请求的-id-必须唯一"></a>

<a id="b39aecf7a5lbm"></a>

<a id="the-custom-id-xxx-for-this-request-is-a-duplicate-of-another-request-the-custom-id-parameter-must-be-unique-for-each-request-in-a-batch"></a>

<a id="2918776353rep"></a>

<a id="duplicate-custom-id"></a>

#### 在单个 Batch 任务中，每条请求的 ID 必须唯一

duplicate\_custom\_idThe custom\_id 'xxx' for this request is a duplicate of another request. The custom\_id parameter must be unique for each request in a batch.

**解决方案：** 在 [JSONL 输入文件](../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md#0214fa4f9dxb3)中搜索报错里的 `custom_id`。保留第一条请求的 ID，给其余重复项分配新的唯一 ID，例如 `"row-002"`、`"row-003"`。重新提交前检查整个文件，确认不同 ID 的数量与请求行数相同，并保留 ID 与原始数据的对应关系。

<a id="存储空间已满或接近满额-文件上传失败"></a>

<a id="2cf16e9641hvy"></a>

<a id="upload-file-capacity-exceed-limit-upload-file-number-exceed-limit"></a>

#### 存储空间已满或接近满额，文件上传失败

Upload file capacity exceed limit. / Upload file number exceed limit.

**原因：** 上传文件失败，当前阿里云账号下的阿里云百炼存储空间已满或接近满额。

**解决方案：** 先用 [Files 接口](../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)列出已有文件。报错含 `capacity` 时，检查文件总大小是否达到 100 GB。含 `number` 时，检查文件数量是否达到 10000 个。确认文件没有被任务引用且不再需要后，再清理文件。

<a id="使用语音识别的websocket-api-发送给服务端的json格式有误"></a>

<a id="443ca522a8yxs"></a>

<a id="invalid-payload-data"></a>

<a id="48dfed8a3buwo"></a>

<a id="websocket-报错"></a>

#### 使用语音识别的WebSocket API，发送给服务端的JSON格式有误

WebSocket 报错Invalid payload data

**解决方案：**

1.  检查发送`run-task`指令时，`payload`中是否有“`"input": {}`”，若无，请添加。
2.  确认在最终是否发送了完整的`finish-task`指令，且遵循其格式说明。请勿发送自创内容（如`{ "input": { "end_of_stream": true } }`）。

<a id="paraformer-流式识别返回的结果过大"></a>

<a id="1692216a0fq74"></a>

<a id="the-decoded-text-message-was-too-big-for-the-output-buffer-and-the-endpoint-does-not-support-partial-messages"></a>

#### Paraformer 流式识别返回的结果过大

WebSocket 报错The decoded text message was too big for the output buffer and the endpoint does not support partial messages

**原因：** 使用语音识别（Paraformer）的流式语音识别时，服务返回的识别结果数据量过大。

**解决方案：** 请分段发送待识别音频，建议每次发送的音频时长约为100毫秒，数据大小保持在1KB至16KB之间。

<a id="cosyvoice-语音合成无法在-5-秒内建立-websocket-连接"></a>

<a id="2bbffc7566y0r"></a>

<a id="timeouterror-websocket-connection-could-not-established-within-5s-please-check-your-network-connection-firewall-settings-or-server-status"></a>

#### CosyVoice 语音合成无法在 5 秒内建立 WebSocket 连接

WebSocket 报错TimeoutError: websocket connection could not established within 5s. Please check your network connection, firewall settings, or server status.

**解决方案：** 请检查本地网络、防火墙设置，或更换网络环境或服务器进行测试。

<a id="cosyvoice声音复刻时-上传的音频格式不符合模型要求-2"></a>

<a id="08d730e5b0yv5"></a>

<a id="unsupported-audio-format-xxx"></a>

#### CosyVoice声音复刻时，上传的音频格式不符合模型要求

WebSocket 报错unsupported audio format:xxx

**解决方案：** 音频格式需为 WAV（16bit）、MP3 或 M4A。请注意，不能仅凭文件后缀名判断格式，建议通过工具（如ffprobe、mediainfo）或命令（如Linux/macOS的file命令）确认音频文件的实际编码格式。

<a id="cosyvoice声音复刻音频文件格式可能不符合要求"></a>

<a id="16acd1c2c222f"></a>

<a id="internal-unknown-error"></a>

#### CosyVoice声音复刻音频文件格式可能不符合要求

WebSocket 报错internal unknown error

**解决方案：** 音频格式需为 WAV（16bit）、MP3 或 M4A。建议通过工具（如ffprobe、mediainfo）或命令确认音频文件的实际编码格式。

<a id="paraformer-录音文件识别请求的参数拼写有误"></a>

<a id="76b1c23355kt1"></a>

<a id="invalid-backend-response-received-missing-status-name"></a>

#### Paraformer 录音文件识别请求的参数拼写有误

WebSocket 报错Invalid backend response received (missing status name)

**原因：** 使用语音识别（Paraformer）的录音文件识别的RESTful API时，请求参数拼写有误。

**解决方案：** 请参照API文档检查代码。

<a id="未检测到有效语音"></a>

<a id="19b94c72fajam"></a>

<a id="no-input-audio-error"></a>

#### 未检测到有效语音

WebSocket 报错NO\_INPUT\_AUDIO\_ERROR

**解决方案：** 若您使用语音识别（Paraformer）实时语音识别，请通过如下方式排查：

1.  检查是否有音频输入。
2.  检查音频格式是否正确（支持pcm、wav、mp3、opus、speex、aac、amr等）。

<a id="paraformer-未检测到有效语音"></a>

<a id="6e02fbcd28lzd"></a>

<a id="success-with-no-valid-fragment"></a>

#### Paraformer 未检测到有效语音

WebSocket 报错SUCCESS\_WITH\_NO\_VALID\_FRAGMENT

**原因：** 若您使用语音识别（Paraformer）录音文件识别，识别结果查询接口调用成功，但是VAD模块未检测到有效语音。

**解决方案：** 请排查录音文件是否包含有效语音，如果都是无效语音（例如纯静音），则没有识别结果是正常现象。

<a id="paraformer-返回的识别结果为空"></a>

<a id="bd1d8d669ewjz"></a>

<a id="asr-response-have-no-words"></a>

#### Paraformer 返回的识别结果为空

WebSocket 报错ASR\_RESPONSE\_HAVE\_NO\_WORDS

**原因：** 若您使用语音识别（Paraformer）录音文件识别，识别结果查询接口调用成功，但是最终识别结果为空。

**解决方案：** 请排查录音文件是否包含有效语音，或有效语音是否都是语气词且开启了顺滑参数`disfluency_removal_enabled`，导致语气词被过滤。

<a id="paraformer-录音文件识别时-待识别文件下载失败"></a>

<a id="a96126552cz69"></a>

<a id="file-download-failed-2-2"></a>

<a id="file-download-failed-2"></a>

#### Paraformer 录音文件识别时，待识别文件下载失败

WebSocket 报错FILE\_DOWNLOAD\_FAILED

**解决方案：** 请检查录音文件路径是否正确，以及是否可以通过外网访问和下载。

<a id="paraformer-录音文件识别时-文件格式错误"></a>

<a id="1e4ec7dd191q9"></a>

<a id="file-check-failed"></a>

#### Paraformer 录音文件识别时，文件格式错误

WebSocket 报错FILE\_CHECK\_FAILED

**解决方案：** 请检查录音文件是否是单轨/双轨的WAV格式或MP3格式。

<a id="paraformer-录音文件识别时-待识别文件过大"></a>

<a id="072211a7080gh"></a>

<a id="file-too-large-2"></a>

#### Paraformer 录音文件识别时，待识别文件过大

WebSocket 报错FILE\_TOO\_LARGE

**解决方案：** 请检查录音文件大小是否超过2GB，超过则需您对录音文件分段。

<a id="paraformer-录音文件识别时-待识别文件归一化失败"></a>

<a id="a4be7d4fb8fwg"></a>

<a id="file-normalize-failed"></a>

#### Paraformer 录音文件识别时，待识别文件归一化失败

WebSocket 报错FILE\_NORMALIZE\_FAILED

**解决方案：** 请检查录音文件是否有损坏，是否可以正常播放。

<a id="paraformer-录音文件识别时-文件解析失败"></a>

<a id="25e758c3d5fb7"></a>

<a id="file-parse-failed"></a>

#### Paraformer 录音文件识别时，文件解析失败

WebSocket 报错FILE\_PARSE\_FAILED

**解决方案：** 请检查录音文件是否有损坏，是否可以正常播放。

<a id="paraformer-录音文件识别时-mkv-解析失败"></a>

<a id="287746c3f5l7x"></a>

<a id="mkv-parse-failed"></a>

#### Paraformer 录音文件识别时，MKV 解析失败

WebSocket 报错MKV\_PARSE\_FAILED

**解决方案：** 请检查录音文件是否损坏，是否可以正常播放。

<a id="paraformer-录音文件识别任务已过期"></a>

<a id="19063d730ebu4"></a>

<a id="file-trans-task-expired"></a>

#### Paraformer 录音文件识别任务已过期

WebSocket 报错FILE\_TRANS\_TASK\_EXPIRED

**解决方案：** TaskId不存在，或者已过期。请重新提交任务。

<a id="paraformer-录音文件识别时-请求参数-file-link-无效"></a>

<a id="e2e32b45a4mtw"></a>

<a id="request-invalid-file-url-value"></a>

#### Paraformer 录音文件识别时，请求参数 `file_link` 无效

WebSocket 报错REQUEST\_INVALID\_FILE\_URL\_VALUE

**解决方案：** 请确认`file_url`参数格式是否正确。

<a id="paraformer-录音文件识别时-content-length检查失败"></a>

<a id="19a3ccaec9rxq"></a>

<a id="content-length-check-failed"></a>

#### Paraformer 录音文件识别时，`Content-Length`检查失败

WebSocket 报错CONTENT\_LENGTH\_CHECK\_FAILED

**解决方案：** 请检查下载待识别录音文件时，HTTP response中的`content-length`与文件实际大小是否一致。

<a id="paraformer-录音文件识别时-需要下载的文件不存在"></a>

<a id="e574897b87w7i"></a>

<a id="file-404-not-found"></a>

#### Paraformer 录音文件识别时，需要下载的文件不存在

WebSocket 报错FILE\_404\_NOT\_FOUND

**解决方案：** 请检查文件URL是否正确。

<a id="paraformer-无权下载待识别的录音"></a>

<a id="d82f1a72f2dok"></a>

<a id="file-403-forbidden"></a>

#### Paraformer 无权下载待识别的录音

WebSocket 报错FILE\_403\_FORBIDDEN

**原因：** 若您使用语音识别（Paraformer）录音文件识别，没有权限下载待识别录音。

**解决方案：** 请检查文件访问权限。

<a id="录音文件所在的服务不可用"></a>

<a id="1d050b1f621sg"></a>

<a id="file-server-error"></a>

#### 录音文件所在的服务不可用

WebSocket 报错FILE\_SERVER\_ERROR

**原因：** 若您使用语音识别（Paraformer）录音文件识别，请求的文件所在的服务不可用。

**解决方案：** 请稍后重试或检查文件服务器状态。

<a id="paraformer-录音文件时长超过-12-小时"></a>

<a id="7413b323103ja"></a>

<a id="audio-duration-too-long"></a>

#### Paraformer 录音文件时长超过 12 小时

WebSocket 报错AUDIO\_DURATION\_TOO\_LONG

**原因：** 若您使用语音识别（Paraformer）录音文件识别，请求的文件时长超过12小时。

**解决方案：** 建议将音频进行切分，分多次提交识别任务。可使用FFmpeg等工具切分。

<a id="paraformer-无法读取音频文件信息"></a>

<a id="787cf9e8f26pr"></a>

<a id="decode-error"></a>

#### Paraformer 无法读取音频文件信息

WebSocket 报错DECODE\_ERROR

**原因：** 若您使用语音识别（Paraformer）录音文件识别，检测音频文件信息失败。

**解决方案：** 请确认文件下载链接中文件为支持的音频格式。

<a id="qwen-tts-vc-realtime-2025-08-20-不支持默认音色"></a>

<a id="fb8f998860y0r"></a>

<a id="client-error-qwen-tts-engine-return-error-code-411"></a>

#### `qwen-tts-vc-realtime-2025-08-20` 不支持默认音色

WebSocket 报错CLIENT\_ERROR-\[qwen-tts:\]Engine return error code: 411

**原因：** 在进行Qwen-TTS实时语音合成时，选用的模型是`qwen-tts-vc-realtime-2025-08-20`，但音色是默认音色。该模型仅支持复刻音色。

**解决方案：** 请使用通过声音复刻生成的音色，而非默认音色。

<a id="使用语音识别-paraformer-时-待识别音频无效"></a>

<a id="f0fed5b7b4nue"></a>

<a id="no-valid-audio-error"></a>

#### 使用语音识别（Paraformer）时，待识别音频无效

WebSocket 报错NO\_VALID\_AUDIO\_ERROR

**解决方案：** 请检查音频格式、采样率等是否满足要求。

<a id="cosyvoice-websocket-指令缺少-input-或-input-text"></a>

<a id="c73ad195bbx3a"></a>

<a id="invalidparameter-task-can-not-be-null"></a>

#### CosyVoice WebSocket 指令缺少 `input` 或 `input.text`

WebSocket 报错InvalidParameter: task can not be null

**原因：**使用CosyVoice语音合成WebSocket API时，run-task 指令或 finish-task 指令的 payload 中缺少 input 字段，或 continue-task 指令中缺少 input.text 字段。

**解决方案：**

1.  检查 run-task 指令：确保 payload 中包含 `"input": {}`（空对象），不可省略 input 字段。
2.  检查 continue-task 指令：确保 payload.input 中包含 text 字段，且 text 不为空字符串。
3.  检查 finish-task 指令：确保 payload 中包含 `"input": {}`。

<a id="实时模型名称有误或模型服务尚未开通"></a>

<a id="ws-close-1007-model-not-found"></a>

<a id="close-code-1007-model-not-found"></a>

#### 实时模型名称有误或模型服务尚未开通

WebSocket 报错close code 1007 Model not found

**原因：**通过 WebSocket 协议调用实时模型（如 Qwen3-Omni-Flash-Realtime）时，请求中的模型名称错误，或该模型服务尚未开通。服务端以 `close code 1007` 关闭连接，reason 为 `Model not found`。

**解决方案：**

-   请对照[模型列表](models.md)中的模型名称，检查您输入的模型名称（参数 `model` 的取值）是否正确。实时模型的名称含 `-realtime` 等后缀，不可省略或改写。
-   请前往[模型广场](https://bailian.console.aliyun.com/model/market)确认该模型服务是否已开通；未开通时请先开通再重试。

<a id="base-url-拼写错误或网络问题"></a>

<a id="f2a3b4c5d6e7u"></a>

<a id="connection-error-2"></a>

<a id="e1f2a3b4c5d6t"></a>

<a id="coding-plan"></a>

#### Base URL 拼写错误或网络问题

Coding PlanConnection error

**解决方案：** 检查 Base URL 域名拼写及网络连接。

<a id="每-5-小时请求额度已用完"></a>

<a id="c5d6e7f8a9b0x"></a>

<a id="hour-allocated-quota-exceeded"></a>

#### 每 5 小时请求额度已用完

Coding Planhour allocated quota exceeded

**解决方案：** 等待 5 小时后额度自动恢复。

<a id="每周请求额度已用完"></a>

<a id="f8a9b0c1d2e3a"></a>

<a id="week-allocated-quota-exceeded"></a>

#### 每周请求额度已用完

Coding Planweek allocated quota exceeded

**解决方案：** 等待至每周一 00:00:00（UTC+8）额度重置。

<a id="每月请求额度已用完"></a>

<a id="c1d2e3f4a5b6d"></a>

<a id="month-allocated-quota-exceeded"></a>

#### 每月请求额度已用完

Coding Planmonth allocated quota exceeded

**解决方案：** 等待至订阅月对应日 00:00:00（UTC+8）额度重置。

<a id="当前并发请求数超出平台动态分配的上限-2"></a>

<a id="f4a5b6c7d8e9g"></a>

<a id="concurrency-allocated-quota-exceeded"></a>

#### 当前并发请求数超出平台动态分配的上限

Coding Planconcurrency allocated quota exceeded

**解决方案：** 等待片刻后重试即可。平台会根据整体资源负载动态调整并发上限，高峰时段可能触发此限制。

<a id="coding-plan-因短时间内资源消耗较高触发临时限流"></a>

<a id="c7d8e9f0a1b2j"></a>

<a id="usage-allocated-quota-exceeded-please-try-again-later"></a>

#### Coding Plan 因短时间内资源消耗较高触发临时限流

Coding Planusage allocated quota exceeded. please try again later.

**原因：** Coding Plan 除调用次数限制外，还会对短时间内的资源消耗进行综合评估。当系统检测到短时间内资源消耗较高时，会触发临时限流。

**解决方案：** 通常等待一小时后即可恢复。建议将大型任务拆分为多个小任务，分时段提交。

<a id="agent-api-响应与重试"></a>

<a id="agent-error-reference"></a>

## Agent API 响应与重试

-   **Managed Agents API：** 业务错误返回 `type`、`error.code`、`error.message`、`request_id`，`request_id` 与响应头 `x-request-id` 一致；鉴权与工作空间路由错误由网关返回扁平的 `request_id`、`code`、`message`。使用 `request_id` 定位请求。
-   **Sandbox API：** 错误响应包含 `code`、`message`、`requestID`。兼容 E2B 协议的接口错误结构贴近 E2B 原生定义，参见 [E2B 官方文档](https://docs.e2b.dev/api-reference)。
-   **RAG API：** 统一响应包含 `error.code`、`error.message`、`error.param`、`request_id`。每个响应都带 `request_id`，联系支持时附上该 ID。重试按下表执行。
-   **ParseX API：** 错误响应中的 `request_id`、`code`、`message` 均为 `string`，请求 ID 可用于定位失败请求。
-   **Security API：** 业务错误返回 `type`、`error.code`、`error.message`、`request_id`，`request_id` 与响应头 `x-request-id` 一致；鉴权与工作空间路由错误由网关返回扁平的 `request_id`、`code`、`message`。使用 `request_id` 定位请求。
-   **Flow Agent API：** 两类接口的错误响应约定和 HTTP 状态说明见 [Flow Agent API 错误码](../../application-api-reference/flow-agent-api/flow-agent-api-errors.md)。
-   **Memory API：** HTTP 状态、错误响应示例及重试策略见 [Memory API 错误码](../../application-api-reference/long-term-memory-new/api-overview/errors.md)。

**RAG API 重试策略：** HTTP 504 最多重试 2 次，其他 5xx 最多重试 3 次，具体间隔见下表。

| 错误类型 | 是否重试 | 间隔与上限 |
| --- | --- | --- |
| 4xx（限流除外） | 否 | — |
| 429 限流 | 是 | 按 `Retry-After` 头，或 1s/2s/4s 指数退避 |
| 504 超时 | 是 | 直接重试，最多 2 次 |
| 其他 5xx | 是 | 1s/2s/4s，最多 3 次 |

<a id="sandbox-api-响应示例"></a>

<a id="sandbox-error-response-example"></a>

#### Sandbox API 响应示例

以下为 Sandbox API 的错误响应示例：

<a id="code-block-4"></a>

```json
{
  "code": 100004,
  "message": "参数缺失",
  "requestID": "request-id"
}
```
