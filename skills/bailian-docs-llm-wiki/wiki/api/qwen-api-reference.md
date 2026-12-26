# qwen api reference

阿里云百炼平台提供多种兼容接口以调用 Qwen 系列及第三方大模型，包括 OpenAI 兼容的 Chat Completions 和 Responses API、Anthropic 兼容 Messages API 以及原生 DashScope API。开发者可根据现有应用架构选择最合适的接入方式，其中 OpenAI 兼容模式迁移成本最低，DashScope 原生接口功能支持最全。本文档汇总了各接口的核心参数、地域端点、模型支持范围及关键限制。

## 1. 支持的接口与模型

百炼平台主要提供以下四种接口形式，不同接口对模型的支持范围和特性有所差异：

| 接口类型 | 兼容性/特点 | 适用场景 |
| :--- | :--- | :--- |
| **OpenAI 兼容 - Chat** | 完全兼容 OpenAI `chat/completions` 格式 | 现有 OpenAI 应用无缝迁移，接入第三方工具 |
| **OpenAI 兼容 - Responses** | 兼容 OpenAI Responses API，内置联网搜索、代码解释器等工具 | 需要自动管理对话历史、使用内置 Agent 能力的复杂任务 |
| **Anthropic 兼容 - Messages** | 兼容 Anthropic `messages` 格式，支持思考（Thinking）和工具调用 | 从 Claude 生态迁移，或偏好 Anthropic 消息结构的应用 |
| **DashScope 原生** | 百炼原生接口，提供最完整的功能集和参数支持 | 需要精细控制多模态输入、显式缓存等高级特性的场景 |

**模型支持概览：**
*   **Qwen 系列**：涵盖 Qwen-Max, Plus, Flash, Coder, VL (视觉), Omni (全模态) 等商业版及开源版模型。
*   **第三方模型**：支持 DeepSeek, Kimi, GLM, MiniMax 等模型的阿里云直供或特定厂商直供版本。
*   **注意**：三方直供模型通常仅在中国站华北2（北京）地域可用，且需先在控制台开通对应服务 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 2. 接入端点与地域配置

所有接口均支持多地域部署。调用时需将 `{WorkspaceId}` 替换为真实的业务空间 ID。百炼已推出业务空间专属域名以提升稳定性和性能，建议优先使用新域名 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

### 2.1 OpenAI 兼容接口 (Chat & Responses)

| 地域 | Base URL (SDK配置) | HTTP 请求路径示例 |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |
| **美国 (弗吉尼亚)** | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |
| **德国 (法兰克福)** | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |
| **日本 (东京)** | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |
| **中国香港** | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` 或 `/responses` |

> **注意**：OpenAI兼容-Responses API 的旧版URL路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，请尽快迁移至新版路径 `/compatible-mode/v1/responses` [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

### 2.2 Anthropic 兼容接口

| 地域 | Base URL (SDK配置) | HTTP 请求路径 |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `/v1/messages` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` | `/v1/messages` |
| **其他地域** | 同 OpenAI 兼容格式，替换域名部分即可 | `/v1/messages` |

认证方式支持通过 `x-api-key` 或 `Authorization: Bearer` 请求头传入百炼 API Key [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

### 2.3 DashScope 原生接口

DashScope 区分纯文本和多模态模型的不同端点：

| 模型类型 | 地域示例 (北京) | HTTP 请求路径 |
| :--- | :--- | :--- |
| **纯文本模型** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation` | POST |
| **多模态模型** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | POST |

SDK 配置需指定 `workspace` 和 `region` 参数 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

## 3. 关键参数说明

### 3.1 通用必选参数

| 参数名 | 类型 | 描述 | 备注 |
| :--- | :--- | :--- | :--- |
| `model` | string | 模型名称/ID | 具体模型列表见控制台或各接口文档 |
| `messages` / `input` | array/string | 对话上下文或输入内容 | Chat/Anthropic/DashScope 用 `messages`；Responses 用 `input` |
| `max_tokens` | integer | 生成输出的最大 Token 数 | Anthropic 接口中为必选；不同模型对思维链长度的计算规则不同 |

### 3.2 多模态输入参数 (OpenAI Chat / DashScope)

当输入包含图像、音频或视频时，`content` 字段需为数组，元素包含 `type` 及对应数据对象：

| type 值 | 数据对象字段 | 描述 | 限制/默认值 |
| :--- | :--- | :--- | :--- |
| `text` | `text` | 文本内容 | - |
| `image_url` | `url`, `detail` | 图片 URL 或 Base64 | `detail`: high(默认)/low/auto; 像素上限 16777216 (high) |
| `input_audio` | `data`, `format` | 音频 URL 或 Base64 | `format`: mp3/wav 等 |
| `video` | `array` of URLs | 图片列表形式的视频 | Qwen4-Max 等支持 4-8000 张公网 URL 图片 |
| `video_url` | `url`, `fps` | 视频文件 URL | `fps`: 0.1-10, 默认 2.0; Qwen-Omni 支持音频+视觉 |

> **注意**：DeepSeek V4.1 Flash 支持 `detail` 值为 `original`，行为与 `high` 相同但兼容官方定义 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

### 3.3 Responses API 特有参数

| 参数名 | 类型 | 描述 | 限制 |
| :--- | :--- | :--- | :--- |
| `previous_response_id` | string | 上一轮响应的 ID | 用于串联多轮对话，无需手动构建历史消息 |
| `store` | boolean | 是否存储响应 | 默认为 `true`；若设为 `false`，后续无法通过 ID 查询或删除 |
| `reasoning.effort` | string | 思考强度控制 | 替代旧的 `thinking.budget_tokens`，影响推理 Token 消耗 |
| `input` | string/array | 输入项 | 开启存储时，单次请求主动传入最多 1000 个 item |

Responses API 的最大输入上下文约为模型窗口大小的 80%，超出部分会自动截断而不报错 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

## 4. 操作流程

### 步骤 1：前置准备
1.  **获取 API Key**：在百炼控制台获取并配置环境变量 `DASHSCOPE_API_KEY`。
2.  **确定 WorkspaceId**：在控制台“业务空间详情”页面查看业务空间 ID。
3.  **安装 SDK**：根据选择的接口安装对应的 Python/Node.js SDK（如 `openai` 或 `dashscope`）。

### 步骤 2：发起请求
以 OpenAI 兼容 Chat 接口为例：
```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-xxx", # 或使用 os.getenv("DASHSCOPE_API_KEY")
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

### 步骤 3：验证与错误处理
1.  **检查状态码**：HTTP 200 表示成功。
2.  **解析响应**：
    *   Chat/Anthropic：读取 `choices` 或 `content` 字段。
    *   Responses：读取 `output` 数组，遍历 `type` 为 `message` 的元素获取文本。
3.  **常见错误**：
    *   `InvalidParameter`：Response ID 不存在或未存储（Responses API）。
    *   `404 Not Found`：Anthropic 客户端尝试访问 `/v1/models` 接口（百炼不支持该接口，需禁用客户端的模型发现功能） [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

## 5. 限制与注意事项

1.  **上下文长度限制**：
    *   **Responses API**：预留约 20% 缓冲区给内置工具和推理，实际可用输入上下文约为模型窗口的 80%。
    *   **Chat API**：受限于具体模型的 `context_window`，超出会报错或截断（取决于模型配置）。
2.  **计费相关**：
    *   **高分辨率图片**：使用 `detail=high` 时，输入 Token 用量通常高于 `low`。
    *   **推理 Token**：Responses API 中，设置 `reasoning.effort` 产生的推理 Token 会计入 `output_tokens_details.reasoning_tokens` 并单独计费。
    *   **缓存命中**：启用显式缓存（`cache_control` 或 Session Cache）后，第二次及之后的请求按缓存读取计费，可显著降低成本。
3.  **功能差异**：
    *   **Anthropic 兼容**：不提供 `/v1/models` 接口；`temperature` 取值范围为 `[0, 2)`，与官方 `[0.0, 1.0]` 不同。
    *   **Responses API**：非列表中阿里云百炼直供文本生成模型仅支持基础兼容能力，Agent 能力（如内置工具）受限。
4.  **域名迁移**：强烈建议从公共域名 (`dashscope.aliyuncs.com`) 迁移至业务空间专属域名 (`{WorkspaceId}.{region}.maas.aliyuncs.com`) 以获得更高稳定性 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
