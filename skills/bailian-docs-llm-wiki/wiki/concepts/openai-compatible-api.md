# OpenAI / Anthropic 兼容接口

OpenAI / Anthropic 兼容接口是百炼在 DashScope 原生 API 之外提供的两套协议适配层：请求/响应结构分别对齐 OpenAI 与 Anthropic 的官方规范，开发者只需替换 `base_url`、`api_key`、`model` 三个参数，即可让已有的 OpenAI/Anthropic SDK、框架代码和第三方 AI 工具直接调用百炼模型。它不是一种新模型能力，而是同一批模型的另一种"说话方式"。

## 协议与路径

同一域名下切换协议只需替换路径：

| 协议 | 路径 | 典型用途 |
| --- | --- | --- |
| OpenAI 兼容 | `/compatible-mode/v1` | 复用 OpenAI SDK / LangChain / 多数第三方客户端 |
| Anthropic 兼容 | `/apps/anthropic` | Claude Code 等 Anthropic 协议工具 |
| DashScope 原生 | `/api/v1` | 百炼特有能力（多模态生成、语音、异步任务、应用调用） |

> Coding Plan 是例外：其 OpenAI 兼容 Base URL 为 `https://coding.dashscope.aliyuncs.com/v1`（不带 `compatible-mode`），Anthropic 兼容仍为 `/apps/anthropic`。路径错配的典型症状是 `404 status code (no body)`。

## 接入三要素

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
)
```

- `{WorkspaceId}` 为业务空间 ID，在控制台「业务空间详情」页查看。
- `model` 原样传入百炼模型 ID，区分大小写、不带前后缀与 provider 前缀。
- 推荐把 Key 写入环境变量（`DASHSCOPE_API_KEY`），不要硬编码。
- SDK：`pip install -U openai`、`npm install --save openai`、`go get github.com/openai/openai-go/v3`、Maven `com.openai:openai-java`。

## Base URL 与凭证配套

**API Key 与 Base URL 必须同计费方案、同地域**，否则返回 401（`invalid_api_key`）或落到按量计费通道产生额外扣费。

| 计费方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 按量计费（业务空间专属域名，推荐） | `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1` | 同域名 + `/apps/anthropic` |
| 按量计费（共享域名，旧） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 同域名 + `/apps/anthropic` |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 同域名 + `/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 同域名 + `/apps/anthropic` |

- 地域：北京 `cn-beijing`、新加坡 `ap-southeast-1`、美国（弗吉尼亚）`us-east-1`、法兰克福 `eu-central-1`、东京 `ap-northeast-1`、中国香港 `cn-hongkong`（共享域名与专属域名覆盖范围略有差异）。各地域 API Key 不通用。
- 共享域名支持跨业务空间 Key；专属域名仅限本空间 Key，吞吐更高，生产推荐。试用域名 `trial.<region>.maas.aliyuncs.com` 限流较小，仅供验证。
- Token Plan / Coding Plan 的 Key（`sk-sp-` 或套餐专属 Key）**仅限 AI 工具交互式使用，不能用于后端服务**。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，官方建议迁移到业务空间专属域名。

## 鉴权差异

| 协议 | Header |
| --- | --- |
| OpenAI 兼容 | `Authorization: Bearer $DASHSCOPE_API_KEY`（SDK 中为 `api_key` / `apiKey`） |
| Anthropic 兼容 | `x-api-key: <KEY>` 或 `Authorization: Bearer <KEY>`，二选一 |

Agents API 可选携带 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端，服务端不依赖该 Header 选择默认值。

## 兼容接口清单

OpenAI 兼容侧并非只有 Chat，而是一组端点：

| 端点 | 能力 |
| --- | --- |
| `/compatible-mode/v1/chat/completions` | 通用文本对话、Vision（`content` 用结构化数组），模型覆盖面最广 |
| `/compatible-mode/v1/responses` | Chat 演进版：内置联网搜索/代码解释器等工具，服务端管理上下文 |
| `/compatible-mode/v1/embeddings` | 文本向量化 |
| `/compatible-mode/v1/files` | 上传文档/Batch/调优文件，返回 `file_id` |
| `/compatible-mode/v1/batches` | JSONL 异步批量任务，成本约 50% |
| `batch.dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` | Batch Chat：单请求同步长等待，成本约 50% |
| `/compatible-mode/v1/conversations` | 服务端会话存储，配合 Responses 自动注入历史 |
| `/compatible-mode/v1/agents`、`/agents/sessions` | Agents API：Agent/Session/Environment/Vault，SSE 流式执行 |
| `/compatible-mode/v1/systemone` | 决策模型（TypeSafe System One），返回分类/评分/概率，不生成文本 |

Anthropic 兼容侧目前**仅提供 `/v1/messages`**，不提供 `/v1/models`（客户端的模型发现请求会返回 404），且未列出中国香港地域接入地址。

> Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移到 `/compatible-mode/v1/responses`。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 必选，百炼模型 ID |
| `messages` | Chat / Anthropic Messages | 必选，按对话顺序排列；角色 `system`/`user`/`assistant`（Chat 另有工具消息） |
| `input` | Responses / Agents | 必选，字符串或消息数组（Responses 支持 `developer` 角色） |
| `system` | Anthropic Messages | 可选，字符串或内容块数组；需显式缓存断点时必须用数组 |
| `max_tokens` | Anthropic 必选 | 语义随模型不同；超限报 `Range of max_tokens should be [1, xxxx]` |
| `stream` | Chat / Responses / Agents | 开启 SSE 流式返回 |
| `enable_thinking` / `thinking_budget` / `reasoning_effort` | 思考类模型 | 通过 OpenAI SDK 的 `extra_body` 或客户端配置传入；`thinking_budget` 不得超过模型上限 |

- 各接口支持的模型集合并不完全一致（Responses 的内置工具能力仅对部分模型开放，非列表模型只有基础兼容能力），接入前以控制台实际可用模型为准。
- 三方直供模型（硅基流动、月之暗面、稀宇科技等）仅在中国站北京地域可用，且需先在模型卡片「立即开通」。
- 框架侧：LangChain 用 `ChatOpenAI` 指向兼容 Base URL 即可，也可用 `ChatTongyi` / LangChain4j。

## 兼容边界：哪些能力不走这套协议

兼容接口覆盖的是**文本生成类协议**。以下能力不在 OpenAI/Anthropic 协议内，需改用 DashScope 原生接口或专用端点：

- 图像生成、视频生成（异步提交 + `GET /api/v1/tasks/{task_id}` 轮询）、语音合成、语音识别：走 `/api/v1/...`。
- 实时语音对话：WebSocket `wss://.../api-ws/v1/realtime`。
- `qwen-deep-research`：仅 DashScope（Python SDK / HTTP），仅北京地域。
- 决策模型：虽挂在 `/compatible-mode/v1/systemone`，但请求体是 `state` + `questions` 的自定义结构，不是 Chat 形态。
- 意图理解 `tongyi-intent-detect-v3`：可用 Chat Completions 调用，但 INTENT_MODE 返回的是 `<tags>`/`<tool_call>`/`<content>` 标签文本，而非标准 `tool_calls`，需自行正则解析并做兜底。

在 Claude Code、Codex 等工具中，这些能力通常通过 Slash Command / Skill / Agent 封装脚本调用原生接口来补齐。

## 在 AI 工具中的配置要点

第三方客户端本质上都是"填三要素"，差异只在配置界面与协议支持度：

- **Claude Code**：Anthropic 协议，Base URL 用 `/apps/anthropic`；`~/.claude.json` 加 `"hasCompletedOnboarding": true` 可绕过首启动连接 `api.anthropic.com` 的认证失败；长输出截断时调 `CLAUDE_CODE_MAX_OUTPUT_TOKENS`。
- **Codex**：`wire_api` 决定协议——Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`。
- **OpenCode / Kilo CLI**（基于 Vercel AI SDK）：配置中的 Anthropic baseURL 需带 `/v1` 后缀（`.../apps/anthropic/v1`），这是 SDK 拼接路径的要求，**不要照搬到其他工具**。
- **Qwen Code / OpenClaw**：思考开关分别通过 `extra_body.enable_thinking`、`reasoning: true` + `compat.thinkingFormat: "qwen"` 控制。
- 客户端预置的 `maxTokens` / `Context Window` 多为保守默认值，实际能力以模型规格为准，输入与输出 Token 之和不得超过上下文长度。

## 常见错误速查

| 现象 | 定位方向 |
| --- | --- |
| `401 invalid_api_key` / `invalid access token` | Key 与 Base URL 跨地域、跨计费方案混用；Key 不属于该业务空间 |
| `404 status code (no body)` | 协议与路径错配（如 Anthropic 工具填了 `/compatible-mode/v1`，或 Coding Plan 漏写 `/v1`） |
| 模型发现请求 404 | Anthropic 兼容不提供 `/v1/models`，属预期行为 |
| `model 'xxx' is not supported` | 模型 ID 拼写/大小写错误，或不在当前套餐、业务空间授权范围内 |
| `Range of max_tokens should be [1, xxxx]` | 输出上限超出模型规格 |
| 用量落到按量计费 | 套餐 Key 与通用 Base URL 混用 |

## 迁移建议

1. 已有 OpenAI 代码：改 `base_url` + `api_key` + `model`，先跑通 Chat Completions，再按需切换 Responses 获取内置工具与服务端上下文。
2. 已有 Anthropic 应用 / Claude Code：改用 `/apps/anthropic`，注意 `max_tokens` 必选、无模型发现端点。
3. 需要多模态生成、语音、异步任务、应用调用等百炼特有能力：保留或混用 DashScope 原生 `/api/v1`，两套协议可共用同一 API Key 与域名。

## 关联主题页

- [preparations](../api/preparations.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [decision model](../api/decision-model.md)
- [more models](../api/more-models.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


