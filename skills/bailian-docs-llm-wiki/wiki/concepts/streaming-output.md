# 流式输出与 SSE 事件流

流式输出指服务端在生成过程中就把结果分块推送给客户端，而不是等全部生成完毕后一次性返回；百炼各条产品线统一使用 **SSE（Server-Sent Events，`Content-Type: text/event-stream`）** 作为承载协议——一次 HTTP 请求保持长连接，服务端持续下发 `data:` 帧，客户端边收边渲染。文本模型、应用、Agent 会话、RAG 问答、语音合成、行业解决方案都复用这一机制，差别只在**开关位置**、**帧内结构**和**增量语义**。

## 两种开启方式

百炼的流式开关分两类，接入时先确认自己走的是哪一类：

| 方式 | 典型接口 | 说明 |
| --- | --- | --- |
| 请求体参数 `stream: true` | OpenAI 兼容 Chat Completions / Responses、Anthropic 兼容 Messages、通义法睿生成类 | 与 OpenAI/Anthropic 生态一致，SDK 直接返回可迭代对象 |
| 请求头 `X-DashScope-SSE: enable` | DashScope 原生模型接口、应用调用、非实时 TTS | 省略该头即为非流式，一次性返回完整 JSON |

部分接口还要求 `Accept: text/event-stream`（知识问答、Agents API 的 SSE 订阅），缺失时可能拿不到事件流。妙读-生成类、法睿咨询等接口则是**默认即 SSE**，路径上就带 `stream`（如 `/miaodu/stream/runDocSummary`），无需额外开关。

## 各场景中的用法

### 文本模型调用

- **OpenAI 兼容 Chat Completions / Responses**：`stream=true`。Responses 面向 Agent 场景，事件流中除文本增量外还承载内置工具调用与服务端状态变化，具体事件类型以对应接口文档为准。
- **DashScope 原生**：`X-DashScope-SSE: enable` + `parameters.incremental_output`。
- **Anthropic 兼容 Messages**：SSE 中区分思考内容与正文、工具调用，迁移 Anthropic 应用时事件语义可沿用。
- 长耗时任务如果不希望长时间挂连接，Responses 提供 `background=true` 的异步模式作为替代方案（创建后轮询获取结果），与流式是两条不同路径。

### 应用调用（智能体 / 工作流）

- DashScope 协议：Header `X-DashScope-SSE: enable`，官方**推荐开启**以降低网关超时风险；配合 `parameters.incremental_output=true` 拿增量。
- 工作流额外有 `parameters.flow_stream_mode`（默认 `full_thoughts`），控制是否把节点中间过程一并吐出。
- **节点的流式开关在控制台配置，改完必须重新发布应用**，否则 API 侧行为不变——这是最常见的"参数传了但没有流式"原因。
- Responses 协议同样支持流式与 `background=true` 异步两种形态。

### 知识问答（RAG）

`POST /api/v2/apps/knowledge/chat` 固定以 SSE 返回，需带 `Accept: text/event-stream`。事件按 **规划 → 工具调用（检索） → 生成** 三阶段推进，客户端可据此分别渲染"正在检索知识库"和最终答案。同体系的知识检索接口（`/indices/knowledge/search`）是普通 JSON，不走 SSE。

### Managed Agents / OpenAI 兼容 Agents API

这两套是**事件驱动**模型，SSE 不只是"打字机效果"，而是会话执行过程的推送通道：

- 写入与读取解耦：`POST .../events` 提交输入（Agents API 返回 `202` 且 Body 为空），执行过程通过 `GET /sessions/{session_id}/events/stream`（Managed Agents）或 `GET /agents/sessions/{session_id}/events`（兼容版，需 `Accept: text/event-stream`、建议带 `OpenAI-Beta: agents=v1`）订阅。
- 兼容版创建 Session 时传 `stream=true`，直接返回 `201 text/event-stream`，省一次订阅请求。
- **事件信封在 REST 列表与 SSE 帧中结构一致**（ID 前缀 `msg_` / `out_`），因此断线后可用 REST 列出 Event 补齐历史，再重新订阅，不必重跑任务。
- 流中看到 `requires_action` 类停止原因时需回填工具结果/审批，会话才会继续；`status` 与 `stop_reason` 是判断"本轮是否真的结束"的依据，不要仅凭连接关闭判断完成。

### 语音合成（非实时 TTS）

Qwen-Audio-TTS / CosyVoice 加 `X-DashScope-SSE: enable` 后按分片返回音频；不加则合成完再返回 JSON（含音频 URL 与过期时间）。Java SDK 对应 `streamCall(param, callback)`，回调 `onEvent` / `onComplete` / `onError`，用 `result.hasAudioData()`、`getAudioDataSize()` 判断分片；非流式为 `callAndReturnAudio` / `call`。流式适合边合成边播放以降低首包延迟。

### 行业解决方案

- **通义法睿**：法律咨询、合同规则/结果生成均为 SSE（合同类为 SSE 增量），`stream=true`。开启 `extra.deepThink` 后返回结构变为 `contents` 数组，按 `contentType` 区分 `deepThink`（思考）、`text`（回答）、`referenceList`（引用）；不传 `extra` 时保持旧结构（`ResponseMarkdown` + `Round` + `Status`）。**解析逻辑必须按是否开启深度思考分支**。
- **妙读-生成类（AiMiaoBi）**：全部 POST + SSE，`SessionId` 多数接口必填，`CleanCache` 可清缓存重生成。

## 关键参数速查

| 参数 / 头 | 位置 | 默认 | 作用 |
| --- | --- | --- | --- |
| `stream` | body | `false` | OpenAI/Anthropic 兼容、法睿等接口的流式开关 |
| `X-DashScope-SSE: enable` | header | 关闭 | DashScope 原生模型、应用、TTS 的流式开关 |
| `Accept: text/event-stream` | header | — | 知识问答、Agents SSE 订阅必需 |
| `incremental_output` | `parameters` | `false`（全量重发） | 推荐 `true`，只下发新增内容 |
| `flow_stream_mode` | `parameters` | `full_thoughts` | 工作流中间过程输出模式 |
| `enable_thinking` | `parameters` | 见模型文档 | 思考内容是否进入事件流 |
| `background` | body | `false` | Responses 异步替代方案 |

## 增量与全量：最容易踩的坑

DashScope 系接口 `incremental_output` 默认 `false`，即**每帧返回到目前为止的完整文本**。若客户端按"追加"处理，会得到指数级重复内容。正确做法：

- `incremental_output=true` → 逐帧 **append**；
- 默认全量模式 → 逐帧 **replace**（直接覆盖渲染）。

[OpenAI 兼容接口](openai-compatible-api.md)天然是 delta 语义，迁移时注意这处默认值差异。

## 客户端实现要点

1. **用 SDK 或成熟 SSE 解析器**，按空行分帧、拼接同一帧内多个 `data:` 行；OpenAI 兼容流以 `data: [DONE]` 收尾，DashScope 系以结束标志/最后一帧的完成状态判定，不要跨协议套用。
2. **超时与缓冲**：长连接需放宽读超时；反向代理（Nginx 等）要关闭响应缓冲，否则流式会被"攒成"一次性返回。
3. **错误发生在流中**：HTTP 200 已发出后出错，只能以错误帧/事件形式下发，客户端必须处理"半截答案 + 错误"的情况，不能只看状态码。
4. **可恢复性**：Agents 类场景优先依赖持久化 Event（REST 列表 + 重新订阅）实现续传；模型/应用类流式一般不可续传，中断需重试。
5. **落库与计费**：把最终完整文本、引用、usage 在流结束时统一落库；思考内容与正文分开存储，便于前端折叠展示。
6. **控制台配置优先**：应用节点流式开关、RAG 服务策略等在控制台侧生效，改完记得重新发布。

> 各接口的事件类型名、结束标志与字段结构存在差异，且随版本演进；实现前请以对应 API 参考文档与控制台在线调试的实际返回为准。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [application call](../api/application-call.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful reading generate class](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class.md)


