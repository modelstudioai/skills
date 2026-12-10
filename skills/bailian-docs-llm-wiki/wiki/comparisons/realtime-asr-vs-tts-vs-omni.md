# 实时语音识别、实时语音合成与全模态实时 API 对比

## 对比目的与背景

百炼「实时 API 目录（realtime-api-directory）」下并列着三类实时接口：**实时语音识别（Realtime ASR）**、**实时语音合成（Realtime TTS）** 和 **全模态实时对话（Omni Realtime）**。三者在文档结构上同级、都强调「低延迟 + 流式」，但解决的问题完全不同：ASR 是「音频进、文字出」，TTS 是「文字进、音频出」，Omni 则是「多模态进、多模态出」的端到端对话。

实际选型中最常见的两类误判是：

1. **把 Omni 当成「ASR + TTS 的打包版」**——于是为了做一个纯转写或纯播报功能，接入了成本与复杂度都更高的全模态会话；
2. **把三段式链路（ASR → LLM → TTS）当成 Omni 的等价替代**——结果在打断、轮次判定、首包延迟上反复调优仍达不到自然对话体验。

本页把三类 API 的输入输出、模型清单、协议形态、接入端点、计量口径与典型场景放在同一张坐标系里对比，给出面向开发者的选型路径与踩坑清单。

> **信息边界提示**：三类文档的成熟度差异很大。Realtime TTS 与 Omni Realtime 的汇总页含参数表与事件时序；而 Realtime ASR 的原始文档**只是一个目录索引页（三个链接）**，不含参数、示例与计费说明。因此本页中 ASR 一侧的多数细节标注为「待核对」，不作为接口契约使用。

---

## 一、定位速览

| 维度 | 实时语音识别（Realtime ASR） | 实时语音合成（Realtime TTS） | 全模态实时（Omni Realtime） |
| --- | --- | --- | --- |
| 一句话定位 | 把流式音频转成文字 | 把文本转成流式音频 | 端到端多模态实时对话 |
| 在链路中的位置 | 输入侧（耳朵） | 输出侧（嘴巴） | 输入 + 理解 + 输出（完整对话体） |
| 是否含语义理解 | 否（仅转写） | 否（仅朗读） | 是（模型直接理解并生成回复） |
| 文档成熟度 | 目录页，无正文规格 | 含事件表、参数表、示例 | 含协议对比、端点、会话参数 |
| 是否需要自行拼装链路 | 需配 LLM/TTS 才能对话 | 需配 LLM 才有内容可播 | 不需要，单连接完成对话 |

---

## 二、关键维度对比

### 2.1 输入与输出

| 维度 | Realtime ASR | Realtime TTS | Omni Realtime |
| --- | --- | --- | --- |
| 主输入 | 音频（流式推送或按消息提交） | 文本 | 文本 + 流式音频 + 图像/视频帧 |
| 输入格式 | 待核对（编码、采样率、声道、分片大小需查子文档） | `text_type` 固定 `PlainText`；Sambert 文本一次性提交 | 音频 `pcm`/`wav`，采样率 8000/16000/24000/48000（qwen3.5 系列）；Qwen3.8 支持 1/2/4 声道、`s16le`、`interleaved`，仅 PCM + 16000 Hz |
| 主输出 | 文本（中间结果 partial / 最终结果 final，字段待核对） | 音频二进制帧 + 句子元信息 | 文本 + 音频（`modalities` 控制） |
| 输出格式 | 待核对（是否含时间戳、标点、ITN） | `pcm`/`wav`/`mp3`（默认）/`opus`；采样率 8000/16000/22050（默认）/24000/44100/48000 | 音频 `pcm`/`wav`，采样率 8000/16000/24000/48000 |
| 音频传输方式 | 待核对 | WebSocket 二进制帧或 AOQ Audio Track；Qwen-TTS-Realtime 走 `response.audio.delta` 的 base64 增量 | WebSocket 事件 / WebRTC 音频轨 / AOQ 媒体通道 |
| 附带能力 | 语种提示、VAD 断句、标点与 ITN（均为待核对项） | 音色选择、音量 `volume`（默认 50，0–100）、语速 `rate`、句级时间戳 | 输入侧转录 `input_audio_transcription`（固定 `qwen3-asr-flash-realtime`）、视觉紧凑表示 `representation_compact` |
| 是否可只要文本 | 本身就是文本输出 | 不适用 | 可设 `modalities: ["text"]`；**不支持仅 `["audio"]`** |

### 2.2 模型与协议形态

| 维度 | Realtime ASR | Realtime TTS | Omni Realtime |
| --- | --- | --- | --- |
| 文档入口 / 模型系列 | `Qwen-Audio-ASR-Streaming`、`Qwen-Audio-ASR-Message`、其他模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime、Sambert | Qwen-Omni-Realtime 系列 |
| 已知模型 ID | 目录页未给出；入口名 ≠ `model` 值 | `qwen-audio-3.1-tts-flash`/`-plus`、`qwen-audio-3.0-tts-flash`/`-plus`、`cosyvoice-v3-plus`/`-flash`、`sambert-zhichu-v1`/`sambert-zhinan-v1`/`sambert-zhijia-v1` 等 | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`、`qwen3-omni-flash-realtime-2025-09-15`（历史型号） |
| 协议形态 | Streaming（流式）与 Message（消息式）两条路线，实际协议待核对 | 三种：双向流式任务事件 / 会话事件 / 单向流式任务事件 | 统一会话事件协议，三种传输通道承载同一套事件 |
| 核心事件 | 待核对 | 任务式：`run-task` → `task-started` → `continue-task` → `finish-task` → `task-finished`（失败 `task-failed`）；会话式：`session.created`/`session.update`/`input_text`/`response.*` | `session.created` → `session.update` → `session.updated` → `input_audio_buffer.append` → `response.*` |
| 轮次 / 断句控制 | VAD 阈值等待核对 | `server_commit`（服务端分段，默认）/ `commit`（客户端提交，延迟最低） | `server_vad`（默认）、`semantic_vad`（3.8 与 3.5 系列）、`semantic_vad_ec`（仅 3.8）；`turn_detection: null` 为 Manual |
| 默认音色 | 不适用 | `voice` 必填且必须与模型匹配；Sambert 由 `model` 决定发音人，无独立 `voice` | `Tina`（新系列）/ `Cherry`（历史型号）；新接入建议用 `audio.output.voice` |

### 2.3 接入端点与鉴权

| 维度 | Realtime ASR | Realtime TTS | Omni Realtime |
| --- | --- | --- | --- |
| 接入通道 | 待核对（WebSocket / HTTP、是否双向流式） | WebSocket、AOQ（Data/Audio 轨）、多语言 SDK | WebSocket、WebRTC、AOQ |
| WebSocket 端点 | 待核对 | Qwen-TTS-Realtime：`/api-ws/v1/realtime`；任务式模型端点见各子文档 | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=...`；新加坡为 `ap-southeast-1` |
| 模型指定位置 | 待核对 | 任务式在 `payload.model`；会话式见子文档 | 查询参数 `model` |
| 其他端点 | — | AOQ 通道 | WebRTC：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=...`，`Content-Type: application/sdp`，返回 Answer SDP；AOQ：同 URL，`application/json` + `x-dashscope-rtc-transport: moq` |
| 鉴权 | 待核对（API Key 传递位置） | 见各子文档 | 握手头 `Authorization: Bearer <API_KEY>`；WebRTC 在 SDP 交换时鉴权，无需先申请 AOQ Token |
| 域名约束 | 待核对 | 见各子文档 | `qwen3.8-omni-flash-realtime` 的 WebSocket **必须用业务空间专属域名**；旧 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仅历史型号可继续用 |
| SDK 覆盖 | 待核对 | Python（`client.audio.tts`）、C#（`CosyVoiceSpeechSynthesizer`）、Ruby、Flutter、移动端 NUI；Qwen-TTS-Realtime 有 Python/Java SDK | AOQ Client SDK：Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux；**WebRTC 无专用 SDK**，Web 端用浏览器原生 API |
| 特殊部署 | 待核对 | — | 三种协议均支持 Token Plan，接入域名中 `WorkspaceId` 固定为 `token-plan` |

### 2.4 计费与成本口径

> **重要**：三篇原始文档**均未给出计费说明**（ASR 目录页明确不含计费，TTS/Omni 汇总页也未列价目）。下表只是「计量维度」的核对清单，用于提示开发者去官方计费文档确认，**不代表已确认的计费规则或单价**。

| 计量维度 | Realtime ASR | Realtime TTS | Omni Realtime |
| --- | --- | --- | --- |
| 计费单位 | 待核对（通常与音频时长相关） | 待核对（通常与合成文本量/音频相关） | 待核对（Token 计量，文本/音频/视觉可能分别计） |
| 影响成本的关键开关 | 会话时长、并发连接数、是否长连接空转 | 合成文本长度、`format`/`sample_rate`、是否重复合成 | `modalities`、是否传视觉输入、`representation_compact`（`normal` 的视觉 Token 为 `none` 的 1/4）、是否开启 `input_audio_transcription` |
| 免费额度 / 限流 | 待核对 | 待核对 | 待核对 |
| 成本优化抓手 | 及时结束会话、避免静音期长时间占用连接 | 缓存高频固定话术音频，避免重复合成 | 关闭不需要的模态、视觉用 `normal` 紧凑表示、按需关闭输入转录 |

**选型时的成本直觉**：纯转写或纯播报场景，用单能力 API 的计量面更窄、更容易预估；Omni 的一次会话同时消耗输入音频、（可选）视觉、输出音频与文本 Token，成本结构更复杂，但省掉了三段式链路中三次调用与中间环节的编排开销。**具体谁更便宜必须按实际单价与用量算，不能凭结构推断。**

---

## 三、各方案的适用场景建议

### 3.1 优先选 Realtime ASR

- **实时字幕 / 会议转写 / 直播字幕**：只要文字，不需要模型回话。
- **语音搜索、语音指令解析**：转写后交给自有 NLU 或规则引擎，语义链路完全自控。
- **通话质检、坐席辅助**：需要把转写文本落库、检索、做离线分析。
- **已有成熟对话大脑**：企业已有自研 LLM / Agent / 业务规则，只缺「耳朵」。

**接入建议**：先按业务形态在 `Qwen-Audio-ASR-Streaming`（持续推流）与 `Qwen-Audio-ASR-Message`（按消息提交）之间二选一，两者都不匹配再查「其他模型」。进入子文档后逐项核对：模型 ID 与版本、协议与鉴权、音频编码/采样率/声道/分片节奏、会话生命周期与超时、partial 与 final 的区分字段、错误码与重试策略。**先用短音频跑通一次完整会话，再压测长连接与并发。**

### 3.2 优先选 Realtime TTS

- **语音播报 / 通知朗读 / 有声内容生产**：文本已确定，只需高质量音频。
- **智能客服的固定话术、IVR**：可缓存音频，成本与延迟都最优。
- **三段式对话链路的输出侧**：ASR → 自有 LLM → TTS，需要逐字控制回复内容。
- **音色定制场景**：需要系统音色 / 复刻音色 / 音色设计音色。

**内部再选型**：

| 需求 | 推荐 | 理由 |
| --- | --- | --- |
| LLM 边生成边合成，追求最低首包延迟 | Qwen-Audio-TTS / CosyVoice（双向流式） | `continue-task` 支持文本持续追加 |
| 已在用会话式事件协议，想统一代码风格 | Qwen-TTS-Realtime | `session.update` + `input_text` + `response.*`，与 Omni 事件风格接近 |
| 需要极低延迟且能自行保证句子完整性 | Qwen-TTS-Realtime 的 `commit` 模式 | 客户端显式提交，跳过服务端分段判断 |
| 文本一次性确定，只要分片收音频 | Sambert | 单向流式，实现最简单 |
| 需要精确句级时间戳做字幕对齐 | Sambert | `result-generated` 的 `output.sentence` 直接返回完整 `begin_time`/`end_time` |
| 多语种自动识别播报 | Qwen-TTS-Realtime | `language_type` 默认 `Auto`，可指定 10 种语种 |

**注意**：Qwen-Audio-TTS 与 CosyVoice 的事件字段几乎完全一致，多数 SDK 共用，切换时只需改 `model` 与匹配的 `voice`——这也是二者之间迁移成本最低的原因。

### 3.3 优先选 Omni Realtime

- **语音助手 / 陪伴对话 / 口语陪练**：需要自然轮次、可打断、低延迟的双向对话。
- **带视觉的实时交互**：摄像头看物讲解、屏幕内容问答、视频客服。
- **移动端 / 桌面端实时通话**：直接用 AOQ Client SDK，采集、编解码、传输、播放全包。
- **浏览器端语音对话**：WebRTC，音频轨收发语音、视频轨送画面、事件走 DataChannel。
- **希望一条连接搞定全部**：不想维护 ASR、LLM、TTS 三段编排与打断同步逻辑。

**协议再选型**：

| 场景 | 推荐协议 | 关键约束 |
| --- | --- | --- |
| 服务端到服务端、后端编排 | WebSocket | 支持 VAD 与 Manual 两种轮次模式；发图像事件前必须先发过至少一次音频输入事件 |
| 浏览器 / Web 前端 | WebRTC | **仅支持 VAD 自动划分轮次**，无法用 Manual；无专用 SDK |
| App / 桌面 / 嵌入式，弱网抗性要求高 | AOQ | SDK 覆盖七端；需 AppServer 换取 `sid`、`aoqTokenForClient`、`clientRelayEndpoints` 等 |

---

## 四、面向开发者的技术选型参考

### 4.1 决策路径

```
需要模型"理解并回话"吗？
├─ 不需要
│   ├─ 音频 → 文字  ⇒ Realtime ASR
│   └─ 文字 → 音频  ⇒ Realtime TTS
└─ 需要
    ├─ 必须逐字控制回复内容 / 已有自研对话大脑 / 需要强审计
    │   ⇒ ASR + 自有 LLM + TTS（三段式）
    └─ 追求自然对话、可打断、低首包延迟，或需要视觉输入
        ⇒ Omni Realtime
```

### 4.2 三段式链路 vs Omni 的权衡

| 对比项 | ASR + LLM + TTS | Omni Realtime |
| --- | --- | --- |
| 首包延迟 | 三段串行叠加，需自行做流式衔接与句切 | 端到端流式，链路更短 |
| 打断 / 轮次判定 | 需自建 VAD + 状态机 + 播放队列清空 | 内建 `server_vad` / `semantic_vad` / `semantic_vad_ec` |
| 回复内容可控性 | **最强**，LLM 输出可逐字审校、可插业务规则 | 靠 `instructions` 约束，注意是**整体替换**而非追加 |
| 副语言信息（语气、情绪、环境音） | ASR 转文字后丢失 | 模型直接消费音频，保留更多上下文 |
| 视觉输入 | 需另接视觉模型并自行融合 | 原生支持图像/视频帧 |
| 工程复杂度 | 高（三套协议、三套错误码、三套限流） | 中（一套事件协议，但需选传输通道） |
| 可观测与审计 | 每段文本可落库，链路清晰 | 需开启 `input_audio_transcription` 才拿到输入文本 |
| 供应商/模型替换灵活性 | 高，各段可独立替换 | 低，整体绑定 |

**混合方案（推荐做法）**：用 Omni 承载对话主链路，同时开启 `input_audio_transcription: {"model": "qwen3-asr-flash-realtime"}` 拿到用户输入转录用于落库与审计；固定话术、合规播报等确定性内容仍走 TTS 预生成缓存。这样既拿到自然对话体验，又补回了可观测性与成本可控性。

### 4.3 协议与工程落地要点

**Realtime TTS**

- 任务式必须**等到 `task-started` 之后**才能发 `continue-task`，抢跑是最常见的联调失败原因。
- `header.task_id` 由客户端生成 UUID，`continue-task` / `finish-task` 必须复用同一个值。
- `header.streaming`：任务式固定 `duplex`，Sambert 固定 `out`；Sambert **不支持** `continue-task` / `finish-task`。
- `voice` 必须与 `model` 匹配，跨系列复制配置容易报参数错误。
- 音频与元信息分离：`result-generated` 只给句子元信息，音频在二进制帧 / AOQ Audio Track（Qwen-TTS-Realtime 则在 `response.audio.delta` 的 base64 里）。
- 结束语义：发完 `finish-task` 后要**继续接收剩余音频**直到 `task-finished`，不要提前断连。

**Omni Realtime**

- 严格时序：`session.created` → `session.update` → **收到 `session.updated` 后**才开始发送输入。
- `audio.input.format` 与 `video.input.representation_compact` 必须在**首段音频之前**配置好，中途改无效。
- WebSocket 下发送图像事件前，必须已发送过至少一次音频输入事件。
- `instructions` 是整体替换语义，多轮追加系统提示需自行拼接全文。
- `voice` 与 `audio.output.voice` 同时存在时以后者为准，新接入直接用后者。
- WebRTC 的 Answer SDP 需**原样**返回浏览器；AOQ 可传 `clientIp` 以获得更优 Relay 接入点。
- **长期 API Key 只能放服务端**，浏览器/移动端一律用临时 Key 或 AppServer 代理鉴权。

**Realtime ASR**

- 目录页不可作为能力清单引用，所有结论回溯子文档。
- 入口标题（如 `Qwen-Audio-ASR-Streaming`）是文档名，**未必等于请求里的 `model` 值**。
- 「其他模型」是兜底入口，参数结构可能与前两类不兼容，切换入口需重新核对请求体。
- 目录可能随模型上下线调整，接入前确认链接与线上可用模型。

### 4.4 选型自检清单

- [ ] 业务真的需要「模型回话」吗？不需要就别上 Omni。
- [ ] 输出是否必须逐字可控 / 可审计？是则倾向三段式或 Omni + 转录。
- [ ] 客户端形态是什么？Web → WebRTC；App/桌面 → AOQ；后端 → WebSocket。
- [ ] 需要 Manual 轮次控制吗？需要则不能用 WebRTC。
- [ ] 音频格式与采样率在链路两端是否一致？TTS 默认 `mp3`/22050，Omni 默认 `pcm`，ASR 侧待核对——不一致就要重采样。
- [ ] 域名是否用对？Omni 新系列 WebSocket 必须走业务空间专属域名。
- [ ] 计费口径是否已在官方计费文档确认？本页所有计费项均为待核对。
- [ ] 是否做过长连接压测与断线重连、超时、错误码演练？

---

## 五、待核对项汇总

| 项目 | 状态 |
| --- | --- |
| ASR 的协议、端点、鉴权、模型 ID | 原始目录页未提供，需查子文档 |
| ASR 的音频格式、采样率、分片节奏、会话时长上限 | 待核对 |
| ASR 的 partial/final 字段、时间戳、标点、ITN、VAD 阈值 | 待核对（不代表已声明支持） |
| 三类 API 的计费单价、免费额度、限流 | 三篇原文均未提供，需查官方计费文档 |
| TTS 任务式模型的完整接入端点 | 汇总页未列全，见各子文档 |
| Sambert 完整时间戳字段与其余参数 | 原文在句级时间戳处截断，需查子文档 |
| Omni `semantic_vad_ec` 的完整行为差异 | 原文截断，需查客户端事件文档 |

> 本页基于三篇目录/汇总型文档整理，未做多子文档交叉校验。若子文档与本页在模型命名、入口数量或参数取值上不一致，**以子文档与线上实际可用模型为准**。

## 来源文档

- 实时语音识别（realtime-api-directory / realtime-asr-model-apis）· 官网：https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis
- 实时语音合成（realtime-api-directory / realtime-tts-model-apis）
- 实时多模态（realtime-api-directory / omni-realtime-api-directory）

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)


