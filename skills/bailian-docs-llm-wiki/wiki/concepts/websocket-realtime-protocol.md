# WebSocket 实时通信协议

WebSocket 是百炼平台实时音视频能力的基础接入协议，通过单条长连接实现客户端与服务端之间的双向流式事件与音频传输。平台的 Omni、ASR、TTS、语音对话、实时翻译及多模态开发套件均支持 WebSocket 接入，且 WebRTC / AOQ 的事件模型也以 WebSocket 定义为基准。

## 在百炼平台中的定位

百炼 Realtime API 提供三种接入协议：WebSocket、WebRTC、AOQ（AI over QUIC）。其中 WebSocket 覆盖面最广——**所有实时模型均支持 WebSocket**，而 ASR 与 TTS 不支持 WebRTC。因此纯识别/合成场景若不走 AOQ，只能使用 WebSocket；浏览器原生支持 WebSocket，也使其成为服务端与桌面端的默认选择。

需要注意：同一模型的三种协议接入文档相互独立，事件名与媒体封装不通用，切换协议通常需要改写会话建立与音频收发逻辑。

## 两类接口路径与事件协议

百炼的 WebSocket 接口分为两条路径，对应两套不同的事件协议，不可混用：

| 路径 | 事件协议 | 使用的模型/服务 |
| --- | --- | --- |
| `/api-ws/v1/inference` | `run-task` / `continue-task` / `finish-task`（duplex 双向流式） | Qwen-Audio-ASR-Streaming、Qwen-Audio-TTS、CosyVoice、Sambert、multimodal-dialog 开发套件 |
| `/api-ws/v1/realtime?model=<模型名>` | `session.update` / `session.updated` 会话协议 | Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime、Qwen-TTS-Realtime |

### Inference 路径典型流程（以 ASR-Streaming 为例）

1. 发送 `run-task` → 收到 `task-started`
2. 收到 `task-started` 后才能开始发送音频（二进制帧）
3. 持续收到 `result-generated`（中间结果与最终句子）
4. 发送 `finish-task` → 接收剩余结果 → 收到 `task-finished`
5. 异常时收到 `task-failed`

关键规则：`sentence_end=true` 仅表示当前句子结束；`heartbeat=true` 为心跳包可跳过；任务结束以 `task-finished` 为准。TTS 侧同协议下，Sambert 例外——文本必须在 `run-task` 中一次性提交，不支持 `continue-task` / `finish-task`。

### Realtime 路径典型流程

连接建立 → 收到 `session.created` → 发送 `session.update` 配置会话 → 收到 `session.updated` 后再发送输入。Omni 场景下，发送图片/视频帧前必须先发送至少一次音频输入事件。

### multimodal-dialog 开发套件的时序差异

开发套件走 Inference 路径但时序更严格：发送 Start 指令收到 `Started` 后，**必须等待 `DialogStateChanged` 且 `state` 为 `Listening`** 才能上传音频；结束时发送 Stop，收到 `Stopped` 后断开。交互模式分 `push2talk`（客户端控制起止）、`tap2talk`（服务端 VAD 判停）、`duplex`（持续上传、支持语音打断），后两者存在 20 秒无音频上传的超时报错限制。

## 接口地址与鉴权

推荐使用业务空间专属域名（旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移；部分 SDK 示例默认地址仍是旧域名，需显式配置）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference          # 北京
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference      # 新加坡
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>
```

必须使用 `wss://`。鉴权在 HTTP Upgrade 握手阶段完成：

| 请求头 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <API_KEY>`，校验失败返回 HTTP 401/403 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据检查相关（Omni） |
| `user-agent` | 否 | 客户端标识 |

安全实践：API Key 配置到环境变量，禁止硬编码；浏览器/移动端等前端场景不要把长期 Key 放入客户端，应由服务端签发短时 Token 下发，或改用 WebRTC/AOQ（Key 仅保存在 AppServer）。注意 `qwen3.8-omni-flash-realtime` 必须使用业务空间专属域名。

## 关键参数

### run-task 消息结构（Inference 路径）

```json
{
  "header": {
    "task_id": "uuid-string",
    "action": "run-task",
    "streaming": "duplex"
  },
  "payload": {
    "task_group": "audio",
    "task": "asr",
    "function": "recognition",
    "model": "<模型ID>",
    "parameters": { "format": "pcm", "sample_rate": 16000 },
    "input": {}
  }
}
```

- `task_id`：客户端生成的 UUID（建议 36 位），贯穿整个会话生命周期，关联后续所有事件。
- `parameters.format`：ASR 支持 `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr`。
- 3.1 版 ASR 额外支持 `keep_dialect`（方言保留）、`vad_model`（VAD 模型选择）及运行中 `continue-task` 更新上下文。

### 音频上传要求（multimodal-dialog）

- 上行格式：16bit、单声道、有符号、little-endian PCM（16kHz）；可选 Opus（`upstream.mode` 设为 `raw-opus`）。
- 上传节奏：建议每 100ms 一次，16kHz/16bit 下每次 3200 字节。
- 下行格式：pcm、mp3（Linux C++ SDK 额外支持 opus）。

### session.update（Realtime 路径）

会话级配置包括输出模态、音色、VAD/轮次检测类型、`enable_search`、`tools`（Function Calling）等，字段随模型系列与版本差异较大（如 LiveTranslate 3.8 用 `session.output_modalities`，3.5 用 `session.modalities`），务必按所选模型版本查阅对应客户端事件文档。

## SDK 覆盖

优先使用官方 WebSocket SDK，避免手写事件协议。覆盖情况不均：

| 模型族 | 语言/平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python（≥2.0.1）、Java（≥v2.22.15）、C#（Bailian.DashScope 1.1.0，.NET 10）；**无 Node.js 与移动端 SDK** |
| Qwen-Audio-ASR / TTS、Fun-ASR、Paraformer | Python、Java、Node.js（部分）、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-LiveTranslate-Realtime | Python、Java、C#、Ruby、Flutter |
| multimodal-dialog | 服务端 Java/Python/Go；移动端 Android/iOS/HarmonyOS（含 Lite 版）；嵌入式 Linux C++、RTOS C |

移动端或 Web 端集成 Omni 建议改用 WebRTC 或 AOQ；服务端 multimodal-dialog SDK 仅支持 WebSocket 链路。

## 注意事项

- **协议与版本不可跨用**：Inference 与 Realtime 两套事件协议独立；同系列不同版本（如 LiveTranslate 3.8 / 3.5）字段与事件名也有显著差异。
- **时序约束**：必须等到确认事件（`task-started` / `session.updated` / `Listening` 状态）后再发送媒体数据，提前发送会导致失败。
- **用量统计**：ASR 的 `usage` 为任务累计值，不要将各事件中的 `usage` 相加。
- **域名迁移**：新接入一律使用 `{WorkspaceId}.<region>.maas.aliyuncs.com` 专属域名，SDK 默认旧地址需显式覆盖。

## 关联主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)
- [realtime api directory qwen audio asr streaming api](../api/realtime-api-directory-qwen-audio-asr-streaming-api.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)
- [realtime api directory audio realtime api directory](../api/realtime-api-directory-audio-realtime-api-directory.md)
- [realtime api directory livetranslate realtime api directory](../api/realtime-api-directory-livetranslate-realtime-api-directory.md)
- [agent development multimodal api references](../guides/agent-development-multimodal-api-references.md)
- [agent development multimodal sdk](../guides/agent-development-multimodal-sdk.md)
- [get started with models model list speech synthesis](../guides/get-started-with-models-model-list-speech-synthesis.md)


