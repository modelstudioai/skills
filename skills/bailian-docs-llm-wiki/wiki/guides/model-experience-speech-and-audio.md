# model experience speech and audio

百炼平台的语音与音频能力覆盖六大方向：语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成和语音转语音（S2S）。各方向提供不同模型系列，支持实时流式和非实时文件两种调用模式，通过 DashScope SDK 或 HTTP/WebSocket API 接入。本文汇总模型选型、关键参数和使用限制，帮助开发者快速定位所需能力。

## 功能总览

| 能力 | 核心用途 | 推荐模型系列 |
|------|----------|-------------|
| 语音识别 | 将音视频中的语音转为文本 | Qwen-Audio-3.1-ASR-Flash 系列 |
| 语音合成 | 将文本转为语音 | qwen-audio-3.1-tts-flash / plus |
| 音频理解 | 对录音进行转写、问答、内容描述 | qwen-audio-3.1-understanding |
| 音频打标 | 异步提取语音/音效/背景声的结构化标注 | qwen-audio-3.1-captioner |
| 音频生成 | 通过文本描述生成多人对话、播客等完整声音场景 | — |
| 语音转语音 | 端到端实时语音对话、同传 | qwen-audio-3.1-realtime-plus / live |

详细目录参见 [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md)。

## 语音识别（ASR）

### 模型选型

根据音频输入方式和业务场景选择模型，详见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)：

| 类型 | 场景 | 模型 | 特点 |
|------|------|------|------|
| 实时 | 会议字幕、持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 持续发送音频，返回中间结果与最终结果 |
| 实时 | 语音输入法、短段语音 | `qwen-audio-3.1-asr-flash-message` | 默认返回句子最终结果，可开启中间结果和文本润色 |
| 非实时 | ≤5 分钟短音频 | `qwen-audio-3.1-asr-flash` | 同步调用，可选 SSE 流式输出 |
| 非实时 | 长录音异步转写 | `qwen-audio-3.1-asr-flash-filetrans` | 提交异步任务，完成后下载结果文件；单文件≤12h / ≤2GB |

### 关键能力与参数

- **热词**：在 `parameters.vocabulary` 中传入 `{"词语": 权重}` 对象（即时热词），或预创建热词列表后引用 ID（预编译热词）。权重为整数，用于调整模型对特定词汇的偏好。
- **上下文增强**：将前几轮对话或业务说明作为上下文消息随音频传入。
- **文本润色**：整理语气词、重复和自我纠正（`message` 和 `flash` 模型原生支持）。
- **说话人分离**：非实时模型支持为不同说话人标注编号。
- **时间戳**：返回句子及字词级时间信息。

准确率优化方法详见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### 调用方式

**实时识别**通过 WebSocket 连接，使用 DashScope SDK 的 `Recognition` 类分块发送音频：

```java
Constants.baseWebsocketApiUrl = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference";
RecognitionParam param = RecognitionParam.builder()
    .apiKey(System.getenv("DASHSCOPE_API_KEY"))
    .model("qwen-audio-3.1-asr-flash-streaming")
    .format("wav").sampleRate(16000).build();
```

**非实时识别**通过 HTTP POST 一次提交音频 URL 或 Base64 Data URI：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d '{"model":"qwen-audio-3.1-asr-flash","input":{"messages":[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"<URL>"}}]}]},"parameters":{"format":"wav","sample_rate":16000}}'
```

### 最佳实践

- 使用 FFmpeg 统一音频为 16kHz、单声道、16-bit PCM WAV。
- 实时连接支持串行复用：同一 WebSocket 上完成一个 `task_id` 后可发起下一个，不可并行。
- 生产环境将音频托管到 OSS，确保 URL 在任务处理期间可达。

详见 [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md)。

## 语音合成（TTS）

### 模型选型

| 场景 | 模型 | 侧重 |
|------|------|------|
| 语音助手、实时对话 | `qwen-audio-3.1-tts-flash` | 低延迟，支持指令控制、情感标签 |
| 有声书、影视配音 | `qwen-audio-3.1-tts-plus` | 高音质与自然度 |

另有 CosyVoice 系列（v3.5-flash/plus、v3-flash/plus、v2）和 Qwen-TTS（`qwen3-tts-flash-realtime`）可选。模型选型详见 [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md)。

### 合成方式

| 方式 | 文本输入 | 音频输出 | 适用场景 |
|------|----------|----------|----------|
| 非流式 | 一次完整文本 | 合成完成后返回完整音频 | 离线内容制作 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 | 尽早开始播放 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 | 对接大模型的实时交互 |

### 音色体系

- **系统音色**：直接通过 `voice` 参数指定，如 `longanhuan_v3.1`。各模型音色不可跨模型混用。
- **复刻音色**：提供参考音频创建，绑定到 `target_model`，不能跨模型使用。
- **设计音色**：通过自然语言描述（`voice_prompt`）创建，无需音频样本。

> **注意**：cosyvoice-v3.5-flash 和 cosyvoice-v3.5-plus 不支持系统音色，必须先通过音色复刻或音色设计创建自定义音色后才能调用合成。

音色列表参见 [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)、[CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)。

### 关键参数

- `voice`：音色 ID（系统音色名或自定义音色 ID）
- `format`：输出格式，支持 PCM、WAV、MP3、Opus，最高 48kHz
- `sample_rate`：采样率（如 24000）
- `instruction`：自然语言指令控制语速、情感、方言
- `enable_ssml`：启用 SSML 标记控制（需设为 `true`）

### SSML 与 LaTeX

SSML 支持模型：qwen-audio-3.1-tts-plus/flash、qwen-audio-3.0-tts-plus/flash、cosyvoice-v3.5/v3/v2 系列。使用时所有文本须包裹在 `<speak>` 标签内，XML 特殊字符需转义。WebSocket 接口下 SSML 只允许发送一次 `continue-task` 事件（即不支持分段输入）。

LaTeX 公式朗读仅 CosyVoice 系列支持，且仅限中文。

详见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

### 调用示例（非实时 HTTP）

```python
response = requests.post(
    'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer',
    headers={"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"},
    json={"model": "qwen-audio-3.1-tts-flash",
          "input": {"text": "你好", "voice": "longanhuan_v3.1", "format": "wav", "sample_rate": 24000}})
audio_url = response.json()["output"]["audio"]["url"]  # 有效期 24 小时
```

流式输出时添加 Header `X-DashScope-SSE: enable`，返回的 `output.audio.data` 为 Base64 编码音频片段。

### 最佳实践

- WebSocket 合成时，收到 `task-started` 后再发送文本；文本发送完毕后必须发送 `finish-task`，否则音频可能不完整。
- HTTP 非流式返回的音频 URL 有效期 24 小时，需及时下载。
- 流式返回 WAV 时文件头可能不反映最终长度，建议合成完成后修正或使用其他格式。

详见 [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md)。

## 音频理解

模型 `qwen-audio-3.1-understanding` 通过提示词驱动，支持分角色转写、内容描述、音频问答和声音事件定位。

**输入限制**：
- 每次一个音频文件（URL 或 Base64 Data URI）
- 时长 ≤ 10 分钟，大小 ≤ 2 GB
- 支持格式：aac、flac、mp3、mp4、wav、ogg、opus 等 18 种音视频格式
- 当前仅支持单轮交互

**可用区域**：华北2（北京）、新加坡

调用接口与 ASR 非实时相同（`multimodal-generation/generation`），通过 `content` 中的 `text` 字段传入分析指令。

> **注意**：旧版 `qwen-audio-turbo` 模型仅供免费体验，免费额度用完后不可调用且不支持付费。生产应用应使用 `qwen-audio-3.1-understanding` 或 Qwen-Omni 替代。详见 [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) 中的说明。

## 音频打标

模型 `qwen-audio-3.1-captioner` 以异步任务方式对音频进行结构化标注，输出带毫秒级时间戳的语音、音效、背景声及场景描述。支持音轨分离（说话人分离、歌声与伴奏分离）。

**输入限制**：
- 公网可下载的文件 URL
- 大小 ≤ 2 GB，时长 ≤ 5 分钟
- 采样率 ≥ 8 kHz
- 语种：中、英、日、韩、法、德、西

**调用流程**：提交异步任务 → 轮询 `task_status` → 下载 `transcription_url` 获取 JSON 结果。

```python
body = {"model": "qwen-audio-3.1-captioner",
        "input": {"file_url": "<URL>"},
        "parameters": {"channel_id": [0]}}
# Header: X-DashScope-Async: enable
```

详见 [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md)。

## 音频生成

通过详细的文本描述一次生成包含多人语音、音效和环境音的完整声音场景，适用于播客、有声书、广播剧和游戏配音。提示词中需描述角色特征（性别、年龄、音色、语速）、台词内容、语气变化及背景声。

与 TTS 的区别：TTS 将固定文本转为人声；音频生成围绕场景同时描述人物和其他声音元素，同一提示词多次生成结果可能不同。

详见 [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md)。

## 语音转语音（S2S）

端到端实时语音交互，相比 Pipeline（ASR + LLM + TTS）方案具有更低延迟和更好的音频感知能力（语调、情绪）。

### 模型选型

| 场景 | 模型 | 接入方式 |
|------|------|----------|
| 语音助手 / 客服 | `qwen-audio-3.1-realtime-plus` | Realtime API (WebSocket/WebRTC/AOQ) |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 工具调用期间继续对话 | `qwen-audio-3.1-live` | WebSocket `/api-ws/v1/live` |
| 同声传译 / 直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音 / 播客翻译 | `qwen3-livetranslate-flash` | Chat Completions (HTTP) |

### Qwen-Audio-Realtime 关键特性

- **交互模式**：声学 VAD（`server_vad`）、语义轮次（`smart_turn_v2`，推荐）、手动控制（push-to-talk）
- **说话人增强**：传入目标用户预录音频，屏蔽旁人声音
- **Function Calling + 联网搜索**：可同时启用
- **音频规格**：输入 PCM 16kHz/16bit/单声道，输出 PCM 24kHz/16bit/单声道
- **语种**：3.1 系列支持 14 种语言 + 21 种中文方言

### Qwen-Audio-Live 关键特性

前台模型负责实时对话，遇到需要调用业务接口的任务可委派给应用（Client 模式）或后台模型（Responses 模式），委派期间继续与用户交互。

> **注意**：Qwen-Audio-Live 旧路径 `/api-ws/v1/realtime` 仍可使用但不再维护，请尽快迁移到 `/api-ws/v1/live`。

详见 [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) 和 [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)。

## 通用接入准备

1. 在百炼控制台获取 API Key，配置环境变量 `DASHSCOPE_API_KEY`
2. 获取业务空间 ID（`{WorkspaceId}`），用于拼接接入域名
3. 安装 DashScope SDK（Python ≥ 2.0.1，Java ≥ 2.20.3）
4. 接入域名格式：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...`（HTTP）或 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/...`（WebSocket）

## 限制与注意事项汇总

| 项目 | 限制 |
|------|------|
| ASR 非实时异步文件 | 单文件 ≤ 12 小时、≤ 2 GB |
| 音频理解 | 单次 ≤ 10 分钟、≤ 2 GB，仅单轮 |
| 音频打标 | 单次 ≤ 5 分钟、≤ 2 GB，采样率 ≥ 8 kHz |
| TTS 音色 | 不可跨模型混用，复刻/设计音色绑定 target_model |
| TTS SSML | 不支持分段输入，须一次提交完整 SSML |
| S2S Realtime 输入 | PCM 16kHz/16bit/单声道 |
| HTTP 音频 URL 有效期 | TTS 非流式返回的 URL 24 小时过期 |
| qwen-audio-turbo | 仅免费体验，额度耗尽后不可付费调用 |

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
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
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
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)


