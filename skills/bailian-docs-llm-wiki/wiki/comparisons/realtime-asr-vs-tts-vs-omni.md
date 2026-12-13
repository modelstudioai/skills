# 实时语音方案对比：实时 ASR、实时 TTS 与 Omni 实时对话

百炼 Realtime API 目录下并列着三类「实时语音」能力：**实时语音识别（ASR）**、**实时语音合成（TTS）** 与 **Qwen-Omni-Realtime 实时多模态对话**。三者名字里都带「实时」，都基于长连接，很容易被误认为是同一套接口的不同参数，实际上它们解决的是链路上完全不同的问题：

- 实时 ASR：**音频进 → 文字出**，负责「听懂」。
- 实时 TTS：**文字进 → 音频出**，负责「说出来」。
- Omni Realtime：**音频/文本/视觉进 → 文本+音频出**，把「听懂 → 思考 → 说出来」收敛进一个模型会话。

本页对这三类方案做横向对比，帮助开发者在「自建 ASR + LLM + TTS 级联」与「直接用 Omni 端到端对话」之间做出选型判断，并明确各方案在协议、参数与限制上的差异，避免把某一分支的实现经验错误地套用到另一分支上。

> **阅读约定**：实时 ASR 与实时 TTS 的入口页均为**目录索引**，本身不含规范性参数定义。本页中凡涉及具体模型清单、默认值、限流与计费的结论，均以对应子文档为准；表格中标注「以子文档为准」的单元格请勿据此做容量或成本估算。

---

## 一、能力定位速览

| 方案 | 一句话定位 | 在对话链路中的位置 | 是否自带「理解/生成」能力 |
| --- | --- | --- | --- |
| 实时 ASR | 流式语音转写 | 输入侧（听懂） | 否，仅转写 |
| 实时 TTS | 流式语音合成 | 输出侧（说出） | 否，仅朗读给定文本 |
| Omni Realtime | 端到端实时多模态对话 | 输入 + 推理 + 输出全链路 | 是，含对话生成、Function Calling / MCP、联网搜索 |

一个关键事实：Omni Realtime 内部**已经内置了 ASR**——输入音频转录固定使用 `qwen3-asr-flash-realtime`，且不可更换模型。因此「Omni + 独立实时 ASR」通常是重复建设，除非你需要一路独立、可自定义模型的转写结果用于落库或质检。

---

## 二、关键维度对比

| 维度 | 实时 ASR | 实时 TTS | Omni Realtime |
| --- | --- | --- | --- |
| **输入格式** | 流式音频分片（编码如 PCM/Opus、采样率、声道数、分片大小与发送节奏均以子文档为准）；Message 分支按消息轮次提交音频 | 文本。duplex 分支支持**流式文本**分段输入；Sambert 通过 `payload.input.text` **一次性**提交全文 | 文本 + 流式音频 + 视觉输入。音频 `pcm`（默认）/`wav`，采样率 8000/16000（默认）/24000/48000；Qwen3.8 支持 1/2/4 声道（必须 PCM + 16000 Hz） |
| **输出格式** | 识别文本（中间结果 partial + 最终结果），可含标点、ITN 等处理 | 音频二进制流：`pcm`/`wav`/`mp3`/`opus`；duplex 默认 `mp3`，Qwen-TTS-Realtime 默认 `pcm`，Sambert SDK 默认 `wav`。另有 `result-generated` 句子元信息（Sambert 含句/字/音素级时间戳） | `modalities=["text"]` 或 `["text","audio"]`（默认）。音频 `pcm`（默认）/`wav`，输出采样率默认 24000 |
| **支持模型 / 分支** | 三分支：Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message、其他模型（具体模型名与版本在子文档枚举） | 四系列：Qwen-Audio-TTS（`qwen-audio-3.1-tts-flash/plus`、`qwen-audio-3.0-tts-flash/plus`）、CosyVoice（`cosyvoice-v3-plus/flash`）、Qwen-TTS-Realtime、Sambert（`sambert-zhichu-v1` 等） | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`、`qwen3-omni-flash-realtime-2025-09-15`（历史型号，仅 WebSocket） |
| **接入协议** | 长连接（WebSocket）为主，具体以子文档为准 | WebSocket；Qwen-Audio-TTS 与 CosyVoice 另支持 AOQ | WebSocket / WebRTC / AOQ 三选一（历史型号仅 WebSocket） |
| **API 端点** | 目录页未给出，需查子文档（注意北京/新加坡地域差异） | Qwen-TTS-Realtime：`/api-ws/v1/realtime`；其余分支端点见子文档 | WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model>`（新加坡 `ap-southeast-1`）；WebRTC/AOQ：`/api/v1/webrtc/realtime`；旧型号可用 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` |
| **事件协议** | 建连 → 配置/开始 → 推送音频 → 增量与最终结果 → 结束 → 关闭；事件名随分支不同 | duplex：`run-task` / `continue-task` / `finish-task`（`streaming: duplex`）；Qwen-TTS-Realtime：`session.update` / `session.created` / `response.audio.delta`；Sambert：仅 `run-task`（`streaming: out`） | `session.created` → `session.update` → `session.updated` → 输入/响应事件 |
| **音频承载方式** | 客户端上行分片（格式见子文档） | duplex：WebSocket 二进制帧 / AOQ Audio Track，**不在 JSON 中**；Qwen-TTS-Realtime：`response.audio.delta` 内 base64 | WebRTC 走音视频轨道 + DataChannel（示例通道名 `oai-events`）；AOQ 媒体由 Client SDK 处理、事件走 Data 轨 |
| **轮次 / 断句控制** | 静音断句（VAD）阈值、中间结果开关等，需到子文档确认 | 无对话轮次概念。Qwen-TTS-Realtime 用 `mode=server_commit`（默认，服务端自动分段）/ `commit`（手动提交，延迟最低） | `turn_detection`：`server_vad`（默认）/ `semantic_vad` / `semantic_vad_ec`（仅 Qwen3.8）/ 关闭走 Manual；`threshold` 默认 0.5，范围 [-1.0, 1.0] |
| **音色 / 发音人** | 不适用 | `voice` 必填且须与模型匹配（如 `qwen-audio-3.1-*` 配 `longanhuan_v3.1`，`cosyvoice-v3-plus` 配 `longanyang`）；支持系统音色、复刻音色、设计音色；Sambert 无 `voice`，由 `model` 决定 | `audio.output.voice`（推荐）/ `voice`；Qwen3.8、Qwen3.5 默认 `Tina`，历史型号默认 `Cherry`；两者同时设置以 `audio.output.voice` 为准 |
| **工具与增强** | 无 | 无 | Function Calling（客户端执行）、MCP（服务端执行，仅 Qwen3.8-Omni-Flash-Realtime）、`enable_search` + `search_options`（Qwen3.8/Qwen3.5） |
| **计费方式** | 目录页未枚举，**以子文档与计费说明为准** | 目录页未枚举，**以子文档与计费说明为准** | 按 Token 计量：2/4 声道输入 Token 为普通音频 **2 倍**；`video.input.representation_compact=normal` 的 Token 为 `none` 的 **1/4**。三种协议均可用于 Token Plan（可用模型与地域以 Token Plan 个人版/团队版说明为准） |
| **典型场景** | 实时字幕、会议转写、语音搜索、通话质检、语音指令前置 | 语音播报、有声内容、智能客服播报侧、LLM 流式输出配音 | 语音助手、AI 陪聊、可视化多模态交互、需要打断与工具调用的实时对话 |

---

## 三、协议差异：三套心智模型，别混用

### 1. 实时 ASR：分支决定协议，不是换 `model` 就行

目录页把能力拆成三支，选支的依据是**交互形态**而非模型好坏：

- 边说边出字、要低延迟增量结果 → **Qwen-Audio-ASR-Streaming**
- 按消息轮次提交音频再取结果 → **Qwen-Audio-ASR-Message**
- 非 Qwen-Audio 系列实时 ASR 模型 → **其他模型**

> ⚠️ **两个高频踩坑**
> 1. Streaming 与 Message 的请求结构与事件名通常不同，切换分支必须同步改客户端协议实现，**不能只替换 `model` 字段**。
> 2. 目录中显示名为 **Qwen-Audio-ASR-Message**，但实际链接文件名是 `qwen-asr-message-api.md`（缺少 `audio` 段）。按显示名拼 URL 会 404，请以原文实际链接为准。

### 2. 实时 TTS：三种事件形态

| 形态 | 覆盖模型 | 文本输入 | 关键约束 |
| --- | --- | --- | --- |
| 双向流式 duplex | Qwen-Audio-TTS、CosyVoice | 分段流式 | **必须收到 `task-started` 后**才能发 `continue-task`；`task_id` 由客户端生成 UUID，三条指令保持一致 |
| 会话式 | Qwen-TTS-Realtime | 流式（`server_commit`/`commit`） | 服务端先下发 `session.created`；`language_type` 默认 `Auto`，单一语种显式指定（`Chinese`/`English`/`Japanese` 等）可显著提升质量 |
| 单向输出 out | Sambert | 一次性全文 | 不支持 `continue-task` / `finish-task`；返回句/字/音素级时间戳 |

duplex 的完整时序：`run-task` → `task-started` → 多次 `continue-task` + 持续接收 `result-generated` 与音频 → `finish-task` → 剩余音频 → `task-finished`（失败为 `task-failed`）。

### 3. Omni Realtime：会话增量更新 + 三种接入通道

`session.update` 是**增量更新**，未传字段保持不变，但 **`instructions` 例外——新值完整替换旧值**；Qwen3.8-Omni-Flash-Realtime 更新会话时必须提供 `session`。

| 通道 | 鉴权时机 | 适用端 | 特别注意 |
| --- | --- | --- | --- |
| WebSocket | 握手头 `Authorization: Bearer <API_KEY>` | 服务端、可控客户端 | `qwen3.8-omni-flash-realtime` **必须**用业务空间专属域名；连接建立 ≠ 业务请求完成 |
| WebRTC | SDP 交换阶段，AppServer 以 `application/sdp` POST Offer，原样返回 Answer | 浏览器 | **仅支持 VAD 自动划分轮次**；无官方 WebRTC SDK，用浏览器原生 API；需安全上下文、麦克风/摄像头权限、处理自动播放限制；无需 AOQ Token |
| AOQ | AppServer 以 `application/json` + `x-dashscope-rtc-transport: moq` 换取凭证 | Android/iOS/HarmonyOS/Windows/macOS/Electron/Linux | 响应含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint` 等；可传 `clientIp` 分配最佳 Relay；Token Plan 场景 `WorkspaceId` 固定为 `token-plan` |

---

## 四、各方案适用场景建议

### 实时 ASR 适用于

- **只需要文字结果**：实时字幕、会议纪要、通话转写与质检、语音搜索 query 提取。
- **已有自研或第三方对话大脑**：LLM/规则引擎已固定，只缺一个低延迟「耳朵」。
- **需要自定义识别控制**：语种设置、标点与 ITN、中间结果开关、VAD 阈值等按业务调优（具体开关以子文档为准）。
- **合规与留痕**：需要把用户原话逐字落库，独立 ASR 通道比依赖 Omni 内置转录更可控。

### 实时 TTS 适用于

- **LLM 流式输出配音**：文本边生成边合成，duplex 分支（Qwen-Audio-TTS / CosyVoice）或 Qwen-TTS-Realtime 是首选。
- **音色是产品资产**：需要音色复刻、音色设计，或固定品牌发音人。
- **需要时间戳做对齐**：口型驱动、字幕逐字高亮 → Sambert 提供句/字/音素级时间戳，但代价是**不支持流式文本输入**，首字延迟不适合实时对话。
- **单向播报**：新闻朗读、通知播报、有声内容生产，文本已完整可用。

### Omni Realtime 适用于

- **完整语音对话产品**：语音助手、AI 陪聊、口语陪练、车载/硬件语音交互。
- **需要自然打断与轮次管理**：`server_vad` / `semantic_vad` / `semantic_vad_ec` 直接提供语义级轮次判定，级联方案需自行实现。
- **需要视觉输入**：摄像头看物答疑、屏幕内容理解等多模态场景，ASR+TTS 组合无法覆盖。
- **需要对话中调用工具**：Function Calling 查订单、MCP 服务端执行、联网搜索取实时信息。
- **多通道麦克风阵列**：Qwen3.8 支持 2 声道 `raw_mic_array`、4 声道 `foa_ambix`（注意 Token 翻倍）。

---

## 五、面向开发者的技术选型参考

### 5.1 先回答三个问题

1. **我的产品需要「模型自己说话」吗？**
   - 不需要（只要文字或只要音频）→ 选实时 ASR 或实时 TTS，不要引入 Omni。
   - 需要 → 继续第 2 问。
2. **对话逻辑必须掌握在我手里吗？**
   - 必须（复杂业务编排、强确定性话术、已有 Agent 框架、需逐字审核输出）→ **级联方案**：实时 ASR + 自有 LLM/Agent + 实时 TTS（duplex）。
   - 可以交给模型（追求自然度与最低端到端延迟）→ **Omni Realtime**。
3. **有视觉输入或工具调用需求吗？**
   - 有 → Omni Realtime 几乎是唯一选项（MCP 仅 Qwen3.8-Omni-Flash-Realtime）。

### 5.2 级联 vs 端到端

| 对比项 | 级联：ASR + LLM + TTS | 端到端：Omni Realtime |
| --- | --- | --- |
| 端到端延迟 | 三段串行叠加，需自行做流式拼接与首包优化 | 单会话内完成，链路更短 |
| 可控性 | 最高：每段可替换、可插审核、可自定义 prompt 与后处理 | 中：靠 `instructions`、`turn_detection`、工具约束 |
| 打断 / 轮次 | 需自建 VAD + 状态机 + 播放中断逻辑 | 内置 VAD / 语义 VAD |
| 音色自由度 | 高：可选 CosyVoice / Qwen-Audio-TTS / 复刻音色 | 受 Omni 音色列表约束（默认 `Tina` / `Cherry`） |
| 多模态 | 不支持视觉 | 支持文本 + 音频 + 视觉 |
| 工程复杂度 | 三条连接、三套协议、三份错误与重连逻辑 | 一条会话，但需处理三种接入通道差异 |
| 成本结构 | ASR + LLM + TTS 三份计费叠加 | 单份 Token 计量，注意多声道 2 倍、视频表征 1/4 的换算 |
| 原话留痕 | 天然具备 | 需开启 `input_audio_transcription`（固定 `qwen3-asr-flash-realtime`，设为 `null` 关闭） |

### 5.3 分支级选型速查

| 需求 | 推荐 |
| --- | --- |
| 边说边出字的实时字幕 | 实时 ASR → Qwen-Audio-ASR-Streaming |
| 按轮次提交整段音频取结果 | 实时 ASR → Qwen-Audio-ASR-Message（注意文件名 `qwen-asr-message-api.md`） |
| LLM 流式文本 → 流式音频，且要复刻音色 | 实时 TTS → Qwen-Audio-TTS / CosyVoice（duplex，WebSocket 或 AOQ） |
| 追求最低合成延迟、可自己保证句子完整性 | 实时 TTS → Qwen-TTS-Realtime，`mode=commit` |
| 延迟与质量平衡、不想自己切句 | 实时 TTS → Qwen-TTS-Realtime，`mode=server_commit`（默认） |
| 需要字级/音素级时间戳做口型或字幕对齐 | 实时 TTS → Sambert（接受非流式文本输入） |
| 浏览器端语音对话，最少自研媒体代码 | Omni → WebRTC（接受仅 VAD 划分轮次） |
| 移动端/桌面端 App，弱网抗抖动 | Omni → AOQ（Client SDK 覆盖全平台，Relay 就近接入） |
| 服务端可控的语音对话、需要 MCP 与多声道 | Omni → WebSocket + `qwen3.8-omni-flash-realtime`（专属域名） |
| 只要文字回复、不要语音输出 | Omni → `modalities=["text"]` |

### 5.4 落地检查清单

**通用**
- [ ] 明确地域（北京 / 新加坡）与鉴权方式，不同方案端点不通用。
- [ ] 实现完整生命周期与错误事件处理，并设计重连策略；**连接建立不代表业务请求完成**。
- [ ] 先用固定音频/文本按固定节奏回放联调，确认事件顺序，再接真实麦克风或 LLM 流。

**实时 ASR**
- [ ] 到子文档核对 `model` 取值、音频编码/采样率/声道、分片大小与发送节奏。
- [ ] 确认中间结果与最终结果的事件字段，UI 侧做好「增量覆盖」而非「追加」。
- [ ] 复核「其他模型」页的最新模型清单与生命周期公告。

**实时 TTS**
- [ ] `voice` 与 `model` 严格匹配；Sambert 不要传 `voice`。
- [ ] duplex 务必等 `task-started` 再发文本；`task_id` 三指令一致。
- [ ] 音频从二进制帧 / Audio Track 取，不要试图从 JSON 里解析（Qwen-TTS-Realtime 例外，走 base64）。
- [ ] 单一语种场景显式设置 `language_type`，别依赖 `Auto`。

**Omni Realtime**
- [ ] `session.update` 是增量的，但要改 `instructions` 就必须给完整新值。
- [ ] `audio.input.format` **在音频输入开始后不可修改**；`video.input.representation_compact` 需在首段音频前设置。
- [ ] 新接入统一用 `audio.output.voice`，避免与 `voice` 双写歧义。
- [ ] 成本敏感时评估：多声道输入 Token ×2、视频 `normal` 表征 Token ×1/4。
- [ ] WebRTC 场景确认浏览器安全上下文、权限与自动播放策略；示例中的 `/api/realtime/sdp` 是**业务自建接口**，不是百炼 URL。

---

## 六、待确认信息（不要从本页推断）

以下内容在本页所依据的目录页中**未给出或未完整给出**，集成前必须回到子文档核对：

1. 实时 ASR 的具体模型名与版本、音频约束默认值、限流（QPS/并发）、单次会话时长上限、音频时长与体积限制、Endpoint 与计费。
2. 实时 TTS 各分支的完整 `sample_rate` 取值范围与限流、计费口径（目录页在 `sample_rate` 处截断）。
3. Omni Realtime `turn_detection` 的完整字段（`silence_duration_ms` 等）、各模型的地域可用性与 Token Plan 具体配额。
4. 三类方案的模型清单均会变动，新增/下线可能先体现在「其他模型」子文档，建议集成前复核最新列表与生命周期公告。

---

## 来源文档

- 实时语音识别（realtime-asr-model-apis）· 官网：https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis
- 实时语音合成（realtime-tts-model-apis）及其 Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime / Sambert 客户端与服务端事件子文档
- 实时多模态（omni-realtime-api-directory）及其 WebSocket / WebRTC / AOQ 接入子文档

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)


