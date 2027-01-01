# qwen api reference

阿里云百炼平台提供多种兼容主流框架的 API 接口以调用千问（Qwen）系列模型，包括推荐的 OpenAI 兼容 Responses API、传统的 Chat Completions API、Anthropic 兼容 Messages API 以及功能最全的原生 DashScope API。开发者可根据现有应用架构选择接入方式，其中 Responses API 支持内置工具调用、简化多轮对话管理及后台任务处理。本文档汇总了各接口的核心参数、地域端点及迁移注意事项。

## 支持的接口与模型

百炼平台目前主要提供以下四种 API 接入方式，不同接口对模型的支持范围略有差异：

| 接口类型 | 推荐场景 | 核心特性 | 参考文档 |
| :--- | :--- | :--- | :--- |
| **OpenAI兼容-Responses** | 新项目首选 | 支持 `previous_response_id` 串联多轮对话；内置联网搜索、代码解释器等工具；支持后台任务。 | [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) |
| **OpenAI兼容-Chat** | 存量应用/第三方工具 | 标准 Chat Completions 格式；需手动维护消息历史；部分模型支持思考模式。 | [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) |
| **Anthropic兼容-Messages** | Anthropic 生态迁移 | 兼容 Claude 格式；支持 `thinking.budget_tokens` 控制思考长度；仅支持 Messages 接口。 | [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) |
| **DashScope** | 需要原生高级功能 | 百炼原生接口；提供最完整的参数集和功能支持；区分文本与多模态端点。 | [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) |

### 支持的主要模型列表

不同接口支持的模型 ID 存在细微差别，以下为常见支持模型：

*   **Qwen Max 系列**: `qwen4-max`, `qwen3.8-max`, `qwen3.7-max` 等
*   **Qwen Plus 系列**: `qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus` 等
*   **Qwen Flash 系列**: `qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash` 等
*   **开源/特定版本**: `qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.5-27b` 等
*   **第三方模型**: `deepseek-v4-pro`, `kimi-k3.1-pro`, `glm-5.3` 等（仅在部分接口和地域可用）

> **注意**：非列表中阿里云百炼直供文本生成模型在 Responses API 中仅支持基础兼容能力，Agent 能力（如内置工具）受限。三方直供模型通常仅在华北2（北京）地域可用，且需在控制台开通服务。

## 关键参数说明

### 通用请求参数

| 参数名 | 类型 | 必选 | 说明 | 适用接口 |
| :--- | :--- | :--- | :--- | :--- |
| `model` | string | 是 | 模型 ID，如 `qwen4-max`。 | 所有接口 |
| `input` / `messages` | array/string | 是 | **Responses**: 输入内容，支持字符串或条目数组。<br>**Chat/Anthropic**: 消息历史数组。 | Responses / Chat / Anthropic |
| `max_output_tokens` / `max_tokens` | integer | 否 | 输出 Token 上限。<br>**Responses**: `max_output_tokens`<br>**Chat**: `max_tokens`<br>**Anthropic**: `max_tokens` (必选) | 对应接口 |
| `reasoning.effort` / `enable_thinking` | object/bool | 否 | 控制思考强度。<br>**Responses**: `{"effort": "none"}`<br>**Chat**: `extra_body={"enable_thinking": False}` | Responses / Chat |
| `store` | boolean | 否 | 是否存储响应以便后续查询。**Responses API 默认为 true**。 | Responses |
| `temperature` | float | 否 | 采样温度。<br>**Anthropic**: 取值范围 `[0, 2)`，与官方 `[0.0, 1.0]` 不同。 | 所有接口 |

### Responses API 特有参数

*   **`previous_response_id`**: 传入上一轮响应的 ID，服务端自动加载上下文，无需重复发送历史消息。
*   **`tools`**: 配置内置工具，如 `web_search`, `code_interpreter`, `file_search` 等。
*   **`background`**: 设置为 `true` 时，请求转为异步后台任务，可通过响应 ID 轮询状态。

### Anthropic API 特有参数

*   **`system`**: 系统提示词，支持字符串或包含 `cache_control` 的对象数组以启用显式缓存。
*   **`thinking.budget_tokens`**: 控制思考过程的 Token 预算（即将废弃，建议迁移至 `output_config.effort`）。

## 使用方式与操作流程

### 前置条件

1.  获取并配置 [API Key](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
2.  确定业务空间 ID (`WorkspaceId`)，可在百炼控制台查看。
3.  安装对应的 SDK（如 Python `openai` 库或 `dashscope` 库）。

### 步骤 1：选择接入端点 (Base URL)

根据部署地域选择正确的 Base URL。百炼已推出业务空间专属域名以提升性能，建议使用新域名格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`。

| 地域 | Region Code | 新域名示例 (Responses/Chat) | 旧域名 (仍可用) |
| :--- | :--- | :--- | :--- |
| 华北2（北京） | cn-beijing | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://dashscope.aliyuncs.com` |
| 新加坡 | ap-southeast-1 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://dashscope-intl.aliyuncs.com` |
| 美国（弗吉尼亚） | us-east-1 | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | - |
| 德国（法兰克福） | eu-central-1 | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | - |
| 日本（东京） | ap-northeast-1 | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | - |
| 中国香港 | cn-hongkong | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | - |

> **注意**：Anthropic 兼容接口的路径为 `/apps/anthropic/v1/messages`，DashScope 原生接口路径为 `/api/v1/services/aigc/text-generation/generation`。

### 步骤 2：发起请求

#### 示例：使用 Responses API 创建响应

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

response = client.responses.create(
    model="qwen4-max",
    input=[
        {"role": "system", "content": "请简短回答。"},
        {"role": "user", "content": "你好！"}
    ],
    reasoning={"effort": "none"},
    store=True, # 默认值，允许后续通过 ID 查询
)

print(response.output_text)
```

#### 示例：从 Chat Completions 迁移到 Responses

若已有 Chat 应用，需进行以下映射调整，详见 [迁移到 Responses API](../../raw/model-api-reference/qwen-api-reference/migrate-to-responses.md)：

1.  **端点变更**: `/chat/completions` -> `/responses`
2.  **方法变更**: `chat.completions.create` -> `responses.create`
3.  **参数映射**:
    *   `messages` -> `input`
    *   `max_tokens` -> `max_output_tokens`
    *   `reasoning_effort` -> `reasoning.effort`
4.  **响应解析**:
    *   Chat: `completion.choices[0].message.content`
    *   Responses: `response.output_text` 或遍历 `response.output` 数组查找 `type="message"` 的项。

### 步骤 3：验证与管理响应

对于 Responses API，若 `store=true`，可使用以下操作管理响应：

1.  **获取响应详情**: `GET /responses/{response_id}` ([获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md))
2.  **删除响应**: `DELETE /responses/{response_id}` ([删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md))
3.  **获取输入项列表**: `GET /responses/{response_id}/input_items` ([获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md))

## 限制与注意事项

### 上下文与截断

*   **Responses API**: 最大输入上下文约为模型窗口大小的 80%（预留 20% 给工具和推理）。超出部分将自动触发截断，不会报错中断。
*   **Input Item 限制**: 开启存储时，单次请求主动传入的 `input` 最多支持 1000 个 item。超出后请求仍处理但响应不被存储，无法通过 `previous_response_id` 引用。

### 计费与缓存

*   **Session 缓存**: Responses API 支持在请求头添加 `x-dashscope-session-cache: enable` 以降低多轮对话成本。
*   **显式缓存**: 支持在 `input_text` 或 `system` 消息中设置 `prompt_cache_breakpoint` 或 `cache_control` 来标记缓存断点，命中后按缓存读取计费。支持模型包括 `qwen4-max`, `kimi-k3.1-pro` 等。

### 已知问题与兼容性

> **注意**：Responses API 暂不支持通过 `X-DashScope-Custom-Data` 请求头将自定义业务标识写入审计日志。依赖此功能的请求请暂时保留原 Chat Completions 调用。

> **注意**：Anthropic 兼容接口不提供模型列表接口 (`/v1/models`)，客户端的模型发现请求会返回 404。

> **注意**：`thinking.budget_tokens` 参数在 Anthropic 兼容接口中即将废弃，新接入建议使用 `output_config.effort` 控制思考强度。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [迁移到 Responses API](../../raw/model-api-reference/qwen-api-reference/migrate-to-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-to-responses)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
