# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，支持文本、流式音频和视觉输入，返回文本与音频。本页汇总该目录下的模型型号、三种接入协议（WebSocket / WebRTC / AOQ）、会话参数与事件协议要点，便于开发者快速定位所需参考文档。完整目录结构见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md)。

## 支持的模型与功能

| 模型 | 说明 |
| --- | --- |
| `qwen3.8-omni-flash-realtime` | 当前主力型号，支持 WebSocket / WebRTC / AOQ；支持 MCP 工具调用、多通道音频输入、视频表征聚合、`semantic_vad_ec` |
| `qwen3.5-omni-plus-realtime` / `qwen3.5-omni-flash-realtime` | 支持三种协议；支持自定义输入/输出采样率、WAV 格式、`idle_timeout_ms` 静默超时主动引导 |
| `qwen3-omni-flash-realtime-2025-09-15` | 历史型号，仅 WebSocket，默认音色 `Cherry`，独有 `smooth_output` 参数 |

核心能力：

- **实时语音对话**：VAD 自动轮次或 Manual 手动提交，支持语音打断。
- **视觉输入**：图片帧或视频流；WebSocket 下发送图像前必须先发送至少一次音频输入事件。
- **Function Calling**：客户端执行工具并回传结果。
- **MCP 工具调用**（仅 Qwen3.8）：服务端执行工具，支持审批流程；可与 Function Calling 共存于 `session.tools`，但不能同时开启联网搜索。
- **联网搜索**：`enable_search`，Qwen3.8 与 Qwen3.5 系列支持，与 `tools` 互斥。
- **音色复刻**：通过音色复刻 API 创建自定义音色。

型号与协议的对应关系详见 [实时多模态概述](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

## 接入协议选型

| 协议 | 媒体传输 | 事件通道 | 适用场景 |
| --- | --- | --- | --- |
| WebSocket | 事件内嵌 Base64 音频/图像 | 同一连接 | 服务端集成、浏览器原生支持；提供 Python / Java / C# SDK |
| WebRTC | 音频/视频媒体轨道 | DataChannel | 浏览器端低延迟音视频；仅支持 VAD 自动轮次；无专用 SDK |
| AOQ (AI over QUIC) | Client SDK 接管采集/编解码/播放 | 独立 Data 轨 | Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux 原生端 |

三种协议均可用于 Token Plan（此时域名中 `WorkspaceId` 固定为 `token-plan`）。

### 地址与鉴权

- **WebSocket**：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>`，握手头 `Authorization: Bearer <API_KEY>`。新加坡地域为 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。`qwen3.8-omni-flash-realtime` **必须**使用业务空间专属域名；旧型号可继续用 `wss://dashscope.aliyuncs.com`（北京）/ `wss://dashscope-intl.aliyuncs.com`（新加坡）。详见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。
- **WebRTC**：由业务 AppServer 携带 API Key 向 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=...` POST Offer SDP（`Content-Type: application/sdp`），将 Answer SDP 原样返回浏览器。鉴权在 SDP 交换时完成，无需 AOQ Token。流程与浏览器完整示例见 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。
- **AOQ**：AppServer 向同一 URL POST JSON，附加请求头 `x-dashscope-rtc-transport: moq`，可选传 `clientIp` 以获得最佳 Relay 接入点。响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`，传给 Client SDK 建连。各平台连接示例见 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

> **注意**：长期 API Key 只能保存在服务端，不得放入浏览器或移动端；前端场景请使用临时 API Key 或由 AppServer 代理鉴权。

## 关键会话参数

连接建立后收到 `session.created`，发送 `session.update` 配置会话，收到 `session.updated` 确认后再发送输入。主要字段（完整定义见 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)）：

| 参数 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["text","audio"]`（默认）；不支持仅 audio |
| `voice` / `audio.output.voice` | 输出音色，新模型默认 `Tina`；两字段同时设置时以 `audio.output.voice` 为准 |
| `instructions` | 系统消息；更新时**整体替换**，不追加 |
| `audio.input.format` / `audio.output.format` | 格式与采样率。Qwen3.5 系列输入支持 pcm/wav、8000–48000 Hz（默认 16000）；输出默认 24000 Hz。Qwen3.8 多通道输入仅限 pcm / 16000 Hz / s16le / interleaved，声道数 1/2/4 |
| `turn_detection.type` | `server_vad`（默认）、`semantic_vad`（语义断句，过滤背景音）、`semantic_vad_ec`（客服场景，仅 Qwen3.8）；设为 `null` 进入 Manual 模式 |
| `turn_detection.threshold` | VAD 灵敏度，[-1.0, 1.0]，默认 0.5 |
| `turn_detection.silence_duration_ms` | 静音判停时长，[200, 6000] ms，默认 800 |
| `turn_detection.idle_timeout_ms` | 静默超时主动引导，[5000, 30000] ms，仅 Qwen3.5 系列 + `server_vad` |
| `input_audio_transcription` | 转录模型固定 `qwen3-asr-flash-realtime`，设 `null` 关闭 |
| `video.input.representation_compact` | Qwen3.8 视频表征聚合：`none`（默认）/ `normal`（Token 降为 1/4）；首段音频前设置 |
| `tools` | Function Calling（`type=function`）与 MCP（`type=mcp`，仅 Qwen3.8）；与 `enable_search` 互斥 |
| `enable_search` / `search_options` | 联网搜索及来源返回开关 |

> **注意**：音频格式相关文档存在版本差异——[服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) 的 `session.created` 描述"当前仅支持 pcm、输出固定 24 kHz"，而客户端事件已支持 Qwen3.5 系列的 wav 与多档采样率；Java SDK 文档也仍写"仅支持 PCM_16000HZ / PCM_24000HZ"。新接入请以客户端事件的 `audio.input/output.format` 嵌套字段为准，历史平铺字段 `input_audio_format` / `output_audio_format` 仅作兼容保留。

> **注意**：Python SDK 文档中 `output_audio_config` 未指定采样率时默认 16000 Hz，与协议层输出默认 24000 Hz 不一致，配置输出音频时请显式设置所需采样率（如 24000）。

## 使用方式

### 交互模式

- **VAD 模式**（默认）：持续发送 `input_audio_buffer.append`，服务端检测语音起止（`speech_started` / `speech_stopped`），自动提交缓冲区并生成响应。适合始终推流的场景。
- **Manual 模式**：`turn_detection` 设为 `null`，客户端显式发送 `input_audio_buffer.commit` + `response.create` 触发响应。适合按下即说、本地文件输入。

两种模式均支持 Function Calling：服务端下发 `response.function_call_arguments.delta/done` → 客户端执行工具 → `conversation.item.create` 回传结果 → `response.create` 续答。

### MCP 流程要点（Qwen3.8）

- `session.updated` 仅表示配置被接受，工具异步发现，以 `mcp_list_tools.completed` 为准；发现完成前的 Response 不能使用 MCP 工具。
- 每次更新 MCP 配置必须同时提供 `server_label` 和 `server_url`，且仅在无活动 Response 时更新。
- 审批拒绝/超时直接触发 `response.mcp_call.failed`；需要基于 MCP 结果续答时，在父 `response.done` 后发送一次不带 MCP 结果的 `response.create`。
- MCP 调用不额外收费，模型推理按模型价格计费。

### SDK

WebSocket 提供官方 SDK（目录见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md)）：

- **Python**：DashScope SDK ≥ 2.0.1，`client.audio.realtime.connect` 建连，接收线程迭代 `events()` 按 `event["type"]` 分发（不再用回调）。参见 [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)。
- **Java**：SDK ≥ v2.22.15，`OmniRealtimeParam` 配置连接、`OmniRealtimeConfig` 配置会话；`instructions`、`smooth_output` 需经 `parameters` Map 传入。参见 [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md)。
- **C#**：.NET 10，本地 NuGet 源安装 Bailian.DashScope；最后一轮 `ResponseCompleted` 后调用 `FinishAsync` 收尾，图片帧用 `SendRawEventAsync` 发送。参见 [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md)。

GitHub 提供音频对话、音视频对话（VAD）和本地文件调用（Manual）三类示例代码。VAD 场景建议使用耳机播放，避免回声误触发打断。

## 限制和注意事项

- **输入长度**：Qwen3.8 全部输入 Token 上限 196608；2/4 声道空间音频与 `representation_compact=none` 的视频输入会成倍消耗 Token。
- **顺序约束**：WebSocket 发送图片/视频帧前须先发送至少一次音频事件；音频格式和视频聚合参数须在首段音频前配置，之后不可修改。
- **连接 ≠ 就绪**：三种协议均以收到 `session.updated` 为会话就绪标志，WebRTC/AOQ 应在确认后再挂载/开启上行媒体轨道。
- **互斥关系**：`tools`（含 Function Calling 与 MCP）与 `enable_search` 不可同时开启。
- **协议差异**：WebRTC 仅支持 VAD 自动轮次，不支持 Manual 模式；浏览器采集媒体需 HTTPS 安全上下文并处理自动播放限制。
- **型号专属参数**：`smooth_output` 仅历史型号生效；`idle_timeout_ms` 仅 Qwen3.5 系列 + `server_vad`；`semantic_vad_ec`、MCP、多通道输入、视频聚合仅 Qwen3.8。不同版本的字段层级不要混用。
- **错误处理**：所有校验失败通过 `error` 事件返回（含 `code`、`message`、`param`），不要把连接建立视为业务请求完成；接收完所需结果后主动关闭连接释放资源。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)


