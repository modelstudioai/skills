# qwen api reference

百炼平台提供四种接口协议调用 Qwen 系列文本生成模型：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages 以及 DashScope 原生接口。开发者可根据已有技术栈选择迁移成本最低的协议，各协议在参数命名、内置能力和上下文管理方式上存在差异。本页汇总各接口的接入地址、核心参数与关键限制，便于快速选型和集成。

## 支持的接口协议

| 协议 | 端点路径 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 迁移现有 OpenAI 应用或接入第三方工具，成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置联网搜索、代码解释器等工具，或希望自动管理对话历史 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 从 Anthropic SDK 迁移，支持思考和工具调用 |
| DashScope 原生 | `/api/v1/services/aigc/text-generation/generation`（纯文本）<br>`/api/v1/services/aigc/multimodal-generation/generation`（多模态） | 需要最完整的功能集和参数支持 |

详见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 接入地址与地域

所有协议均使用业务空间专属域名，格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，其中 `{WorkspaceId}` 替换为控制台中的业务空间 ID。

支持的地域及 region 标识：

- 华北2（北京）：`cn-beijing`
- 新加坡：`ap-southeast-1`
- 美国（弗吉尼亚）：`us-east-1`
- 德国（法兰克福）：`eu-central-1`
- 日本（东京）：`ap-northeast-1`
- 中国香港：`cn-hongkong`

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名以获得更好的性能和稳定性。Responses API 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，需迁移至 `/compatible-mode/v1/responses`。

认证方式统一使用百炼 API Key（环境变量 `DASHSCOPE_API_KEY`）。Anthropic 兼容接口额外支持 `x-api-key` 请求头。

## 支持的模型

各协议支持的模型范围略有不同：

- **Chat Completions / DashScope**：Qwen 商业版与开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、DeepSeek、Kimi、GLM、MiniMax（含三方直供）。
- **Responses**：qwen4-max、qwen3.8-max、qwen3.7-max/plus/flash、qwen3.6/3.5 系列、deepseek-v4 系列、glm-5.x、kimi-k3 系列等。非阿里云直供模型的 Agent 能力（内置工具）受限。
- **Anthropic Messages**：千问 Max/Plus/Flash/Coder/VL、千问开源模型、DeepSeek、Kimi、GLM、MiniMax-M2.5 等。

> **注意**：三方直供模型（如硅基流动 DeepSeek、月之暗面 Kimi）仅在华北2（北京）地域可用，调用前需在百炼控制台开通对应服务。

具体模型名称和计费以 [百炼控制台模型市场](https://bailian.console.aliyun.com/model/market) 为准。

## 关键参数对比

### 输入格式

| 协议 | 输入字段 | 说明 |
| --- | --- | --- |
| Chat Completions | `messages` (array) | 按对话顺序排列的消息数组，支持 system/user/assistant 角色 |
| Responses | `input` (string 或 array) | 支持直接传入字符串，也兼容消息数组；通过 `previous_response_id` 串联多轮对话 |
| Anthropic Messages | `messages` (array) + `system` | system 提示词独立于 messages 之外 |
| DashScope | `input.messages` (array) | 原生格式，功能最完整 |

### 思考强度控制

- **Responses**：通过 `reasoning.effort` 参数控制。
- **Anthropic Messages**：推荐使用 `output_config.effort`（百炼扩展参数）；`thinking.budget_tokens` 即将废弃。
- **Chat Completions / DashScope**：通过 `enable_thinking` 等参数开启深度思考。

### 输出长度限制

- **Anthropic Messages** 中 `max_tokens` 的含义因模型而异：qwen4-max、deepseek-v4 系列、qwen3.8-max/flash 等模型的 `max_tokens` 包含回复内容+思维链；其他模型仅限制回复内容，思考部分由 `thinking.budget_tokens` 单独控制。详见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

### 多模态输入

Chat Completions 支持 `image_url`、`input_audio`、`video`（图片列表）、`video_url` 等内容类型。Responses 支持 `input_image`、`input_file`（PDF，最大 100 MB）。DashScope 多模态接口使用独立的 multimodal-generation 端点。

### 缓存机制

- **Responses**：请求头添加 `x-dashscope-session-cache: enable` 即可自动缓存对话上下文；也支持通过 `prompt_cache_breakpoint` 手动标记显式缓存断点。
- **Anthropic Messages**：通过 `cache_control.type: "ephemeral"` 标记缓存断点，支持 `ttl` 设置（`5m` / `1h`），仅 qwen4-max、qwen4-35b-a3b、kimi-k3.1-pro、kimi-k3 支持 ttl 配置。

## Responses API 特有能力

[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) 接口相比 Chat Completions 的主要优势：

1. **内置工具**：联网搜索（`web_search`）、网页抓取（`web_extractor`）、代码解释器（`code_interpreter`）、文搜图（`web_search_image`）、图搜图（`image_search`）、知识库搜索（`file_search`）、MCP 调用。
2. **简化上下文管理**：传递 `previous_response_id` 即可延续对话，无需手动构建完整消息历史。
3. **响应生命周期管理**：支持 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)、[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)、[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)。

响应状态流转：`queued` → `in_progress` → `completed` / `failed` / `incomplete` / `cancelled`。后台任务可通过 GET 轮询获取结果。

## 限制与注意事项

1. **Responses 上下文截断**：最大输入上下文约为模型窗口大小的 80%（预留 20% 给内置工具和推理），超出部分自动截断，不会报错。
2. **Responses input 条目限制**：开启存储时，单次请求主动传入的 input 最多 1000 个 item；超出后请求仍正常处理，但响应不被存储，后续无法通过 `previous_response_id` 引用。
3. **Anthropic temperature 范围**：百炼取值范围为 [0, 2)，与 Anthropic 官方的 [0.0, 1.0] 不同，迁移时需确认。
4. **Anthropic 接口范围**：仅提供 `/v1/messages`，不提供 `/v1/models` 模型列表接口，客户端的模型发现请求会返回 404。
5. **时间戳单位不一致**：[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 返回的 `created_at` 单位为毫秒，而创建响应/获取响应接口返回的 `created_at` 单位为秒。

> **注意**：Responses API 仅处理文档明确列出的参数，任何未提及的 OpenAI 参数会被静默忽略，不会报错。从 OpenAI 迁移时需逐一确认所用参数是否在支持列表中。

## 快速示例（Python，Chat Completions）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

response = client.chat.completions.create(
    model="qwen3.7-plus",
    messages=[{"role": "user", "content": "你好"}],
)
print(response.choices[0].message.content)
```

将 `{WorkspaceId}` 替换为实际业务空间 ID，确保已配置 `DASHSCOPE_API_KEY` 环境变量并安装 OpenAI SDK。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)


