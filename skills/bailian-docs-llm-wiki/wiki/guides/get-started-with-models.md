# get started with models

本文档指导开发者快速接入百炼平台的模型服务，涵盖模型选择、调用方式、关键参数配置及常见约束。所有模型均通过统一 API 接口调用，支持同步推理与流式响应。建议首次使用前通读 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 文档中的导航结构。

## 支持的模型与功能

当前平台提供多类大语言模型（如 `qwen4-max`、`qwen2.5-72b`、`qwen-audio` 等）及多模态模型，覆盖文本生成、代码补全、语音理解、图像描述等场景。完整模型列表见 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md)。部分模型支持[函数调用](../concepts/function-calling.md)（Function Calling）、工具集成（Tool Use）和自定义系统提示（system [prompt](prompt.md)），具体能力以各模型文档为准。注意：`qwen4-max` 的详细规格与适用场景请参考 [qwen4-max](../../raw/get-started-with-models/qwen4-max.md)。

## 关键参数

调用模型 API 时，必填参数包括 `model`（模型标识符，如 `"qwen4-max"`）、`input.messages`（消息数组，格式为 `[{ "role": "user", "content": "..." }]`）。常用可选参数有：
- `parameters.temperature`：控制输出随机性（0.0–2.0，默认 1.0）
- `parameters.top_p`：核采样阈值（0.0–1.0，默认 0.8）
- `parameters.max_tokens`：最大生成 token 数（需 ≤ 模型上下文窗口限制）
- `stream`：布尔值，启用流式响应（默认 `false`）

> **注意**：`parameters.stop` 在部分旧版文档中被列为支持，但实际 API 已统一归入 `stop_sequences` 字段；请以 [错误码](../../raw/get-started-with-models/error-code-start.md) 中的参数校验规则为准，避免因字段名不匹配导致 400 错误。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头；
2. **端点**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`（文本类）或对应多模态路径；
3. **请求体**：JSON 格式，遵循 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中定义的消息结构；
4. **响应解析**：成功时返回 `output.text`（非流式）或按 SSE 分块返回 `delta.content`（流式）。

## 限制和注意事项

- 单次请求 `input.messages` 总长度（含 system + user + assistant）不得超过模型上下文窗口（例如 `qwen4-max` 为 32,768 tokens）；
- 免费试用额度仅限新用户首月，后续需绑定计费账号；具体配额与地域绑定策略详见 [地域和服务部署范围](../../raw/get-started-with-models/regions.md)；
- 限流策略按 API Key 维度生效，突发流量可能触发 `429 Too Many Requests`，建议实现指数退避重试；详细规则参见 [限流](../../raw/get-started-with-models/rate-limit.md)。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


