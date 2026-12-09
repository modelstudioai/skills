# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，模型接收文本、流式音频和视觉输入（图片/视频帧），返回文本与音频。当前主力型号 `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime` 均支持 WebSocket、WebRTC、AOQ 三种接入协议，事件协议统一以 WebSocket 定义为基准。本页汇总模型能力、关键参数、接入方式与限制，详细字段见各原始文档。

## 支持的模型与功能

| 模型 | 说明 |
| --- | --- |
| `qwen3.8-omni-flash-realtime` | 最新型号；支持 MCP 工具调用、多通道空间音频输入、视频表征聚合、`semantic_vad_ec`；**必须使用业务空间专属域名** |
| `qwen3.5-omni-plus-realtime` / `qwen3.5-omni-flash-realtime` | 支持自定义输入/输出音频格式与采样率、`semantic_vad`、静默超时主动引导（`idle_timeout_ms`） |
| `qwen3-omni-flash-realtime-2025-09-15` | 历史型号；默认音色 `Cherry`，独有 `smooth_output` 参数；可继续使用旧域名 |

核心功能：

- **实时语音/音视频对话**：VAD 自动轮次或 Manual 手动提交两种模式，支持语音打断。
- **Function Calling**：客户端执行工具并回传结果。
- **MCP 工具调用**（仅 Qwen3.8）：服务端执行工具，支持审批流程，可与 Function Calling 在同一会话共存。
- **联网搜索**：`enable_search`，Qwen3.8 与 Qwen3.5 系列支持。
- **输入音频转录**：固定使用 `qwen3-asr-flash-realtime`，不可更换模型。
- **音色复刻**：通过音色复刻 API 创建自定义音色。

模型总览与协议选型见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

## 接入方式

### WebSocket

- 端点：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>`（新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`）。
- 鉴权：握手请求头 `Authorization: Bearer <API_KEY>`；可选 `X-DashScope-WorkSpace`、`X-DashScope-DataInspection`。
- 流程：连接 → 收到 `session.created` → 发送 `session.update` → 收到 `session.updated` 后再发送输入。
- 发送图片/视频帧前，必须先发送至少一次音频输入事件。
- 官方 SDK：Python（≥2.0.1）、Java（≥v2.22.15）、C#（本地 NuGet 包 Bailian.DashScope 1.1.0，.NET 10）。

完整时序（VAD / Manual / Function Calling / MCP）见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### WebRTC

- 音频轨道收发语音、视频轨道发送画面，模型事件走 DataChannel（`oai-events`）。
- 鉴权在 SDP 交换时完成：业务 AppServer 携带 API Key 向 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=...` 转发 Offer SDP（`Content-Type: application/sdp`），将 Answer SDP 原样返回浏览器。无需 AOQ Token。
- **仅支持 VAD 自动划分轮次**，不支持 Manual 模式。
- 百炼不提供专用 WebRTC SDK，Web 端用浏览器原生 API。连接建立后仍需完成 `session.update`/`session.updated` 再挂载上行媒体轨道。

详见 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

- Client SDK 负责媒体采集、编解码、传输和播放；模型事件走独立 Data 轨。
- SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。
- 鉴权：AppServer 向同一 `/api/v1/webrtc/realtime` 端点发 JSON 请求，附请求头 `x-dashscope-rtc-transport: moq`；响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`，传给 SDK 建连。可选 `clientIp` 用于分配最佳 Relay 接入点。
- Token Plan 场景下接入域名中的 `WorkspaceId` 固定为 `token-plan`。

详见 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

## 关键参数（session.update）

完整字段定义见 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)，服务端回显与结果事件见 [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)。

| 参数 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["text","audio"]`（默认）。不支持仅 `["audio"]` |
| `voice` / `audio.output.voice` | 输出音色，新模型默认 `Tina`；两者同时设置时以 `audio.output.voice` 为准 |
| `instructions` | 系统消息；更新时**整体替换**，不追加 |
| `audio.input.format` | `type`：`pcm`（默认）/`wav`；`sample_rate`：8000/16000（默认）/24000/48000 Hz（Qwen3.5 系列）。Qwen3.8 多通道输入只能 PCM + 16000 Hz + `s16le` + `interleaved`，声道数 1/2/4 |
| `audio.output.format` | `pcm`（默认）/`wav`；采样率 8000/16000/24000（默认）/48000 Hz（Qwen3.5 系列） |
| `turn_detection.type` | `server_vad`（默认）/ `semantic_vad`（Qwen3.8、Qwen3.5）/ `semantic_vad_ec`（仅 Qwen3.8，客服场景更易打断）；设为 `null` 进入 Manual 模式 |
| `turn_detection.threshold` | [-1.0, 1.0]，默认 0.5，越低越灵敏 |
| `turn_detection.silence_duration_ms` | [200, 6000]，默认 800 |
| `turn_detection.idle_timeout_ms` | [5000, 30000]，仅 Qwen3.5 系列 + `server_vad`；静默超时后模型主动引导对话 |
| `input_audio_transcription` | `{"model":"qwen3-asr-flash-realtime"}` 启用转录，设 `null` 关闭 |
| `video.input.representation_compact` | 仅 Qwen3.8；`none`（默认）/`normal`（Token 降为 1/4）；首段音频前设置，之后不可改 |
| `tools` | Function Calling（`type=function`）与 MCP（`type=mcp`，仅 Qwen3.8）；与 `enable_search` 互斥 |
| `enable_search` / `search_options` | 联网搜索及来源返回开关 |
| `smooth_output` | 仅历史型号 `qwen3-omni-flash-realtime-2025-09-15` 生效 |

最小会话配置示例（Qwen3.8）：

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

> **注意**：[Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) 中仍写明输入仅支持 `PCM_16000HZ_MONO_16BIT`、输出仅支持 `PCM_24000HZ_MONO_16BIT` 且"不支持自定义输出采样率"，与服务端事件文档中"当前不支持自定义输出采样率"的表述一致，但客户端事件文档已允许 Qwen3.5 系列通过 `audio.*.format` 自定义格式与采样率。新接入请以客户端事件的嵌套字段为准，Java SDK 枚举描述可能滞后。

> **注意**：Python SDK 文档中 `output_audio_config` 未指定采样率时默认 16000 Hz，而客户端事件文档中输出默认采样率为 24000 Hz。使用 SDK 配置输出音频时请显式设置所需采样率（如 24000），避免歧义。

## 交互模式与工具调用

- **VAD 模式**（默认）：持续发送 `input_audio_buffer.append`，服务端检测语音起止（`speech_started`/`speech_stopped`），自动提交缓冲区并生成响应。
- **Manual 模式**：`turn_detection` 设为 `null`，客户端显式发送 `input_audio_buffer.commit` + `response.create` 触发响应，适用于按下即说场景。
- **Function Calling**：服务端下发 `response.function_call_arguments.delta/done` → 客户端执行工具 → `conversation.item.create` 回传结果 → `response.create` 续答。
- **MCP**（仅 Qwen3.8）：`session.updated` 仅表示配置被接受，工具异步发现（`mcp_list_tools.completed/failed`）完成后才可用；由服务端执行工具，可插入审批环节；父 `response.done` 后如需基于结果续答，客户端再发一次不带 MCP 结果的 `response.create`。MCP 不额外收费，推理按模型价格计费。

SDK 用法参见 [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)（事件通过迭代 `events()` 分发，不再走回调）。

## 限制和注意事项

- **API Key 安全**：长期 API Key 只保存在服务端，禁止放入浏览器或移动端；前端场景使用临时 API Key 或经 AppServer 转发鉴权。
- **域名要求**：`qwen3.8-omni-flash-realtime` 必须使用业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`；旧型号可继续用 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`，建议迁移。
- **Token 上限**：Qwen3.8 全部输入 Token 总数上限 196608；2/4 声道空间音频输入 Token 为普通音频的 2 倍。
- **配置时机**：输入音频格式、`representation_compact` 须在首段音频发送前配置，之后不可修改；MCP 配置仅在没有活动 Response 时更新，且每次必须同时提供 `server_label` 和 `server_url`。
- **互斥约束**：`tools`（Function Calling/MCP）与 `enable_search` 不可同时开启。
- **图像输入顺序**：WebSocket 发送图片/视频帧前须先发送至少一次音频输入事件。
- **连接 ≠ 就绪**：三种协议均以 `session.updated` 确认作为可发送输入的标志，不要把连接建立当作业务请求完成。
- **WebRTC 限制**：仅 VAD 模式；浏览器需安全上下文、媒体权限，并处理自动播放限制。
- **回声打断**：VAD 模式下建议使用耳机播放，避免扬声器回声触发误打断。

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


