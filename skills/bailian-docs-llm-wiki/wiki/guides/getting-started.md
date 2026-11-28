# getting started

百炼平台提供统一的 API 接口与 CLI 工具，支持快速接入大模型能力。本文档面向开发者，说明基础使用路径、关键参数含义、功能边界及常见约束。所有操作均需完成 [安装与鉴权](getting-started/installation.md) 后方可进行。

## 支持的模型/功能

当前支持调用 Qwen 系列（如 qwen-max、qwen-plus、qwen-turbo）、Yi 系列及部分第三方开源模型（通过 `model` 参数指定）。文本生成、流式响应、[函数调用](../concepts/function-calling.md)（function calling）和多轮对话上下文管理为默认启用功能。图像理解（multimodal）仅限标注为 `vision` 的模型，且输入需符合 [快速开始](getting-started/quickstart.md) 中的 base64 或 URL 格式要求。不支持训练微调或模型导出。

## 关键参数

- `model`: 必填，模型 ID（如 `qwen-max`），必须与平台当前可用模型列表一致，可查 [概览](getting-started/overview.md)  
- `input.messages`: 至少包含一条 user 角色消息，系统提示词（system）为可选  
- `parameters.temperature`: 浮点数，范围 0.0–2.0，默认 1.0；设为 0 可启用确定性输出  
- `stream`: 布尔值，true 时返回 SSE 流，false 时返回完整 JSON 响应  
> **注意**：`top_p` 与 `temperature` 不建议同时设为极端值（如 `temperature=0` 且 `top_p=0.1`），可能导致无响应或超时，该行为在 [快速开始](getting-started/quickstart.md) 中未明确警告，但实测已验证。

## 使用方式

推荐通过 CLI 工具快速验证：  
```bash
bailian chat --model qwen-turbo --message "你好"
```  
或调用 REST API（需携带 `Authorization: Bearer <api_key>`）：  
`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`  
详细请求体结构与示例见 [快速开始](getting-started/quickstart.md)。SDK 调用方式请参考对应语言文档（Python/Java/Go）。

## 限制和注意事项

- 单次请求 `input.messages` 总 token 数上限为 32768（含 system [prompt](prompt.md)），超出将返回 400 错误  
- 免费试用额度每日重置，超出后需绑定付费账号，配额策略详见 [概览](getting-started/overview.md)  
- CLI 工具 v0.8.0+ 才支持 `--stream` 参数，旧版本会静默忽略，此兼容性问题在 [安装与鉴权](getting-started/installation.md) 中未说明，但已在 [快速开始](getting-started/quickstart.md) 的 CLI 示例中体现最新用法  
- 所有请求受地域限制：API Endpoint 必须与 API Key 所属 Region 一致（如 cn-beijing Key 不能调用 cn-shanghai Endpoint），否则返回 403

## 来源文档

- [开始使用](../../raw/cli/getting-started.md)


