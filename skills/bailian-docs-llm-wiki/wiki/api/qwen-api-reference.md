# qwen api reference

Qwen 系列大模型通过百炼平台提供多种 API 接入方式，支持文本生成、多轮对话、工具调用等核心能力。开发者可根据技术栈兼容性、功能需求和运维复杂度选择合适接口。所有接口均需通过百炼平台鉴权访问，且模型调用受配额与速率限制约束。

## 支持的模型/功能

当前支持的 Qwen 模型包括 `qwen-max`、`qwen-plus` 和 `qwen-turbo`，覆盖高性能、均衡型与轻量级场景。各接口支持的功能略有差异：
- OpenAI 兼容 Chat Completions 接口支持标准 `messages` 输入与 `stream` 流式响应，但**不原生支持工具调用**（需自行解析并调用）；详见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。
- OpenAI 兼容-Responses 接口内置联网搜索、代码解释器等工具链，自动维护对话状态，适合快速构建智能助手；该能力在 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 中有明确说明。
- Anthropic 兼容-Messages 接口支持 `tool_use` 与 `thinking` 模式，适用于需要显式推理步骤的场景；其参数语义与 Anthropic 官方规范对齐，具体细节参见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

> **注意**：DashScope 原生接口文档中声明支持 `enable_search` 参数，但实测该参数在 `qwen-max` 上已失效，推荐改用 OpenAI 兼容-Responses 接口实现搜索功能。

## 关键参数

通用关键参数包括：
- `model`: 必填，如 `"qwen-max"`；
- `messages`: 对话历史数组，格式为 `[{ "role": "user", "content": "..." }]`；
- `temperature`: 控制输出随机性（0.0–2.0），默认 1.0；
- `max_tokens`: 输出最大 token 数，不同模型上限不同（`qwen-turbo` 默认 2048）；
- `stream`: 布尔值，启用流式响应（部分接口如 DashScope 需配合 `incremental_output=true`）。

## 使用方式

1. 获取 API Key：在百炼控制台「API 密钥」页面创建；
2. 设置请求头：`Authorization: Bearer <your_api_key>`；
3. 发送 POST 请求至对应 endpoint（如 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)为 `/v1/chat/completions`）；
4. 解析 JSON 响应或处理 SSE 流数据。

## 限制和注意事项

- 所有接口均受账户级 QPS 与日调用量限制，超出将返回 `429 Too Many Requests`；
- `qwen-turbo` 不支持 `function calling` 或 `tool_use`，仅支持基础文本生成；
- 多轮对话中，[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)**不自动维护 history**，需客户端显式传入完整 `messages`；而 OpenAI 兼容-Responses 接口会自动管理上下文（见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)）；
- 输入内容长度超过模型上下文窗口时，服务端将截断而非报错，建议客户端预估并分片处理。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)


