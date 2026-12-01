# get started with models

本文档指导开发者快速接入百炼平台的模型服务，涵盖模型选择、调用方式、关键参数配置及常见约束。所有模型均通过统一 API 接口调用，支持同步推理与流式响应。建议首次使用前通读 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 全文以建立整体认知。

## 支持的模型与核心功能

- 当前平台提供多类大语言模型（如 `qwen4-max`、`qwen2.5-72b`）、多模态模型及嵌入模型，完整列表见 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md)  
- 功能覆盖文本生成、[函数调用](../concepts/function-calling.md)（tool calling）、结构化输出（JSON Schema）、多轮对话状态管理、以及图像理解等（详见 [qwen4-max](../../raw/get-started-with-models/qwen4-max.md) 文档）  
- 所有模型均支持标准 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（`/v1/chat/completions`），无需适配不同 SDK  

> **注意**：[开始使用](../../raw/model-user-guide/get-started-with-models.md) 中引用的 `get-started-with-models/what-is-model-studio.md` 已迁移至新路径 `model-studio/overview.md`，旧链接将失效，请以控制台实际导航为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型 ID，必须与 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md) 中一致（如 `"qwen4-max"`） |
| `messages` | array | 是 | 对话历史，格式同 OpenAI；系统消息（`role: system`）在部分模型中被忽略 |
| `temperature` | number | 否 | 默认 `0.8`，取值范围 `[0.0, 2.0]`；设为 `0` 可启用确定性输出（非所有模型支持） |
| `stream` | boolean | 否 | 设为 `true` 启用流式响应；注意流式下 `usage` 字段仅在末尾 chunk 返回 |

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头，API Key 从百炼控制台「API 密钥」页获取  
2. **请求示例**（cURL）：
   ```bash
   curl -X POST "https://dashscope.aliyuncs.com/api/v1/chat/completions" \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
           "model": "qwen4-max",
           "messages": [{"role": "user", "content": "你好"}]
         }'
   ```
3. **SDK 调用**：推荐使用官方 Python SDK（`dashscope>=1.20.0`），自动处理重试与流式解析；参考 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的代码片段

## 限制和注意事项

- **限流策略**：按 API Key 维度实施 QPS 与总 [Token](../concepts/token.md) 数双重限制，具体阈值见 [限流](../../raw/get-started-with-models/rate-limit.md)；超限返回 `429 Too Many Requests`  
- **地域约束**：模型服务仅在杭州、上海、北京、深圳、新加坡等指定地域部署，跨地域调用将失败；详情参阅 [地域和服务部署范围](../../raw/get-started-with-models/regions.md)  
- **错误处理**：常见错误码（如 `InvalidParameter`、`ModelNotAvailable`）含义及排查方法见 [错误码](../../raw/get-started-with-models/error-code-start.md)  
- **输入长度**：单次请求 `messages` 总 token 数不得超过模型上下文窗口的 90%（例如 `qwen4-max` 上下文为 32k，则建议 ≤28.8k），否则返回 `400 Bad Request`

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


