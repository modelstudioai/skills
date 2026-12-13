# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API：模型接收文本、流式音频与视觉输入，返回文本和音频。本页汇总该目录下的模型支持范围、接入协议（WebSocket / WebRTC / AOQ）、会话关键参数与事件流程，以及各文档之间需要注意的差异，便于开发者快速定位应查阅的原始参考页。

## 支持的模型与能力

| 模型 | WebSocket | WebRTC | AOQ | 备注 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash-realtime` | ✅ | ✅ | ✅ | 必须使用业务空间专属域名；支持多通道音频、视频表征聚合、MCP |
| `qwen3.5-omni-plus-realtime` | ✅ | ✅ | ✅ | 支持 `idle_timeout_ms` 静默引导 |
| `qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ | 同上 |
| `qwen3-omni-flash-realtime-2025-09-15` | ✅（历史） | — | — | 历史型号，参数以 Python SDK 文档为准；默认音色 `Cherry`，支持 `smooth_output` |

能力概览：

- 输出模态：`["text"]` 或 `["text","audio"]`（默认）。
- 轮次划分：`server_vad`（默认）、`semantic_vad`、`semantic_vad_ec`（仅 Qwen3.8 系列），或关闭 VAD 走 Manual 模式。
- 工具：Function Calling（客户端执行）与 MCP（服务端执行，仅 Qwen3.8-Omni-Flash-Realtime）。
- 联网搜索：`enable_search` + `search_options`（Qwen3.8 与 Qwen3.5 系列）。
- 输入音频转录：固定使用 `qwen3-asr-flash-realtime`，不可更换模型。

模型与协议的对应关系见 [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。三种协议均可用于 Token Plan，可用模型与地域以 Token Plan 个人版/团队版说明为准。

## 接入方式

### WebSocket

- 端点：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model>`；新加坡为 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。
- 鉴权：握手请求头 `Authorization: Bearer <API_KEY>`；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`。
- 旧型号可继续使用 `wss://dashscope.aliyuncs.com` / `wss://dashscope-intl.aliyuncs.com`；`qwen3.8-omni-flash-realtime` 必须使用业务空间专属域名。
- 时序：连接 → `session.created` → `session.update` → `session.updated` → 发送输入。连接建立不代表业务请求完成。

详见 [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### WebRTC

- 媒体走音视频轨道，模型事件与文本走 DataChannel（示例中通道名 `oai-events`）。
- 鉴权在 SDP 交换阶段完成：AppServer 以 `Content-Type: application/sdp` POST Offer SDP 到 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model>`，原样返回 Answer SDP。无需申请 AOQ Token。
- 仅支持 VAD 自动划分轮次；百炼不提供专用 WebRTC SDK，Web 端用浏览器原生 API。
- 浏览器需安全上下文、麦克风/摄像头权限，并处理自动播放限制。示例中的 `/api/realtime/sdp` 是业务自建接口，不是百炼 URL。

流程与完整浏览器示例见 [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

- 媒体由 Client SDK 采集/编解码/播放，模型事件走独立 Data 轨。
- AppServer 以 `Content-Type: application/json`、`x-dashscope-rtc-transport: moq` POST 同一 `/api/v1/webrtc/realtime` 路径获取凭证；请求体可选 `clientIp`（用于分配最佳 Relay 接入点）。
- 响应关键字段：`sid`、`aoqTokenForClient`、`clientRelayEndpoints`（`endpoint`/`port`/`route_index`）、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`；设置 `tokenExpiresInSecs` 时返回 `sidExpiresInSecs`。
- Client SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。Token Plan 场景下域名中的 `WorkspaceId` 固定为 `token-plan`。

详见 [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

## 关键会话参数（session.update）

`session.update` 为增量更新，未传字段保持不变；`instructions` 例外——新值完整替换旧值。Qwen3.8-Omni-Flash-Realtime 更新会话时必须提供 `session`。

| 字段 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["text","audio"]`（默认） |
| `voice` / `audio.output.voice` | 输出音色，Qwen3.8/Qwen3.5 默认 `Tina`，历史型号默认 `Cherry`。新接入建议用 `audio.output.voice`，两者同时设置时以其为准 |
| `audio.input.format` | `type`：`pcm`（默认）/`wav`；`sample_rate`：8000/16000（默认）/24000/48000。音频输入开始后不可修改 |
| `audio.output.format` | `type`：`pcm`（默认）/`wav`；`sample_rate`：8000/16000/24000（默认）/48000 |
| 多通道输入（Qwen3.8） | `sample_format=s16le`、`channels`∈{1,2,4}、`packing=interleaved`、`channel_layout`（1→`mono`，2→`raw_mic_array`，4→`foa_ambix`）；必须 PCM + 16000 Hz；2/4 声道输入 Token 为普通音频 2 倍 |
| `video.input.representation_compact` | `none`（默认，细粒度）/`normal`（Token 为 `none` 的 1/4）；首段音频前设置 |
| `input_audio_transcription` | `{"model":"qwen3-asr-flash-realtime"}` 启用，设为 `null` 关闭 |
| `turn_detection` | `type`、`threshold`（[-1.0,1.0]，默认 0.5）、`silence_duration_ms`（[200,6000]，默认 800）、`idle_timeout_ms`（[5000,30000]，仅 Qwen3.5 + `server_vad`）；设为 `null` 进入 Manual 模式 |
| `enable_search` / `search_options.enable_source` | 联网搜索及来源列表；与 `tools` 互斥 |
| `tools` | `type=function`（Function Calling）与 `type=mcp`（Qwen3.8）可共存 |
| `input_audio_format` / `output_audio_format` | 历史兼容字段，新接入改用 `audio.*.format` |
| `smooth_output` | 仅 `qwen3-omni-flash-realtime-2025-09-15` 生效 |

字段完整定义见 [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)，回显结构与错误码见 [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)。

> **注意**：服务端事件页在 `session.created` 中仍写“输入/输出仅支持 `pcm`，输出固定 24 kHz，不支持自定义输出采样率”，而客户端事件页已支持 `wav` 与 8000/16000/24000/48000 Hz。以客户端事件页的 `audio.input.format` / `audio.output.format` 为准，`session.created` 的描述属历史遗留。

> **注意**：Python SDK 文档称 `output_audio_config` 未指定采样率时默认 16000 Hz，与客户端事件页“输出默认 24000 Hz”不一致。使用 SDK 配置输出音频时请显式指定采样率（如 24000）。

> **注意**：`smooth_output` 默认值在客户端事件页为 `true`（口语化），Java SDK 页为 `null`（模型自动选择）；Java SDK 的 `inputAudioFormat`/`outputAudioFormat` 也仍限定 `PCM_16000HZ_MONO_16BIT` / `PCM_24000HZ_MONO_16BIT`。SDK 文档滞后于事件参考，且 SDK 的 `turn_detection_type` 未列出 `semantic_vad_ec`，需要该模式时按事件参考直接构造事件。

## 交互流程

### VAD 模式（默认）

`turn_detection.type = "server_vad"`，客户端持续 `input_audio_buffer.append`；服务端依次下发 `input_audio_buffer.speech_started` → `speech_stopped` → `committed` → `conversation.item.created`，并自动生成响应。适合始终推流的场景，建议用耳机避免回声打断。

### Manual 模式

`turn_detection = null`。客户端 `append` → `input_audio_buffer.commit` → `response.create` 显式触发响应，适合“按下即说”和本地文件输入。

### Function Calling（客户端执行）

`response.function_call_arguments.delta` → `.done` → 客户端执行工具 → `conversation.item.create` 回传结果 → `response.create` 续答。

### MCP（服务端执行，Qwen3.8）

- 工具发现异步：`session.updated` 仅表示配置被接受；`mcp_list_tools.in_progress` 可能早于 `session.updated`；成功时先 `conversation.item.created`（含工具列表）再 `mcp_list_tools.completed`，失败时先带 error 的 item 再 `mcp_list_tools.failed`。
- 调用顺序：`response.output_item.added(mcp_call)` → `mcp_call_arguments.delta/done` →（可选审批 `mcp_approval_request` / `mcp_approval_response`）→ `mcp_call.in_progress` → `completed`/`failed` → `output_item.done` → 父 `response.done`。
- 审批拒绝或超时直接 `response.mcp_call.failed`，不经过 `in_progress`。
- 需要基于 MCP 结果续答时，在父 `response.done` 后发送一次**不附带 MCP 结果**的 `response.create`。
- 每次新增/更新 MCP 配置必须同时提供 `server_label` 与 `server_url`，且仅在无活动 Response 时更新；MCP 地址与凭证不会在 `session.updated` 中回显。

## SDK

| 语言 | 最低版本 / 安装 | 入口 |
| --- | --- | --- |
| Python | DashScope SDK ≥ 2.0.1 | `client.audio.realtime.connect`，会话配置走 `update_session`；事件在接收线程迭代 `events()` 按 `event["type"]` 分发（不再用回调） |
| Java | DashScope SDK ≥ v2.22.15 | `OmniRealtimeParam` 构造 `OmniRealtimeConversation`；`OmniRealtimeConfig` 传入 `updateSession`，`instructions`/`smooth_output` 需通过 `parameters` 设置 |
| C# | Bailian.DashScope 1.1.0（本地 NuGet 源），.NET 10 | 最后一轮 `ResponseCompleted` 后调用 `FinishAsync`（Omni 使用 `CloseOnly`）；图片帧用 `SendRawEventAsync` |

索引见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md)，各语言参数表见 [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)、[Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) 与 [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md)。示例代码位于 GitHub `alibabacloud-bailian-speech-demo/samples/conversation/omni`（音频对话 / 音视频对话 / 本地调用三类）。

## 限制与注意事项

- **密钥安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端；前端场景使用临时 API Key 或由 AppServer 转发鉴权。
- **图像输入顺序**：WebSocket 发送图片或视频帧前，必须先发送至少一次音频输入事件。
- **格式锁定时机**：`audio.input.format`、`video.input.representation_compact` 需在首段音频前配置，音频输入开始后不可修改；输出格式建议在会话建立初期配置。
- **上下文上限**：Qwen3.8-Omni-Flash-Realtime 全部输入 Token 上限 196608，输入长度计算规则与 Qwen3.5-Omni-Realtime 一致。
- **互斥关系**：`tools`（Function Calling / MCP）与 `enable_search` 不可同时开启。
- **字段不可混用**：不同型号使用各自事件参考中的字段层级；多通道字段一旦提供必须符合约束，不得用 `null` 代替省略。
- **协议差异**：WebRTC 仅支持 VAD 自动轮次；AOQ / WebRTC 的模型事件走各自数据通道，事件定义以 WebSocket 接入为基础。
- **计费**：MCP 工具调用不额外收费，模型推理按模型价格计费；2/4 声道音频与视频表征聚合方式影响 Token 数。
- **就绪判定**：连接建立 ≠ 模型初始化完成。WebRTC/AOQ 应在收到 `session.updated` 后再开启上行媒体；错误统一通过 `error` 事件处理，接收完所需结果后主动关闭连接。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)


