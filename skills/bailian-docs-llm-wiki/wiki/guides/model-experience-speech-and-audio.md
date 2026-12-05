# model experience speech and audio

百炼平台的语音与音频能力覆盖语音识别（ASR）、语音合成（TTS）、音频打标、音频生成和语音转语音（S2S）五大方向，均通过 DashScope SDK 或 HTTP/WebSocket API 调用。各方向按"实时流式"与"非实时文件"两种模式提供不同模型，开发者可根据延迟要求、输入方式和业务场景选型。本文汇总模型清单、关键参数、调用方式和使用限制，便于快速接入。

## 功能总览

| 方向 | 说明 | 入口文档 |
| --- | --- | --- |
| 语音识别 | 音视频转文本，支持实时/非实时、多语言方言、热词、说话人分离 | [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) |
| 语音合成 | 文本转语音，支持系统音色、音色复刻/设计、SSML、情感控制 | [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) |
| 音频打标 | 异步提取语音、音效、背景声及场景描述，支持音轨分离 | [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) |
| 音频生成 | 通过提示词一次生成语音+音效+环境音的完整声音场景 | [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) |
| 语音转语音 | 端到端语音对话、同传翻译，低延迟且保留语调情绪信息 | [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) |

## 语音识别（ASR）

### 模型选型

推荐使用 Qwen-Audio 3.1 系列：

| 类型 | 模型 | 适用场景 | 结果返回 |
| --- | --- | --- | --- |
| 实时-持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 会议记录、实时字幕 | 中间结果 + 最终结果 |
| 实时-短段输入 | `qwen-audio-3.1-asr-flash-message` | 输入法、语音消息 | 默认句子最终结果，可开启中间结果和润色 |
| 非实时-短音频 | `qwen-audio-3.1-asr-flash` | ≤5 分钟录音文件 | 同步返回，可选 SSE 流式输出 |
| 非实时-长音频 | `qwen-audio-3.1-asr-flash-filetrans` | 长录音异步转写 | 提交任务后下载结果文件 |

### 关键参数与调用方式

- **实时**：WebSocket 协议（`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`），通过 DashScope SDK 的 `Recognition` / `RecognitionParam` 分块发送音频。核心参数：`model`、`format`（如 wav）、`sampleRate`（如 16000）。
- **非实时**：HTTP POST 到 `/api/v1/services/aigc/multimodal-generation/generation`，音频以 URL 或 Base64 Data URI 放入 `input.messages[].content[].input_audio.data`；`parameters.format`、`parameters.sample_rate` 指定格式。SSE 通过请求头 `X-DashScope-SSE: enable` 开启。
- **准确率优化**（详见[提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)）：
  - 即时热词：`parameters.vocabulary` 传入 `{"词语": 权重}` JSON 对象，随请求变化；
  - 预编译热词：先创建热词列表，请求中引用列表 ID，适合固定业务词库；
  - 上下文增强：将对话历史或业务说明作为上下文消息随音频传入。
- **其他能力**：文本润色（仅 `-message` 和 `-flash` 支持原生润色）、保留方言表达、说话人分离、字词级时间戳。注意"识别方言"与"保留方言文本表达"是两种不同能力。

### 限制与实践要点

- 长音频异步转写：单文件 ≤12 小时、≤2 GB。
- 8 kHz 电话音频需选择匹配的模型和采样率；可用 FFmpeg 统一转为 16 kHz、16-bit、单声道 WAV/PCM。
- 连接复用：`run-task` / `finish-task` 协议支持同一 WebSocket 连接串行运行多个任务（每个任务用唯一 `task_id`），但不可并行；Qwen3-ASR-Realtime 使用会话协议，会话结束后需主动断开。
- URL 输入需保证任务处理期间公网可下载，生产环境建议托管到 OSS。

## 语音合成（TTS）

### 模型选型

| 模型 | 定位 |
| --- | --- |
| `qwen-audio-3.1-tts-flash` | 低延迟交互：语音助手、实时对话、智能客服 |
| `qwen-audio-3.1-tts-plus` | 高音质内容制作：有声书、影视配音、品牌声音 |

另有 CosyVoice 系列（`cosyvoice-v3-flash`、`cosyvoice-v3.5-flash/plus` 等）和 Qwen-TTS（`qwen3-tts-flash-realtime`）可选。

> **注意**：`cosyvoice-v3.5-flash` 和 `cosyvoice-v3.5-plus` **不支持系统音色**，必须先通过音色复刻或音色设计创建自定义音色再合成，否则报错。而旧版 `cosyvoice-v3-flash` 提供系统音色（如 `longanyang`），两者行为不同，迁移时需注意。

### 合成方式

| 方式 | 文本输入 | 音频输出 | 场景 |
| --- | --- | --- | --- |
| 非流式 | 一次完整文本 | 完成后返回完整音频（URL） | 离线内容制作 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 | 尽早开始播放 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 | 对接 LLM 的实时交互 |

- **非实时（HTTP）**：POST `/api/v1/services/audio/tts/SpeechSynthesizer`，`input` 中传 `text`、`voice`、`format`、`sample_rate`。非流式从 `output.audio.url` 下载（**URL 有效期 24 小时**）；SSE 流式从 `output.audio.data` 逐段解码 Base64。
- **实时（WebSocket）**：DashScope SDK `SpeechSynthesizer` / `SpeechSynthesisParam`，收到 `task-started` 后再发送文本，发完必须发送 `finish-task` 并等待 `task-finished`，否则音频可能不完整。服务端自动分句：完整语句立即合成，不完整语句暂存。
- 移动端弱网场景可选 AOQ（AI over QUIC）协议，内置回声消除和降噪。

### 音色与效果控制

- **系统音色**：`voice` 参数必须属于当前 `model` 的音色列表，**不能跨模型混用**，否则返回 `InvalidParameter`。例如 `longanhuan_v3.1`（Qwen-Audio-TTS）、`Cherry`/`Serena`（Qwen-TTS）、`longanyang`（CosyVoice v3）。完整清单见[Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)。
- **音色复刻**：提供参考音频 URL 或 Base64 Data URI，`target_model` 绑定目标模型，返回 `voice_id`。复刻音色**绑定创建时的模型，不能跨模型使用**；多模型共用同一声音需分别创建。
- **音色设计**：用自然语言 `voice_prompt` 描述声音（建议具体、多维、客观），配合 `preview_text` 生成预览音频，确认后保存 `voice_id` 复用。
- **指令控制**：`instruction` 字段调整语速、情感、方言（如"请讲上海话。"）。CosyVoice 的 Instruct 文本须严格按规定中文格式填写（含结尾句号）。
- **SSML / LaTeX**：SSML 控制停顿、发音、语速等，文本须包裹在 `<speak>` 中且 XML 特殊字符转义；WebSocket/HTTP 需设 `enable_ssml: true`，且 **SSML 只能一次提交完整文本，不支持分段输入**。LaTeX 公式朗读仅 CosyVoice 系列支持、仅中文。
- **音频输出**：PCM、WAV、MP3、Opus 等，最高 48 kHz。流式 WAV 文件头可能不含最终长度，需要精确时长时用 `pcm` 格式接收后自行补 WAV 头。

## 音频打标

模型：`qwen-audio-3.1-captioner`（华北2-北京）。异步 HTTP 调用 `/services/audio/asr/transcription`，请求头带 `X-DashScope-Async: enable`，`input.file_url` 传公网文件 URL，`parameters.channel_id` 指定声道；轮询 `/tasks/{task_id}` 直到 `SUCCEEDED`，从 `transcription_url` 下载 JSON 标注结果。

能力：全要素转写与摘要（语音、说话人、时间戳、环境声、音效、背景音乐）、声学场景分析、音轨分离（说话人分离/歌声伴奏分离，输出多声道 WAV）、毫秒级时间戳标注。

输入限制：单文件 ≤2 GB、**时长 ≤5 分钟**、采样率 ≥8 kHz；支持 aac/mp3/mp4/wav/flac 等常见音视频格式；语种支持中、英、日、韩、法、德、西。

> **注意**：音频打标时长上限为 5 分钟，与非实时语音识别 filetrans 的 12 小时上限差异很大，长音频请勿直接套用打标接口。

## 音频生成

通过详细的自然语言提示词一次生成语音、音效与环境音，适合播客、多人对话、有声书、广播剧等完整声音场景。提示词写法要点：

- 声明场景与背景声（如"背景声：窗外细雨轻敲玻璃"）；
- 为每个角色给出年龄、性别、音色特质、语速描述；
- 在台词前后嵌入语气、停顿、重音等表演指示。

同一提示词多次生成结果可能不同。仅需固定文本转人声时，用 TTS 更合适。

## 语音转语音（S2S）

### S2S vs Pipeline

- **S2S 单模型**：端到端流式处理，延迟低，能感知语调情绪；适合交互式对话。
- **Pipeline（ASR + LLM + TTS）**：三阶段串行，延迟较高，但可为每阶段独立选最优模型。

### 模型选型

| 场景 | 推荐模型 | API |
| --- | --- | --- |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API |
| 语音助手/客服（含 Function Calling、语义 VAD） | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 对话中委派任务、工具运行期间继续对话 | `qwen-audio-3.1-live` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 同声传译/直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音/播客翻译（文件模式） | `qwen3-livetranslate-flash` | Chat Completions |

### Qwen-Audio-Realtime 关键规格

- 事件驱动架构：`session.update` 配置会话 → `input_audio_buffer.append` 持续送音频 → 接收 `response.audio.delta` / `response.done`。
- 音频格式：输入 PCM 16 kHz/16 bit/单声道；输出 PCM 24 kHz/16 bit/单声道。
- 三种交互模式：声学 VAD（`server_vad`）、智能语义轮次（`smart_turn_v2`，推荐）、手动 push-to-talk。语义轮次模式下无意义附和声不打断对话，并支持说话人增强（传入目标用户预录音频锁定说话人）。
- 支持 Function Calling、联网搜索（可同时启用）、对话上下文管理、音色复刻。
- 3.1 系列支持 14 种语言及 20+ 中文方言；可通过 `session.input_audio_transcription.language` / `session.output_audio.language` 指定源/目标语种（输出语种尽力生效，不改变回复文本语种）。马来语暂不支持。
- 接入协议：WebSocket、WebRTC、AOQ；客户端弱网/双工降噪场景优先 AOQ。

### Qwen-Audio-Live

前台模型负责听说对话，任务可委派给应用（Client 模式）或百炼后台模型（Responses 模式），**工具执行期间对话不中断**。

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 仍可用但**不再维护**，新接入应使用 `/api-ws/v1/live`，存量应用尽快迁移。另外 Live 仅支持业务空间专属域名，连接 URL 中必须填入 `{WorkspaceId}`。

## 通用接入准备与注意事项

1. 在百炼控制台获取 API Key，配置环境变量 `DASHSCOPE_API_KEY`；获取业务空间 ID，替换 endpoint 中的 `{WorkspaceId}`（各地域域名不同）。
2. 安装 DashScope SDK：Python ≥2.0.1；SSML 场景 Java ≥2.20.3。
3. 所有示例默认华北2（北京）地域，跨地域调用需核对模型与音色的支持地域（如 CosyVoice 部分音色仅北京可用）。
4. 实时合成的回调运行在 WebSocket 线程，阻塞逻辑会导致音频接收卡顿，应将音频写入独立缓冲区异步处理。
5. 各模型/音色支持的能力（方言、SSML、时间戳、指令控制）范围不同，使用前逐项核对对应文档，不要假设全系列一致。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)


