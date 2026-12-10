# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，支持文本、流式音频和视觉输入，返回文本与音频。本页汇总该系列模型的接入协议、关键参数、SDK 用法及限制事项，帮助开发者快速完成集成。完整目录结构见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md)。

## 支持的模型

| 模型 | WebSocket | WebRTC | AOQ | 备注 |
|------|-----------|--------|-----|------|
| `qwen3.8-omni-flash-realtime` | ✅ | ✅ | ✅ | 必须使用业务空间专属域名；支持 MCP、多通道音频、视频聚合 |
| `qwen3.5-omni-plus-realtime` | ✅ | ✅ | ✅ | 支持自定义采样率（8k/16k/24k/48k）、idle_timeout_ms |
| `qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ | 同上 |
| `qwen3-omni-flash-realtime-2025-09-15` | ✅ | — | — | 历史型号，默认音色 Cherry，支持 smooth_output |

三种协议均可用于 Token Plan，可用模型和地域以 Token Plan 说明为准。详见 [概述](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

## 接入协议选型

### WebSocket

浏览器原生支持，适合服务端或需要精细控制事件的场景。连接地址格式：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>
```

握手时设置 `Authorization: Bearer <API_KEY>`。发送图片/视频帧前需先发送至少一次音频输入事件。详细流程见 [WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### WebRTC

通过音频轨道收发语音、视频轨道发送画面，模型事件走 DataChannel。仅支持 VAD 自动划分轮次。鉴权在 SDP 交换时完成，由业务 AppServer 转发 Offer/Answer SDP，无需先获取 AOQ Token。百炼不提供专用 WebRTC SDK，Web 端使用浏览器原生 API。详见 [WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

音视频媒体与模型事件分轨传输，SDK 负责采集、编解码、传输和播放。Client SDK 支持 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。建连凭证通过 HTTP POST 获取（请求头含 `x-dashscope-rtc-transport: moq`），响应包含 `aoqTokenForClient`、Relay 接入点等。详见 [AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

## 关键参数

以下参数通过 `session.update` 事件配置，字段定义见 [客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)。

### 会话核心配置

| 参数 | 说明 |
|------|------|
| `modalities` | `["text"]` 仅文本；`["text","audio"]`（默认）同时输出文本和音频 |
| `voice` / `audio.output.voice` | 输出音色，新模型默认 `Tina`，历史型号默认 `Cherry`。新接入建议用 `audio.output.voice` |
| `instructions` | 系统消息，更新时完整替换，不自动追加 |
| `turn_detection.type` | `server_vad`（默认）、`semantic_vad`、`semantic_vad_ec`（仅 Qwen3.8）；设为 `null` 启用 Manual 模式 |
| `turn_detection.threshold` | VAD 灵敏度，[-1.0, 1.0]，默认 0.5 |
| `turn_detection.silence_duration_ms` | 静音触发时长，[200, 6000] ms，默认 800 |
| `turn_detection.idle_timeout_ms` | 静默超时主动引导，[5000, 30000] ms，仅 Qwen3.5 + server_vad |
| `enable_search` | 联网搜索，与 `tools` 互斥 |
| `tools` | Function Calling（type=function）和 MCP（type=mcp，仅 Qwen3.8）可共存 |

### 音频格式

| 参数路径 | 适用模型 | 可选值 |
|----------|----------|--------|
| `audio.input.format.type` | Qwen3.5 系列 | `pcm`（默认）、`wav` |
| `audio.input.format.sample_rate` | Qwen3.5 系列 | 8000/16000(默认)/24000/48000 Hz |
| `audio.output.format.type` | Qwen3.5 系列 | `pcm`（默认）、`wav` |
| `audio.output.format.sample_rate` | Qwen3.5 系列 | 8000/16000/24000(默认)/48000 Hz |
| Qwen3.8 多通道输入 | Qwen3.8 | 仅 PCM、16000 Hz、s16le、interleaved；channels 支持 1/2/4 |

> **注意**：Python SDK 文档中 `output_audio_config` 未指定采样率时默认 16000 Hz，而客户端事件参考中 `audio.output.format.sample_rate` 默认值为 24000 Hz。建议显式设置所需采样率以避免歧义。

### 视频配置（仅 Qwen3.8）

`video.input.representation_compact`：`none`（默认，完整表征）或 `normal`（聚合，Token 数为 none 的 1/4）。需在首段音频发送前设置。

## 交互模式

### VAD 模式（默认）

服务端自动检测语音起止，检测到语音结束后自动提交缓冲区并生成响应。适用于持续发送音频的场景。

### Manual 模式

`turn_detection` 设为 `null`，客户端显式发送 `input_audio_buffer.commit` + `response.create` 触发响应。适用于按下即说场景。

### Function Calling

两种模式下均支持。服务端发送 `response.function_call_arguments.delta/done`，客户端执行工具后通过 `conversation.item.create` 回传结果，再发 `response.create` 续答。

### MCP 工具调用（仅 Qwen3.8）

由服务端执行工具，支持审批流程。工具发现异步完成（`mcp_list_tools.completed`），发现完成前的 Response 不使用 MCP 工具。MCP 与 Function Calling 可共存，但与 `enable_search` 互斥。

## SDK

| 语言 | 最低版本 | 参考 |
|------|----------|------|
| Python | ≥ 2.0.1 | [Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) |
| Java | ≥ 2.22.15 | [Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) |
| C# | Bailian.DashScope 1.1.0 | [C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) |

Python SDK 通过 `client.audio.realtime.connect` 建连，事件通过迭代 `events()` 分发；Java SDK 通过 `OmniRealtimeParam` 构造 + `OmniRealtimeConversation` 回调；C# SDK 使用 `SendRawEventAsync` 发送自定义事件，最后一轮 `ResponseCompleted` 后调用 `FinishAsync`。

示例代码统一托管于 [GitHub](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/omni)，提供音频对话、音视频对话、本地文件调用三种模式。

## 限制与注意事项

- **域名要求**：`qwen3.8-omni-flash-realtime` 必须使用业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，旧型号可继续使用 `dashscope.aliyuncs.com`。
- **API Key 安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端。前端场景使用临时 API Key 或由 AppServer 代理鉴权。
- **输入 Token 上限**：Qwen3.8 全部输入 Token 总数上限 196608。
- **图像发送顺序**：WebSocket 下发送图片/视频帧前，必须先发送至少一次音频输入事件。
- **音频格式锁定**：`audio.input.format` 和 `video.input.representation_compact` 需在首段音频发送前配置，开始后不可修改。
- **tools 与 enable_search 互斥**：不可同时开启。
- **MCP 约束**：每次更新必须同时提供 `server_label` 和 `server_url`；仅在没有活动 Response 时更新。
- **WebRTC 轮次**：仅支持 VAD 自动划分，不支持 Manual 模式。
- **smooth_output**：仅历史型号 `qwen3-omni-flash-realtime-2025-09-15` 生效，新模型忽略此字段。
- **回声问题**：VAD 模式下推荐使用耳机播放音频，避免扬声器回声触发误打断。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)


