# 流式输出

流式输出指服务端在模型生成过程中持续向客户端推送增量结果，而非等待全部生成完毕后一次性返回。百炼平台的文本生成、应用调用、知识库问答和实时音视频接口均支持流式输出，用于降低首字延迟、实现打字机效果与实时交互。

## 各场景中的使用方式

### 文本生成 API（Qwen 及第三方模型）

四套接口均可开启流式：

| 接口 | 开启方式 |
| --- | --- |
| OpenAI 兼容 Chat Completions | `stream=true`，响应为 SSE 格式的 chunk 序列 |
| OpenAI 兼容 Responses | `stream=true`，以事件流形式返回增量内容 |
| Anthropic 兼容 Messages | `stream=true`，按 Anthropic 协议返回事件流 |
| DashScope 原生 | `incremental_output=true`（配合 SDK 的 stream 调用或 HTTP SSE），每次仅返回新增内容 |

使用 OpenAI SDK 时直接迭代返回的 stream 对象即可；DashScope SDK 通过流式调用方法获取逐段响应。注意 Qwen-Audio 不支持 OpenAI 兼容协议，只能走 DashScope 接口。

### 智能体与工作流应用调用

通过 `/api/v1/apps/{APP_ID}/completion`（DashScope）或应用版 Responses API 调用时：

- `stream=true` 开启流式输出，官方推荐设为 `true`；
- `incremental_output=true` 开启增量模式（默认 `false`，即每帧返回累计全文），推荐设为 `true` 以减少传输量；
- 工作流应用另有 `flow_stream_mode` 控制节点级推送粒度：
  - `message_format_plus`：全节点推送（推荐）；
  - `message_format`：仅指定节点输出；
  - `full_thoughts`：默认值，不推荐新业务使用。
- 新版智能体开启 `enable_thinking` 后，可配合 `has_thoughts=true` 在流中获取 `thoughts` 思考过程字段。

### 知识库问答服务

Knowledge（原 RAG）的问答服务在检索片段之上叠加大模型生成，支持基于大模型的流式问答，返回带引用的增量回答。适合前端边生成边渲染的文档问答场景。

### 实时音视频 API

实时多模态、ASR、TTS、音视频翻译等接口天然基于流式交互，但协议不同：依赖 **WebSocket 长连接**而非 HTTP SSE。流程为握手鉴权 → 持续发送流式数据 → 持续监听并处理增量响应。需确保网络环境支持持久连接，并按各子文档确认音频采样率、编码格式与并发配额。

## 关键参数速查

| 参数 | 适用接口 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `stream` | OpenAI 兼容 / Anthropic 兼容 / 应用调用 | `false` | 是否流式返回 |
| `incremental_output` | DashScope（模型与应用） | `false` | 增量输出，推荐 `true` |
| `flow_stream_mode` | 工作流应用 | `full_thoughts` | 节点推送模式，推荐 `message_format_plus` |
| `has_thoughts` | 新版智能体应用 | — | 流中输出思考过程 |

## 开发者注意事项

- **增量 vs 全量**：DashScope 默认非增量（每帧含累计文本），前端若直接追加渲染会出现重复内容，务必显式设置 `incremental_output=true`。
- **结束标志**：以响应中的 `finish_reason`（如 `stop`）判断生成结束；OpenAI 兼容协议以流的终止标记为准。
- **用量统计**：Token 用量通常在流的最后一帧返回，计费与非流式一致。
- **协议区分**：HTTP SSE（文本/应用）与 WebSocket（实时音视频）不可混用，选型时先确认目标接口的协议要求。
- **排障**：保留 `request_id` 便于定位问题；流式连接中断时优先核对 endpoint 地域与 API Key 所属地域是否匹配。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [application call](../api/application-call.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [knowledge base](../guides/knowledge-base.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [bailian application calling](../guides/bailian-application-calling.md)


