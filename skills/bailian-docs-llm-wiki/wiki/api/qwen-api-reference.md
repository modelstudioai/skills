# qwen api reference

阿里云百炼平台提供多种兼容主流生态的 API 接口用于调用 Qwen 及第三方大模型，包括 OpenAI 兼容模式（Chat/Responses）、Anthropic 兼容模式以及 DashScope 原生接口。开发者可根据现有应用架构选择最合适的接入方式，以最低迁移成本实现文本生成、多模态理解及 Agent 工具调用等功能。本文档汇总了各接口的核心参数、地域配置及关键限制。

## 1. 支持的接口类型与特性

百炼平台主要提供以下四种 API 调用方式，具体差异如下：

| 接口类型 | 兼容性目标 | 核心特性 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **OpenAI Chat** | OpenAI Chat Completions | 标准对话格式，支持多模态输入 | 快速迁移现有 OpenAI 应用，通用对话场景 |
| **OpenAI Responses** | OpenAI Responses API | 内置联网搜索、代码解释器等工具；自动管理上下文 | 复杂 Agent 任务，需简化历史消息管理的场景 |
| **Anthropic Messages** | Anthropic Messages API | 支持思考过程（Thinking）和工具调用 | 从 Claude 生态迁移的应用 |
| **DashScope** | 百炼原生协议 | 功能最全，支持所有百炼特有参数 | 需要深度定制或调用百炼独有功能的场景 |

> **注意**：[文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 指出，不同接口在参数支持上存在差异。例如，Responses API 仅处理文档明确列出的参数，未提及的 OpenAI 参数会被忽略。

## 2. 接入地址与地域配置

所有接口均支持多地域部署。调用时需将 `{WorkspaceId}` 替换为真实的业务空间 ID。建议优先使用业务空间专属域名以获得更高稳定性。

### 2.1 OpenAI 兼容接口 (Chat & Responses)

| 地域 | Base URL (SDK) | HTTP Endpoint (Chat) | HTTP Endpoint (Responses) |
| :--- | :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |
| **美国 (弗吉尼亚)** | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |
| **德国 (法兰克福)** | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |
| **日本 (东京)** | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |
| **中国香港** | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` | `POST .../responses` |

*来源：[OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md), [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)*

### 2.2 Anthropic 兼容接口

| 地域 | Base URL (SDK) | HTTP Endpoint |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `POST .../v1/messages` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` | `POST .../v1/messages` |
| **其他地域** | 同上述格式，替换 Region ID | - |

*来源：[Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)*

### 2.3 DashScope 原生接口

DashScope 接口区分纯文本与多模态端点：

| 模型类型 | HTTP Endpoint 示例 (北京) | SDK 配置要点 |
| :--- | :--- | :--- |
| **纯文本** | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation` | `region="cn-beijing"` |
| **多模态** | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | `region="cn-beijing"` |

*来源：[DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)*

## 3. 关键请求参数详解

### 3.1 通用必选参数

| 参数名 | 类型 | 说明 | 备注 |
| :--- | :--- | :--- | :--- |
| `model` | string | 模型名称/ID | 如 `qwen-max`, `qwen-plus`, `deepseek-v4-pro` 等。三方直供模型仅在北京地域可用且需开通服务。 |
| `messages` / `input` | array/string | 对话内容 | Chat API 使用 `messages` 数组；Responses API 使用 `input` (string 或 array)。 |
| `api_key` | header | 认证密钥 | 通过 `Authorization: Bearer <key>` 或 `x-api-key` 传递。 |

### 3.2 OpenAI Chat API 特有参数

| 参数名 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `temperature` | float | 文档未提供 | 控制随机性。 |
| `max_tokens` | int | 文档未提供 | 输出最大 Token 数。 |
| `stream` | bool | false | 是否流式输出。 |
| `detail` | string | high | **图像精度**。仅 Qwen4+ Max/Plus/Flash 支持。可选 `high`(原图,上限16M像素), `low`(上限2.6M像素), `auto`。显式传入 `max_pixels` 时优先于 `detail`。 |

*来源：[OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)*

### 3.3 OpenAI Responses API 特有参数

| 参数名 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `store` | bool | true | 是否存储响应。若为 false，后续无法通过 ID 查询或删除。 |
| `previous_response_id` | string | null | 上一轮响应的 ID，用于串联多轮对话，无需手动构建历史消息。 |
| `reasoning.effort` | string | null | 控制思考强度。替代旧版 `thinking.budget_tokens`。 |
| `tools` | array | [] | 内置工具列表，如 `web_search`, `code_interpreter`, `file_search` 等。 |

> **注意**：Responses API 的最大输入上下文约为模型窗口大小的 80%，预留 20% 给工具调用和推理。超出部分会自动截断而不报错。开启存储时，单次请求主动传入的 `input` 最多支持 1000 个 item。

*来源：[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)*

### 3.4 Anthropic Messages API 特有参数

| 参数名 | 类型 | 范围/默认 | 说明 |
| :--- | :--- | :--- | :--- |
| `max_tokens` | int | 必选 | 生成输出的最大 Token 数。**注意**：对于 Qwen4-Max 等模型，此值包含思维链长度；对于其他模型，仅限制回复内容。 |
| `temperature` | float | [0, 2) | **差异点**：百炼取值范围为 [0, 2)，而 Anthropic 官方为 [0.0, 1.0]。迁移时需调整。 |
| `system` | string/array | 可选 | 系统提示词。支持数组形式以标记缓存断点 (`cache_control`)。 |
| `thinking` | object | 可选 | 思考配置。`budget_tokens` 即将废弃，建议使用 `output_config.effort`。 |

*来源：[Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)*

## 4. 操作流程：Responses API 生命周期管理

Responses API 提供了更完整的会话管理能力，以下是典型的多轮对话流程：

1.  **前置条件**：获取 API Key，确定 `{WorkspaceId}`，安装 OpenAI SDK。
2.  **创建响应**：
    *   调用 `POST /compatible-mode/v1/responses`。
    *   设置 `store=true` (默认) 以便后续查询。
    *   记录返回结果中的 `id` (格式 `resp_xxx`)。
    *   *出处：[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)*
3.  **获取响应状态/结果**：
    *   调用 `GET /compatible-mode/v1/responses/{response_id}`。
    *   检查 `status` 字段：`queued`/`in_progress` 表示进行中，`completed` 表示完成。
    *   完成后从 `output` 数组中提取 `type=message` 的内容。
    *   *出处：[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)*
4.  **查看输入历史**：
    *   调用 `GET /compatible-mode/v1/responses/{response_id}/input_items`。
    *   支持分页参数 `limit` (1-100, 默认20) 和 `order` (asc/desc)。
    *   *出处：[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)*
5.  **删除响应**：
    *   调用 `DELETE /compatible-mode/v1/responses/{response_id}`。
    *   返回 `deleted: true` 表示成功。
    *   *出处：[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)*

## 5. 限制与注意事项

*   **模型可用性**：
    *   三方直供模型（如 SiliconFlow DeepSeek）仅在中国站华北2（北京）地域可用，且需在控制台单独开通服务。
    *   Responses API 对非列表内的阿里云直供模型仅支持基础兼容，Agent 能力受限。
*   **视频输入限制**：
    *   Qwen-VL/Omni 系列：图片列表形式视频支持 4–8000 张（公网URL）或最多 250 张（Base64）。
    *   `fps` 参数：默认 2.0，范围 [0.1, 10]。MiniMax 系列模型范围不同 ([0.2, 5])。
*   **PDF 文件限制**：
    *   Responses API 中 `input_file` 仅支持 PDF，最大 100 MB。
    *   OCR 解析页数取决于任务类型，普通理解建议参考特定模型文档。
*   **时间戳单位差异**：
    *   > **注意**：[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 返回的 `created_at` 单位为**毫秒**，而 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) 返回的 `created_at` 单位为**秒**。开发时需注意转换。
*   **域名迁移**：
    *   旧版 Responses API 路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移至新版路径 `/compatible-mode/v1/responses`。

## 来源文档

- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
