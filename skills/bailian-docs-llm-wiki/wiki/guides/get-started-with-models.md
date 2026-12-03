# get started with models

本文档面向开发者，介绍如何快速接入和调用百炼平台提供的大模型服务。你将了解当前支持的主流模型、关键请求参数、标准调用方式，以及生产环境需关注的限制与注意事项。所有内容均基于最新稳定版 API 和控制台能力。

## 支持的模型与功能

百炼平台提供多类大语言模型（LLM）、多模态模型及推理优化版本，覆盖文本生成、代码补全、长上下文理解、图像理解等场景。当前主力模型包括 `qwen2.5-7b`、`qwen2.5-72b`、`qwen-vl-plus` 和 `qwen4-max`（详见 [qwen4-max](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)）。完整模型列表可通过控制台或 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 页面实时查看。部分模型支持流式响应、[函数调用](../concepts/function-calling.md)（Function Calling）和自定义 system prompt。

> **注意**：[选择模型](../../raw/model-user-guide/get-started-with-models/models.md) 文档中提及的 `qwen1.5-110b-chat` 已于 2024 年 Q3 下线，实际可用模型请以 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 为准。

## 关键参数

调用模型 API 时，必需参数包括 `model`（模型 ID，如 `"qwen2.5-7b"`）、`input.messages`（消息数组，至少含一个 user 角色消息）。推荐设置 `parameters.temperature`（默认 0.8）、`parameters.top_p`（默认 0.8）和 `parameters.max_tokens`（默认 2048，最大 32768）。`stream` 参数控制是否启用[流式输出](../concepts/streaming.md)（布尔值）。详细参数说明见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 使用方式

1. 在百炼控制台开通模型服务并获取 API Key；
2. 构造 HTTPS POST 请求至 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`（文本模型）或对应多模态端点；
3. 设置 `Authorization: Bearer <api_key>` 和 `Content-Type: application/json`；
4. 发送 JSON payload，示例见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) 文档附录中的合法请求体结构。

## 限制和注意事项

- 单次请求 `input.messages` 中总 token 数不得超过模型 context length（如 `qwen2.5-72b` 为 32768）；
- 免费试用额度按自然日重置，超出后需绑定付费账号；
- 地域限制：API 仅在 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) 所列 Region 可用（如 `cn-beijing`, `ap-southeast-1`），跨 Region 调用将返回 403；
- 限流策略：默认 10 QPS / Key，可提交工单申请提升，具体规则参见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


