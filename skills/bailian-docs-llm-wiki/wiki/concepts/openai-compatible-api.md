# OpenAI 兼容接口

OpenAI 兼容接口是百炼（Model Studio）提供的一组遵循 OpenAI API 规范的 HTTP 端点，请求/响应结构、SSE 流式事件与错误格式均与 OpenAI 对齐，可直接使用 OpenAI SDK 调用。开发者通常只需替换 `api_key`、`base_url`、`model` 三个参数，即可把现有 OpenAI 代码或生态工具迁移到百炼。

## 迁移三要素

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],   # 百炼 API Key
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen3.7-plus",                      # 百炼模型 ID
    messages=[{"role": "user", "content": "你好"}],
)
```

HTTP 直调时在 `base_url` 后拼接路径，鉴权统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`。建议将 Key 写入环境变量，不要硬编码。

## 接入地址

### 模型调用（按量计费）

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

可用 region：`cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。各地域覆盖的接口并不一致：Chat/Vision 覆盖北京、新加坡、弗吉尼亚、东京；Responses 额外覆盖法兰克福、中国香港；Conversations 与 Batch（文件输入）目前仅文档化北京与新加坡。以控制台实际可用地域为准。

旧域名 `https://dashscope.aliyuncs.com`（新加坡 `dashscope-intl.aliyuncs.com`）仍可用，但自 2026 年 9 月 30 日起不再支持新特性，请求超时仅 600 秒（专属域名为 3600 秒）。从旧域名迁移只需替换域名，`/compatible-mode/v1` 路径保持不变。

### 订阅套餐（凭证与地址隔离）

| 计费方案 | API Key | OpenAI 兼容 Base URL |
| --- | --- | --- |
| 按量计费 | 普通百炼 Key | `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `sk-sp-` 前缀 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `sk-sp-` 前缀 | `https://coding.dashscope.aliyuncs.com/v1` |

三套凭证与地址**不能混用**，否则无法正确抵扣套餐额度。注意 Coding Plan 的路径是 `/v1`，不带 `compatible-mode`。

### 鉴权约束

- API Key 按地域绑定，跨地域调用返回 HTTP 401，`code=invalid_api_key`。
- Agents API 的 Key 必须属于目标工作空间，只能访问该空间下的资源。
- RAM 子账号需先在百炼权限管理中授权。

## 兼容接口一览

| 接口 | 路径（相对 `base_url`） | 用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本/多模态对话，最通用的迁移入口 |
| Responses | `/responses` | 内置工具（联网搜索、代码解释器）、服务端托管上下文 |
| Vision | `/chat/completions` | 图像理解、OCR（Qwen-VL / Qwen-OCR） |
| Embeddings | `/embeddings` | 文本向量化 |
| Files | `/files` | 上传调优数据集、文档、批量任务输入 |
| Batch（文件输入） | `/batches` | 异步大批量离线推理 |
| Batch Chat | `batch.dashscope.aliyuncs.com` 上的 `/chat/completions` | 单请求同步批量推理，成本更低 |
| Conversations | `/conversations` | 会话持久化，配合 Responses 自动注入历史 |
| Agents | `/agents`、`/agents/sessions` | 创建 Agent、开启 Session、SSE 接收执行过程 |

Responses 旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须迁移至 `/compatible-mode/v1/responses`。

## 在百炼各场景中的用法

**模型调用**：Chat Completions 是迁移成本最低的入口，覆盖 Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、Qwen-Omni 及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。需要 Agent 原生能力或服务端管理对话历史时改用 Responses，但其模型支持列表更窄，非列表内模型仅具备基础兼容能力。

**应用调用（智能体/工作流）**：走 OpenAI 兼容的 Responses 协议，端点为 `POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`，请求体 `background=true` 即转为异步调用。该路径与模型调用的 `/compatible-mode/v1` 不同，且相关文档标注仅适用于华北2（北京）。

**Agents API**：语义对齐 `client.beta.agents.*`，资源包括 Agents、Sessions、Environments、Vaults。`OpenAI-Beta: agents=v1` 头仅为兼容客户端，可省略。

**检索链路**：通用文本向量的同步接口同时提供 OpenAI 兼容与 DashScope 两种协议；多模态向量与 Rerank 走各自专用接口。

**文件与批量**：新项目建议优先使用 OpenAI 兼容 File 接口（`/compatible-mode/v1/files`），DashScope 原生 `/api/v1/files` 主要用于兼容历史场景。上传得到的 `file_id` 可用于调优、文档分析与 Batch 任务。

**框架与工具**：LangChain（Python / JS / Java）可直接接入；Cherry Studio、Chatbox、Cline、VS Code、Codex、Qwen Code、OpenCode 等工具在「自定义模型」中选择 OpenAI Compatible，填入 Base URL、对应计费方案的 Key 与模型 ID 即可。Anthropic 协议工具（如 Claude Code）须改用 `/apps/anthropic` 端点，不能用 OpenAI 兼容地址。

## 关键参数

**Chat Completions**

| 参数 | 说明 |
| --- | --- |
| `model` | 必填，模型 ID，区分大小写、前后不得有空格 |
| `messages` | 必填，按对话顺序排列；纯文本时 `content` 为 string，多模态或显式缓存时为 array |
| `stream` | 流式输出，长请求建议开启以降低超时风险 |
| `tools` | Function Calling / 工具调用 |
| `extra_body.enable_thinking` | 百炼扩展参数，开启思考模式（OpenAI SDK 需置于 `extra_body`） |

**Embeddings**：`dimensions` 控制向量维度（如 text-embedding-v4 支持 2048/1536/1024/768/512/256/128/64，默认 1024）；v1/v2 与 async 系列不支持该参数，固定 1536。

**Files**：`purpose` 取 `fine-tune` / `file-extract` / `batch`，决定后续用途与单文件大小上限（300 MB / 150 MB / 500 MB）。虽标注非必选，建议始终显式指定。

**Agents**：创建 Agent 必填 `model`（缺失返回 400，`error.param=model`）；创建 Session 必填 `agent_id`，`environment={"type":"none"}` 表示不创建沙箱——此时不提供 Shell、文件读写等内置工具，也不支持环境侧 MCP。

**应用 Responses**：`background=true` 切换异步；子业务空间的应用需额外传 Workspace ID。

## 与其他协议的关系

百炼同时提供 OpenAI 兼容、Anthropic 兼容（`/apps/anthropic`）与 DashScope 原生（`/api/v1/...`）三套协议，共享同一套模型与 API Key。选型原则：复用 OpenAI 生态选 OpenAI 兼容；迁移 Anthropic 应用选 Anthropic 兼容；需要最完整的功能集与参数支持选 DashScope 原生。

## 注意事项

- 各兼容接口的模型支持列表不一致，接入前以对应接口文档与控制台模型市场的实际列表为准。
- 部分文档示例中的模型名（如 Agents 快速开始的 `qwen3.8-max`）可能为占位或过时值，不要直接复制。
- 第三方直供模型仅在中国站华北2（北京）可用，且需先在控制台开通服务。
- 兼容不等于等价：OpenAI 特有参数未必全部支持，百炼扩展能力（思考模式、联网搜索等）需通过 `extra_body` 或 Responses 接口传入。

## 关联主题页

- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [application call](../api/application-call.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [vector and sort](../api/vector-and-sort.md)
- [file management api](../api/file-management-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [get started with models](../guides/get-started-with-models.md)


