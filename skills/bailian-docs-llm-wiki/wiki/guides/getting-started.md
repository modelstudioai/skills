# getting started

百炼平台提供统一的 API 接口与 CLI 工具，支持快速接入大模型能力。开发者可通过 REST API 或 `bailian` CLI 调用模型，无需部署基础设施。所有调用均需通过阿里云 AccessKey 或 STS 临时凭证鉴权。

## 支持的模型/功能

当前支持通义千问系列（如 `qwen-max`、`qwen-plus`、`qwen-turbo`）、文本嵌入模型（`text-embedding-v1`）及多模态模型（`qwen-vl-plus`）。[函数调用](../concepts/function-calling.md)（Function Calling）、流式响应（`stream=true`）、系统提示词（`system` 字段）等高级功能均已开放。详细模型列表与能力说明见 [开始使用](../../raw/cli/getting-started.md)。

## 关键参数

必需参数包括：  
- `model`: 模型 ID（区分大小写，如 `qwen-turbo`）；  
- `input.messages`: 非空消息数组，至少含一个 `user` 角色消息；  
- `parameters.temperature`: 浮点数（0.0–2.0），默认 `1.0`；  
- `parameters.top_p`: 浮点数（0.0–1.0），默认 `1.0`。  

`max_tokens` 默认为 2048，最大允许值因模型而异（例如 `qwen-max` 最高支持 8192）。具体取值范围请参考 [开始使用](../../raw/cli/getting-started.md) 中的模型规格说明。

> **注意**：原始文档 [开始使用](../../raw/cli/getting-started.md) 中提及 `input` 可为字符串，但该格式已废弃；当前 API 仅接受结构化 `input.messages` 格式，否则返回 `400 Bad Request`。请以 [概览](../../raw/getting-started/overview.md) 的最新请求体定义为准。

## 使用方式

1. **CLI 方式**：安装 `bailian` CLI 后，执行 `bailian chat --model qwen-turbo --message "你好"`；  
2. **API 方式**：向 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation` 发送 POST 请求，携带 `Authorization: Bearer <api_key>`；  
3. **SDK 方式**：推荐使用 `dashscope` Python SDK（v1.20.0+），初始化时传入 `api_key` 即可。完整示例见 [快速开始](../../raw/getting-started/quickstart.md)。

## 限制和注意事项

- 单次请求 `input.messages` 总长度上限为 32768 token（按模型 tokenizer 计算）；  
- 免费试用额度为每月 100 万 tokens，超出后按量计费；  
- 流式响应需设置 `Accept: text/event-stream` 头，且不可与 `response_format=json_object` 共存；  
- 所有请求必须在 `X-DashScope-Source: bailian` header 中声明来源。未声明或值非法将被拒绝。  

请务必阅读 [安装与鉴权](../../raw/getting-started/installation.md) 中关于 AK/SK 安全存储与最小权限配置的实践建议。

## 来源文档

- [开始使用](../../raw/cli/getting-started.md)


