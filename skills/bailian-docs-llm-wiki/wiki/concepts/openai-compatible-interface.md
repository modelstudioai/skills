# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的调用协议，开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有基于 OpenAI SDK 的代码迁移到百炼，调用千问及第三方模型。它是百炼上迁移成本最低的接入方式，与 DashScope 原生接口、Anthropic 兼容接口并列存在。

## 接口族一览

OpenAI 兼容并非单一端点，而是一组按能力划分的接口：

| 接口 | 路径（相对 base_url） | 主要用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本对话、工具调用、[流式输出](streaming-output.md)、多模态输入 |
| Responses | `/responses` | Agent 原生能力、内置工具（联网搜索、代码解释器）、服务端托管上下文 |
| Vision | `/chat/completions`（多模态 content） | 图像/视频理解、OCR |
| Embeddings | `/embeddings` | 文本向量化 |
| Files | `/files` | 文档问答输入、Batch 输入、调优数据集 |
| Batch | `/batches` | 异步大批量推理，费用为实时调用的 50% |
| Conversations | `/conversations` | 服务端会话存储，配合 Responses 使用 |
| Agents / Sessions / Environments / Vaults | 各资源独立端点 | 以编程方式管理智能体及其运行资源 |

选型建议：直接复用 OpenAI 代码选 **Chat Completions**；需要内置工具或托管对话历史选 **Responses**；需要最完整的功能集与参数支持时改用 DashScope 原生接口。

## 在百炼各场景中的使用

### 1. 模型直调

Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型均可通过 Chat Completions 调用。Responses 的完整 Agent 能力仅覆盖明确列举的模型（如 qwen4-max、qwen3.8/3.7/3.6/3.5 系列、deepseek-v4.x、glm-5.x、kimi-k3），列表外的直供文本模型只有基础兼容能力。

专用模型同样走这套协议：机器翻译 `qwen-mt-plus`、意图识别 `tongyi-intent-detect-v3`、文字提取 `qwen3.5-ocr` / `qwen-vl-ocr-*`、界面交互 `gui-plus`。部分新一代图像生成模型也支持 OpenAI 兼容协议，其余仍需 DashScope。

### 2. 应用调用

已发布的智能体与工作流应用可通过 OpenAI 兼容的 Responses API 调用，复用现有 OpenAI 代码库，支持同步与异步两种模式：

```text
POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses
SDK base_url: https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/
```

注意应用调用当前**仅适用于华北2（北京）地域**。

### 3. 智能体资源管理

Agents API 采用 OpenAI 风格设计，按资源划分为 Agents（智能体本体）、Sessions（会话上下文）、Environments（运行环境）、Vaults（凭据保管库）四类端点。熟悉 OpenAI SDK 的开发者可低成本迁移，但具体 base URL、鉴权头和资源路径需以百炼子文档为准。涉及敏感凭据时应使用 Vaults 托管，避免硬编码。

### 4. 第三方工具与客户端接入

Cherry Studio、Chatbox、WorkBuddy、千问Go 等聊天客户端，以及 Qwen Code、OpenCode、Codex、Cline 等 CLI/Agent 工具，均通过"自定义供应商 + OpenAI 兼容地址"的方式接入。IDE 类工具（Qoder、Grok Build、Trae、VS Code）在"设置 → 模型 → 添加自定义模型"中填写。

**多数工具只填 Base URL，不要追加 `/chat/completions`**；VS Code 的 Custom Endpoint 例外，`models[].url` 需要完整路径。

### 5. 框架集成

LangChain / LangChain4j 可直接对接 OpenAI 兼容接口。若需要 DashScope 独有能力（Qwen-Audio、稀疏向量等），则改用 DashScope 协议或 `ChatTongyi`。

## 关键参数与配置

### Base URL

推荐使用业务空间专属域名，性能与稳定性更好。`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

| 地域 | region 标识 |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |
| 日本（东京） | `ap-northeast-1` |
| 德国（法兰克福） | `eu-central-1` |
| 中国香港 | `cn-hongkong` |

旧域名 `https://dashscope.aliyuncs.com`（北京）、`https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移。

> **地域覆盖不一致**：Chat 文档列出北京/弗吉尼亚/新加坡/东京四地，Responses 额外提供法兰克福与中国香港。以所调用接口文档中的 endpoint 列表为准，不要跨接口套用地域。

不同计费方案的地址相互隔离，必须与对应 Key 配套：

| 方案 | API Key 特征 | OpenAI 兼容 Base URL |
| --- | --- | --- |
| 按量计费 | `sk-` 开头 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | Coding Plan 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` |

### 鉴权

使用百炼 API Key：OpenAI SDK 通过 `api_key` / `apiKey` 传入，HTTP 直调使用 `Authorization: Bearer <API_KEY>`。建议写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码。

**各地域的 API Key 不通用**。用北京 Key 调用弗吉尼亚 endpoint 会返回 HTTP 401（`code=invalid_api_key`），这表示地域不匹配而非 Key 失效。

### 请求参数

- Chat Completions：`model`（必选）、`messages`（必选），消息角色包括 `system`、`user`、`assistant`；常用 `stream`、`tools` 等。
- Responses：`input`（必选，字符串或消息数组）。
- **非 OpenAI 标准参数**（如 `translation_options`、`top_k`、`enable_thinking`、`thinking_budget`）：Python OpenAI SDK 须放入 `extra_body`；Node.js SDK 或 HTTP 直调作为顶层参数传递。

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={
        "translation_options": {"source_lang": "Chinese", "target_lang": "English"}
    }
)
```

## 限制与排查

**不支持 OpenAI 兼容协议的场景**：

- Qwen-Audio —— 仅 DashScope 接口
- 多模态 Embedding（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）
- `output_type=sparse` 稀疏向量
- `qwen-deep-research` —— 仅 Python DashScope SDK / HTTP

**其他注意事项**：

- 第三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在华北2（北京）可用，且需先在控制台开通服务并完成授权。
- Responses 旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**，必须迁移到 `/compatible-mode/v1/responses`。
- Coding Plan 仅限编程工具中交互式使用，禁止 API 直接调用、自动化脚本或批量调用。

**故障排查顺序**：endpoint 地域 → Key 所属地域与方案 → `{WorkspaceId}` 是否替换 → 模型是否在该地域上线。买了 Token Plan/Coding Plan 却填百炼 Key 或通用 Base URL，请求会走按量计费通道产生扣费，或返回 401/403——这是最常见的接入故障。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [application call](../api/application-call.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [more models](../api/more-models.md)
- [image generation](../api/image-generation.md)


