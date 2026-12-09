# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的 HTTP 端点，统一挂载在 `/compatible-mode/v1` 路径下。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有基于 OpenAI SDK 的代码无缝迁移至百炼，调用千问系列及第三方模型的全部能力。

## 覆盖的接口族

| 接口 | 端点路径 | 用途 |
|------|----------|------|
| Chat Completions | `/compatible-mode/v1/chat/completions` | 文本/多模态对话，流式与非流式 |
| Responses | `/compatible-mode/v1/responses` | Agent 原生能力、内置工具（联网搜索、代码解释器）、上下文托管 |
| Embedding | `/compatible-mode/v1/embeddings` | 文本向量化 |
| File | `/compatible-mode/v1/files` | 文件上传/查询/删除，供文档问答、Batch、调优使用 |
| Batch | `/compatible-mode/v1/batches` | 异步批量推理，费用为实时调用 50% |
| Conversations | `/compatible-mode/v1/conversations` | 服务端会话存储，配合 Responses 自动注入历史 |
| Agents | `/compatible-mode/v1/agents` | Agent 生命周期管理、Session 交互、托管环境、自动化任务 |

Chat Completions 同时承载 Vision（图像理解）场景，无需独立端点。

## 接入配置

### Base URL

推荐使用业务空间专属域名：

```text
https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 在控制台「业务空间详情」页获取。支持的地域包括华北2（北京 `cn-beijing`）、新加坡（`ap-southeast-1`）、弗吉尼亚（`us-east-1`）、东京（`ap-northeast-1`）、法兰克福（`eu-central-1`）、中国香港（`cn-hongkong`），各接口覆盖范围略有差异。

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议尽快迁移——业务空间专属域名提供更高吞吐（超时 3600s vs 600s）、更低时延和空间级流量隔离。

Token Plan 和 Coding Plan 使用各自独立的 Base URL（分别为 `token-plan.cn-beijing.maas.aliyuncs.com` 和 `coding.dashscope.aliyuncs.com`），API Key 与 Base URL **必须配套**，混用会导致 401 鉴权错误。

### 认证

统一使用百炼 API Key，推荐写入环境变量 `DASHSCOPE_API_KEY`：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

API Key 与创建地域强绑定。用北京 Key 调用弗吉尼亚端点会返回 HTTP 401（`invalid_api_key`），这表示地域不匹配而非 Key 失效。遇到 401/403/404 时优先核对 `base_url` 与 Key 的地域一致性。

### SDK 安装

```bash
pip install -U openai          # Python
npm install --save openai      # Node.js
go get 'github.com/openai/openai-go/v3'  # Go
```

Java 通过 Maven 引入 `com.openai:openai-java`（推荐 ≥3.5.0）。LangChain / LangChain4j 可直接复用上述兼容端点。

## 在不同场景中的使用方式

### 文本生成与多模态对话

通过 Chat Completions 接口调用 Qwen 商业版/开源版、DeepSeek、Kimi、GLM、MiniMax 等模型。请求由 `messages` 数组构成，支持 system/user/assistant 角色，多轮对话需显式传入历史消息。多模态输入通过 `image_url`、`input_audio`、`video_url` 等内容类型传递。

核心可调参数：

| 参数 | 说明 |
|------|------|
| `model` | 模型 ID，如 `qwen4-max`、`qwen3.7-plus` |
| `stream` | 开启 SSE 流式输出 |
| `enable_thinking` | 深度思考模式（仅支持流式，且 `incremental_output` 须为 `true`） |
| `reasoning_effort` | 思考强度：`low` / `high` / `xhigh` |
| `max_tokens` | 最大输出 Token 数 |
| `temperature` / `top_p` | 采样控制 |
| `response_format` | 结构化输出：`json_object` 或 `json_schema` |
| `tools` | Function Calling 定义 |
| `enable_search` | 联网搜索（部分模型支持） |

### Responses API 与 Agent 能力

Responses 接口面向需要内置工具和自动上下文管理的场景。输入字段为 `input`（字符串或消息数组），通过 `previous_response_id` 串联多轮对话，思考强度由 `reasoning.effort` 控制。支持 `web_search`、`code_interpreter`、`file_search` 等内置工具，以及 `input_image`、`input_file`（PDF，最大 100 MB）等多模态输入。

Agents API 进一步提供完整的 Agent 生命周期管理（创建 Agent → 创建 Session → 提交 Event → 查询 History），支持托管沙箱环境和定时自动化任务，当前仅限北京地域。

### 应用调用

已发布的智能体和工作流应用可通过 Responses API 调用，端点为 `/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`。支持同步和异步（`background=true`）两种模式。注意：应用级 Responses API 目前不支持 `previous_response_id` 自动上下文管理，需每次传递完整对话历史。

### Embedding 与 Rerank

文本 Embedding 通过 `/compatible-mode/v1/embeddings` 调用，关键参数包括 `model`、`input`、`dimension`（输出向量维度）。Rerank 模型通过 DashScope 接口调用，不在 OpenAI 兼容路径内。

### AI 编程工具接入

Claude Code、Codex、Grok Build（原 Cursor）、Cherry Studio 等二十余款工具通过填写 Base URL + API Key + 模型 ID 三要素即可接入百炼。部分工具（Qoder、Qwen Code、OpenClaw 等）已内置百炼供应商选项，选择后填入 Key 即完成配置。

## 关键限制与注意事项

- **三方直供模型**（硅基流动 DeepSeek、月之暗面 Kimi 等）仅在华北2（北京）可用，需先在控制台开通。
- **Responses 支持的模型范围**窄于 Chat Completions，非列表内模型的 Agent 能力受限。
- **部分模型仅支持流式输出**（Qwen3 开源版、Qwen3.5-Omni 等），非流式调用会失败。
- **旧版 Responses 路径** `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，需迁移至 `/compatible-mode/v1/responses`。
- **DashScope 域名**自 2026 年 9 月 30 日起不再支持新特性，迁移只需替换域名部分，无需修改业务逻辑。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [get started with models](../guides/get-started-with-models.md)
- [preparations](../api/preparations.md)
- [model experience text generation model](../guides/model-experience-text-generation-model.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [application call](../api/application-call.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)


