# 语音合成与语音识别对比

## 背景与目的

百炼平台提供两大类语音能力：**语音合成（TTS）** 将文本转换为自然语音，**语音识别（ASR）** 将音频转写为文字。两者在数据流方向、模型体系、接口协议和计费逻辑上存在显著差异，但在实际业务中往往协同使用（如智能客服的"听→理解→说"闭环）。本文从开发者视角对两类 API 进行系统对比，帮助团队在技术选型阶段快速定位所需能力、理解接入差异，并做出合理的架构决策。

---

## 核心维度对比

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **数据流方向** | 文本 → 音频 | 音频 → 文本 |
| **输入格式** | 纯文本 / SSML / LaTeX；通过 `input.text` 传入 | 公网音频 URL 或 Base64 Data URI；通过 `input_audio.data` 或 `input.file_urls` 传入 |
| **输出格式** | 音频文件（mp3 / pcm / wav / opus），一次性返回链接或 SSE 流式音频块 | JSON 结构化文本（含时间戳、分句等），同步直接返回或异步下载结果文件 |
| **支持模型系列** | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax | Qwen-Audio-ASR、Fun-ASR、Paraformer、Qwen-ASR |
| **典型模型 ID** | `qwen-audio-3.1-tts-flash`、`cosyvoice-v3.5-plus`、`qwen3-tts-flash`、`speech-2.8-hd` | `qwen-audio-3.1-asr-flash`、`fun-asr`、`paraformer-v2`、`qwen-audio-3.1-asr-flash-filetrans` |
| **调用模式** | 同步（一次返回完整音频）/ SSE 流式（逐块推送音频） | 同步 / SSE 流式（短音频）；异步提交 + 轮询（长音频 Filetrans） |
| **主要 API 端点** | TTS 专用：`/api/v1/services/audio/tts/SpeechSynthesizer`；多模态生成：`/api/v1/services/aigc/multimodal-generation/generation` | 多模态生成：`/api/v1/services/aigc/multimodal-generation/generation`；异步转写：`/api/v1/services/audio/asr/transcription` |
| **域名与地域** | Qwen-Audio-TTS / CosyVoice 限华北2（北京），推荐 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；Qwen-TTS / MiniMax 仍用 `dashscope.aliyuncs.com` | 统一使用 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（移动端 SDK 走 WebSocket） |
| **SDK 覆盖** | HTTP API（全系列）、Java SDK、Python SDK（Qwen-Audio-TTS / CosyVoice） | HTTP API（全系列）、Python / Java / C# / Ruby / Node.js SDK；Android / iOS / HarmonyOS 移动端 SDK |
| **流式控制头** | `X-DashScope-SSE: enable` | 同步：`X-DashScope-SSE: enable`；异步：`X-DashScope-Async: enable` |
| **音色 / 热词定制** | 系统音色、声音复刻、声音设计三类；`voice` 须与 `model` 匹配 | 定制热词（`speech-biasing` CRUD）；对话上下文 `input.context` 提升专有词汇准确率 |
| **关键可调参数** | `format`、`sample_rate`、`volume`、`rate`（语速）、`pitch`（音调）、`seed`（可复现）、`instruction`（情感/方言控制） | `input_audio.data`（音频源）、`input.context`（上下文）、`file_urls`（批量文件）、任务状态轮询 |
| **结果有效期** | 音频链接即时可用（具体时效视存储策略） | 异步转写结果 `transcription_url` 有效期 **24 小时** |
| **计费方式** | 按合成字符数计费（不同模型单价不同） | 按音频时长计费（同步/异步模型单价可能不同） |
| **典型延迟特征** | Flash 系列低延迟，适合实时交互；HD 系列音质优先 | Flash 系列低延迟；Filetrans / Paraformer 适合离线批处理，延迟取决于音频长度 |

---

## 接口协议差异详解

### 请求结构对比

**语音合成**的请求体以文本为核心：

```json
{
  "model": "cosyvoice-v3.5-plus",
  "input": {
    "text": "欢迎使用百炼平台",
    "voice": "longxiaochun"
  },
  "parameters": {
    "format": "mp3",
    "sample_rate": 24000,
    "rate": 1.0
  }
}
```

**语音识别（同步）**的请求体以音频为核心，采用 messages 结构：

```json
{
  "model": "qwen-audio-3.1-asr-flash",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {"input_audio": {"data": "https://example.com/audio.wav"}},
          {"input_text": "这是一段关于云计算的技术讨论"}
        ]
      }
    ]
  }
}
```

**语音识别（异步）**则提交文件 URL 列表：

```json
{
  "model": "qwen-audio-3.1-asr-flash-filetrans",
  "input": {
    "file_urls": ["https://example.com/long-recording.wav"]
  }
}
```

### 响应模式对比

| 模式 | TTS 行为 | ASR 行为 |
|---|---|---|
| 同步 | 返回完整音频文件 URL 或 Base64 | 直接返回识别文本 JSON |
| SSE 流式 | 逐块推送音频二进制数据，可边收边播 | 逐步返回中间识别结果，适合实时字幕 |
| 异步 | 不适用 | 返回 `task_id`，需轮询 `/api/v1/tasks/{task_id}` 获取状态，完成后下载结果 |

---

## 适用场景建议

### 语音合成（TTS）典型场景

| 场景 | 推荐模型 | 理由 |
|---|---|---|
| 智能客服 / 语音助手实时应答 | Qwen-Audio-TTS Flash / CosyVoice Flash | 低延迟，SSE 流式可边合成边播放 |
| 有声读物 / 播客批量生产 | CosyVoice Plus / MiniMax HD | 高音质，支持丰富音色和情感控制 |
| 品牌专属声音 | CosyVoice（声音复刻） | 支持自定义音色克隆，保持品牌一致性 |
| 多语言 / 方言内容 | Qwen-Audio-TTS（`instruction` + `language_hints`） | 指令控制方言与情感，灵活度高 |
| 数学公式 / 技术文档朗读 | Qwen-Audio-TTS / CosyVoice（LaTeX + SSML） | 原生支持 LaTeX 和 SSML 标记 |

### 语音识别（ASR）典型场景

| 场景 | 推荐模型 | 理由 |
|---|---|---|
| 实时语音转文字 / 直播字幕 | Qwen-Audio-ASR Flash / Fun-ASR-Flash | 同步 + SSE 流式，低延迟返回中间结果 |
| 会议录音 / 长音频离线转写 | Qwen-Audio-ASR-Filetrans / Paraformer | 异步模式，支持长文件，无需保持连接 |
| 移动端语音输入 | Qwen-Audio-ASR（Android/iOS/HarmonyOS SDK） | 原生移动端 SDK，WebSocket 连接 |
| 专业领域（医疗/法律/金融） | Qwen-Audio-ASR + 定制热词 / 上下文 | `speech-biasing` 热词表和 `input.context` 显著提升专业术语准确率 |
| 多语言混合识别 | Qwen-ASR（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)） | 兼容生态，便于已有 OpenAI 集成迁移 |

### TTS + ASR 联合场景

| 场景 | 架构建议 |
|---|---|
| 智能外呼 / IVR | ASR Flash（听）→ LLM（理解）→ TTS Flash（说），全链路流式以降低端到端延迟 |
| 语音翻译 | ASR（源语言识别）→ 翻译模型 → TTS（目标语言合成） |
| 无障碍阅读辅助 | TTS 将网页/文档转为语音；ASR 将用户语音指令转为操作命令 |
| 语音质检 | ASR Filetrans 批量转写客服录音 → NLP 分析 → TTS 生成质检报告语音摘要 |

---

## 技术选型决策参考

### 第一步：确定数据流方向

```
需要"文字变声音"？ → 语音合成（TTS）
需要"声音变文字"？ → 语音识别（ASR）
两者都需要？       → 分别选型，关注端到端延迟
```

### 第二步：确定实时性要求

| 实时性需求 | TTS 选择 | ASR 选择 |
|---|---|---|
| 实时交互（< 500ms 首包） | Flash 系列 + SSE 流式 | Flash 系列 + SSE 流式 |
| 准实时（秒级） | Plus / HD 系列同步调用 | 同步调用 |
| 离线批处理 | 同步调用，批量提交 | Filetrans / Paraformer 异步模式 |

### 第三步：确定集成方式

| 集成环境 | TTS 可用方案 | ASR 可用方案 |
|---|---|---|
| 后端服务（Python/Java） | HTTP API / Python SDK / Java SDK | HTTP API / Python SDK / Java SDK |
| 前端 / Node.js | HTTP API | HTTP API / Node.js SDK |
| 移动端（Android/iOS） | HTTP API（无原生 SDK） | 原生移动端 SDK（WebSocket） |
| 已有 OpenAI 生态 | 不直接兼容 | Qwen-ASR 提供 OpenAI 兼容端点 |

### 第四步：关注限制与注意事项

- **TTS 音色绑定**：`voice` 必须与 `model` 匹配；CosyVoice v3.5 系列不支持系统音色，v2 不支持声音设计。切换模型时需重新创建或选择音色。
- **ASR 结果时效**：异步转写结果下载链接仅 24 小时有效，务必及时持久化。
- **地域约束**：Qwen-Audio-TTS 和 CosyVoice 仅限华北2（北京）地域；ASR 移动端 SDK 同样指向北京域名。跨地域部署需考虑网络延迟。
- **采样率一致性**：TTS 输出的 `sample_rate` 应与下游播放器或 ASR 输入要求对齐，避免重采样开销。HTTP API 支持 12000 Hz 但部分 SDK 文档未列出，集成时以实际测试为准。
- **AIGC 标识**：TTS 支持 `enable_aigc_tag` 在音频中嵌入隐性标识，合规场景建议开启。

---

## 总结

语音合成与语音识别是百炼语音能力的两翼，前者解决"让机器开口说话"，后者解决"让机器听懂人话"。两者共享统一的鉴权体系和部分端点路径，但在请求结构、响应模式、SDK 覆盖和计费维度上各有特点。开发者应根据业务的数据流方向、实时性要求和集成环境，分别选择最合适的模型系列与调用模式，并在联合使用时重点关注端到端延迟和音频格式的一致性。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


