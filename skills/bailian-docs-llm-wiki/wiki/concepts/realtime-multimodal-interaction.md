# 实时多模态交互（WebSocket/WebRTC/AOQ）

实时多模态交互是百炼平台通过流式协议实现音频、视频、文本混合输入输出的低延迟对话能力，支持 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入方式。开发者可根据终端类型和场景需求选择协议，构建语音助手、视频通话、实时翻译等应用。

## 核心概念

**会话生命周期**：所有协议均遵循「建连 → session.update 配置 → 收发媒体/事件 → 关闭」的统一流程。连接建立仅表示传输通道就绪，必须完成会话配置并收到确认后才能开始上行媒体。

**协议选型原则**：
- **WebSocket**：服务端集成首选，浏览器原生支持，适合需要精细控制事件的场景
- **WebRTC**：浏览器与移动端低延迟音视频，仅适用于交互类能力（全模态、语音对话、Live、翻译），纯 ASR/TTS 不支持
- **AOQ**：跨端统一接入方案，SDK 负责采集、编解码、传输和播放，覆盖 Android/iOS/HarmonyOS/Windows/macOS/Electron/Linux

## 在百炼平台的应用场景

### 1. 实时全模态对话（Qwen-Omni-Realtime）

支持文本、流式音频和视觉输入的混合交互，返回文本与音频。典型模型：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`。

**关键能力**：
- 语义 VAD（`semantic_vad`）自动划分对话轮次
- Function Calling 与 MCP 工具调用
- 声音复刻与多音色切换
- 联网搜索（`enable_search`）

### 2. 实时语音对话（Qwen-Audio-Realtime）

端到端双工语音交互，支持语音打断和说话人增强。模型包括 `qwen-audio-3.1-realtime-plus`（重质量）、`qwen-audio-3.1-realtime-flash`（重速度）。

**注意**：3.1-flash 版本明确不支持语音打断，若业务依赖用户随时插话，需选用 plus 版本或 3.0 系列。

### 3. 带后台任务的双工对话（Qwen-Audio-Live）

前台语音模型处理实时对话，后台委派复杂任务给大语言模型（如 `qwen4-max`）。支持 Client 模式（应用自行执行）和 Responses 模式（百炼代为调用）。

**特殊要求**：即使只收发语音，WebRTC Offer SDP 也必须包含 `m=video` 和 `m=application` 两个媒体段。

### 4. 实时音视频翻译（Qwen-LiveTranslate-Realtime）

60 种源语言实时同传，时延低至 2.3 秒。`qwen3.8-livetranslate-flash-realtime` 支持音频+图片输入并可区分多发言人，`qwen3.5` 版本支持锁定源语种。

### 5. 多模态交互开发套件（MultiModalDialog SDK）

面向 Agent 应用的端到端 SDK，覆盖服务端（Java/Python/Go）、移动端、嵌入式（Linux C++/RTOS C）。支持 push2talk/tap2talk/duplex 三种交互模式，内置 ASR/TTS 模型选择。

## 接入协议详解

### WebSocket

**连接地址**（必须使用业务空间专属域名）：
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>
```

**鉴权**：握手时设置 `Authorization: Bearer <API_KEY>`，API Key 无效返回 HTTP 401/403。

**音频格式**：
- 输入：PCM 16kHz/16bit/mono（默认），部分模型支持 Opus 编码
- 输出：PCM 24kHz/16bit/mono（默认），可配置采样率 8k/16k/24k/48k

**SDK 覆盖**：Python、Java、C#、Node.js、Android、iOS、HarmonyOS、Flutter（按模型族不同有所差异）。

### WebRTC

**SDP 交换流程**：
1. 业务 AppServer 以 `Content-Type: application/sdp` POST Offer SDP 到：
   ```
   https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<模型名>
   Authorization: Bearer <API_KEY>
   ```
2. 将 Answer SDP 原样返回浏览器
3. 发送 `session.update` 并收到 `session.updated` 后再挂载上行媒体轨道

**特点**：
- 音频通过媒体轨道传输，模型事件走 DataChannel
- 仅支持 VAD 自动划分轮次（不支持 Manual 模式）
- 百炼不提供专用 WebRTC SDK，Web 端使用浏览器原生 API

### AOQ（AI over QUIC）

**凭证获取**：AppServer 向与 WebRTC 相同的 URL 发起 JSON 请求，额外携带请求头 `x-dashscope-rtc-transport: moq`，可选传 `clientIp` 帮助分配最佳 Relay 节点。

**响应字段**：
- `aoqTokenForClient`：客户端建连凭证
- `sid`：会话 ID
- `clientRelayEndpoints`：Relay 接入点列表
- `clientRelayCertFingerprint`：证书指纹

**有效期**：临时凭证须在收到后 **5 分钟内**使用，每次新会话需重新获取。

**SDK 职责**：负责音频采集、编解码、传输和播放，应用通过 Data 轨收发模型事件。

## 关键参数配置

### 会话核心参数（session.update）

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `modalities` | 输出模态 | `["text"]` 仅文本；`["text","audio"]` 文本+语音（默认） |
| `voice` / `audio.output.voice` | 输出音色 | `Tina`（新模型默认）、`Cherry`（历史型号）、`yunshu`（Live 默认） |
| `instructions` | 系统提示词 | 更新时完整替换，不自动追加 |
| `turn_detection.type` | 轮次检测模式 | `server_vad`（默认）、`semantic_vad`、`duplex`（Live）、`null`（Manual） |
| `turn_detection.threshold` | VAD 灵敏度 | [-1.0, 1.0]，默认 0.5 |
| `turn_detection.silence_duration_ms` | 静音触发时长 | [200, 6000] ms，默认 800 |
| `turn_detection.idle_timeout_ms` | 静默超时引导 | [5000, 30000] ms，仅 Qwen3.5 + server_vad |
| `enable_search` | 联网搜索 | `true`/`false`，与 `tools` 互斥 |
| `tools` | 工具定义 | Function Calling（type=function）和 MCP（type=mcp，仅 Qwen3.8） |

### 音频格式参数

| 参数路径 | 适用模型 | 可选值 |
|----------|----------|--------|
| `audio.input.format.type` | Qwen3.5 系列 | `pcm`（默认）、`wav`、`opus` |
| `audio.input.format.sample_rate` | Qwen3.5 系列 | 8000/16000(默认)/24000/48000 Hz |
| `audio.output.format.sample_rate` | Qwen3.5 系列 | 8000/16000/24000(默认)/48000 Hz |

### 翻译专用参数

| 参数 | 说明 |
|------|------|
| `translation.language` | 目标语种，默认 `en` |
| `translation.corpus.phrases` | 热词配置，建议不超过 10 个 |
| `input_audio_transcription.model` | ASR 模型，3.5 可设 `null` 关闭，3.8 不可关闭 |

## 鉴权与安全

**永久 API Key**：从百炼控制台对应业务空间获取，配置到环境变量，禁止硬编码在客户端。

**临时 API Key**：浏览器/移动端场景应由服务端生成临时 Key 下发：
```bash
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800
Authorization: Bearer $DASHSCOPE_API_KEY
```
- 有效期范围 [1, 1800] 秒，默认 60 秒
- 返回以 `st-` 为前缀的临时 Key
- 继承生成它的全部权限，到期自动

## 关联主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)
- [realtime api directory audio realtime api directory](../api/realtime-api-directory-audio-realtime-api-directory.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)
- [realtime api directory livetranslate realtime api directory](../api/realtime-api-directory-livetranslate-realtime-api-directory.md)
- [get started with models model list speech to speech](../guides/get-started-with-models-model-list-speech-to-speech.md)
- [model experience omni modal](../guides/model-experience-omni-modal.md)
- [agent development multimodal sdk](../guides/agent-development-multimodal-sdk.md)
- [agent development multimodal api references](../guides/agent-development-multimodal-api-references.md)
- [world model api reference client sdk](../api/world-model-api-reference-client-sdk.md)
- [more about models](../api/more-about-models.md)


