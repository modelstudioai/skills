# model experience speech and audio

百炼平台的语音与音频能力覆盖「语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成、语音转语音（S2S）」六条产品线，统一通过 DashScope SDK 或 HTTP/WebSocket 接口调用。本文面向开发者，汇总各能力的模型选型、关键参数、接入方式与已知限制，便于快速定位到对应的详细文档。所有示例默认使用华北2（北京）地域的业务空间专属域名。

## 能力总览

| 能力 | 典型场景 | 入口文档 |
| --- | --- | --- |
| 语音识别 | 实时字幕、会议记录、录音转写 | [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) |
| 语音合成 | 语音助手、有声书、播报 | [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) |
| 音频理解 | 提示词驱动的转写、翻译、音频问答 | [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) |
| 音频打标 | 异步全要素标注、音轨分离 | [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) |
| 音频生成 | 多人对话、播客、带音效的场景音 | [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) |
| 语音转语音 | 端到端语音对话、同声传译 | [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) |

## 通用接入约定

- 在控制台获取 API Key 并配置环境变量 `DASHSCOPE_API_KEY`。
- HTTP 域名：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`；WebSocket 域名：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`。`{WorkspaceId}` 需替换为同地域的业务空间 ID。
- SDK：Python `dashscope>=2.0.1`；Java SSML 场景需 `2.20.3` 及以上。
- 流式开关：HTTP 用请求头 `X-DashScope-SSE: enable|disable`；异步任务用 `X-DashScope-Async: enable`，随后轮询 `GET /api/v1/tasks/{task_id}`。

## 语音识别（ASR）

### 模型选型

| 输入方式 | 场景 | 模型 | 结果返回 |
| --- | --- | --- | --- |
| 实时 | 会议、字幕等持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 中间结果 + 最终结果 |
| 实时 | 输入法、语音消息等短段输入 | `qwen-audio-3.1-asr-flash-message` | 默认仅句子最终结果，可分别开启中间结果与文本润色 |
| 非实时 | ≤5 分钟短音频 | `qwen-audio-3.1-asr-flash` | 同步返回，可选 SSE 流式 |
| 非实时 | 长录音、后台转写 | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务，完成后下载结果文件 |

调用细节分别见 [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) 与 [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md)。

### 关键参数

- `model`、`input.messages[].content[].input_audio.data`：音频 URL 或 Base64 Data URI。
- `parameters.format`（如 `wav`）、`parameters.sample_rate`（如 `16000`）。
- `parameters.vocabulary`：即时热词，JSON 对象，键为热词文本（string），值为权重（integer，示例用 4）。
- 预编译热词：先创建热词列表（词语 + 权重 + 可选语种），请求中引用列表 ID，适合跨请求复用。
- 上下文增强：把对话历史或业务说明作为上下文消息随音频传入，无需逐词设权重。

三种优化方式的取舍见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### 其他能力与限制

- 文本润色（整理语气词、重复、自我纠正）：`qwen-audio-3.1-asr-flash-message` 与 `qwen-audio-3.1-asr-flash` 原生支持。
- 说话人分离、字词级时间戳、敏感词过滤：非实时链路提供，具体以模型支持范围为准。
- 长音频异步转写：单文件时长 ≤12 小时、大小 ≤2 GB。
- 连接复用：`run-task` → `task-started` → 发送音频 → `finish-task` → `task-finished`，同一连接可用新 `task_id` 串行发起下一个任务，**不可并行**。Qwen3-ASR-Realtime 使用会话协议，会话结束需主动断连。详见 [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md)。

音频预处理推荐 FFmpeg 统一为 16 kHz、16-bit、单声道：

```bash
ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav
# 无 WAV 头的裸 PCM（部分 SDK 示例使用）
ffmpeg -i input.mp3 -ac 1 -ar 16000 -c:a pcm_s16le -f s16le asr-example.pcm
```

> **注意**：不同文档中 `sample_rate` 的取值类型不一致——[非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) 的 cURL 示例写作字符串 `"16000"`，而 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) 写作整数 `16000`。以对应 API 参考的参数类型为准，建议统一使用整数。

## 语音合成（TTS）

### 模型与合成方式

| 需求 | 推荐模型 |
| --- | --- |
| 低延迟交互（语音助手、客服） | `qwen-audio-3.1-tts-flash` |
| 音质与表现力（有声书、配音） | `qwen-audio-3.1-tts-plus` |

| 合成方式 | 文本输入 | 音频输出 |
| --- | --- | --- |
| 非流式 | 一次完整文本 | 合成完成后返回完整音频 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 |

HTTP 一次提交完整文本走 [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md)（`POST /api/v1/services/audio/tts/SpeechSynthesizer`）；分段/持续输入走 [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)（WebSocket）。

### 关键参数

- `input.text`、`input.voice`、`input.format`（`wav`/`mp3`/`pcm`/`opus`）、`input.sample_rate`（最高 48 kHz，示例常用 24000）。
- `instruction`：自然语言指令控制语速、情感、方言（例如 `请讲上海话。`）。
- 情感与富语言标签：直接插入文本中。
- `enable_ssml: true`：启用 SSML（HTTP/WebSocket）。
- 语速、语调、音量、码率可调，取值范围以对应 API 参数说明为准。

### 音色

- 系统音色分模型维护，见 [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)（如 `longanhuan_v3.1`、`longanlingxin_v3.1`）、[CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)（如 `longanyang`、`longanhuan_v3`）、[Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md)（如 `Cherry`、`Serena`，用于 `qwen3-tts-flash-realtime`）。
- 自定义音色：[音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) 用音频样本创建；[音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) 用文字描述（`voice_prompt` + `preview_text`）创建并返回预览音频。两者均需指定 `target_model`，返回的 `voice_id` 填入 `voice`。

> **注意**：`voice` 必须属于当前 `model` 支持的音色列表，复刻/设计音色在创建时绑定 `target_model`，**不能跨模型复用**；不匹配时返回 `InvalidParameter`（如 `Engine error [411]: TTS speak operation failed`）。需要多个模型使用同一声音时，须为每个模型分别创建音色。

> **注意**：`cosyvoice-v3.5-flash` 与 `cosyvoice-v3.5-plus` **不提供系统音色**，必须先复刻或设计音色后再合成。

### SSML 与 LaTeX

- SSML 支持模型：`qwen-audio-3.1-tts-plus/flash`、`qwen-audio-3.0-tts-plus/flash`、`cosyvoice-v3.5-flash/plus`、`cosyvoice-v3-flash/plus`、`cosyvoice-v2`；仅复刻音色及列表中标注支持 SSML 的系统音色可用。
- 文本必须包裹在 `<speak></speak>` 中，可并列不可嵌套；XML 特殊字符需转义。
- SSML **必须一次提交完整文本**，不支持分段输入；WebSocket 下只允许发送一次 `continue-task`。
- LaTeX 公式朗读仅 CosyVoice 系列支持，且仅中文；不支持 Markdown 数学代码块。详见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

### 工程要点

- WebSocket：收到 `task-started` 后再顺序发送文本；文本发完必须发 `finish-task` 并等待 `task-finished`，否则音频可能不完整。
- HTTP 非流式：从 `output.audio.url` 下载，**URL 有效期 24 小时**；SSE 流式：`output.audio.data` 为 Base64 片段，按序解码追加。
- 流式 WAV 的文件头可能不反映最终长度，需要精确时长时另行统计。
- 更多见 [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md)。

## 音频理解与音频打标

**音频理解**（`qwen-audio-3.1-understanding`）走多模态生成接口 `/api/v1/services/aigc/multimodal-generation/generation`，通过提示词控制行为：语音转写（ASR）、分角色转写（SD）、语音翻译（S2TT）、音频问答与内容描述（AU）。提示词中可显式声明「方言处理方式 / 是否文本润色 / 是否归一化 / 指定输出语种」，参数含 `sample_rate`、`incremental_output`。

**音频打标**（`qwen-audio-3.1-captioner`）为异步任务，接口 `/api/v1/services/audio/asr/transcription`，请求头带 `X-DashScope-Async: enable`：

- 输入：`input.file_url`（公网可下载的音视频 URL，每次一个）；`parameters.channel_id` 指定声道。
- 限制：文件 ≤2 GB、时长 ≤5 分钟、采样率 ≥8 kHz；支持 aac/amr/flac/m4a/mp3/mp4/mov/ogg/opus/wav/webm 等格式；语种支持中、英、日、韩、法、德、西。
- 输出：毫秒级时间戳、说话人、音效与背景声、整段场景描述；单声道录音可做音轨分离，结果保存在同一多声道 WAV 中。

> **注意**：[音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) 中的 `qwen-audio-turbo` / `qwen-audio-turbo-latest` 属于旧版模型，**仅供免费体验，额度用尽后不可调用且不支持付费**，仅限北京地域；生产场景请改用 `qwen-audio-3.1-understanding` 或 Qwen-Omni。该文档的上下文/计费口径不适用于新模型。

## 音频生成

通过文本描述（可带参考音频）一次生成语音、音效与环境音，适合播客、多人对话、广播剧等完整声音场景。提示词写法要点：

- 先声明场景与背景声（如「播客节目，两位主播闲聊」「背景声：窗外细雨轻敲玻璃」）。
- 为每个说话人标注性别、年龄、音色特质、语速与风格。
- 在台词前后描述语气变化、停顿、重音与非语言声音（笑声、吸气声等）。
- 同一提示词多次生成结果可能不同。仅需固定文本转人声时，优先使用 TTS。

## 语音转语音（S2S）

S2S 单模型端到端处理，延迟低且能感知语调与情绪；若需为各环节分别选型，则走 ASR + LLM + TTS 的 Pipeline 路线。

| 场景 | 推荐模型 | API |
| --- | --- | --- |
| 语音助手 / 客服对话、语义 VAD + Function Calling | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 对话中委派任务、工具执行期间继续说话 | `qwen-audio-3.1-live` | Realtime API |
| 同声传译 / 直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音 / 播客翻译（文件模式） | `qwen3-livetranslate-flash` | Chat Completions |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API |

**Qwen-Audio-Realtime 要点**（见 [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md)）：

- 事件驱动：`session.update` → `input_audio_buffer.append` → `response.audio.delta` / `response.done`。
- 音频规格：输入 PCM 16 kHz / 16 bit / 单声道；输出 PCM 24 kHz / 16 bit / 单声道。
- 交互模式：`server_vad`（声学 VAD）、`smart_turn` / `smart_turn_v2`（语义轮次，推荐 v2）、push-to-talk（手动）。语义轮次下无意义附和声不打断对话，并支持传入目标说话人音频做说话人增强。
- 语种指定：`session.input_audio_transcription.language`、`session.output_audio.language`（后者仅作用于 TTS，不保证生效，也不改变回复文本语种）。
- 支持 Function Calling、联网搜索、对话上下文管理、系统音色与复刻音色。
- 接入协议：WebSocket / WebRTC / AOQ；客户端弱网、回声消除场景优先 AOQ。

**Qwen-Audio-Live 要点**（见 [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)）：前台模型持续对话，任务通过 `delegation` 委派——`client` 模式由应用处理并回传结果，Responses 模式由百炼调用后台模型处理。连接示例：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live`，会话内 `session.model` 指定会话模型，`turn_detection.type` 可设为 `duplex`。

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 虽仍可用，但**后续不再维护**，存量应用应尽快迁移到 `/api-ws/v1/live`。

## 限制与注意事项汇总

1. **地域绑定**：语音相关模型示例均基于华北2（北京）业务空间专属域名，API Key、WorkspaceId 与域名地域必须一致；部分音色仅在特定地域可用（如 `longanhuan_v3` 仅北京）。
2. **音色与模型强绑定**：系统音色不可跨模型混用，复刻/设计音色绑定 `target_model`。
3. **文本语言需匹配音色**：`text` 语种应在所选音色支持范围内，否则发音异常。
4. **SSML 不支持分段输入**，与双向流式互斥。
5. **异步结果与 URL 时效**：TTS 非流式音频 URL 有效期 24 小时；ASR/打标异步结果需及时下载。
6. **连接不可并行复用**：同一 WebSocket 连接同一时刻只跑一个任务；结束通知（`finish-task`）不可省略。
7. **输入规格先校验**：用 `ffprobe` 确认容器、编码、采样率与声道，8 kHz 电话音频需选择匹配的模型与采样率。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)


