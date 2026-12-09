# 语音合成与语音识别对比

百炼平台同时提供**语音合成（TTS, Text-to-Speech）**和**语音识别（ASR, Automatic Speech Recognition）**两大音频能力。两者在数据流向上互为逆过程——合成将文本转为音频，识别将音频转为文本——但在模型体系、接口设计、调用模式和计费逻辑上存在显著差异。本文从开发者视角出发，系统梳理两类 API 的关键维度，帮助团队在技术选型阶段快速定位适合自身场景的方案，避免集成过程中的常见误区。

---

## 核心概念对照

| 概念 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **数据流向** | 文本 → 音频 | 音频 → 文本 |
| **核心任务** | 将输入文本合成为自然流畅的语音 | 将输入音频转写为带时间戳的文字 |
| **质量衡量** | 自然度、音色相似度、韵律表现力 | 字错率（WER/CER）、时间戳精度、说话人分离准确率 |

---

## 关键维度对比

### 1. 输入与输出格式

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **输入内容** | 纯文本、SSML 标记文本、LaTeX 公式（`$...$` 包裹） | 音频文件（公网 URL 或 Base64 Data URI） |
| **输入格式要求** | UTF-8 字符串；SSML 需设置 `enable_ssml=true` | WAV、MP3、PCM 等；裸 PCM 需额外指定 `sample_rate` |
| **输出内容** | 音频文件（URL 或二进制流） | 结构化 JSON（含转写文本、词级时间戳等） |
| **输出音频/文本格式** | `mp3`（默认）、`pcm`、`wav`、`opus` | JSON 文本结果，可下载结果文件 |
| **采样率控制** | 可选 8000 / 12000 / 16000 / 22050（默认）/ 24000 / 44100 / 48000 Hz | 由输入音频决定；裸 PCM 需显式声明实际采样率 |

### 2. 支持模型一览

| 类别 | 模型系列 | 典型模型 ID | 特点 |
|---|---|---|---|
| **TTS** | Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` | 新一代合成引擎，支持系统/复刻/设计音色 |
| **TTS** | CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v2` 等 | 多版本迭代；v3.5 不支持系统音色，v2 仅支持复刻 |
| **TTS** | Qwen-TTS | `qwen3-tts-flash` | 走多模态生成端点，Java SDK 使用 `MultiModalConversation` 类 |
| **TTS** | MiniMax | `speech-2.8-hd`、`speech-02-turbo` 等 | 第三方模型，HD/Turbo 两档质量 |
| **ASR** | Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash` | 同步/流式短音频转写，词级时间戳，上下文增强 |
| **ASR** | Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步长录音转写，支持说话人分离 |
| **ASR** | Fun-ASR | `fun-asr` | 异步通用录音转写 |
| **ASR** | Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步/流式短音频转写（FunAudio 引擎） |
| **ASR** | Paraformer | `paraformer-v2` | 经典非实时转写，多语言支持 |
| **ASR** | 定制热词 | `speech-biasing` | 热词列表 CRUD 管理，提升专有词汇识别率 |

### 3. API 端点与调用模式

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **主要端点（Qwen-Audio / CosyVoice / Flash ASR）** | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer` | 同步：`POST .../api/v1/services/aigc/multimodal-generation/generation`；异步提交：`POST .../api/v1/services/audio/asr/transcription` |
| **备选端点（Qwen-TTS / MiniMax）** | `POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | — |
| **同步调用** | ✅ 一次返回完整音频 URL 或二进制数据 | ✅ Flash 系列一次返回转写结果 |
| **SSE 流式** | ✅ 通过 `X-DashScope-SSE: enable` 逐片返回音频字节 | ✅ Flash 系列逐步返回中间识别文本 |
| **异步任务** | ❌ 不支持 | ✅ Filetrans / Fun-ASR / Paraformer：提交 → 轮询 `task_id` → 下载结果 |
| **异步请求头** | — | `X-DashScope-Async: enable`（提交时必填） |
| **地域限制** | Qwen-Audio-TTS / CosyVoice 仅华北2（北京） | Flash 系列华北2（北京）；部分模型支持新加坡地域 |

> ⚠️ **端点混用风险**：TTS 中 Qwen-Audio-TTS / CosyVoice 使用业务空间专属域名，而 Qwen-TTS / MiniMax 仍使用 `dashscope.aliyuncs.com`。ASR 的 Flash 系列也使用专属域名但路径不同。集成时务必以对应模型文档为准，切勿跨系列套用端点。

### 4. SDK 支持矩阵

| SDK / 语言 | TTS（Qwen-Audio-TTS / CosyVoice） | TTS（Qwen-TTS） | TTS（MiniMax） | ASR（Flash 系列） | ASR（Filetrans / Fun-ASR / Paraformer） |
|---|:---:|:---:|:---:|:---:|:---:|
| **HTTP API** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Python** | ✅（≥ 2.0.1） | — | — | — | ✅ |
| **Java** | ✅（≥ 2.22.15，`HttpSpeechSynthesizer`） | ✅（≥ 2.19.0，`MultiModalConversation`） | — | — | ✅ |
| **C# / Ruby** | — | — | — | ✅ | ✅ |
| **Android / iOS / HarmonyOS** | — | — | — | ✅（WebSocket） | ✅（WebSocket） |
| **Node.js** | — | — | — | — | ✅（仅 Filetrans） |

> ⚠️ **Java SDK 类不可混用**：TTS 的 Qwen-Audio-TTS / CosyVoice 使用 `HttpSpeechSynthesizer`，而 Qwen-TTS 使用 `MultiModalConversation`，两者参数构建方式和回调机制完全不同。

### 5. 特色能力对比

| 能力 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **音色定制** | ✅ 系统音色、声音复刻、声音设计三类 | — |
| **SSML 标记** | ✅ 控制停顿、语速、发音等 | — |
| **LaTeX 公式朗读** | ✅ `$...$` 包裹自动处理 | — |
| **音量 / 码率调节** | ✅ `volume` [0,100]、`bit_rate`（opus） | — |
| **词级时间戳** | — | ✅ Flash 系列输出词级对齐信息 |
| **说话人分离** | — | ✅ Filetrans 系列支持 |
| **上下文增强** | — | ✅ 传入对话上下文提高专有名词准确率 |
| **定制热词** | — | ✅ 独立 CRUD 接口管理热词列表 |
| **多语言** | 取决于模型与音色 | ✅ Paraformer 等多语言模型 |

### 6. 计费方式概览

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **计量单位** | 通常按合成字符数或音频时长计费 | 通常按识别音频时长计费 |
| **流式 vs 非流式** | 同一请求，计费口径一致 | 同步与异步任务计费口径可能不同 |
| **免费额度** | 各模型系列可能有独立试用额度 | 各模型系列可能有独立试用额度 |

> 💡 具体单价和免费额度请查阅百炼控制台「费用中心」及各模型的计费说明页，本文不列出具体价格以避免时效性偏差。

---

## 适用场景建议

### 语音合成（TTS）典型场景

| 场景 | 推荐模型系列 | 理由 |
|---|---|---|
| **智能客服 / IVR 播报** | CosyVoice（flash 版） | 低延迟流式输出，适合实时对话场景 |
| **有声读物 / 长文朗读** | Qwen-Audio-TTS / CosyVoice（plus 版） | 高自然度，支持 SSML 精细控制韵律 |
| **品牌专属语音 / 数字人** | CosyVoice（复刻 / 设计音色） | 声音复刻可还原特定人声，声音设计可创造全新音色 |
| **教育课件 / 公式朗读** | Qwen-Audio-TTS | 原生支持 LaTeX 公式，无需预处理 |
| **快速原型 / 轻量集成** | Qwen-TTS / MiniMax | HTTP 直接调用，无需 SDK 依赖 |
| **多语种内容生产** | MiniMax（HD 系列） | 第三方模型可能在特定语种上有优势 |

### 语音识别（ASR）典型场景

| 场景 | 推荐模型系列 | 理由 |
|---|---|---|
| **实时字幕 / 语音助手** | Qwen-Audio-ASR（Flash） | 同步/流式低延迟，词级时间戳便于字幕对齐 |
| **会议录音转写** | Qwen-Audio-ASR-Filetrans | 异步处理长音频，说话人分离区分发言人 |
| **批量音视频归档** | Fun-ASR / Paraformer | 异步批量提交，适合后台流水线 |
| **医疗 / 法律等专业领域** | Flash + 定制热词 | 热词列表显著提升专业术语识别率 |
| **移动端语音输入** | Flash 系列（移动 SDK） | Android / iOS / HarmonyOS 原生 WebSocket SDK |
| **多语言转写** | Paraformer | 经典多语言支持 |

### TTS + ASR 联合场景

| 联合场景 | 组合方式 | 说明 |
|---|---|---|
| **语音对话机器人** | ASR（Flash）→ LLM → TTS（CosyVoice flash） | 端到端低延迟链路，流式 ASR + 流式 TTS 减少用户等待 |
| **语音内容审核** | ASR（Filetrans）→ 文本审核 → TTS 告警播报 | 先转写再分析，异常时合成语音通知 |
| **无障碍阅读辅助** | TTS 朗读 + ASR 语音指令 | 视障用户通过语音交互控制内容播放 |
| **语音克隆 + 验证** | TTS（复刻音色）→ ASR 回检 | 合成后用 ASR 转写验证内容一致性 |

---

## 开发者技术选型参考

### 选型决策流程

```
你的需求是什么？
├── 文本 → 音频（TTS）
│   ├── 需要自定义音色？
│   │   ├── 是 → CosyVoice（注意版本限制）
│   │   └── 否 → Qwen-Audio-TTS（功能最全）
│   ├── 需要流式输出？
│   │   ├── 是 → Qwen-Audio-TTS / CosyVoice（SSE）
│   │   └── 否 → 任意系列均可
│   └── 只用 HTTP、不想引入 SDK？
│       └── Qwen-TTS / MiniMax（端点和参数更简单）
│
└── 音频 → 文本（ASR）
    ├── 音频时长？
    │   ├── 短音频（< 数分钟）→ Flash 系列（同步/流式）
    │   └── 长录音（数十分钟~小时级）→ Filetrans / Fun-ASR / Paraformer（异步）
    ├── 需要说话人分离？
    │   └── 是 → Qwen-Audio-ASR-Filetrans
    ├── 需要专业术语高准确率？
    │   └── 是 → 任意 ASR + 定制热词
    └── 移动端集成？
        └── Flash / Filetrans 均有 Android / iOS / HarmonyOS SDK
```

### 集成注意事项

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


