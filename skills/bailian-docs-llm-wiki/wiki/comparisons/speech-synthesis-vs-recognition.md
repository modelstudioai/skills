# 语音合成与语音识别对比

## 背景与目的

百炼平台提供两大类语音能力：**语音合成（TTS）**将文本转换为音频，**语音识别（ASR）**将音频转换为文本。两者在数据流方向、模型体系、API 协议和计费逻辑上存在本质差异，但在实际业务中经常组合使用（如智能客服、语音助手、有声内容生产等）。本文从开发者视角对两类能力进行系统对比，帮助技术团队在选型阶段快速定位适合自身场景的模型系列与接入方式。

---

## 核心维度对比

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| **数据流方向** | 文本 → 音频 | 音频 → 文本 |
| **输入格式** | 纯文本 / SSML / LaTeX；通过 `input.text` 传入 | 公网音视频 URL 或 Base64 Data URI（`data:audio/wav;base64,...`）；通过 `input.messages` 或 `input.file_urls` 传入 |
| **输出格式** | 音频文件（mp3 / pcm / wav / opus）或音频下载 URL；可选字级时间戳 | 转写文本 JSON（含词级时间戳）；异步模式返回 `transcription_url` 指向的结果文件 |
| **支持模型系列** | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax | Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR / Fun-ASR-Flash、Qwen-ASR、Paraformer |
| **调用模式** | 同步 HTTP（一次返回完整音频）或 SSE 流式（逐块接收音频） | 同步 HTTP / SSE 流式（Flash 类）；异步「提交-轮询」（Filetrans / Fun-ASR / Paraformer）；OpenAI 兼容（Qwen-ASR） |
| **主要 API 端点** | ① `{WorkspaceId}.cn-beijing.maas.aliyuncs.com/.../tts/SpeechSynthesizer`（Qwen-Audio-TTS / CosyVoice）<br>② `dashscope.aliyuncs.com/.../multimodal-generation/generation`（Qwen-TTS / MiniMax） | ① `.../multimodal-generation/generation`（同步 Flash 类）<br>② `.../audio/asr/transcription`（异步 Filetrans 类）<br>③ `/compatible-mode/v1/chat/completions`（Qwen-ASR OpenAI 兼容） |
| **服务端 SDK 覆盖** | Java（≥ 2.22.15）、Python（≥ 2.0.1）——仅 Qwen-Audio-TTS / CosyVoice | Python、Java、Node.js、C#、Ruby——覆盖范围因模型而异；移动端另有 Android / iOS / HarmonyOS SDK |
| **自定义能力** | 音色复刻、音色设计（CosyVoice / Qwen-Audio-TTS）；情感控制（MiniMax）；指令控制与热词纠音（Qwen-Audio-TTS） | 定制热词管理接口；对话上下文增强（`input.context`）；说话人分离（`diarization_enabled`） |
| **地域限制** | Qwen-Audio-TTS / CosyVoice 仅华北2（北京）；Qwen-TTS / MiniMax 另提及新加坡 | 异步类主要华北2（北京）；Qwen-ASR 美国地域不支持 OpenAI 兼容模式 |
| **典型延迟特征** | 同步模式等待全部合成完成后返回；SSE 模式首包延迟较低，适合播放侧边合成边播 | Flash 同步类秒级返回；Filetrans 异步类取决于音频时长，需轮询等待 |
| **计费粒度（参考）** | 按合成字符数计费（具体单价因模型而异） | 按音频时长计费（具体单价因模型而异） |

---

## 模型系列细分对比

### 语音合成侧

| 模型系列 | 核心优势 | 适用偏好 |
| --- | --- | --- |
| **Qwen-Audio-TTS** | 多语种与方言、指令控制（`instruction`）、热词纠音（`hot_fix`）、SDK 完善 | 需要精细控制发音、多方言场景 |
| **CosyVoice** | 音色复刻与设计、字级时间戳、AIGC 隐性标识 | 品牌专属音色、有声读物逐字对齐 |
| **Qwen-TTS** | 轻量接入、`language_type` 指定语言 | 快速集成、对音色定制无强需求 |
| **MiniMax** | 情感控制（`emotion`）、混合音色（`timbre_weights`）、文本规范化 | 情感丰富的播报、角色配音 |

### 语音识别侧

| 模型系列 | 核心优势 | 适用偏好 |
| --- | --- | --- |
| **Qwen-Audio-ASR（Flash）** | 同步低延迟、上下文增强、词级时间戳 | 实时交互、短音频即时转写 |
| **Fun-ASR-Flash** | 同步低延迟、轻量调用 | 短句识别、嵌入式设备 |
| **Qwen-ASR** | OpenAI 兼容协议、DashScope 双通道 | 已有 OpenAI 生态的团队无缝迁移 |
| **Qwen-Audio-ASR-Filetrans** | 异步长音频、说话人分离 | 会议录音、长视频转写 |
| **Fun-ASR / Paraformer** | 异步批量、SDK 覆盖广（含 Node.js） | 大批量离线转写、多语言栈团队 |

---

## 适用场景建议

### 优先选择语音合成（TTS）的场景

- **有声内容生产**：新闻播报、有声书、课件朗读——推荐 CosyVoice（字级时间戳便于字幕对齐）或 Qwen-Audio-TTS（方言支持）。
- **智能客服 / IVR 播报**：将动态生成的回复文本实时转为语音——推荐 Qwen-TTS（轻量快速）或 MiniMax（情感自然）。
- **品牌音色定制**：企业专属虚拟代言人——推荐 CosyVoice 音色复刻 / 设计功能。
- **多角色对话合成**：小说演播、游戏 NPC 配音——推荐 MiniMax 混合音色 + 情感控制。

### 优先选择语音识别（ASR）的场景

- **实时语音交互**：语音助手、语音搜索——推荐 Qwen-Audio-ASR Flash 或 Fun-ASR-Flash（同步低延迟）。
- **会议纪要 / 长录音转写**：小时级音频、多人发言——推荐 Filetrans 异步类（支持说话人分离）。
- **字幕生成**：视频后期制作——推荐 Paraformer 或 Fun-ASR（词级时间戳 + 批量处理）。
- **已有 OpenAI 工作流迁移**：团队已使用 Whisper API 格式——推荐 Qwen-ASR OpenAI 兼容模式，改动最小。

### TTS + ASR 组合场景

| 组合场景 | TTS 选型建议 | ASR 选型建议 |
| --- | --- | --- |
| 智能语音客服 | Qwen-TTS / MiniMax（低延迟 + 情感） | Qwen-Audio-ASR Flash（同步即时） |
| 语音翻译管线 | Qwen-Audio-TTS（多语种输出） | Qwen-Audio-ASR Flash（源语言识别） |
| 有声书 + 字幕双向校验 | CosyVoice（字级时间戳） | Paraformer（词级时间戳比对） |

---

## 技术选型决策参考

### 1. 确定数据流方向

```
用户输入是文本？ → TTS
用户输入是音频？ → ASR
两者皆有？       → 组合管线，分别选型
```

### 2. 确定延迟要求

| 延迟要求 | TTS 推荐 | ASR 推荐 |
| --- | --- | --- |
| 首包 < 1s，边合成边播 | SSE 流式（Qwen-Audio-TTS / CosyVoice） | — |
| 端到端 < 3s | Qwen-TTS 同步 | Flash 同步类 |
| 可接受分钟级等待 | 任意同步模型 | Filetrans 异步类 |

### 3. 确定 SDK 与协议约束

- **仅 Java / Python 后端**：TTS 侧 Qwen-Audio-TTS / CosyVoice SDK 成熟；ASR 侧几乎所有模型均有覆盖。
- **Node.js / C# / Ruby 后端**：TTS 侧目前无官方 SDK，需直接调用 HTTP API；ASR 侧 C# / Ruby 覆盖较全，Node.js 仅 Filetrans。
- **移动端（Android / iOS / HarmonyOS）**：ASR 提供专用 SDK；TTS 暂无移动端 SDK，需自行封装 HTTP 调用。
- **OpenAI 兼容协议**：仅 ASR 侧 Qwen-ASR 支持；TTS 侧无此协议。

### 4. 确定地域部署

- 华北2（北京）：TTS 与 ASR 均完整支持，推荐作为默认部署地域。
- 新加坡 / 美国：部分模型可用但功能受限，接入前务必核实对应模型文档中的地域说明。

### 5. 关注易混淆点

| 易混淆项 | 说明 |
| --- | --- |
| 端点路径相似 | TTS 的 Qwen-TTS / MiniMax 与 ASR 的 Flash 类共用 `multimodal-generation/generation` 路径，但请求体结构完全不同（TTS 用 `input.text`，ASR 用 `input.messages`），不可混用 |
| SDK 类名差异 | TTS 用 `HttpSpeechSynthesizer`；Qwen-TTS Java 示例用 `MultiModalConversation`；ASR 各模型有独立类，切勿跨系列混用 |
| 域名迁移 | Qwen-Audio-TTS / CosyVoice 已迁移至业务空间专属域名；Qwen-TTS / MiniMax / 部分 ASR 仍使用 `dashscope.aliyuncs.com`，以各模型文档为准 |
| 异步 vs 流式 | TTS 的 SSE 是"流式输出音频块"；ASR 的异步是"提交任务后轮询结果"，两者概念不同 |

---

## 总结

语音合成与语音识别是方向相反但高度互补的两类能力。选型时应首先明确数据流方向和延迟要求，再根据 SDK 覆盖、地域限制、自定义能力等约束缩小候选范围。对于需要同时使用两者的复合场景，建议分别独立选型后通过业务层编排串联，避免在协议层面强行统一带来的复杂度。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


