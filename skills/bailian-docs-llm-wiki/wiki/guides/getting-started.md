# getting started

百炼平台的 `getting started` 是开发者接入服务的第一站，涵盖环境准备、模型调用和基础配置。本文档整合 CLI 工具链与 API 的共性流程，适用于快速验证和集成开发。所有操作均基于标准 HTTP 接口或官方 CLI，无需额外 SDK。

## 支持的模型/功能

当前支持调用通义千问系列（Qwen1.5、Qwen2、Qwen2.5）、Qwen-VL 多模态模型，以及部分定制化精调模型（如 `qwen-plus`）。文本生成、[函数调用](../concepts/function-calling.md)（Function Calling）、流式响应（`stream=true`）和 JSON Schema 输出约束均已稳定支持。多模态输入需通过 base64 编码图像并指定 `input.images` 字段，具体格式见 [开始使用](../../raw/cli/getting-started.md) 中的快速示例。

## 关键参数

必需参数包括：`model`（模型 ID，区分大小写）、`input.messages`（符合 OpenAI 格式的 message 数组）。推荐显式设置 `parameters.temperature`（默认 0.8）和 `parameters.top_p`（默认 0.95）。若启用结构化输出，须传入 `parameters.response_format = { "type": "json_object" }` 并确保 `input.messages` 中 system prompt 明确要求 JSON 输出。更多参数说明请参考 [安装与鉴权](../../raw/cli/getting-started.md) 的附录表格。

## 使用方式

1. **CLI 方式**：安装 `bailian-cli` 后执行 `bailian chat --model qwen-max --message "你好"`；  
2. **API 方式**：向 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation` 发送 POST 请求，携带 `Authorization: Bearer <api_key>` 和标准 JSON body；  
3. **流式调用**：在请求体中添加 `"stream": true`，响应为 SSE 格式，解析逻辑详见 [快速开始](../../raw/cli/getting-started.md)。

> **注意**：原始文档中 `getting-started/overview.md` 提到支持“历史会话自动管理”，但当前 API 实际不维护服务端会话状态，开发者需自行传递 `input.history` 或使用 `conversation_id` 进行上下文串联——该描述已过时。

## 限制和注意事项

- 单次请求 `input.messages` 最多 32 轮对话，总 token 数上限依模型而定（如 `qwen-max` 为 32768）；  
- 免费试用额度仅限新注册账号首 30 天，超出后需绑定支付方式；  
- 图像输入尺寸建议 ≤ 1024×1024，过大可能导致预处理超时；  
- 所有请求必须携带有效 `X-DashScope-Source` header（值为 `bailian`），否则返回 403，此要求未在 [开始使用](../../raw/cli/getting-started.md) 中明确强调，但为实际生效的强制校验。

## 来源文档

- [开始使用](../../raw/cli/getting-started.md)


