# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，接收文本、流式音频和视觉输入，返回文本与音频。本页汇总该目录下的模型支持范围、三种接入协议（WebSocket / WebRTC / AOQ）、会话关键参数、事件时序与 SDK 用法，并标注各型号之间的差异与限制。完整字段定义以 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) 及其子页为准。

## 支持的模型与功能

| 模型 | WebSocket | WebRTC | AOQ | 备注 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash-realtime` | ✅ | ✅ | ✅ | 必须使用业务空间专属域名；支持 MCP、多通道音频、视频表征聚合 |
| `qwen3.5-omni-plus-realtime` | ✅ | ✅ | ✅ | 支持自定义输入/输出采样率、`idle_timeout_ms` |
| `qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ | 同上 |
| `qwen3-omni-flash-realtime-2025-09-15`（历史型号） | ✅ | — | — | 默认音色 `Cherry`，独有 `smooth_output`；可继续使用旧域名 |

核心能力：

- **输出模态**：`["text"]` 或 `["text","audio"]`（默认）。不支持仅音频输出。
- **轮次检测**：`server_vad`（声学，默认）、`semantic_vad`（语义，过滤回应语/背景音）、`semantic_vad_ec`（客服场景，更易打断，仅 Qwen3.8 系列）。设为 `null` 进入 Manual 模式。
- **工具调用**：Function Calling（客户端执行）；Qwen3.8 额外支持 MCP（服务端执行），两者可在同一 `session.tools` 中共存。
- **联网搜索**：`enable_search`，Qwen3.8 与 Qwen3.5 系列支持。
- **输入音频转录**：固定使用 `qwen3-asr-flash-realtime`，不可更换模型。
- **音色复刻**：见概述页中的音色复刻 API 链接。

三种协议均可用于 Token Plan，可用模型与地域以 Token Plan 个人版/团队版说明为准。

## 接入方式

### WebSocket

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=...   # 新加坡
```

- 握手请求头：`Authorization: Bearer <API_KEY>`；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（按模型要求使用）。
- 旧域名 `wss://dashscope.aliyuncs.com` / `wss://dashscope-intl.aliyuncs.com` 仅供历史型号使用。
- 浏览器原生支持 WebSocket，但长期 API Key 必须保存在服务端，前端使用临时 API Key。
- 发送图片或视频帧前，**必须先发送至少一次音频输入事件**。

详细流程见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### WebRTC

- SDP 交换端点：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=...`
- 请求头 `Authorization: Bearer <API_KEY>`、`Content-Type: application/sdp`，请求体为 Offer SDP，响应体为 Answer SDP（HTTP 200）。
- 音频走音频轨道、画面走视频轨道，模型事件走 DataChannel（示例中命名 `oai-events`）。
- **仅支持 VAD 自动划分轮次**，无 Manual 模式。
- 鉴权在 SDP 交换时完成，不需要 AOQ Token；百炼不提供专用 WebRTC SDK，Web 端用浏览器原生 API。
- 浏览器需安全上下文、麦克风/摄像头权限，并处理自动播放限制。示例中的 `/api/realtime/sdp` 是业务自建接口，非百炼 URL。

参考 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

- 与 WebRTC 共用 `POST /api/v1/webrtc/realtime` 路径，但 `Content-Type: application/json`，并附加请求头 `x-dashscope-rtc-transport: moq`。
- 请求体可选 `clientIp`（客户端真实公网 IP），用于分配最佳 Relay 接入点；不填则使用网关 IP。
- 响应关键字段：`sid`、`aoqTokenForClient`（传给 SDK 的 `token`）、`clientRelayEndpoints[]`（`endpoint`/`port`/`route_index`）、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`；`sidExpiresInSecs` 仅在请求设置 `tokenExpiresInSecs` 时返回。
- Client SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux；SDK 负责采集、编解码、传输与播放，应用通过 Data 轨收发模型事件。
- Token Plan 场景下接入域名中的 `WorkspaceId` 固定为 `token-plan`。

参考 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

## 关键参数（session.update）

连接建立后收到 `session.created`，再发送 `session.update`，收到 `session.updated` 确认后才开始输入。后续更新只传需要修改的字段。最小示例：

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

| 字段 | 说明 | 取值 / 默认 |
| --- | --- | --- |
| `modalities` | 输出模态 | `["text"]` / `["text","audio"]`（默认） |
| `voice` | 输出音色（兼容字段） | Qwen3.8 / Qwen3.5 默认 `Tina`；历史型号 `Cherry` |
| `audio.output.voice` | 新接入推荐字段 | 与 `session.voice` 同时设置时以此为准 |
| `audio.input.format` | 输入格式 | `pcm`（默认）/ `wav`；采样率 8000/16000（默认）/24000/48000 Hz（Qwen3.5 系列） |
| `audio.output.format` | 输出格式 | `pcm`（默认）/ `wav`；采样率默认 24000 Hz（Qwen3.5 系列） |
| `audio.input.channels` 等 | Qwen3.8 多通道输入 | 声道 1/2/4，仅 `pcm` + 16000 Hz + `s16le` + `interleaved`；`channel_layout` 默认 `mono`/`raw_mic_array`/`foa_ambix` |
| `video.input.representation_compact` | Qwen3.8 视频表征聚合 | `none`（默认）/ `normal`（Token 数为 1/4）；首段音频前设置 |
| `instructions` | 系统消息 | 更新时整体替换，不追加 |
| `input_audio_transcription` | 输入转录 | `{"model":"qwen3-asr-flash-realtime"}`；`null` 关闭 |
| `turn_detection.type` | VAD 类型 | `server_vad` / `semantic_vad` / `semantic_vad_ec`；`null` = Manual |
| `turn_detection.threshold` | 灵敏度 | `[-1.0, 1.0]`，默认 0.5 |
| `turn_detection.silence_duration_ms` | 静音判停 | `[200, 6000]`，默认 800 |
| `turn_detection.idle_timeout_ms` | 静默主动引导 | `[5000, 30000]`，仅 Qwen3.5 系列 + `server_vad` |
| `enable_search` / `search_options.enable_source` | 联网搜索及来源回传 | 默认 `false`；与 `tools` 互斥 |
| `tools` | Function Calling（`type=function`）/ MCP（`type=mcp`） | MCP 每次更新须同时提供 `server_label` 与 `server_url`，且仅在无活动 Response 时更新 |
| `smooth_output` | 口语化/书面化风格 | 仅历史型号生效 |

`input_audio_format` / `output_audio_format` 为历史兼容字段，新接入建议改用 `audio.input.format` / `audio.output.format`。完整字段与约束见 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)，回显结构见 [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)。

> **注意**：服务端事件页对 `session.created` 的描述仍写"输入仅支持 pcm 16 kHz、输出仅支持 pcm 24 kHz、不支持自定义输出采样率"，而客户端事件页已允许 Qwen3.5 系列配置 `wav` 与 8000–48000 Hz 采样率。以客户端事件页为准，`session.created` 中的格式字段反映的是默认值而非能力上限。

> **注意**：Python SDK 文档中 `output_audio_config` 未指定采样率时默认 16000 Hz，与协议层输出默认 24000 Hz 不一致。使用 SDK 配置输出音频时请显式设置所需采样率（如 24000）。

> **注意**：Java SDK 页仍将 `inputAudioFormat` / `outputAudioFormat` 限定为 `PCM_16000HZ_MONO_16BIT` / `PCM_24000HZ_MONO_16BIT`，且 `turnDetectionType` 未列出 `semantic_vad_ec`；这些描述落后于客户端事件页，使用前请核对 SDK 版本。

## 交互时序

### VAD 模式（默认）

客户端持续 `input_audio_buffer.append` → 服务端 `input_audio_buffer.speech_started` / `speech_stopped` → `input_audio_buffer.committed` → `conversation.item.created` → 模型响应。适合始终推送音频的场景。

### Manual 模式

`turn_detection = null`。客户端 `append` → `input_audio_buffer.commit` → `response.create` 触发响应。适合按下即说、本地文件回放。

### Function Calling（两种模式通用）

`response.function_call_arguments.delta` → `.done` → 客户端执行工具 → `conversation.item.create` 回传结果 → `response.create` 续答。

### MCP（仅 Qwen3.8）

- 工具发现异步进行：`session.updated` 只表示配置被接受；`mcp_list_tools.in_progress` 可能早于 `session.updated` 到达；成功时先 `conversation.item.created`（工具列表）再 `mcp_list_tools.completed`，失败时先带 error 的 item 再 `mcp_list_tools.failed`。
- 调用顺序：`response.output_item.added(mcp_call)` → `mcp_call_arguments.delta/done` → 可选审批 `mcp_approval_request` / `mcp_approval_response` → `mcp_call.in_progress` → `completed` / `failed` → `output_item.done` → 父 `response.done`。
- 审批拒绝或超时直接 `response.mcp_call.failed`，不经过 `in_progress`。
- 需要模型基于 MCP 结果续答时，在父 `response.done` 后再发一次不带 MCP 结果的 `response.create`。
- 百炼不额外收取 MCP 工具调用费，推理按模型价格计费。

## SDK

| 语言 | 最低版本 / 安装 | 入口 |
| --- | --- | --- |
| Python | DashScope SDK ≥ 2.0.1 | `client.audio.realtime.connect`，`update_session` 配置会话，接收线程迭代 `events()` 按 `event["type"]` 分发 |
| Java | DashScope SDK ≥ v2.22.15 | `OmniRealtimeParam` 构造连接，`OmniRealtimeConfig` + `updateSession`；`instructions`、`smooth_output` 通过 `parameters(Map)` 传入 |
| C# | Bailian.DashScope 1.1.0（本地 NuGet 源），.NET 10 | 最后一轮 `ResponseCompleted` 后调用 `FinishAsync`（Omni 使用 `CloseOnly`）；图片帧用 `SendRawEventAsync` |

Python / Java 官方示例（GitHub `alibabacloud-bailian-speech-demo/samples/conversation/omni`）提供音频对话、音视频对话（VAD，`enable_turn_detection=True`）和本地文件调用（Manual，`False`）三类。VAD 场景建议使用耳机，避免回声触发打断。详见 [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)、[Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) 与 [C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md)。

> **注意**：Python SDK 的 `enable_input_audio_transcription` 是 `update_session` 的方法参数，不是 `session.update` 事件的顶层字段；直接拼 JSON 时应使用 `session.input_audio_transcription`。

## 限制与注意事项

- **域名**：`qwen3.8-omni-flash-realtime` 必须使用 `{WorkspaceId}.<region>.maas.aliyuncs.com` 业务空间专属域名；历史型号可沿用 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`。
- **密钥安全**：长期 API Key 只保存在服务端；浏览器/移动端使用临时 API Key 或由 AppServer 代理鉴权。
- **Token 上限**：Qwen3.8 全部输入 Token 总数上限 196608；2/4 声道空间音频输入 Token 为普通音频的 2 倍；`representation_compact=normal` 时视频 Token 为 `none` 的 1/4。
- **配置时机**：输入音频格式、多通道参数、视频聚合方式须在首段音频发送前设置，之后不可修改；不同型号的事件字段层级不可混用。
- **互斥关系**：`tools`（含 Function Calling 与 MCP）与 `enable_search` 不能同时开启。
- **图像输入**：WebSocket 下必须先发送至少一次音频事件再发图像；WebRTC 仅支持 VAD 轮次。
- **连接 ≠ 就绪**：WebSocket/WebRTC/AOQ 连接建立仅表示通道可用，必须等到 `session.updated` 后再开启上行媒体或发送输入；错误统一通过 `error` 事件处理。
- **多通道约束**：Qwen3.8 多通道输入只能 `pcm` / 16000 Hz / `s16le` / `interleaved`，字段省略走默认值，显式提供时必须符合约束，不得以 `null` 代替省略。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)


