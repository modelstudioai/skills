# qwen api reference

Qwen 系列大模型通过百炼平台提供多种 API 接入方式，支持文本生成、多轮对话、工具调用等核心能力。开发者可根据技术栈兼容性、功能需求和运维复杂度选择合适接口。所有接口均需通过百炼平台鉴权访问，且模型调用受配额与速率限制约束。

## 支持的模型/功能

当前支持的 Qwen 模型包括 `qwen-max`、`qwen-plus` 和 `qwen-turbo`，覆盖高性能、均衡型与轻量级场景。各接口支持的功能略有差异：
- OpenAI 兼容 Chat Completions 接口支持标准 `messages` 输入与 `stream` 流式响应，但**不原生支持工具调用**（需自行解析并调用）；详见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。
- OpenAI 兼容-Responses 接口内置联网搜索、代码解释器等工具链，并自动维护对话历史，适合快速构建智能助手；该能力在 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 中有明确说明。
- Anthropic 兼容-Messages 接口支持 `tool_use` 与 `thinking` 模式，适用于需要显式推理步骤的场景；其参数结构与行为定义见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

> **注意**：DashScope 原生接口文档中声明支持 `enable_search` 参数，但实测该参数在 `qwen-max` 上已失效，推荐改用 OpenAI 兼容-Responses 接口实现联网搜索功能。

## 关键参数

通用关键参数包括：
- `model`：必需，取值如 `"qwen-max"`、`"qwen-plus"`；
- `messages`：必需（除部分旧版非聊天接口外），格式为 `[{ "role": "user", "content": "..." }]`；
- `temperature`：控制输出随机性，默认 `0.8`，范围 `0.0–1.0`；
- `max_tokens`：最大生成长度，不同模型上限不同（如 `qwen-turbo` 默认限 4096）；
- `stream`：布尔值，启用流式响应（仅部分接口支持，详见各子文档）。

## 使用方式

1. 获取 API Key：在百炼控制台「API 密钥」页面创建；
2. 设置请求头：`Authorization: Bearer <your_api_key>`；
3. 发送 POST 请求至对应 endpoint（例如 DashScope 接口为 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`）；
4. 解析 JSON 响应体中的 `output.text` 或流式 chunk 中的 `delta.content`。

完整示例与 SDK 调用方式请参考 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 中各子链接。

## 限制和注意事项

- 单次请求 `messages` 总 token 数不得超过模型上下文窗口（`qwen-max` 为 32768，`qwen-turbo` 为 8192）；
- 免费试用额度按自然日重置，超出后需开通按量付费；
- 非流式请求超时默认为 60 秒，流式请求建议设置客户端超时 ≥ 120 秒；
- 所有接口均不支持跨模型会话状态共享，如需长期记忆需自行实现 history 管理（OpenAI 兼容-Responses 除外，其自动维护）。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)


