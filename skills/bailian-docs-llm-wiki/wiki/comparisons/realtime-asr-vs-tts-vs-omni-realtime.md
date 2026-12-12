# 实时语音方案对比：实时语音识别、实时语音合成与 Omni 实时交互

百炼 Realtime API 目录下存在三类容易被混淆的「实时语音」能力：**实时语音识别（Realtime ASR）**、**实时语音合成（Realtime TTS）** 与 **Qwen-Omni-Realtime 实时多模态交互**。三者都强调「低延迟、流式、边输入边输出」，但解决的问题完全不同：ASR 是「音频 → 文本」，TTS 是「文本 → 音频」，Omni 是「音频/文本/视觉 → 文本 + 音频」的端到端对话。

实践中最常见的选型失误有两类：一是把 Omni 当成「带 ASR 的 TTS」使用，为简单播报场景付出不必要的会话复杂度与成本；二是用 ASR + 自建 LLM + TTS 拼接对话链路，却在打断、轮次判定、上下文一致性上反复返工。本页从输入输出、模型、协议、接入地址、计费口径与典型场景等维度做横向对比，帮助开发者在动手集成前确定方案边界。

> 说明：ASR 与 TTS 的入口页均为**目录页**，不含参数表、示例代码与计费/限流说明；本页对这两类方案只归纳目录级可确认的信息，具体取值一律以子文档为准。

## 一、能力定位速览

| 方案 | 一句话定位 | 数据流向 | 是否包含「理解/生成」 |
| --- | --- | --- | --- |
| 实时语音识别（Realtime ASR） | 把持续输入的音频转成文本 | 音频 → 文本 | 否，仅转写 |
| 实时语音合成（Realtime TTS） | 把文本（可流式追加）转成音频 | 文本 → 音频 | 否，仅朗读 |
| Qwen-Omni-Realtime | 端到端实时多模态对话 | 文本/音频/视觉 → 文本 + 音频 | 是，模型直接理解并回复 |

## 二、关键维度对比

### 2.1 输入与输出

| 维度 | 实时 ASR | 实时 TTS | Omni 实时交互 |
| --- | --- | --- | --- |
| 输入模态 | 音频（分片持续推送） | 文本（duplex 可逐段追加；Sambert 一次性提交） | 文本、流式音频、视觉画面 |
| 输入格式 | 编码（PCM/Opus 等）、采样率、声道数、分片大小需查子文档 | `parameters.text_type=PlainText`；部分 SDK 支持 SSML / Markdown 过滤开关 | `audio.input.format.type`：`pcm`（默认）/`wav`（仅 3.5 系列）；采样率 8000/16000（默认）/24000/48000；3.8 + WebSocket 支持 1/2/4 多通道（`s16le`、`interleaved`，固定 PCM 16 kHz） |
| 输出模态 | 文本（含中间结果/增量） | 音频（+ 句子元信息、时间戳） | 文本 + 音频，`modalities` 取 `["text"]` 或 `["text","audio"]`（默认），**不支持仅 `["audio"]`** |
| 输出格式 | 文本增量；标点/ITN、时间戳、热词等能力需逐接口核对 | `pcm` / `wav` / `mp3`（默认）/ `opus`；Qwen-TTS-Realtime 默认 `pcm`；采样率 8000/16000/22050（默认）/24000/44100/48000 | `audio.output.format.type`：`pcm`/`wav`；采样率 8000/16000/24000（默认）/48000（仅 3.5 系列） |
| 音频承载方式 | 由子文档协议定义 | duplex：WebSocket 二进制帧 / AOQ Audio Track（**不在 JSON 事件内**）；Qwen-TTS-Realtime：`response.audio.delta`（Base64） | WebSocket：事件内 base64；WebRTC：媒体轨道；AOQ：SDK 接管采集/编解码/播放 |
| 附带能力 | 语种指定、静音断句、时间戳等按接口而异 | 音色（系统/复刻/设计）、`volume` 0–100（默认 50）、`rate`/`pitch`、字级/音素级时间戳 | 内置转写 `input_audio_transcription`、`turn_detection`、`tools`（function / mcp）、`enable_search`、视觉紧凑表示 |

### 2.2 支持模型与接入方式

| 维度 | 实时 ASR | 实时 TTS | Omni 实时交互 |
| --- | --- | --- | --- |
| 模型/接口分组 | Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message、其他模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime、Sambert | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`；历史 `qwen3-omni-flash-realtime-2025-09-15` |
| 常见模型 ID | 目录页未列出，需进子文档确认 `model` 取值与版本后缀 | `qwen-audio-3.1-tts-plus`/`-flash`、`qwen-audio-3.0-tts-plus`/`-flash`、`cosyvoice-v3-plus`/`-flash`、`sambert-zhichu-v1` 等 | 同左列；`qwen3.8-omni-flash-realtime` **必须**使用业务空间专属域名 |
| 传输协议 | 目录页未定义，Streaming 与 Message 为两种调用范式 | WebSocket、AOQ（Sambert 仅 WebSocket） | WebSocket、WebRTC、AOQ（历史型号仅保留 WebSocket 资料） |
| 事件模型 | 需查子文档；两种范式参数与事件**不可互换** | duplex：`run-task` → `task-started` → `continue-task` → `finish-task` → `task-finished`/`task-failed`；Qwen-TTS-Realtime：`session.update`/`session.updated` + `response.audio.delta` + `response.done`/`session.finished`；Sambert：仅 `run-task`（`streaming: out`） | 统一客户端/服务端事件协议，以 WebSocket 为基准；`session.update` 配置会话，VAD 或 Manual 划分轮次 |
| 典型接入地址 | 目录页未给出，以子文档 Endpoint 为准 | 以子文档 Endpoint 为准（按系列/地域区分） | WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model>`；WebRTC/AOQ：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model>`（SDP 或 JSON + `x-dashscope-rtc-transport: moq`） |
| 鉴权 | API Key 传递方式见子文档 | 见子文档 | WebSocket 握手头 `Authorization: Bearer <API_KEY>`；WebRTC 在 SDP 交换时鉴权（无需 AOQ Token）；AOQ 返回 `aoqTokenForClient` 等给 Client SDK。**长期 Key 只能留在 AppServer** |
| 地域 | 目录页未列出 | 北京、新加坡；Qwen-Audio-TTS 另列法兰克福；Sambert 仅北京 | 北京、新加坡（`ap-southeast-1`） |
| SDK 覆盖 | 见子文档 | Qwen-Audio-TTS 与 CosyVoice 共用入口：Python `client.audio.tts`，C#/Ruby `CosyVoiceSpeechSynthesizer` | AOQ 覆盖 Android/iOS/HarmonyOS/Windows/macOS/Electron/Linux；WebRTC 走浏览器原生 API，**无官方 SDK** |

### 2.3 交互控制、计费与成本相关因素

| 维度 | 实时 ASR | 实时 TTS | Omni 实时交互 |
| --- | --- | --- | --- |
| 流式方向 | 输入流式（Streaming 边说边出字；Message 以消息为单位） | 双向流式（Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime）或单向流式（Sambert，`streaming: out`） | 输入输出均流式，全双工对话 |
| 轮次/断句控制 | 静音断句等能力按接口而异 | Qwen-TTS-Realtime `mode`：`server_commit`（默认，服务端判断合成时机）/`commit`（客户端提交，延迟最低但需自保句子完整） | `turn_detection.type`：`server_vad`（默认）/`semantic_vad`/`semantic_vad_ec`（仅 3.8）；设为 `null` 进入 Manual；`threshold` [-1.0,1.0] 默认 0.5、`silence_duration_ms` [200,6000] 默认 800、`idle_timeout_ms` [5000,30000]（仅 3.5 + `server_vad`） |
| 打断与主动引导 | 不涉及 | 不涉及 | VAD 天然支持轮次切换；3.5 系列静默超时后模型可主动引导对话 |
| 计费方式 | 目录页**不含**计费与限流说明，须查子文档与控制台 | 目录页未给出统一计费口径，须查各系列子文档与控制台 | 目录页未给出单价；三种协议均可用于 **Token Plan**（接入域名中 `WorkspaceId` 固定为 `token-plan`） |
| 成本敏感项 | 音频时长、并发路数（以子文档为准） | 合成文本量、模型档位（plus/flash）、是否开启时间戳等附加能力 | 音频/视觉 Token 量；`video.input.representation_compact=normal`（仅 3.8）视觉 Token 降为 1/4；`enable_search`、`tools` 会引入额外开销 |
| 典型场景 | 实时字幕、会议转写、语音输入、质检前置转写 | 语音播报、有声内容、智能客服话术朗读、口型/时间戳对齐 | 语音助手、实时口语陪练、视频/画面理解问答、可打断的车机与硬件交互 |

## 三、各方案适用场景建议

### 3.1 优先选实时 ASR

- **只需要文本结果**：实时字幕、会议/课堂转写、通话质检与关键词检索的前置环节。
- **语音输入框 / 命令词识别**：需要边说边出字的中间结果来驱动 UI。
- **已有自研 NLU 或业务规则引擎**：文本落地后交给自有系统处理，不希望模型介入语义。
- 接口形态选择：需要低延迟中间结果 → **Streaming**；以完整消息为单位提交音频并取结果 → **Message**；非 Qwen-Audio 系列 → **其他模型**（该入口是聚合页，不同模型的音频格式与能力差异大，不要假设与 Qwen-Audio 一致）。

### 3.2 优先选实时 TTS

- **文本来源已确定**：LLM 流式输出播报、通知/播报类内容、有声读物。
- **需要与 LLM 流式输出对齐**：选双向流式系列（Qwen-Audio-TTS / CosyVoice），LLM 每吐出一段就 `continue-task`，首包延迟显著低于「等全文再合成」。
- **需要极致低延迟且能自行切句**：Qwen-TTS-Realtime 的 `commit` 模式；若不想自己判断句子完整性，用默认 `server_commit`。
- **需要字级/音素级时间戳做口型或字幕对齐**：Sambert 的 `result-generated.output.sentence` 直接返回句级、`words`、`phonemes`（音素级需同时开启字级）；代价是文本必须一次性提交，且仅北京地域。
- **音色定制**：`voice` 支持系统音色/复刻音色/音色设计音色，但必须与模型匹配（如 `longanhuan_v3.1` 对 Qwen 3.1、`longanyang`/`longanhuan_v3` 对 CosyVoice v3）；Sambert 通过 `model` 选发音人，无独立 `voice`。

### 3.3 优先选 Omni 实时交互

- **完整语音对话闭环**：用户说话 → 模型理解 → 语音回答，且要求可打断、轮次自然。
- **需要视觉输入**：摄像头画面理解、屏幕内容问答（3.8 可用 `representation_compact` 控制视觉成本）。
- **需要工具调用与联网**：`tools` 支持 `type=function`（客户端执行）与 `type=mcp`（服务端执行，仅 3.8），二者可同会话共存；`enable_search` + `search_options.enable_source` 可返回来源列表。
- **多端交付**：浏览器优先 WebRTC，移动端/桌面端优先 AOQ（SDK 接管采集、编解码与播放），服务端集成用 WebSocket。
- **顺带需要用户话术文本**：开启 `input_audio_transcription={"model":"qwen3-asr-flash-realtime"}` 即可拿到转写，无需再并联一路 ASR；注意该模型值不可更改，设为 `null` 关闭。

### 3.4 组合方案：ASR + 自有 LLM + TTS

当业务需要**强可控的中间文本**（敏感词过滤、审计留痕、固定话术模板、自有大模型或 RAG 管线）时，拼接链路仍是最稳妥的选择：ASR 出文本 → 业务侧决策 → TTS 播报。代价是打断、轮次判定、上下文管理与首包延迟预算全部由客户端承担。

## 四、面向开发者的技术选型参考

### 4.1 决策路径

1. **输出里需要音频吗？** 不需要 → 实时 ASR，结束。
2. **输入里需要音频/视觉，且要模型「理解并回答」吗？** 不需要（文本已就绪）→ 实时 TTS。
3. **需要模型自主理解 + 语音回复 + 可打断吗？** 需要 → Omni 实时交互。
4. **中间文本必须完全可控（合规/自有模型/固定话术）吗？** 是 → ASR + 自有 LLM + TTS 组合，而非 Omni。
5. **确定方案后再定形态**：ASR 选 Streaming/Message；TTS 选 duplex/单向、`server_commit`/`commit`；Omni 选 WebSocket/WebRTC/AOQ 与 VAD/Manual。

### 4.2 落地检查清单

| 方案 | 集成前必须确认的事项 |
| --- | --- |
| 实时 ASR | `model` 取值与版本后缀；音频编码/采样率/声道/分片节奏；结束信号与事件顺序；语种、ITN、热词、时间戳是否支持；Endpoint 与地域；错误码与重连策略 |
| 实时 TTS | `run-task.payload` 固定字段（`task_group=audio`、`task=tts`、`function=SpeechSynthesizer`、`parameters.text_type=PlainText`）；`header.task_id` 为客户端 UUID 且三个事件必须一致；`run-task` **不携带待合成文本**，须等 `task-started` 后再 `continue-task`；`voice` 与 `model` 匹配；音频从二进制帧/Audio Track 取而非 JSON |
| Omni 实时交互 | 3.8 必须用业务空间专属域名；`modalities` 不能只给 `["audio"]`；`instructions` 是**整体替换**不是追加；新接入用 `audio.output.voice`（与 `voice` 同时设置时以其为准）；长期 API Key 不下发前端，改用临时 Key 或服务端代理；WebRTC 仅支持 VAD 轮次 |

### 4.3 常见踩坑与迁移提示

- **范式不可混用**：ASR 的 Streaming 与 Message 参数、事件不通用，切换需同步改客户端；TTS 的 Sambert 不支持 `continue-task`/`finish-task`，从 duplex 迁到 Sambert 必须改为一次性提交文本。
- **不要把目录页当规格书**：ASR 目录页无参数、无示例、无计费限流；条目会随模型上下线变化，链接失效或与控制台不一致时以最新官方 API 参考为准。
- **命名陷阱**：ASR 目录条目名为 `Qwen-Audio-ASR-Message`，但文件名是 `qwen-asr-message-api.md`（缺少 `audio` 段），按名称检索可能匹配不到，建议按路径定位。
- **已知文档口径冲突**（集成时以「更具体的一侧」为准，并实测验证）：
  - TTS `sample_rate`：Qwen-Audio-TTS 客户端事件的取值列表在 44100 后被截断，CosyVoice 客户端事件明确含 48000；以所选模型规格为准。
  - Sambert 默认采样率在不同 SDK 文档中描述不一致。
  - Omni 服务端事件的 `session.created` 仍写「仅 pcm、输出固定 24 kHz、不支持自定义采样率」，而客户端事件已支持 3.5 系列的 `wav` 与多档采样率——**以客户端事件为准**，`input_audio_format`/`output_audio_format` 属历史兼容字段；输出采样率默认值在两处文档中亦存在冲突。
- **成本优化顺序**：先降视觉/音频 Token（Omni 的 `representation_compact=normal`、关闭不需要的转写与搜索），再考虑模型档位（plus → flash），最后优化会话时长与并发。

## 五、来源文档

- [实时语音识别（ASR）模型接口目录](api/realtime-api-directory-realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)
- [实时语音合成（TTS）模型接口目录](api/realtime-api-directory-realtime-tts-model-apis.md)
- [Qwen-Omni-Realtime 实时多模态接口目录](api/realtime-api-directory-omni-realtime-api-directory.md)

> 本页为选型对比页，不复述任何单价、限流阈值与完整参数表。计费口径、模型上下线与参数变更请以各子文档及控制台最新信息为准；若本页描述与子文档冲突，一律以子文档为准。

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)


