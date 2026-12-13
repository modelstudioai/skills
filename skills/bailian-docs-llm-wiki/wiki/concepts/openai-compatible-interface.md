# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的 HTTP 接口，路径统一以 `/compatible-mode/v1` 为前缀（Coding Plan 为 `/v1`），使用百炼 API Key 鉴权。开发者只需替换 `api_key`、`base_url`、`model` 三个参数，即可将现有 OpenAI 代码、SDK 与第三方工具直接接入百炼模型，无需改写业务逻辑。

## 接口族一览

| 接口 | 路径（相对 base_url） | 用途 |
| --- | --- | --- |
| Chat Completions | `POST /chat/completions` | 文本/多模态对话，流式与非流式，迁移成本最低 |
| Responses | `POST /responses` | 内置工具（联网搜索、代码解释器、网页提取等）、简化上下文管理 |
| Vision | `POST /chat/completions` | 图像理解、OCR，通过 `image_url` 内容块传入 |
| Files | `POST /files`、`GET /files`、`DELETE /files/{id}` | 文档问答、Batch 输入、调优数据集 |
| Batch（文件输入） | `POST /batches` 等 | 异步批量任务，成本为实时调用的 50% |
| Batch Chat | `POST /chat/completions`（独立域名） | 单请求同步批量推理，长连接等待 |
| Embeddings | `POST /embeddings` | 文本向量化 |
| Conversations | `/conversations`、`/conversations/{id}` | 服务端会话存储，配合 Responses 使用 |
| Agents | `/agents`、`/agents/sessions` 等 | 智能体、会话、执行环境、凭据保管 |

Responses 另有响应管理子接口（删除响应、获取输入项列表等）。Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须改用 `/compatible-mode/v1/responses`。

## 接入配置

### 三要素

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen3.8-max",
    messages=[{"role": "user", "content": "你好"}],
)
```

- **api_key**：建议置于环境变量 `DASHSCOPE_API_KEY`，避免硬编码。HTTP 直调时使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- **base_url**：必须与 API Key 属于**同一地域、同一计费方案、同一业务空间**。
- **model**：与百炼模型名完全一致，区分大小写、无多余前后缀与空格。
- SDK：`pip install -U openai` / `npm install openai` / Java `com.openai`。

### Base URL 形态

| 方案 | 域名形态（北京为例） | 说明 |
| --- | --- | --- |
| 业务空间专属域名（推荐） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | Key 以 `sk-sp-` 开头，仅工具交互式使用 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | Key 以 `sk-sp-` 开头，注意路径无 `compatible-mode` |
| Batch Chat | `https://batch.dashscope.aliyuncs.com/compatible-mode/v1` | 独立域名 |

`{WorkspaceId}` 在控制台「业务空间详情」页查看。支持地域：`cn-beijing`（华北2 北京）、`ap-southeast-1`（新加坡）、`us-east-1`（美国弗吉尼亚）、`eu-central-1`（德国法兰克福）、`ap-northeast-1`（日本东京）、`cn-hongkong`（中国香港）。Agents API 当前仅 `cn-beijing`。

> 填写 Base URL 时结尾**不要**追加 `/chat/completions`（VS Code 的 `models[].url` 等要求完整 URL 的字段除外）。

## 在百炼各场景中的使用

**存量 OpenAI 应用迁移**：Chat Completions 覆盖 Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、Qwen-Omni 及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。使用厂商直供模型前需在控制台模型广场开通并确认授权。

**智能体原生能力**：需要内置工具与服务端上下文管理时用 Responses + Conversations 组合；需要托管沙箱、Session/Turn 事件流时用 Agents API（`client.beta.agents.*`，创建 Agent → 创建 Session → SSE 接收 → 查询历史）。Agents 的 `OpenAI-Beta: agents=v1` Header 仅为兼容客户端，服务端不依赖它。

**开发框架集成**：LangChain 的 `ChatOpenAI`、LangChain4j 等只需把 base_url 指向兼容端点即可复用现有链路。

**第三方工具与编程 CLI**：Codex、Qwen Code、OpenCode、Cline、Cherry Studio、Chatbox 等按「协议 + Base URL + API Key + 模型 ID」四要素配置，四者必须属于同一计费方案。Claude Code 走 Anthropic 端点（`/apps/anthropic`），配成 `/v1` 会报 404。

**文件与批量任务**：新项目优先使用 OpenAI 兼容 File 接口 `/compatible-mode/v1/files`；DashScope 原生 `/api/v1/files` 主要用于历史兼容。上传得到的 `file_id` 可用于文档分析（`file-extract`）、Batch（`batch`）、模型调优（`fine-tune`）。离线批量推理走 Batch 接口，成本约为实时调用的 50%。

**全模态（Omni）非实时调用**：走 Chat Completions / Responses；实时音视频对话走 Realtime API（WebSocket / WebRTC / AOQ），不属于 OpenAI 兼容 HTTP 接口范畴。

## 关键参数

### 通用

`model`、`messages`、`stream`、`stream_options={"include_usage": true}`、`temperature`、`max_tokens`、`tools`。非 OpenAI 标准的百炼扩展参数在 Python SDK 中通过 `extra_body` 传入。

### 多模态与 Omni

| 参数 | 说明 |
| --- | --- |
| `messages[].content` | 内容块数组：`text`、`image_url`、`input_audio`（`data` 为 URL 或 Base64，`format` 如 `wav`）、`video_url` |
| `modalities` | `["text"]` 仅文本；`["text","audio"]` 文本 + 音频（需模型支持语音输出） |
| `audio` | `{"voice": "Tina", "format": "wav"}`，输出音频时必填 |
| `stream` | 语音输出**必须**为 `true` |
| `translation_options` | 翻译模型专用，`source_lang` / `target_lang`，需经 `extra_body` 传入 |

响应解析：文本读 `choices[0].delta.content`，思考内容读 `reasoning_content`；音频读 `choices[0].delta.audio["data"]`（Base64 分片，PCM 24 kHz）。

### Agents

创建 Agent：`model`（必填）、`name`、`instructions`；创建 Session：`agent_id`、`environment`（`{"type":"none"}` 表示不创建沙箱）、`input`、`stream`；查询历史：`limit`、`order`（`asc`/`desc`），Items 查询需同时传 `session_id`。

## 与其他协议的关系

百炼同时提供 OpenAI 兼容、Anthropic 兼容（`/apps/anthropic`）与 DashScope 原生（`/api/v1/...`）三套协议，共享同一套模型与 API Key 体系，但参数命名、上下文管理方式与功能覆盖不同：

- **OpenAI 兼容 Chat**：生态最广、迁移成本最低。
- **OpenAI 兼容 Responses**：内置工具与自动上下文管理，模型以白名单方式支持。
- **DashScope 原生**：功能集与参数支持最完整。

各接口的模型支持列表并不一致，跨接口切换前需确认目标模型在该接口、该地域均已上线。

## 常见错误与排查

| 现象 | 常见原因 |
| --- | --- |
| 401 `invalid_api_key` / `Incorrect API key provided` | API Key 与 base_url 地域不匹配（Key 按地域绑定），并非 Key 失效 |
| 401 / 403 | Key 与计费方案混用（如 `sk-sp-` 套餐 Key 配按量域名，或反之） |
| 404 | 路径写错：漏 `/compatible-mode/v1`、Coding Plan 误加 `compatible-mode`、使用已下线的 Responses 旧路径 |
| 模型不存在 | 模型名拼写/大小写不符，或该模型未在当前地域、当前接口上线 |

排查顺序：base_url 地域 → API Key 所属地域与业务空间 → 路径前缀 → 模型可用性。响应头中的 `x-request-id` 请保留以便工单排查。

## 注意事项

- 各地域 API Key 不通用；调优后部署的模型只能用其所在业务空间的 API Key 调用。
- 套餐（Token Plan / Coding Plan）与按量计费体系完全隔离，混用可能被识别为按量付费产生额外扣费。
- 部分子接口的地域覆盖不完整（如 Responses 的删除响应、获取输入项列表仅给出北京地址），跨地域使用前建议实测确认。
- 官方文档中共享域名与业务空间专属域名两种口径并存，接入时以所用工具/接口子文档给出的地址为准，并确认地域与 Key 一致。

## 关联主题页

- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [preparations](../api/preparations.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [file management api](../api/file-management-api.md)
- [model experience omni modal](../guides/model-experience-omni-modal.md)
- [coding plan guide](../guides/coding-plan-guide.md)


