# qwen api reference

阿里云百炼平台提供多种兼容接口以调用 Qwen 系列及第三方大模型，包括 OpenAI 兼容的 Chat Completions 和 Responses API、Anthropic 兼容 Messages API 以及原生 DashScope API。开发者可根据现有应用架构选择最合适的接入方式，其中 OpenAI 兼容模式迁移成本最低，而 DashScope 原生接口提供最完整的功能集与参数支持。

## 支持的接口类型

百炼平台主要提供以下四种接口形式，具体功能差异如下：

1.  **OpenAI 兼容 - Chat Completions**：与 OpenAI 客户端库直接兼容，适用于大多数标准对话场景，支持多模态输入（文本、图像、音频、视频）。详见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
2.  **OpenAI 兼容 - Responses**：内置联网搜索、代码解释器等工具，自动管理对话历史，简化上下文维护。详见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
3.  **Anthropic 兼容 - Messages**：兼容 Anthropic Messages API，支持思考过程输出和工具调用，适合从 Claude 生态迁移的应用。详见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。
4.  **DashScope 原生接口**：百炼官方 SDK 接口，支持所有高级特性如显式缓存、特定模型参数等。详见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

## 关键请求参数

不同接口的参数命名略有差异，但核心逻辑一致。以下是通用关键参数说明：

*   **model** (必选)：指定模型名称。支持 Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、DeepSeek、Kimi、GLM 等。三方直供模型通常仅在中国站华北2（北京）地域可用。
*   **messages / input** (必选)：
    *   在 Chat/DashScope 接口中为 `messages` 数组，包含 `system`、`user`、`assistant` 角色消息。
    *   在 Responses 接口中为 `input`，支持纯字符串或消息数组。
    *   **多模态支持**：User Message 的 `content` 可包含 `text`、`image_url`、`input_audio`、`video` 等类型。注意 `detail` 参数用于控制图片处理精度（high/low/auto），高分辨率图片使用 `high` 会增加 Token 消耗。
*   **max_tokens**：限制生成输出的最大 Token 数。
    > **注意**：在 Anthropic 兼容接口中，`max_tokens` 的含义因模型而异。对于部分模型（如 qwen4-max），它限制的是“回复内容+思维链”的总和；而对于其他模型，它仅限制回复内容，思维链长度由 `thinking.budget_tokens` 单独控制。此外，Anthropic 兼容接口的 `temperature` 取值范围为 [0, 2)，与官方 Anthropic API 的 [0.0, 1.0] 不同。
*   **tools / tool_choice**：定义可供模型调用的函数或内置工具（如 web_search, code_interpreter）。Responses API 对内置工具的支持更为完善。

## 使用方式与端点配置

### Base URL 配置
所有接口均建议使用业务空间专属域名以提升稳定性和性能。格式通常为：
`https://{WorkspaceId}.{Region}.maas.aliyuncs.com/...`

*   **OpenAI 兼容路径**：`/compatible-mode/v1/chat/completions` 或 `/compatible-mode/v1/responses`
*   **Anthropic 兼容路径**：`/apps/anthropic/v1/messages`
*   **DashScope 原生路径**：`/api/v1/services/aigc/text-generation/generation` (纯文本) 或 `/api/v1/services/aigc/multimodal-generation/generation` (多模态)

> **注意**：旧版 URL 路径（如 `/api/v2/apps/protocols/compatible-mode/v1/responses`）已停止维护，请尽快迁移至新版路径。

### 认证方式
*   **OpenAI/DashScope**：通过 `Authorization: Bearer <API_KEY>` 请求头传入。
*   **Anthropic 兼容**：支持 `x-api-key` 或 `Authorization: Bearer` 请求头，二者选其一即可。

### SDK 示例 (Python)
```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

## 限制与注意事项

1.  **上下文窗口限制**：
    *   Responses API 的最大输入上下文约为模型窗口大小的 80%，预留 20% 给工具调用和推理生成。超出部分会自动截断而不报错。
    *   Chat Completions 接口需手动管理消息历史长度，避免超过模型最大上下文限制。
2.  **存储与查询限制**：
    *   Responses API 中，若开启存储 (`store=true`)，单次请求主动传入的 `input` 最多支持 1000 个 item。超出限制时请求仍会处理，但本次响应不被存储，后续无法通过 `previous_response_id` 引用。
    *   获取输入项列表接口返回的 `created_at` 单位为毫秒，而创建/检索响应接口返回的 `created_at` 单位为秒，开发时需注意时间戳单位转换。
3.  **模型兼容性**：
    *   并非所有模型都支持所有接口的高级特性。例如，非阿里云百炼直供的文本生成模型在 Responses API 中仅支持基础兼容能力，Agent 能力（如内置工具）受限。
    *   Qwen-VL 仅部分模型支持直接传入视频文件，多数情况需传入图片列表形式的视频帧。
4.  **地域可用性**：
    *   三方直供模型（如 SiliconFlow DeepSeek）仅在中国站华北2（北京）地域可用，且需在控制台开通对应服务。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)


