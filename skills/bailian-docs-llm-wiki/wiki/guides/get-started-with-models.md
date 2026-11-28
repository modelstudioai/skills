# get started with models

本文档指导开发者快速接入百炼平台的模型服务，涵盖模型选择、调用方式、关键参数配置及常见约束。所有模型均通过统一 API 接口调用，支持同步推理与流式响应。建议首次使用前阅读 [开始使用 (raw/model-user-guide/get-started-with-models.md)](../../raw/model-user-guide/get-started-with-models.md) 以建立整体认知。

## 支持的模型与核心功能

- 当前支持的模型包括 `qwen2.5-7b`、`qwen2.5-72b`、`qwen3-8b`、`qwen3-72b`、`qwen4-max` 等（完整列表见 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)）  
- 功能覆盖文本生成、多轮对话、[函数调用](../concepts/function-calling.md)（tool calling）、结构化输出（JSON Schema）、图像理解（需搭配 `qwen-vl` 系列）等  
- 所有模型均集成于 Model Studio，可通过控制台或 API 统一管理；[模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) 提供架构说明

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型 ID，如 `"qwen3-72b"`；必须与 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 中一致 |
| `input.messages` | array | 是 | 对话消息数组，格式为 `[{ "role": "user", "content": "..." }]` |
| `parameters.temperature` | number | 否 | 默认 `0.8`，取值范围 `[0.0, 1.0]`；设为 `0` 可启用确定性采样 |
| `parameters.max_tokens` | integer | 否 | 输出最大 token 数，默认 `2048`，上限依模型而异（如 `qwen4-max` 支持最高 `32768`） |
| `stream` | boolean | 否 | 设为 `true` 启用流式响应 |

> **注意**：`qwen4-max` 的 `max_tokens` 上限在 [qwen4-max](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) 中标注为 `32768`，但部分区域部署版本实际限制为 `16384`，请以实时 API 返回的 `x-ratelimit-limit` 头为准。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头，API Key 从百炼控制台「API 密钥」页面获取  
2. **端点**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`  
3. **示例请求体**：
   ```json
   {
     "model": "qwen3-72b",
     "input": {
       "messages": [{"role": "user", "content": "你好"}]
     },
     "parameters": {
       "temperature": 0.5,
       "max_tokens": 1024
     }
   }
   ```
4. 响应结构统一，含 `output.text`（非流式）或 `output.choices[].delta.content`（流式）字段；错误处理详见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)

## 限制和注意事项

- **地域限制**：模型服务仅在杭州、上海、北京、深圳、新加坡、法兰克福等已开通地域可用，详情见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)  
- **限流策略**：默认 QPS 为 5（每秒请求数），TPM（每分钟 token 数）依模型等级不同（如 `qwen3-8b` 为 60k TPM，`qwen4-max` 为 200k TPM），超出将返回 `429` 错误；[限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) 文档提供配额调整路径  
- **输入长度**：单次请求 `input.messages` 总 token 数不得超过模型上下文长度（如 `qwen3-72b` 为 `32768`），超长将被截断且不报错，建议客户端预估  
- **安全合规**：禁止输入含违法、侵权、隐私数据的内容；所有请求经内容安全过滤，可能触发静默拦截或返回空响应

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


