# 实时语音识别与实时语音合成对比

## 背景与目的

百炼平台提供了两大类实时语音处理能力：**实时语音识别（Realtime ASR）** 和 **实时语音合成（Realtime TTS）**。两者分别解决"语音→文字"和"文字→语音"的转换需求，在智能客服、语音助手、会议转写、有声内容生产等场景中经常协同使用，但在技术协议、模型体系、接入方式和计费逻辑上存在显著差异。

本文旨在帮助开发者快速理解两类服务的核心区别，明确各自的能力边界与适用场景，从而在技术选型阶段做出合理决策。

---

## 核心维度对比

| 对比维度 | 实时语音识别（Realtime ASR） | 实时语音合成（Realtime TTS） |
|---|---|---|
| **数据流向** | 音频 → 文本（Speech-to-Text） | 文本 → 音频（Text-to-Speech） |
| **输入格式** | PCM / WAV 等原始音频流或分段音频消息 | 纯文本（PlainText），支持流式逐句提交或一次性提交 |
| **输出格式** | 识别文本（含中间结果与最终结果） | PCM、WAV、MP3（默认）、Opus 等音频流 |
| **支持模型系列** | Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message、其他 ASR 模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime、Sambert |
| **交互模式** | Streaming（持续流式）、Message（按消息粒度提交） | duplex（双向流式）、server_commit / commit（服务端/客户端触发）、out（单向输出） |
| **通信协议** | WebSocket 或 HTTP（视具体接口而定） | WebSocket（全系列支持）、AOQ（仅 Qwen-Audio-TTS / CosyVoice） |
| **API 端点风格** | 各子接口独立定义，需查阅对应文档 | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`（duplex/Sambert）；`wss://dashscope.aliyuncs.com/api-ws/v1/realtime`（Qwen-TTS-Realtime） |
| **地域覆盖** | 以各子接口文档为准 | 北京 + 新加坡（Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime）；仅北京（Sambert） |
| **音色/发音人体系** | 不涉及 | 系统音色、复刻音色、音色设计音色（Qwen-Audio-TTS / CosyVoice）；固定发音人绑定 model ID（Sambert） |
| **多语种支持** | 取决于具体 ASR 模型能力 | Qwen-TTS-Realtime 显式支持 10 种语言指定（Chinese、English、Japanese、Korean 等），默认 Auto 检测 |
| **时间戳能力** | 部分模型支持字级时间戳（需确认子文档） | Sambert 支持字级 + 音素级时间戳；其他系列视模型而定 |
| **移动端 SDK** | 需查阅各子接口文档 | Qwen-Audio-TTS / CosyVoice 共用双向流式移动端 SDK |
| **计费方式** | 通常按音频时长计费（具体规则见子文档） | 通常按合成字符数或音频时长计费（具体规则见子文档） |
| **典型延迟特征** | 流式模式下可实现数百毫秒级首字输出 | duplex 模式支持边输入边合成；commit 模式延迟最低但需客户端管理句子完整性 |

---

## 模型体系详细对照

### 实时语音识别模型

| 模型接口 | 交互特点 | 适用场景 |
|---|---|---|
| **Qwen-Audio-ASR-Streaming** | 持续输入音频流，实时返回识别结果 | 直播字幕、实时会议转写、语音助手连续对话 |
| **Qwen-Audio-ASR-Message** | 按消息粒度提交音频片段，获取对应结果 | 语音消息转文字、分段录音识别、离线音频批量处理 |
| **其他 ASR 模型** | 参数和行为可能与 Qwen-Audio 系列不同 | 特定语种、特定领域的识别需求 |

> ⚠️ ASR 目录页为索引性质，不包含具体请求参数、响应格式及并发限制，务必进入子文档获取完整规格。

### 实时语音合成模型

| 模型系列 | 代表型号 | 交互模式 | 流式输入 | AOQ | 核心特点 |
|---|---|---|---|---|---|
| **Qwen-Audio-TTS** | `qwen-audio-3.1-tts-flash/plus` | duplex | ✅ | ✅ | `_v3.1` 后缀音色，支持复刻与音色设计 |
| **CosyVoice** | `cosyvoice-v3-flash/plus` | duplex | ✅ | ✅ | 无版本后缀或 `_v3` 音色，与 Qwen-Audio-TTS 共享协议 |
| **Qwen-TTS-Realtime** | `qwen3-tts-flash-realtime` | server_commit / commit | ✅ | ❌ | 独立 Realtime API 协议，10 语种显式指定 |
| **Sambert** | `sambert-zhichu-v1` 等 | out | ❌ | ❌ | 传统拼接式，固定发音人，字级+音素级时间戳，仅北京 |

---

## 适用场景建议

### 选择实时语音识别（ASR）的场景

- **实时字幕与转写**：直播、会议、课堂等需要即时将语音转为文字的场景，优先选用 Streaming 模式。
- **语音消息处理**：IM 应用中的语音条转文字、客服录音质检等按段处理的场景，适合 Message 模式。
- **语音交互前端**：作为语音助手、智能硬件的"耳朵"，将用户语音指令转化为可处理的文本。
- **多模态理解前置**：配合大语言模型进行语音内容分析、摘要、翻译等下游任务。

### 选择实时语音合成（TTS）的场景

- **低延迟语音对话**：AI 助手、智能客服的实时语音回复，推荐 Qwen-Audio-TTS / CosyVoice 的 duplex 模式或 Qwen-TTS-Realtime 的 commit 模式。
- **长文本播报**：新闻朗读、有声书、导航播报等，可选用 plus 系列获得更高质量，或 Sambert 获取精确时间戳用于口型同步。
- **多语种内容生产**：面向国际化业务，Qwen-TTS-Realtime 提供显式语种控制，避免自动检测的不确定性。
- **个性化音色定制**：品牌专属声音、虚拟人配音等，Qwen-Audio-TTS / CosyVoice 支持复刻音色和音色设计。
- **移动端集成**：需要原生 SDK 支持的 App 场景，Qwen-Audio-TTS / CosyVoice 提供统一的双向流式移动端接口。

### ASR + TTS 联合使用的典型架构

```
用户语音 ──→ [Realtime ASR] ──→ 识别文本 ──→ LLM / 业务逻辑 ──→ 回复文本 ──→ [Realtime TTS] ──→ 语音播放
```

在此链路中，ASR 和 TTS 的延迟叠加直接影响端到端体验。建议：
- ASR 侧选用 Streaming 模式减少等待；
- TTS 侧选用 duplex 或 commit 模式实现边生成边播放；
- 两端均使用 WebSocket 保持长连接，避免重复握手开销。

---

## 开发者技术选型参考

### 1. 协议兼容性注意事项

| 要点 | 说明 |
|---|---|
| ASR 与 TTS 协议不互通 | ASR 的 Streaming/Message 协议与 TTS 的 duplex/Realtime/out 协议完全独立，不可混用 |
| TTS 内部协议也分阵营 | Qwen-Audio-TTS / CosyVoice / Sambert 使用 duplex/out 事件协议；Qwen-TTS-Realtime 使用独立的 Realtime API 协议（`session.update` / `input_text_buffer.append` 等），两者不兼容 |
| Sambert 不支持流式指令 | 对 Sambert 发送 `continue-task` 或 `finish-task` 会导致错误 |

### 2. 域名与鉴权差异

- **TTS duplex/Sambert** 已迁移至 `{WorkspaceId}` 专属域名，推荐使用新域名接入。
- **Qwen-TTS-Realtime** 仍使用旧域名 `dashscope.aliyuncs.com`，尚未迁移，开发时注意区分。
- **ASR** 端点以各子文档为准，可能采用不同的域名策略。
- 所有接口统一使用 `Authorization: Bearer <api_key>` 鉴权，握手阶段验证，失败返回 HTTP 401/403。

### 3. 选型决策流程

```
是否需要语音→文字？
  ├─ 是 → 实时 ASR
  │       ├─ 持续音频流？ → Qwen-Audio-ASR-Streaming
  │       └─ 分段/消息式？ → Qwen-Audio-ASR-Message
  └─ 否 → 是否需要文字→语音？
            ├─ 是 → 实时 TTS
            │       ├─ 需要流式输入 + 低延迟？ → Qwen-Audio-TTS / CosyVoice (duplex)
            │       ├─ 需要多语种显式控制？ → Qwen-TTS-Realtime
            │       ├─ 需要精确时间戳 + 固定发音人？ → Sambert
            │       └─ 需要移动端 SDK？ → Qwen-Audio-TTS / CosyVoice
            └─ 否 → 评估其他百炼平台能力
```

### 4. 关键提醒

- **文档层级意识**：ASR 和 TTS 的目录页均为索引，具体参数、限制、计费规则必须查阅子文档，切勿基于目录页做生产环境假设。
- **音色与模型绑定**：TTS 中音色 ID 须与模型匹配（如 `_v3.1` 音色只能用于 Qwen-Audio-TTS），跨系列使用会报错。
- **地域约束**：Sambert 仅限北京地域；海外业务需确认目标模型在新加坡节点的可用性。
- **采样率对齐**：ASR 输出的音频参数与 TTS 输入的音频格式需在联合使用时保持一致，避免重采样带来的质量损失和额外延迟。

---

## 相关文档导航

- 实时语音识别 API 目录：api/realtime-api-directory-realtime-asr-model-apis
- 实时语音合成 API 目录：api/realtime-api-directory-realtime-tts-model-apis
- Qwen-Audio-TTS 客户端事件：model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-client-events
- CosyVoice 客户端事件：model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis/cosyvoice-client-events
- Qwen-TTS-Realtime WebSocket 接入指南：model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models/qwen-tts-realtime-api-reference/interactive-process-of-qwen-tts-realtime-synthesis

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)


