# qwen api reference

阿里云百炼平台提供多种兼容接口以调用 Qwen 系列及第三方大模型，包括 OpenAI 兼容的 Chat Completions 和 Responses API、Anthropic 兼容 Messages API 以及原生 DashScope API。开发者可根据现有应用架构选择最合适的接入方式，其中 OpenAI 兼容模式迁移成本最低，DashScope 原生接口功能支持最全。本文档汇总了各接口的关键参数、地域端点、模型支持范围及使用限制。

## 支持的接口与模型

百炼平台主要提供以下四种 API 接口形式，不同接口对模型的支持范围和特性有所差异：

| 接口类型 | 描述 | 适用场景 |
| :--- | :--- | :--- |
| **OpenAI 兼容 - Chat** | 与 OpenAI 客户端库直接兼容 | 现有应用迁移、接入第三方工具 |
| **OpenAI 兼容 - Responses** | 内置联网搜索、代码解释器等工具，自动管理对话历史 | 复杂任务处理、Agent 开发 |
| **Anthropic 兼容 - Messages** | 兼容 Anthropic Messages API，支持思考和工具调用 | 从 Claude 生态迁移的应用 |
| **DashScope** | 百炼原生接口 | 需要最完整功能集和参数支持的场景 |

**模型支持概览：**
*   **Qwen 系列**：涵盖 Max、Plus、Flash、VL（视觉）、Coder、Omni（全模态）等商业版及开源版模型。
*   **第三方模型**：支持 DeepSeek、Kimi、GLM、MiniMax 等模型的阿里云直供或特定厂商直供版本。
*   **注意**：三方直供模型通常仅在中国站华北2（北京）地域可用，且需先在控制台开通对应服务 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 关键参数说明

不同接口的请求体结构存在差异，以下是核心参数的对比与说明：

### 通用必选参数

| 参数名 | 类型 | 说明 | 备注 |
| :--- | :--- | :--- | :--- |
| `model` | string | 模型 ID | 具体名称需查阅控制台，如 `qwen-max`, `qwen-plus` 等 |
| `messages` / `input` | array/string | 输入内容 | Chat/Anthropic/DashScope 使用 `messages`；Responses API 使用 `input` |

### OpenAI 兼容 - Chat 特有参数

*   **多模态输入**：`content` 字段支持数组格式，包含 `text`, `image_url`, `input_audio`, `video` 等类型。
    *   `image_url`: 支持 URL 或 Base64 Data URL。自 Qwen4 起，`detail` 参数默认值为 `high`，影响像素处理上限（High: 16777216, Low: 2621440）[OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
    *   `video`: Qwen-VL/Omni 支持视频文件理解，`fps` 控制抽帧频率（默认 2.0）。
*   **上下文管理**：需手动维护完整的消息历史数组。

### OpenAI 兼容 - Responses 特有参数

*   **内置工具**：支持 `web_search`, `code_interpreter`, `file_search` 等工具调用，无需手动实现工具逻辑。
*   **上下文缓存**：通过请求头 `x-dashscope-session-cache: enable` 启用 Session 缓存，降低多轮对话延迟 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
*   **思考强度**：通过 `reasoning.effort` 参数控制模型思考深度。
*   **限制**：最大输入上下文约为模型窗口的 80%，超出部分自动截断且不报错。

### Anthropic 兼容 - Messages 特有参数

*   **鉴权**：支持 `x-api-key` 或 `Authorization: Bearer` 头部传入 API Key。
*   **温度范围**：取值范围为 `[0, 2)`，与 Anthropic 官方 `[0.0, 1.0]` 不同，迁移时需调整 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。
*   **扩展参数**：支持 `output_config` 用于结构化输出和思考强度控制；`thinking.budget_tokens` 即将废弃，建议改用 `output_config.effort`。

## 使用方式与操作流程

### 前置条件

1.  **获取 API Key**：在阿里云百炼控制台创建并获取 API Key。
2.  **确定业务空间 ID (WorkspaceId)**：在控制台“业务空间详情”页面查看。
3.  **安装 SDK**（可选）：若使用 Python/Node.js SDK，需安装对应的 `openai` 或 `dashscope` 库。

### 步骤 1：配置基础 URL (Base URL)

百炼为多个地域提供了专属域名以提升稳定性。请根据部署地域替换 `{WorkspaceId}`。

| 地域 | OpenAI/Anthropic 兼容模式 Base URL | DashScope 原生 HTTP 地址前缀 |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1` |
| **美国 (弗吉尼亚)** | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1` |
| **德国 (法兰克福)** | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1` |
| **日本 (东京)** | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1` |
| **中国香港** | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1` |

> **注意**：旧版通用域名 `dashscope.aliyuncs.com` 仍可用，但建议迁移至上述业务空间专属域名以获得更高性能 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

### 步骤 2：发起请求

#### 示例：OpenAI 兼容 Chat Completions (Python)

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx", # 替换为百炼 API Key
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

#### 示例：OpenAI 兼容 Responses (Python)

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx",
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

response = client.responses.create(
    model="qwen-max",
    input="帮我搜索一下今天的天气",
    tools=[{"type": "web_search"}] # 启用内置联网搜索
)
print(response.output_text)
```

### 步骤 3：验证与后续操作

*   **Chat Completions**：直接读取返回结果中的 `choices`。
*   **Responses API**：
    *   若需查询历史响应，使用 `GET /responses/{response_id}` [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。
    *   若需删除存储的响应，使用 `DELETE /responses/{response_id}` [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)。
    *   若需获取输入项列表，使用 `GET /responses/{response_id}/input_items` [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)。

## 限制与注意事项

1.  **Responses API 兼容性**：
    *   仅处理文档明确列出的参数，未提及的 OpenAI 参数将被忽略。
    *   旧版 URL 路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须使用新版路径 `/compatible-mode/v1/responses` [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
    *   开启存储时，单次请求主动传入的 `input` 最多支持 1000 个 item，超出部分虽正常处理但不被存储。

2.  **Anthropic 兼容差异**：
    *   不提供模型列表接口 (`/v1/models`)，客户端若尝试发现模型会返回 404。
    *   `max_tokens` 的含义因模型而异：对于 Qwen4-Max 等模型，它限制回复+思维链总和；对于其他模型，可能仅限制回复内容 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

3.  **计费与 Token**：
    *   高分辨率图片使用 `detail: high` 时，Token 用量通常高于 `low`。
    *   Responses API 中，推理 Token (`reasoning_tokens`) 会被计入输出 Token 并单独计费。

4.  **地域可用性**：
    *   部分第三方直供模型（如 SiliconFlow DeepSeek）仅在华北2（北京）地域可用，且需预先开通服务。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
