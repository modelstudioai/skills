# qwen api reference

阿里云百炼平台提供多种兼容主流框架的 API 接口以调用千问（Qwen）及第三方模型，主要包括推荐的 OpenAI 兼容 Responses API、传统的 Chat Completions API、Anthropic 兼容 Messages API 以及功能最全的原生 DashScope API。开发者可根据现有应用架构选择接入方式，其中 Responses API 在多轮对话管理、内置工具调用及上下文缓存方面具有显著优势。

## 支持的接口与模型

百炼平台支持通过以下四种主要协议接入模型服务：

| 接口类型 | 推荐场景 | 核心特性 |
| :--- | :--- | :--- |
| **OpenAI兼容-Responses** | **新项目首选** | 支持响应 ID 续聊、内置联网搜索/代码解释器等工具、Session 缓存降低延迟。 |
| **OpenAI兼容-Chat** | 已有 Chat 应用迁移 | 兼容标准 `messages` 数组输入，适用于仅支持该接口的第三方工具。 |
| **Anthropic兼容-Messages** | Anthropic 生态迁移 | 兼容 Claude 格式，支持思考过程（Thinking）和工具调用。 |
| **DashScope** | 需要原生完整功能 | 百炼原生接口，提供最完整的参数支持和特定地域的多模态能力。 |

**支持的模型列表：**
不同接口支持的模型略有差异，常见模型包括 `qwen4-max`, `qwen3.8-max`, `qwen3.7-plus`, `qwen3.5-flash`, `deepseek-v4-pro`, `kimi-k3` 等。具体可用模型需参考各接口文档中的“支持的模型”章节。例如，[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) 中列出了 Responses API 支持的详细模型 ID，而 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) 则针对 Anthropic 协议提供了特定的模型映射。

> **注意**：非列表中阿里云百炼直供文本生成模型在 Responses API 中仅支持基础兼容能力，Agent 能力（如内置工具）受限。三方直供模型（如 SiliconFlow DeepSeek）仅在华北2（北京）地域可用，且部分模型将于 2027 年下线，请留意官方公告。

## 关键参数对比

不同接口在参数命名和行为上存在差异，以下是核心参数的对照表：

| 功能项 | Responses API (推荐) | Chat Completions API | Anthropic Messages API | DashScope API |
| :--- | :--- | :--- | :--- | :--- |
| **输入字段** | `input` (string 或 array) | `messages` (array) | `messages` (array) + `system` | `input.messages` / `input.prompt` |
| **最大输出长度** | `max_output_tokens` | `max_tokens` 或 `max_completion_tokens` | `max_tokens` (必选) | `parameters.max_tokens` |
| **思考强度控制** | `reasoning.effort` | `enable_thinking` (布尔值) | `output_config.effort` | `parameters.enable_thinking` |
| **多轮对话标识** | `previous_response_id` | 手动传入历史 `messages` | 手动传入历史 `messages` | 手动传入历史 `messages` |
| **流式输出** | `stream=true` | `stream=true` | `stream=true` | `X-DashScope-SSE: enable` |
| **存储响应** | `store` (默认 true) | N/A (无状态) | N/A (无状态) | N/A (无状态) |

**参数说明细节：**
*   **Responses API 的 `input`**：支持直接传入字符串（如 `"你好"`）或消息对象数组。若开启存储，单次请求主动传入的 `input` 最多支持 1000 个 item。
*   **Anthropic API 的 `temperature`**：取值范围为 `[0, 2)`，与 Anthropic 官方的 `[0.0, 1.0]` 不同，迁移时需调整。
*   **DashScope 的多模态端点**：纯文本模型使用 `/text-generation/generation`，多模态模型（如 Qwen-VL/Omni）使用 `/multimodal-generation/generation`。

## 使用方式与操作流程

### 前置条件
1.  获取并配置 [API Key](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
2.  确定业务空间 ID (`{WorkspaceId}`)，可在百炼控制台查看。
3.  安装对应 SDK（如 Python `openai` 库或 `dashscope` 库）。

### 步骤 1：选择接口与配置 Base URL
根据所选接口配置正确的 `base_url`。百炼已推出业务空间专属域名以提升稳定性，建议优先使用新域名格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/...`。

*   **Responses API**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses`
*   **Chat API**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions`
*   **Anthropic API**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages`

### 步骤 2：构建请求体
以 Responses API 为例，构建包含模型、输入和思考强度的请求：

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx", # 替换为百炼 API Key
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

response = client.responses.create(
    model="qwen4-max",
    input=[
        {"role": "system", "content": "请简短回答。"},
        {"role": "user", "content": "你好！"}
    ],
    reasoning={"effort": "none"}, # 关闭思考模式
    store=True # 保存响应以便后续查询
)
print(response.output_text)
```

### 步骤 3：处理响应与多轮对话
*   **Responses API**: 从 `response.id` 获取响应 ID。下一轮对话时，传入 `previous_response_id=response.id` 即可自动携带上下文，无需重复发送历史消息。
*   **Chat/Anthropic/DashScope**: 需手动将上一轮的助手回复追加到 `messages` 数组中。

### 验证
检查返回结果中的 `status` 字段是否为 `completed`，并确认 `usage` 中的 Token 消耗符合预期。对于后台任务（Responses API），可通过 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) 接口轮询状态。

## 限制与注意事项

1.  **上下文截断**：Responses API 的最大输入上下文约为模型窗口大小的 80%（预留 20% 给工具和推理），超出部分会自动截断且不报错。
2.  **URL 路径变更**：OpenAI 兼容 Responses API 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移至 `/compatible-mode/v1/responses`。
3.  **自定义数据头**：Responses API 暂不支持通过 `X-DashScope-Custom-Data` 请求头写入审计日志，依赖此功能的请求需保留原 Chat Completions 调用。
4.  **图片处理精度**：在 Chat Completions 中，`detail` 参数影响图像处理的像素上限。`high` 模式按原图分辨率处理（上限 16777216 像素），`low` 模式上限为 2621440 像素。高分辨率图片使用 `high` 会导致更高的 Token 消耗。
5.  **错误处理**：删除或获取不存在的 Response ID 时，会返回 `InvalidParameter` 错误。

> **注意**：不同文档间关于 `max_tokens` 的定义存在细微差别。在 Anthropic 兼容接口中，对于部分模型（如 qwen4-max），`max_tokens` 限制的是“回复内容+思维链”的总和；而在其他模型或接口中，可能仅限制回复内容。请务必查阅对应模型的详细参数说明。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [迁移到 Responses API](../../raw/model-api-reference/qwen-api-reference/migrate-to-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-to-responses)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
