# qwen api reference

阿里云百炼平台提供多种兼容接口用于调用 Qwen 系列及第三方大模型，包括 OpenAI 兼容的 Chat Completions 和 Responses API、Anthropic 兼容 Messages API 以及原生 DashScope API。开发者可根据现有应用架构选择最合适的接入方式，其中 OpenAI 兼容模式迁移成本最低，DashScope 原生接口功能最全。本文档汇总了各接口的核心参数、地域端点、支持模型及关键限制。

## 支持的接口与模型

百炼平台主要提供以下四种接口形式，不同接口对模型的支持范围和特性有所差异：

| 接口类型 | 描述 | 适用场景 |
| :--- | :--- | :--- |
| **OpenAI 兼容 - Chat** | 与 OpenAI 客户端库直接兼容 | 现有 OpenAI 应用迁移、接入第三方工具 |
| **OpenAI 兼容 - Responses** | 内置联网搜索、代码解释器等工具，自动管理对话历史 | 复杂 Agent 任务、多轮对话简化开发 |
| **Anthropic 兼容 - Messages** | 兼容 Anthropic Messages API，支持思考和工具调用 | 从 Claude 生态迁移的应用 |
| **DashScope** | 百炼原生接口 | 需要最完整功能集和参数支持的场景 |

**支持模型范围：**
*   **通用模型**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni。
*   **第三方模型**：DeepSeek、Kimi、GLM、MiniMax 等（部分仅在中国站华北2北京地域可用，需先在控制台开通服务）。
*   **具体模型 ID**：如 `qwen4-max`, `qwen3.7-plus`, `deepseek-v4-pro` 等，详细列表请参见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 及各子文档。

> **注意**：三方直供模型（如 SiliconFlow DeepSeek）仅在中国站的华北2（北京）地域可用，且调用前需在百炼控制台手动开通对应服务。

## 接入端点与地域配置

所有接口均支持多地域部署。调用时需将 `{WorkspaceId}` 替换为真实的业务空间 ID。建议优先使用业务空间专属域名以获得更高稳定性。

### OpenAI 兼容 (Chat & Responses) 与 DashScope 端点

| 地域 | Base URL / SDK 配置 | HTTP 请求路径示例 (Chat) |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |
| **美国 (弗吉尼亚)** | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |
| **德国 (法兰克福)** | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |
| **日本 (东京)** | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |
| **中国香港** | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `POST .../chat/completions` |

*注：DashScope 原生接口的路径略有不同，纯文本模型为 `/api/v1/services/aigc/text-generation/generation`，多模态模型为 `/api/v1/services/aigc/multimodal-generation/generation`。*

### Anthropic 兼容端点

| 地域 | Base URL | HTTP 请求路径 |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `POST .../v1/messages` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` | `POST .../v1/messages` |
| **其他地域** | 同上述格式，替换 region code | `POST .../v1/messages` |

> **注意**：OpenAI 兼容 Responses API 的旧版 URL 路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，请务必迁移至新版路径 `/compatible-mode/v1/responses`。

## 关键参数说明

### 通用必选参数

| 参数名 | 类型 | 描述 | 备注 |
| :--- | :--- | :--- | :--- |
| `model` | string | 模型名称/ID | 必选。具体取值见控制台或各接口文档。 |
| `messages` / `input` | array/string | 输入内容 | Chat API 用 `messages`；Responses API 用 `input`（支持字符串或数组）。 |
| `max_tokens` | integer | 最大输出 Token 数 | Anthropic/DashScope 中常见。不同模型对“思考过程”是否计入此限制有不同定义。 |

### OpenAI 兼容 - Chat 特有参数

*   **多模态输入**：`content` 字段若包含图像、音频或视频，需设为 array 类型。
    *   `type`: `text`, `image_url`, `input_audio`, `video`, `video_url`。
    *   `detail`: 图片处理精度 (`high`, `low`, `auto`)。默认 `high`。高分辨率图片使用 `high` 时 Token 用量通常高于 `low`。
    *   `fps`: 视频抽帧频率，范围 [0.1, 10]，默认 2.0。

### OpenAI 兼容 - Responses 特有参数

*   **上下文管理**：通过传递上一轮响应的 `previous_response_id` 实现多轮对话，无需手动构建消息历史。
*   **Session 缓存**：在请求头添加 `x-dashscope-session-cache: enable` 可自动缓存对话上下文，降低延迟与成本。
*   **思考强度**：通过 `reasoning.effort` 控制模型思考深度。
*   **条目限制**：开启存储时，单次请求主动传入的 `input` 最多支持 1000 个 item。超出后响应不被存储，无法后续查询。

### Anthropic 兼容 - Messages 特有差异

| 差异项 | 百炼行为 | Anthropic 官方行为 |
| :--- | :--- | :--- |
| **Temperature** | 取值范围 `[0, 2)` | 取值范围 `[0.0, 1.0]` |
| **模型发现** | 不提供 `/v1/models` 接口，返回 404 | 提供模型列表接口 |
| **扩展参数** | 支持 `output_config` (结构化输出/effort) | 无此参数 |
| **Thinking** | `thinking.budget_tokens` 即将废弃，建议用 `output_config.effort` | 使用 `thinking.budget_tokens` |

## 操作流程：以 OpenAI 兼容 Responses API 为例

以下是创建并获取一个带工具调用的响应的标准流程：

1.  **前置条件**
    *   获取百炼 API Key ([原文标题](../../raw/model-api-reference/qwen-api-reference.md))。
    *   安装 OpenAI SDK 或准备 HTTP 客户端。
    *   确定业务空间 ID (`{WorkspaceId}`)。

2.  **创建响应 (Create Response)**
    *   发送 POST 请求至 `/compatible-mode/v1/responses`。
    *   设置 `model` (如 `qwen3.8-max`) 和 `input`。
    *   可选：启用工具（如 `web_search`, `code_interpreter`）。
    *   记录返回的 `id` (格式 `resp_xxx`)。

3.  **获取响应状态 (Retrieve Response)**
    *   若为异步或长耗时任务，发送 GET 请求至 `/compatible-mode/v1/responses/{response_id}`。
    *   检查 `status` 字段：
        *   `queued` / `in_progress`: 继续轮询。
        *   `completed`: 读取 `output` 中的结果。
        *   `failed` / `cancelled`: 检查 `error` 字段。
    *   引用出处：[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)

4.  **验证与清理**
    *   解析 `output` 数组，提取 `type` 为 `message` 的 `content` 作为最终回复。
    *   若不再需要该响应数据，可发送 DELETE 请求至 `/compatible-mode/v1/responses/{response_id}` 删除存储。
    *   引用出处：[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)

## 限制与注意事项

1.  **上下文截断**：Responses API 的最大输入上下文约为模型窗口大小的 80%（预留 20% 给工具和推理），超出部分自动截断且不报错。
2.  **计费差异**：
    *   开启思考模式（Reasoning）时，推理 Token 会被计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
    *   高分辨率图片处理（`detail=high`）通常比低分辨率消耗更多 Input Tokens。
3.  **SDK 兼容性**：
    *   Node.js SDK 中删除响应的方法名为 `del` 而非 `delete`。
    *   Python SDK 中获取输入项列表的方法为 `client.responses.input_items.list()`。
4.  **时间戳单位不一致**：
    *   “创建/检索响应”接口返回的 `created_at` 单位为**秒**。
    *   “获取输入项列表”接口返回的 `created_at` 单位为**毫秒**。
    *   引用出处：[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
5.  **文件上传限制**：
    *   Responses API 中 `input_file` 类型目前仅支持 PDF，最大 100 MB。
    *   页数上限取决于 OCR 任务类型：`document_parsing` 最大 50 页，其他情况最大 10 页。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
