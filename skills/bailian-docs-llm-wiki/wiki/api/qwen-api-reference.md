# qwen api reference

阿里云百炼平台提供多种兼容主流协议的 Qwen 模型调用方式，包括 OpenAI 兼容 Chat 和 Responses API、Anthropic 兼容 Messages API，以及原生 DashScope API。所有接口均支持多地域部署与业务空间专属域名，开发者可根据现有技术栈选择最适配的接入方式。

## 支持的模型/功能

Qwen 系列模型覆盖文本生成、多模态理解（图像、视频、音频）、代码生成、数学推理等场景，具体支持情况因协议而异：

- **OpenAI 兼容 Chat API**：支持 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*`、`qwen-vl`、`qwen-coder`、`qwen-omni`、`qwen-math` 等商业版与开源版模型；**Qwen-Audio 不支持该协议**，仅支持 DashScope 协议 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
- **OpenAI 兼容 Responses API**：在 Chat 基础上增强 Agent 能力，内置联网搜索、网页抽取、代码解释器、文搜图、图搜图、知识库搜索等工具，并支持 `previous_response_id` 简化多轮上下文管理 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
- **Anthropic 兼容 Messages API**：支持 `qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen3-vl-plus` 等模型，提供 `output_config.effort` 控制思考强度，但 `temperature` 取值范围为 `[0, 2)`，与 Anthropic 官方 `[0.0, 1.0]` 不同 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。
- **DashScope 原生 API**：支持全量模型，包括 `qwen-audio`，且多模态输入使用 `image` 字段（非 `image_url`），`max_pixels` 参数位置与 Chat Completions 不同 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

> **注意**：文档 1 与文档 8 对 `qwen-audio` 的支持描述存在矛盾——文档 1 明确指出“Qwen-Audio不支持OpenAI兼容协议”，而文档 8 在 DashScope 协议下将其列为支持模型。此为协议级限制，非模型能力缺失，应以协议文档为准。

## 关键参数

| 参数 | 协议 | 说明 |
|------|------|------|
| `model` | 全部 | 必填。模型 ID 需严格匹配控制台可用列表，如 `qwen3.8-max`、`qwen3.7-plus`；第三方模型（如 `deepseek-v4.1-flash`）需先在控制台开通服务。 |
| `messages` / `input` | Chat / Responses | Chat 使用标准 OpenAI `messages` 数组；Responses 支持字符串或消息数组，且支持 `previous_response_id` 自动回溯历史。 |
| `detail` / `max_pixels` | Chat（多模态） | 控制图像处理精度。`detail`（`high`/`low`/`auto`）与 `max_pixels` 冲突时，后者优先；二者在 Chat Completions 与 DashScope 中的嵌套层级不同 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。 |
| `reasoning.effort` | Responses | 控制思考强度（`none`/`low`/`medium`/`high`），影响 `output_tokens_details.reasoning_tokens` 计费。 |
| `output_config.effort` | Anthropic | 功能等价于 `reasoning.effort`，为 Anthropic 协议扩展参数。 |
| `store` | Responses | 设为 `true` 后，返回的 `response_id` 才可被 `GET /responses/{id}`、`GET /responses/{id}/input_items` 和 `DELETE /responses/{id}` 调用。 |

## 使用方式

### 接入地址与认证
- **统一要求**：所有协议均需将 `{WorkspaceId}` 替换为真实业务空间 ID，并通过 `Authorization: Bearer <API_KEY>` 或对应 SDK 的 `api_key` 参数传入百炼 API Key。
- **推荐域名**：华北2（北京）、新加坡、中国香港地域已启用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），性能与稳定性优于旧域名 `dashscope.aliyuncs.com`，**强烈建议迁移**（三处文档均强调此点）。
- **协议路径差异**：
  - Chat：`/compatible-mode/v1/chat/completions`
  - Responses：`/compatible-mode/v1/responses`（旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停用）[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
  - Anthropic：`/apps/anthropic/v1/messages`
  - DashScope：`/api/v1/services/aigc/text-generation/generation`（文本）或 `/multimodal-generation/generation`（多模态）

### SDK 示例（Python）
```python
# OpenAI SDK（Chat 或 Responses）
from openai import OpenAI
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

# DashScope SDK
import dashscope
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing"
)
```

## 限制和注意事项

- **上下文长度**：Responses API 为内置工具预留约 20% 上下文缓冲区，实际可用输入长度约为模型窗口的 80%，超出部分自动截断 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
- **存储与查询约束**：仅当请求中显式设置 `store=true` 时，返回的 `response_id` 才支持后续检索、获取输入项列表或删除操作；未开启存储的响应无法通过 API 查询。
- **多模态输入格式**：Chat Completions 使用 `image_url` 对象，DashScope 使用 `image` 字符串（URL 或 Base64）；`fps` 参数在视频理解中同时用于抽帧与时间建模，但 MiniMax 模型的取值范围（`[0.2, 5]`）与 Qwen 系列（`[0.1, 10]`）不同。
- **缓存机制**：`qwen4-max` 支持显式缓存断点（`prompt_cache_breakpoint`），而其他模型仅支持会话级缓存（`x-dashscope-session-cache: enable`），需按文档规范配置 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

## 来源文档

- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)


