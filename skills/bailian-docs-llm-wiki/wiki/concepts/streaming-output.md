# 流式输出（SSE）

流式输出是百炼平台通过 Server-Sent Events（SSE）协议向客户端逐块推送模型生成结果的传输方式，响应 `Content-Type` 为 `text/event-stream`。相比等待完整结果一次性返回，SSE 让开发者可以在首个 token 生成后立即开始渲染或处理，显著降低用户感知延迟。

## 各场景中的使用方式

### Managed Agents API

Session 创建后，客户端通过专用 SSE 端点订阅事件流：

```
GET /sessions/{session_id}/events/stream
```

平台推送的事件类型包括助手输出、工具调用请求和会话状态变更（`session_status`）。当会话从 `running` 回到 `idle` 时，SSE 携带 `stop_reason`（`end_turn` / `requires_action` / `retries_exhausted`），客户端据此决定下一步操作——继续对话、回填工具结果或处理失败。

### OpenAI 兼容 Agents API

创建 Session 时设置 `stream=true`，接口返回 `201 text/event-stream`。注意 **`201` 仅表示受理**，不代表 Turn 已执行完成；需持续消费事件流直到收到终态事件。后续轮次通过 POST Event 提交输入后，同样以 SSE 接收实时输出。

### Flow Agent API（DashScope / Responses）

- **DashScope API**：请求体中设置 `"stream": true`，响应以 SSE 逐块返回。适用于新版智能体应用（Agent 2.0）、旧版智能体应用和工作流应用。
- **Responses API（OpenAI 兼容模式）**：同步调用支持流式；**异步调用（`background=True`）不支持流式输出**，只能通过轮询获取最终结果。

### 千问联网检索 Agent

`stream` 参数**必须为 `true`**，当前仅支持流式响应。SSE 事件中除生成文本外，还包含工具调用状态（`extra` 中的 `group` / `step` / `step_change`）、引用来源、追问推荐等结构化信息。尾包通过 `finish_reason: "stop"` 标识结束。

### 通义法睿

法律咨询（`RunLegalAdviceConsultation`）、合同审查规则生成与结果生成、法规检索等接口均以 SSE 返回。开启 `deepThink` 后，返回结构从 `ResponseMarkdown` 切换为 `contents` 数组，按 `contentType` 区分深度思考内容与最终回答。

### 妙笔（创作文章）与妙读（生成类）

所有生成类接口（写作、润色、续写、摘要、导读、脑图等）统一采用 SSE 流式响应。妙读 `/miaodu/stream/*` 路径下的接口响应为三段结构（`RequestId` + `Header` + `Body`），`Header.Event` 标识事件类型，`Header.ErrorCode` 为 `success` 时表示正常。

### 语音合成（TTS）

Qwen-Audio-TTS 和 CosyVoice 通过请求头 `X-DashScope-SSE: enable` 开启流式，音频数据逐块推送，客户端可边接收边播放。省略该 Header 则同步返回完整音频文件链接。

### 客服对话 Agent（伶鹊 CCAI）

问答接口 `POST /sse/bailian/chat` 固定以 SSE 流式返回，无同步模式可选。

## 关键参数与配置速查

| 场景 | 启用方式 | 备注 |
|------|----------|------|
| Managed Agents | `GET .../events/stream` | 独立端点，长连接 |
| OpenAI 兼容 Agents | 请求体 `stream=true` | 创建 Session 时指定 |
| DashScope 应用调用 | 请求体 `stream=true` | — |
| Responses API 同步 | SDK `stream=True` | 异步模式不可用 |
| 联网检索 Agent | `stream=true`（必填） | 仅支持流式 |
| 通义法睿 | `stream=true` | 部分接口固定 SSE |
| 妙笔 / 妙读 | 接口默认 SSE | 无需额外参数 |
| TTS（Qwen-Audio / CosyVoice） | Header `X-DashScope-SSE: enable` | 不设置则同步返回 |
| 客服对话 Agent | 接口默认 SSE | 仅支持流式 |

## 客户端实现要点

1. **解析协议**：SSE 每条消息以 `data:` 开头、双换行分隔。使用语言内置的 SSE 客户端或 DashScope SDK 的流式迭代器，避免手动拼接 JSON 片段。
2. **判断结束**：不同接口的终止信号不同——有的用 `finish_reason: "stop"`，有的用 `Header.Event` 终态值，有的用 `stop_reason`。务必按具体接口文档处理，不要假设统一的 `[DONE]` 标记。
3. **错误与重连**：SSE 连接中断后，Managed Agents 可通过 GET Events 列表补回缺失事件；其他接口通常需要重新发起请求。建议在客户端实现指数退避重试。
4. **超时设置**：流式连接可能持续数十秒甚至数分钟（如深度思考、多轮工具调用），HTTP 客户端的读超时应设为 120s 以上，避免因空闲间隔误断。

## 关联主题页

- [managed agents api](../api/managed-agents-api.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [flow agent api](../api/flow-agent-api.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [agent development web search agent](../guides/agent-development-web-search-agent.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful reading generate class](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development official application voicepica ccai beebot agent](../guides/agent-development-official-application-voicepica-ccai-beebot-agent.md)


