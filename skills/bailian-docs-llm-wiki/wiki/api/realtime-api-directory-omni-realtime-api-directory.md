# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，可接收文本、流式音频与视觉输入，并以流式方式返回文本和音频。它支持 WebSocket、WebRTC、AOQ（AI over QUIC）三种接入协议，事件协议以 WebSocket 定义为基准，另两种协议通过各自的数据通道传输同一套模型事件。本页汇总模型与协议选型、接入地址与鉴权、关键会话参数、交互时序以及开发中需要注意的限制。

## 支持的模型与协议

| 模型 | WebSocket | WebRTC | AOQ | 默认音色 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash-realtime` | 支持（必须用业务空间专属域名） | 支持 | 支持 | `Tina` |
| `qwen3.5-omni-plus-realtime` | 支持 | 支持 | 支持 | `Tina` |
| `qwen3.5-omni-flash-realtime` | 支持 | 支持 | 支持 | `Tina` |
| `qwen3-omni-flash-realtime-2025-09-15`（历史型号） | 支持（可继续用原 dashscope 域名） | — | — | `Cherry` |

协议特性对比（详见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)）：

- **WebSocket**：音频通过 `input_audio_buffer.append` 事件发送，图片/视频帧也走事件；支持 VAD 与 Manual 两种轮次模式。发送图像事件前必须先发送至少一次音频输入事件。
- **WebRTC**：音频轨道收发语音、视频轨道发送画面，模型事件走 DataChannel；**仅支持 VAD 自动划分轮次**。百炼不提供专用 WebRTC SDK，Web 端用浏览器原生 API。
- **AOQ**：Client SDK 负责媒体采集、编解码、传输与播放，模型事件走独立 Data 轨。SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。

三种协议均可用于 Token Plan（Token Plan 场景下接入域名中的 `WorkspaceId` 固定为 `token-plan`）。

## 接入地址与鉴权

### WebSocket

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime
```

- 模型通过查询参数 `model` 指定；握手请求头设置 `Authorization: Bearer <API_KEY>`。
- 可选头：`user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（按模型要求使用）。
- 旧域名 `wss://dashscope.aliyuncs.com`（北京）、`wss://dashscope-intl.aliyuncs.com`（新加坡）仅历史型号可继续使用。

### WebRTC

由业务 AppServer 转发 SDP：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=qwen3.8-omni-flash-realtime
Authorization: Bearer <API_KEY>
Content-Type: application/sdp
Body: Offer SDP
```

成功返回 HTTP 200，正文为 Answer SDP，需原样返回浏览器。鉴权在 SDP 交换时完成，**无需先申请 AOQ Token**。完整浏览器示例见 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ

同一 URL，但 `Content-Type: application/json`，并附加 `x-dashscope-rtc-transport: moq`；请求体可选 `{"clientIp":"<客户端公网 IP>"}` 以获得更优 Relay 接入点。响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`，传给 Client SDK 的 connect 配置。流程见 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

> **注意**：长期 API Key 必须保存在服务端，不得放入浏览器或移动端；前端场景请使用临时 API Key 或由 AppServer 代理鉴权。

## 关键会话参数

连接建立后收到 `session.created`，再发送 `session.update`，收到 `session.updated` 后才开始发送输入。最小示例：

```json
{
  "type": "session.update",
  "session": {
    "modalities": ["text", "audio"],
    "voice": "Tina",
    "turn_detection": { "type": "server_vad" }
  }
}
```

常用字段（完整定义见 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)）：

| 字段 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["text","audio"]`（默认）。不支持仅 `["audio"]` |
| `voice` / `audio.output.voice` | 输出音色。新接入建议用 `audio.output.voice`；两者同时设置时以 `audio.output.voice` 为准 |
| `instructions` | 系统消息，**整体替换**而非追加 |
| `audio.input.format` | `type`：`pcm`/`wav`；`sample_rate`：8000/16000/24000/48000（qwen3.5 系列）。需在首段音频前配置 |
| `audio.output.format` | `type`：`pcm`/`wav`；`sample_rate`：8000/16000/24000/48000（qwen3.5 系列） |
| `audio.input.channels` 等 | Qwen3.8 多通道输入：`channels` 1/2/4、`sample_format=s16le`、`packing=interleaved`、`channel_layout` 与声道数匹配；仅 PCM + 16000 Hz |
| `video.input.representation_compact` | `none`（默认）/`normal`；`normal` 的视觉 Token 为 `none` 的 1/4，首段音频前设置 |
| `input_audio_transcription` | `{"model":"qwen3-asr-flash-realtime"}` 启用转录，模型值不可改；设为 `null` 关闭 |
| `turn_detection` | `null` 关闭 VAD（Manual 模式）；否则配置 `type`/`threshold`/`silence_duration_ms` 等 |
| `turn_detection.type` | `server_vad`（默认）、`semantic_vad`（Qwen3.8 与 Qwen3.5 系列）、`semantic_vad_ec`（仅 Qwen3.8 系列，更易打断） |
| `turn_detection.threshold` | `[-1.0, 1.0]`，默认 0.5；越高越不灵敏 |
| `turn_detection.silence_duration_ms` | `[200, 6000]`，默认 800 |
| `turn_detection.idle_timeout_ms` | `[5000, 30000]`，仅 qwen3.5 系列 + `server_vad`；静默超时后模型主动引导对话 |
| `enable_search` / `search_options` | 联网搜索，默认 `false`；`search_options.enable_source` 返回来源列表 |
| `tools` | Function Calling（`type=function`）与 MCP（`type=mcp`，仅 Qwen3.8） |
| `smooth_output` | 仅 `qwen3-omni-flash-realtime-2025-09-15` 生效 |

> **注意**：音频格式与采样率的支持范围在各文档中不一致。[Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) 与 Java SDK 仍写"输入仅 `pcm` 16 kHz、输出仅 `pcm` 24 kHz，不支持自定义采样率"，而客户端事件与 Python SDK 已支持 `wav` 及 8000/16000/24000/48000 Hz（限 qwen3.5 系列）。以客户端事件为准，并按实际模型验证；`input_audio_format`/`output_audio_format` 为历史兼容字段。

> **注意**：输出采样率默认值存在冲突——客户端事件中 `audio.output.format.sample_rate` 默认 24000 Hz，而 Python SDK 的 `output_audio_config` 未指定采样率时默认 16000 Hz。使用 SDK 时请显式设置所需采样率（如 24000）。

> **注意**：`smooth_output` 默认值描述不一致：客户端事件写 `true`（默认），Python/Java SDK 写 `None`/`null`（模型自动选择）。仅影响历史型号。

## 交互流程

### VAD 模式（默认）

`turn_detection.type = server_vad`，服务端检测语音起止：

```
input_audio_buffer.append（客户端持续发送）
→ input_audio_buffer.speech_started
→ input_audio_buffer.speech_stopped
→ input_audio_buffer.committed
→ conversation.item.created
→ response.*（模型响应）
```

### Manual 模式

`turn_detection = null`，适用于"按下即说"：客户端 `append` → `input_audio_buffer.commit` → `response.create`，服务端回 `input_audio_buffer.committed`、`conversation.item.created` 与响应事件。

### Function Calling（客户端执行工具）

```
response.function_call_arguments.delta → .done
→ 客户端执行工具
→ conversation.item.create（回传结果）
→ response.create
→ response.audio.delta / response.text.delta
```

### MCP（服务端执行工具，仅 Qwen3.8）

- `session.updated` 仅表示 MCP 配置被接受，**不代表工具可用**；`mcp_list_tools.in_progress` 可能早于 `session.updated` 到达。
- 工具发现完成前可继续发送音频，但只有发现完成后的 Response 才能使用对应 MCP 工具。
- 调用顺序：`response.output_item.added(mcp_call)` → `mcp_call_arguments.delta/done` →（可选审批 `mcp_approval_request` / `mcp_approval_response`）→ `response.mcp_call.in_progress` → `completed`/`failed` → `output_item.done` → 父 `response.done`。
- 审批拒绝或超时直接触发 `response.mcp_call.failed`，不经过 `in_progress`。
- 需要模型基于 MCP 结果续答时，在收到父 `response.done` 后发送一次**不附带 MCP 结果**的 `response.create`。
- 每次新增/更新 MCP 配置必须同时提供 `server_label` 和 `server_url`，且仅在没有活动 Response 时更新。MCP 连接地址与凭证不会在 `session.updated` 中回显。

详细时序见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

## SDK

| 语言 | 最低版本 | 入口 |
| --- | --- | --- |
| Python | DashScope SDK ≥ 2.0.1 | `client.audio.realtime.connect`，会话事件改为迭代 `events()` 并按 `event["type"]` 分发（不再用回调） |
| Java | DashScope SDK ≥ v2.22.15 | `OmniRealtimeParam` → `OmniRealtimeConversation`；`OmniRealtimeConfig` → `updateSession` |
| C# | Bailian.DashScope 1.1.0（本地 NuGet 源安装，.NET 10 示例） | 最后一轮 `ResponseCompleted` 后调用 `FinishAsync`；Omni Realtime 使用 `CloseOnly` |

Java 中 `instructions`、`smooth_output` 需通过 `OmniRealtimeConfig.parameters(Map.of(...))` 设置。Python 的 `enable_input_audio_transcription` 是 `update_session` 的方法参数，不是 `session.update` 的顶层字段。SDK 目录见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md)。

## 限制与注意事项

- **连接就绪 ≠ 会话就绪**：WebSocket 收到 `session.created`、WebRTC/AOQ 连接成功后，都必须先发 `session.update` 并等到 `session.updated`，再开启上行媒体或发送输入。
- **图像输入顺序**：WebSocket 发送图片/视频帧前，必须先发送至少一次音频输入事件。
- **格式不可中途变更**：`audio.input.format`、`video.input.representation_compact` 需在首段音频前配置，音频输入开始后不可修改；多通道字段一旦提供必须符合约束，不能用 `null` 代替省略。
- **工具与搜索互斥**：`tools`（Function Calling / MCP）与 `enable_search` 不可同时开启。Function Calling 与 MCP 可在同一 `session.tools` 中共存。
- **上下文上限**：Qwen3.8-Omni-Flash-Realtime 全部输入 Token 上限 196608，更新会话时必须提供 `session`。2/4 声道空间音频的输入 Token 为普通音频的 2 倍。
- **WebRTC 浏览器约束**：需安全上下文（HTTPS/localhost）、麦克风与摄像头权限，并处理自动播放限制；示例页面与自建 `/api/realtime/sdp` 必须同源。`/api/realtime/sdp` 是业务自建接口，不是百炼 URL。
- **回声与打断**：VAD 模式下建议使用耳机播放，避免回声触发误打断。
- **计费**：MCP 工具调用不额外收费，模型推理按模型价格计费。
- **错误处理**：所有配置校验失败通过 `error` 事件返回（含 `type`/`code`/`message`/`param`），不要把连接建立当作业务请求完成；接收完所需结果后主动关闭连接并释放媒体资源。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)


