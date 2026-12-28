# qwen api reference

阿里云百炼平台提供多种兼容主流生态的 API 接口用于调用 Qwen 系列模型，包括 OpenAI 兼容模式（Chat Completions 与 Responses）、Anthropic 兼容模式以及 DashScope 原生接口。开发者可根据现有应用架构选择最合适的接入方式，以最低迁移成本实现文本生成、多模态理解及工具调用等功能。本文档汇总了各接口的核心参数、地域配置及关键限制。

## 支持的接口类型与适用场景

百炼平台主要提供以下四种 API 调用方式，具体功能差异如下：

| 接口类型 | 兼容性/特点 | 适用场景 |
| :--- | :--- | :--- |
| **OpenAI Chat Completions** | 完全兼容 OpenAI SDK | 现有基于 OpenAI 的应用迁移，或接入第三方工具 |
| **OpenAI Responses** | 兼容 OpenAI Responses API | 需要内置联网搜索、代码解释器、自动管理对话历史等高级 Agent 能力 |
| **Anthropic Messages** | 兼容 Anthropic Messages API | 从 Claude 生态迁移，支持思考过程输出和工具调用 |
| **DashScope** | 百炼原生接口 | 需要最完整的功能集、特定参数控制或非标准协议集成 |

> **注意**：不同接口对模型的支持范围略有差异。例如，部分三方直供模型（如 SiliconFlow DeepSeek）仅在华北2（北京）地域可用，且需先在控制台开通服务 [原文标题](../../raw/model-api-reference/qwen-api-reference.md)。

## 关键参数说明

### 通用请求参数

所有接口均需指定 `model` 名称和输入内容。以下是各接口特有的关键参数对比：

| 参数名 | 所属接口 | 类型 | 必选 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `model` | 全部 | string | 是 | 模型 ID，如 `qwen-max`, `qwen-plus`, `deepseek-v3` 等。具体列表见控制台。 |
| `messages` / `input` | Chat / Responses | array/string | 是 | 对话上下文。Chat 使用 `messages` 数组；Responses 支持纯字符串或结构化 `input` 数组。 |
| `max_tokens` | Anthropic / DashScope | integer | 视模型而定 | 生成输出的最大 Token 数。在 Anthropic 接口中，该值可能包含思维链长度，具体行为因模型而异 [原文标题](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。 |
| `temperature` | Anthropic | float | 否 | 采样温度。**注意**：百炼取值范围为 `[0, 2)`，与 Anthropic 官方 `[0.0, 1.0]` 不同，迁移时需调整 [原文标题](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。 |
| `reasoning.effort` | Responses | object | 否 | 控制模型的思考强度，替代旧版 `thinking.budget_tokens` [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。 |
| `previous_response_id` | Responses | string | 否 | 用于串联多轮对话，自动回溯历史上下文，无需手动构建消息数组 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。 |

### 多模态输入支持

在 OpenAI Chat Completions 接口中，`content` 字段支持混合输入。当传入图像、音频或视频时，需使用数组格式并指定 `type`：

*   **图片**：`type: "image_url"`，支持 URL 或 Base64 Data URL。Qwen-VL 系列模型支持直接传入视频文件，但需注意像素处理规则（`detail` 参数影响 Token 消耗）[原文标题](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
*   **音频**：`type: "input_audio"`，需指定 `format` (如 mp3, wav)。
*   **视频**：`type: "video"` (图片列表) 或 `type: "video_url"` (视频文件)。Qwen-Omni 模型支持同时理解视觉与音频信息。

## 使用方式与操作流程

### 前置条件

1.  **获取 API Key**：登录阿里云百炼控制台，创建并获取 API Key [原文标题](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
2.  **安装 SDK**：根据选择的接口类型，安装对应的 Python/Node.js SDK（如 `openai` 或 `dashscope`）。
3.  **确定业务空间 ID (`WorkspaceId`)**：在控制台“业务空间详情”页面查看。

### 步骤 1：配置 Base URL

百炼为不同地域提供了专属域名以提升稳定性。请根据部署地域替换 `{WorkspaceId}` 和区域代码。

| 地域 | OpenAI/Responses Base URL | Anthropic Base URL | DashScope HTTP Endpoint |
| :--- | :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `.../api/v1/services/aigc/text-generation/generation` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` | `.../api/v1/services/aigc/text-generation/generation` |
| **美国 (弗吉尼亚)** | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/apps/anthropic` | `.../api/v1/services/aigc/text-generation/generation` |
| **德国 (法兰克福)** | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/apps/anthropic` | `.../api/v1/services/aigc/text-generation/generation` |
| **日本 (东京)** | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/apps/anthropic` | `.../api/v1/services/aigc/text-generation/generation` |
| **中国香港** | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | *文档未提供独立路径，参考其他地域结构* | `.../api/v1/services/aigc/text-generation/generation` |

> **注意**：旧版全局域名 `https://dashscope.aliyuncs.com` 仍可用，但建议迁移至上述业务空间专属域名以获得更高性能 [原文标题](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。此外，OpenAI Responses API 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，请务必使用新版路径 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

### 步骤 2：发起请求

#### 示例：使用 OpenAI SDK 调用 Chat Completions

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx", # 替换为您的 API Key
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

#### 示例：使用 OpenAI SDK 调用 Responses API

Responses API 支持更灵活的输入和内置工具。若需启用 Session 缓存以降低延迟，可在请求头添加 `x-dashscope-session-cache: enable` [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

```python
response = client.responses.create(
    model="qwen-max",
    input="帮我写一个快速排序算法",
    tools=[{"type": "code_interpreter"}] # 启用代码解释器
)
```

### 步骤 3：验证响应

*   **Chat Completions**：检查 `choices` 数组中的 `message.content`。
*   **Responses**：检查 `output` 数组。正文位于 `type: "message"` 项的 `content` 中；推理过程位于 `type: "reasoning"` 项；工具调用结果位于对应的 `*_call` 类型项中 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。
*   **状态码**：HTTP 200 表示成功。若返回 400，常见原因包括参数错误、超出上下文限制或使用了不支持的流式查询参数。

## 限制与注意事项

### 上下文与截断

*   **Responses API 上下文限制**：为预留内置工具调用空间，Responses API 的最大输入上下文约为模型窗口大小的 **80%**。超出部分将自动触发截断，不会报错中断，但可能导致信息丢失 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
*   **Input Item 数量限制**：开启存储时，单次请求主动传入的 `input` 最多支持 **1000 个 item**。超出后请求仍会处理，但该响应不会被存储，后续无法通过 `previous_response_id` 引用 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

### 计费与 Token 计算

*   **推理 Token**：在 Responses API 中，设置 `reasoning.effort` 或开启思考模式时，生成的推理 Token 会被计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。
*   **高分辨率图片**：在 Chat Completions 中使用 `detail: "high"` 处理图片时，输入 Token 用量通常高于 `low` 模式 [原文标题](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

### 接口差异与兼容性

*   **Anthropic 兼容性**：百炼仅提供 `/v1/messages` 接口，不提供 `/v1/models` 模型列表接口。客户端若尝试发现模型列表将收到 404 错误 [原文标题](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。
*   **时间戳单位不一致**：在 Responses API 中，“创建响应”和“检索响应”接口返回的 `created_at` 单位为**秒**，而“获取输入项列表”接口返回的 `created_at` 单位为**毫秒**，开发时需注意转换 [原文标题](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)。
*   **废弃参数**：Anthropic 接口中的 `thinking.budget_tokens` 即将废弃，新接入建议使用 `output_config.effort` 控制思考强度 [原文标题](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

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
