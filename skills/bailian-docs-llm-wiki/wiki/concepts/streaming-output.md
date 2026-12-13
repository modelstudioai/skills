# 流式输出（SSE / 增量返回）

流式输出指服务端在生成过程中通过 SSE（Server-Sent Events，`text/event-stream`）持续下发事件片段，客户端边接收边渲染，而不必等待整段结果生成完毕。在百炼平台，它是文本生成、音频理解、智能体执行、知识问答与行业应用生成类接口的通用返回形态，"增量返回"则进一步区分每次下发的是**新增片段**还是**累积全文**。

## 开启方式：三种协议约定

不同接口体系开启流式的方式不同，迁移时最容易踩坑：

| 接口体系 | 开启方式 | 说明 |
| --- | --- | --- |
| OpenAI 兼容（Chat Completions / Responses / Agents） | 请求体 `stream: true` | 沿用 OpenAI 协议约定，SDK 直接返回可迭代的事件流 |
| DashScope 原生 HTTP | 请求头 `X-DashScope-SSE: enable` | `disable`（默认）为一次性 JSON；开启后返回 `event: result` 事件序列 |
| 应用类 / Agents 事件订阅 | 请求头 `Accept: text/event-stream` | 如知识问答、Managed Agents 的事件订阅接口 |

部分接口是**强制流式**的，例如音视频翻译（`qwen3-livetranslate-flash`，走 OpenAI 兼容 `chat/completions`）仅支持流式；AI 妙笔的全部 `Run*` 生成接口均为 `POST` + SSE。

## 各场景中的使用

### 文本生成（Qwen 系列及第三方模型）

四套接口（OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages、DashScope）共享同一模型与 API Key 体系，但流式的开关位置与事件字段命名不同：OpenAI / Anthropic 兼容接口用请求体参数，DashScope 用 `X-DashScope-SSE` 请求头。跨接口迁移时，除了改参数名，还要改事件解析逻辑。具体字段以各接口的 API 参考为准。

### 音频理解（非实时）

`POST /api/v1/services/aigc/multimodal-generation/generation`，通过 `X-DashScope-SSE: enable` 开启，返回 `event: result`：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  -d '{"model":"qwen-audio-3.1-understanding","input":{"messages":[...]},
       "parameters":{"incremental_output":true}}'
```

- 文本位于 `output.choices[].message.content[].text`。
- `parameters.incremental_output` 默认 `false`（每帧返回累积全文），`true` 时返回增量片段，**仅在 SSE 下生效**。
- `usage`（含 `audio_tokens` / `text_tokens`）在 SSE 下为**累计值**，取最后一帧即可，不要逐帧相加。

### 智能体（Agents）

**OpenAI 兼容 Agents API**：创建 Session 时传 `stream=True`，创建响应本身就是首轮的 SSE 流；后续轮次用 `client.beta.agents.sessions.stream(session_id, input=...)`。该方法**先订阅事件再提交输入**，避免快速回复被漏掉；调用前需确认 Session 已回到 `idle`。

```python
for event in stream:
    if event.type == "agent.session.created":
        session_id = event.session.id
    elif event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break
```

**Managed Agents Session API**：事件订阅是独立接口 `GET /sessions/{session_id}/events/stream`（`Accept: text/event-stream`），与写入事件的 `POST /sessions/{session_id}/events` 分离。断线后可用 `GET /sessions/{session_id}/events` 查询历史事件补齐，SSE 只是同一份事件记录的实时通道。

### 知识问答（RAG）

`POST /api/v2/apps/knowledge/chat`，需 `Accept: text/event-stream`，SSE 中依次返回**规划、工具调用、生成**三个阶段的事件，并携带引用切片。对照之下，知识检索 `POST /api/v1/indices/knowledge/search` 是一次性 JSON，不支持流式——需要"打字机效果"的问答场景必须走问答接口。

### 行业应用：通义法睿 / AI 妙笔

- **通义法睿**：公共参数 `stream` 控制是否流式，生成类接口通常传 `true`。法律咨询、生成审查规则、生成审查结果为 SSE（后两者明确为增量返回）；法规/案例检索为分页 JSON，合同抽取、上传文件为同步 JSON。
- **AI 妙笔**：整篇写作、分步骤写作、文本加工等 `Run*` 接口全部 SSE 返回；素材检索、配置查询、配图任务、效果反馈为普通 JSON。流式响应中的 `Header.SessionId` **必须落库保存**，因为 `FeedbackDialogue` 以 `SessionId` 为必填。

### 与 Realtime 流式协议的区别

Realtime API（Omni、ASR、TTS、语音对话、音视频翻译）同样是"流式"，但走 **WebSocket / WebRTC / AOQ**，以"连接 + 双向事件"组织，不是 SSE。此外 ASR 的 `-message`（按句/消息返回）与 `-streaming`（增量流式返回）是两套接口，协议事件不通用，由模型名后缀决定。选型时不要把 SSE 客户端直接套用到 Realtime 场景。

## 关键参数速查

| 参数 / 头 | 位置 | 取值 | 作用 |
| --- | --- | --- | --- |
| `stream` | 请求体 | `true` / `false` | [OpenAI 兼容接口](openai-compatible-interface.md)、法睿等应用接口开启流式 |
| `X-DashScope-SSE` | 请求头 | `enable` / `disable`（默认） | DashScope 原生 HTTP 开启 SSE |
| `Accept` | 请求头 | `text/event-stream` | 知识问答、Managed Agents 事件订阅 |
| `parameters.incremental_output` | 请求体 | `true` / `false`（默认） | 增量片段 vs 累积全文，仅 SSE 下生效 |

## 增量 vs 累积：最容易出错的一点

- **累积模式**（`incremental_output=false`）：每帧都是从头到当前的完整文本，渲染时应**整体替换**；若按增量拼接会得到重复内容。
- **增量模式**（`incremental_output=true`，或 Agents 的 `*.output_text.delta`）：每帧只含新增片段，渲染时**追加**；直接替换会只剩最后一个片段。
- 用量、引用等汇总字段在流中通常是累计快照，以最后一帧为准。

## 开发者注意事项

1. **先订阅、后发送**。Agents 场景下若先提交输入再建立 SSE，可能漏掉极快返回的事件；优先使用 SDK 提供的"订阅+提交"一体化方法。
2. **明确终止条件**。以语义事件收尾（如 `agent.session.idle`）或协议约定的结束标记，不要靠连接断开判断成功。
3. **流中错误不走 HTTP 状态码**。SSE 一旦开始，HTTP 已是 200，失败信息在事件体内，需要在事件循环里单独处理。
4. **保留可追踪 ID**。响应头的 `x-request-id`、流中的 `SessionId` / `TaskId` 需落库，用于排查与后续反馈、多轮续写。
5. **关闭中间层缓冲**。反向代理/网关的响应缓冲会破坏实时性；客户端输出记得 `flush=True`。
6. **准备回放兜底**。Managed Agents 提供事件历史查询，妙笔的 `TaskId` 会话组有 12 小时超时；断线重连策略应基于历史查询而非重复提交输入。
7. **不要假设所有接口都支持 SSE**。检索、配置查询、异步任务（音频打标、智能配图的提交+轮询）均为普通 JSON，强行加流式头无效。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles.md)
- [audio api directory](../api/audio-api-directory.md)


