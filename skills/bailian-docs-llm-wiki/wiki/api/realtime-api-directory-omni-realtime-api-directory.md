# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API：输入文本、流式音频与视觉画面，输出文本和音频。同一套事件协议（客户端事件 / 服务端事件）可通过 WebSocket、WebRTC、AOQ 三种传输方式接入，事件定义以 WebSocket 为基准。本页汇总模型支持范围、会话关键参数、接入方式与已知限制，便于快速选型和排错。

## 支持的模型与协议

当前主力型号：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`，三者均支持 WebSocket、WebRTC 和 AOQ；历史型号 `qwen3-omni-flash-realtime-2025-09-15` 仅保留 WebSocket 资料。详见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

| 协议 | 媒体通道 | 事件通道 | 轮次划分 | 适用端 |
| --- | --- | --- | --- | --- |
| WebSocket | 事件内 base64 音频/图像 | 同一连接 | VAD / Manual | 服务端、浏览器（需代理鉴权） |
| WebRTC | 音频/视频媒体轨道 | DataChannel（`oai-events`） | 仅 VAD | 浏览器原生 API，无官方 SDK |
| AOQ（AI over QUIC） | SDK 接管采集/编解码/播放 | 独立 Data 轨 | VAD / Manual | Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux |

三种协议均可用于 Token Plan（此时接入域名中的 `WorkspaceId` 固定为 `token-plan`）。

## 接入地址与鉴权

- WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model>`；新加坡为 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。握手头 `Authorization: Bearer <API_KEY>`。
- `qwen3.8-omni-flash-realtime` **必须**使用业务空间专属域名；旧型号可继续用 `wss://dashscope.aliyuncs.com` / `wss://dashscope-intl.aliyuncs.com`。
- WebRTC：AppServer 以 `Content-Type: application/sdp` POST 到 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model>`，请求体为 Offer SDP，响应体为 Answer SDP。鉴权在 SDP 交换时完成，**不需要** AOQ Token。参见 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。
- AOQ：同一 URL，但 `Content-Type: application/json` 且必须带 `x-dashscope-rtc-transport: moq`；响应返回 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`，传给 Client SDK。可选请求体 `clientIp` 用于分配最优 Relay 接入点。参见 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

长期 API Key 只能保存在业务 AppServer，不得下发到浏览器或移动端；前端场景使用临时 API Key 或由服务端代理。

## 会话关键参数（session.update）

字段定义与取值范围以 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) 为准。

| 字段 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["text","audio"]`（默认）。不支持仅 `["audio"]` |
| `voice` / `audio.output.voice` | 默认 `Tina`（3.8/3.5 系列），历史型号默认 `Cherry`；新接入建议用 `audio.output.voice`，两者同时设置时以其为准 |
| `audio.input.format` | `type`：`pcm`（默认）/`wav`；`sample_rate`：8000/16000（默认）/24000/48000。仅 3.5 系列可选 `wav` 与非 16k |
| `audio.output.format` | `type`：`pcm`/`wav`；`sample_rate`：8000/16000/24000（默认）/48000，仅 3.5 系列 |
| 多通道输入 | 仅 3.8 + WebSocket：`channels` 1/2/4、`sample_format=s16le`、`packing=interleaved`、`channel_layout`（mono / raw_mic_array / foa_ambix），固定 PCM 16 kHz |
| `input_audio_transcription` | `{"model":"qwen3-asr-flash-realtime"}` 启用，模型值不可改；设为 `null` 关闭 |
| `turn_detection` | `type`：`server_vad`（默认）/`semantic_vad`/`semantic_vad_ec`（仅 3.8）；设为 `null` 进入 Manual 模式 |
| `turn_detection.threshold` | `[-1.0, 1.0]`，默认 0.5 |
| `turn_detection.silence_duration_ms` | `[200, 6000]`，默认 800 |
| `turn_detection.idle_timeout_ms` | `[5000, 30000]`，仅 3.5 系列 + `server_vad`，静默超时后模型主动引导对话 |
| `instructions` | 系统消息，**整体替换**而非追加 |
| `enable_search` / `search_options` | 3.8 与 3.5 系列支持，默认 `false`；`search_options.enable_source` 返回来源列表 |
| `tools` | `type=function`（客户端执行）与 `type=mcp`（服务端执行，仅 3.8）可同会话共存 |
| `video.input.representation_compact` | 仅 3.8：`none`（默认）/`normal`，`normal` 的视觉 Token 为 1/4 |
| `smooth_output` | 仅 `qwen3-omni-flash-realtime-2025-09-15` 生效 |

> **注意**：音频格式能力在不同文档中口径不一致。[Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) 的 `session.created` 描述仍写“输入/输出仅支持 pcm、输出固定 24 kHz、不支持自定义采样率”，而客户端事件已支持 3.5 系列的 `wav` 与多档采样率。以客户端事件为准，`input_audio_format` / `output_audio_format` 为历史兼容字段。

> **注意**：输出采样率默认值存在冲突：客户端事件写 `audio.output.format.sample_rate` 默认 24000，[Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) 的 `output_audio_config` 写未指定时默认 16000。建议**始终显式指定**输出采样率（如 24000）。Java SDK 文档仍只列出 `PCM_16000HZ_MONO_16BIT` / `PCM_24000HZ_MONO_16BIT` 固定枚举，属于较旧口径。

> **注意**：`smooth_output` 默认值不一致：客户端事件写默认 `true`，Java SDK 写默认 `null`（模型自动选择）。该字段仅对历史型号生效，新接入无需依赖。

## 使用方式

### 通用时序

1. 建连（WebSocket 握手 / SDP 交换 / AOQ connect）。
2. 收到 `session.created` 后发送 `session.update`。
3. 等到 `session.updated` 再发送输入或开启上行媒体轨道；连接建立**不代表**模型初始化完成。
4. 处理服务端事件（增量文本/音频、状态、`error`）。
5. 收齐结果后关闭连接并释放资源。

### VAD 与 Manual

- VAD（默认）：`turn_detection.type = server_vad`，服务端自动检测语音起止，依次下发 `input_audio_buffer.speech_started` / `speech_stopped` / `committed` 与 `conversation.item.created`，适合持续推流。
- Manual：`turn_detection = null`，客户端显式发送 `input_audio_buffer.commit` + `response.create`，适合“按下即说”。
- Function Calling：服务端下发 `response.function_call_arguments.delta` → `.done`，客户端执行工具后用 `conversation.item.create` 回传结果，再发 `response.create` 续答。完整时序见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### MCP（仅 qwen3.8-omni-flash-realtime）

- `session.updated` 只表示配置被接受，工具是否可用要看 `mcp_list_tools.completed` / `failed`；`mcp_list_tools.in_progress` 可能早于 `session.updated` 到达。
- 工具由 Realtime 服务端执行；需要审批时客户端回 `mcp_approval_response`，拒绝或超时直接触发 `response.mcp_call.failed`。
- 父 `response.done` 在该 Response 的全部 MCP item 终态后下发；若需模型基于 MCP 结果续答，收到父 `response.done` 后再发一次**不带 MCP 结果**的 `response.create`。
- 每次新增/更新 MCP 配置必须同时提供 `server_label` 和 `server_url`，且只能在无活动 Response 时更新。MCP 连接地址与凭证不会在 `session.updated` 中回显。

### SDK

| 语言 | 最低版本 / 获取方式 | 要点 |
| --- | --- | --- |
| Python | DashScope SDK ≥ 2.0.1 | `client.audio.realtime.connect` 建连，`update_session` 配置；事件改为迭代 `events()` 按 `event["type"]` 分发，不再走回调 |
| Java | DashScope SDK ≥ v2.22.15 | `OmniRealtimeParam` 建连、`OmniRealtimeConfig` 配置；`instructions`、`smooth_output` 需通过 `parameters(Map)` 传入 |
| C# | 下载 `Bailian.DashScope-1.1.0.zip`，本地 NuGet 源安装，.NET 10 | 最后一轮 `ResponseCompleted` 后调用 `FinishAsync`（Omni 为 `CloseOnly`）；图片帧用 `SendRawEventAsync` |

Python/Java 的 `enable_turn_detection` / `enableTurnDetection`：VAD 示例设 `true`，本地文件 Manual 示例设 `false`。WebRTC 无官方 SDK，AOQ 需按平台下载 Client SDK。

## 限制与注意事项

- **输入顺序**：WebSocket 发送图片或视频帧前，必须先发送至少一次音频输入事件。
- **不可中途修改**：`audio.input.format`、`video.input.representation_compact` 需在首段音频前配置，音频输入开始后不可修改；输出格式建议在会话初期配置。
- **互斥关系**：`tools` 与 `enable_search` 不可同时开启（Function Calling 与 MCP 之间可共存）。
- **Token 上限**：Qwen3.8-Omni-Flash-Realtime 全部输入 Token 上限 196608，计算规则与 3.5 系列一致；2/4 声道空间音频 Token 为普通音频的 2 倍，`representation_compact=normal` 的视觉 Token 为 `none` 的 1/4。
- **多通道约束**：必须 PCM + 16000 Hz + `s16le` + `interleaved`；字段可省略但不可传 `null`，显式提供时 `channel_layout` 必须与 `channels` 匹配。
- **WebRTC**：仅支持 VAD 自动分轮；浏览器需安全上下文与麦克风/摄像头权限，并处理自动播放限制；示例页面与自建 `/api/realtime/sdp` 必须同源，该接口不是百炼官方 URL。
- **音频规格**：裸 PCM 为单声道、16 bit 小端；WAV 源文件需先转裸 PCM（C# 示例）。VAD 场景推荐耳机播放，避免回声触发打断。
- **计费**：MCP 工具调用不额外收费，模型推理按模型价格计费。
- **错误处理**：参数校验失败返回 `error`（含 `type`/`code`/`message`/`param`），例如 `modalities: ["audio"]` 会报 `invalid_value`；不要把连接成功当作业务请求完成。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)


