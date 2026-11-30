# get started with models

本文档指导开发者快速接入百炼平台的模型服务，涵盖模型选择、调用方式、关键参数配置及常见约束。所有模型均通过统一 API 接口调用，支持同步推理与流式响应。建议首次使用前通读 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 全文以建立整体认知。

## 支持的模型与核心功能

- 当前平台提供多类大语言模型（如 `qwen4-max`、`qwen2.5-72b`）、多模态模型及嵌入模型，完整列表见 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md)  
- 功能覆盖文本生成、[函数调用](../concepts/function-calling.md)（tool calling）、结构化输出（JSON Schema）、多轮对话管理、图像理解（部分多模态模型）等  
- 模型能力细节（如上下文长度、输入格式限制、是否支持 system prompt）需查阅对应模型专属文档，例如 [qwen4-max](../../raw/get-started-with-models/qwen4-max.md) 的 token 限制与流式兼容性说明  

## 关键参数

调用模型 API 时，以下参数为必需或强推荐配置：

| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | string | 必填，模型 ID，必须与 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md) 中一致（如 `"qwen4-max"`） |
| `input.messages` | array | 必填，消息数组，每项含 `role`（`user`/`assistant`/`system`）和 `content`；`system` 角色仅部分模型支持，详见各模型文档 |
| `parameters.temperature` | number | 可选，控制输出随机性（0.0–2.0），默认值因模型而异，`qwen4-max` 默认为 `0.8`（参见 [qwen4-max](../../raw/get-started-with-models/qwen4-max.md)） |
| `parameters.stream` | boolean | 可选，启用流式响应（`true`/`false`），注意：并非所有模型均支持流式，启用前请确认 |

> **注意**：原始文档中 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 提到“所有模型均支持 `stream: true`”，但实测 `qwen2.5-7b` 在部分地域暂不支持流式。请以 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md) 中标注的 `stream_support` 字段为准。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头，API Key 从百炼控制台「API 密钥」页获取  
2. **端点**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`（通用文本生成）  
3. **示例请求体**：
   ```json
   {
     "model": "qwen4-max",
     "input": {
       "messages": [{"role": "user", "content": "你好"}]
     },
     "parameters": {
       "temperature": 0.5,
       "stream": false
     }
   }
   ```
4. 响应解析参考 [错误码](../../raw/get-started-with-models/error-code-start.md) 和 [限流](../../raw/get-started-with-models/rate-limit.md) 文档，尤其注意 `429 Too Many Requests` 的重试策略  

## 限制和注意事项

- **地域限制**：模型服务仅在特定地域部署（如 `cn-beijing`、`cn-hangzhou`），跨地域调用将失败，详情见 [地域和服务部署范围](../../raw/get-started-with-models/regions.md)  
- **配额与限流**：免费额度按日重置；超出后触发限流（QPS/TPM），具体阈值取决于模型类型和账号等级，[限流](../../raw/get-started-with-models/rate-limit.md) 文档提供详细分级规则  
- **输入长度**：总 token 数（prompt + completion）不得超过模型最大上下文长度，超长请求将被截断或拒绝，务必校验 `input.messages` 内容长度  
- **安全合规**：禁止输入含个人身份信息（PII）、敏感业务数据或违法内容；平台会执行实时内容安全过滤，可能返回空响应或 `400 Bad Request`

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


