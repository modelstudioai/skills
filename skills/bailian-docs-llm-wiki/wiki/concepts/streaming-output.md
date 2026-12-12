# 流式输出与 SSE 事件流

流式输出指服务端在生成过程中持续下发中间结果，而非等待全部完成后一次性返回；百炼平台统一以 HTTP SSE（`Content-Type: text/event-stream`）承载这种增量推送，既用于文本 token 的逐段输出，也用于音频分片、Agent 的规划／工具调用／状态事件。对开发者而言，它同时意味着两件事：**更低的首字延迟**，以及**必须自行处理事件解析、结束判定与断流恢复**。

## 三种开启方式

百炼不同接口族开启流式的开关位置不同，混用是最常见的接入错误。

| 接口族 | 开启方式 | 说明 |
| --- | --- | --- |
| OpenAI 兼容（Chat Completions / Responses / Agents） | 请求体 `stream: true` | 与 OpenAI SDK 行为一致 |
| DashScope 原生（文本、多模态、TTS） | 请求头 `X-DashScope-SSE: enable` | 省略该头即为一次性 JSON 返回 |
| Agents / Session 类接口 | 专用 SSE 端点，或创建时 `stream=true` | 事件订阅与资源创建分离 |

部分应用类接口**只支持流式**：千问联网检索 Agent 的 `stream` 必须为 `true`，传 `false` 或不传直接失败。

## 各场景中的用法

| 场景 | 流式载体 | 流内容 |
| --- | --- | --- |
| Qwen 文本生成（四套接口） | `stream` / `X-DashScope-SSE` | 增量文本、思考内容、工具调用片段 |
| 语音合成（Qwen-Audio-TTS / CosyVoice / Qwen-TTS / MiniMax） | `X-DashScope-SSE: enable` | 音频分片；非流式则返回完整音频 URL |
| 托管智能体 Session | `GET /sessions/{id}/events/stream` | 会话内原子 Event（消息、状态变更） |
| OpenAI 兼容 Agents Session | `GET /agents/sessions/{id}/events`；创建 Session 时 `stream=true` 返回 `201 text/event-stream` | Turn 执行过程与 Item 事件 |
| RAG 知识问答 | `POST /api/v2/apps/knowledge/chat`（SSE） | 规划 → 工具调用 → 生成三阶段 |
| 通义深度搜索 | `POST /api/v2/apps/deep-search-agent/chat/completions` | 计划规划、思考、检索、工具调用、报告 |
| 千问联网检索 Agent | `POST /api/v2/apps/web-search-agent/chat/completions` | 检索与生成过程、引用角标等增值输出 |
| AiMiaoBi 妙读生成类 | 全部 POST + SSE（`/miaodu/stream/...` 等） | 摘要／导读／脑图／改写内容增量 |

注意：**同一产品内并非所有接口都流式**。RAG 的知识检索（`/api/v1/indices/knowledge/search`）是一次性 JSON，只有知识问答走 SSE；TTS 的 `synthesize()` 为非流式、`stream()` 为流式。

### Agent 场景：写入与订阅是两条链路

托管智能体与 OpenAI 兼容 Agents 都采用「异步写事件 + SSE 读事件」模型：

- `POST .../events` 提交客户端事件后立即返回（OpenAI 兼容侧为 `202`、Body 为空），**不携带模型输出**；
- 服务端事件通过 SSE 订阅获取，或通过历史查询（`GET .../events`、`GET .../items`、`GET .../turns`）补齐；
- 所有 GET 查询都不会启动模型、不恢复执行、不创建资源，可安全用于断线后回放。

因此，只发事件不订阅 SSE 的客户端会「看不到任何回复」。长任务建议同时依赖 Session 状态机：`status` 回到 `idle` 时按 `stop_reason` 判别 `end_turn`（可发下一轮）、`requires_action`（需回填工具结果／审批）、`retries_exhausted`（失败）。

## 事件语义与结束判定

不同接口族的结束信号不统一，客户端解析器必须按族实现：

| 接口族 | 事件结构 | 结束判定 |
| --- | --- | --- |
| AiMiaoBi 妙读 | `RequestId` + `Header`（`Event`/`EventInfo`/`SessionId`/`TaskId`/`TraceId`）+ `Payload`（`Output` + `Usage`） | `Header.Event` 取 `task-started` / `result-generated` / `finished` / `task-failed`；RunDocWashing、RunCommentGeneration 另有顶层 `End`（boolean） |
| DashScope 应用类（知识问答、深搜、联网检索） | `output` + `usage`，阶段信息随事件下发 | 以接口文档定义的终态事件为准；联网检索可用 `show_step_info` 控制是否输出工具调用状态 |
| Agents / Session | 原子 Event 流 | 结合事件类型与 Session `status` / `stop_reason` |
| OpenAI 兼容文本 | `data:` 增量 chunk | 遵循 OpenAI 流式协议约定 |

**通用原则：不要只看 HTTP 状态码。** 流式响应在首包发出后状态码已固定为 200，后续错误只能以事件形式下发（如 `task-failed`、`Header.ErrorCode`/`ErrorMessage`）。业务判定应基于事件字段，并保留 `request_id` / `RequestId` / `TraceId` 用于排障。

## 关键参数与配置

| 参数 / 头 | 位置 | 作用 |
| --- | --- | --- |
| `stream` | 请求体（OpenAI 兼容、应用类 Agent） | 开启流式；联网检索 Agent 必须为 `true` |
| `X-DashScope-SSE: enable` | 请求头（DashScope 原生、TTS） | 开启 SSE；省略为一次性返回 |
| `Authorization: Bearer $DASHSCOPE_API_KEY` | 请求头 | 全部接口通用；API Key 需与地域匹配 |
| `Content-Type: application/json` | 请求头 | 请求侧固定；响应侧为 `text/event-stream` |
| `OpenAI-Beta: agents=v1` | 请求头 | OpenAI 兼容 Agents 建议携带 |
| `show_step_info` | `agent_options`（联网检索） | 是否输出工具调用状态事件，默认 `false` |
| `SessionId` / `session_id` | 请求体 / 路径 | 事件通道标识，妙读多数接口必填 |
| `Usage` / `usage` | 响应尾部事件 | `InputTokens`/`OutputTokens`/`TotalTokens`，用于计费统计 |

增量与全量的切换、用量随流返回的开关（如 OpenAI 兼容侧的 stream options、DashScope 侧的增量输出参数）请以对应 API 参考为准，不同接口族命名不一致。

## 集成实践要点

1. **先确认开关位置**：DashScope 用头、OpenAI 兼容用体。把 `stream: true` 传给 TTS 接口不会生效。
2. **禁用中间层缓冲**：反向代理、网关、Serverless 网关的响应缓冲会让流式退化为一次性返回，需关闭 buffering 并延长读超时（深搜、托管 Agent 单轮可达分钟级）。
3. **按事件类型分发，而非按字符串拼接**：规划、思考、检索、工具调用、正文属于不同事件语义，直接拼接会把过程信息混入最终答案。
4. **断流可恢复**：Agents 场景用历史查询（events / items / turns）回放，不要重复提交客户端事件；文本场景通常需重发请求。
5. **用量取末包**：`Usage` 一般在流末下发，中途断开会导致计费统计缺失。
6. **音频流单独处理**：TTS 的 SSE 载荷是音频分片，需按 `format` / `sample_rate` 解码落盘或推播放器，不能按文本事件解析。
7. **归档不影响历史**：托管 Session 归档后 `status` 变为 `terminated`，但事件历史仍可查询；删除为硬删除，事件一并清除。

## 已知差异与注意事项

- 妙读接口路径前缀不统一（`/miaodu/stream/` 与 `/quanmiao/aimiaobi/`），且结束判定分 `Header.Event` 与顶层 `End` 两套，不要套用同一模板。
- 应用广场类 Agent（深搜、联网检索）需**先在控制台发布**并取到 `agent_id` / `agent_version`，未发布时流式调用会直接报错；请求中显式传入的动态参数会覆盖控制台配置。
- 各地域 API Key 不通用，业务空间专属域名与旧域名（`dashscope.aliyuncs.com`）并存，流式行为一致但鉴权失败时表现为首包即报错。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful reading generate class](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class.md)
- [agent development tongyi deepsearch](../guides/agent-development-tongyi-deepsearch.md)
- [agent development web search agent](../guides/agent-development-web-search-agent.md)


