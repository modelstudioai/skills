# model experience speech and audio

百炼平台的语音与音频能力覆盖六大方向：语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成、语音转语音（S2S）。各方向均以 Qwen-Audio 3.1 系列为主推模型，通过 DashScope SDK 或 HTTP/WebSocket 原生协议接入，调用地址为业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（WebSocket 为 `wss://.../api-ws/v1/...`）。本页汇总模型选型、关键参数、调用方式与限制，便于开发者快速定位对应文档。

## 能力总览

| 方向 | 典型任务 | 主文档 |
| --- | --- | --- |
| 语音识别 | 实时字幕、会议转写、录音文件转写 | [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) |
| 语音合成 | 文本转语音、音色复刻/设计、SSML 控制 | [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) |
| 音频理解 | 提示词驱动的转写、分角色转写、翻译、音频问答 | [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) |
| 音频打标 | 异步全要素标注、时间戳、音轨分离 | [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) |
| 音频生成 | 一次生成语音+音效+环境音的完整场景 | [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) |
| 语音转语音 | 端到端实时对话、同传、任务委派 | [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) |

## 语音识别（ASR）

### 模型选型

| 输入方式 | 场景 | 模型 | 结果返回 |
| --- | --- | --- | --- |
| 实时 | 字幕、会议持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 中间结果 + 最终结果 |
| 实时 | 输入法、语音消息等短段输入 | `qwen-audio-3.1-asr-flash-message` | 默认句子最终结果，可分别开启中间结果与文本润色 |
| 非实时 | ≤5 分钟短音频 | `qwen-audio-3.1-asr-flash` | 同步返回，可选 SSE 流式 |
| 非实时 | 长录音、后台转写 | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务，完成后下载结果文件 |

能力差异：原生文本润色由 `qwen-audio-3.1-asr-flash-message` 与 `qwen-audio-3.1-asr-flash` 支持；说话人分离、敏感词过滤、字词级时间戳等能力见 [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md)。

### 准确率优化

三种方式，按已有信息选择（详见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)）：

- **即时热词**：请求内 `parameters.vocabulary` 传入 `{"词语": 权重}`（键为 string，值为 integer），适合随请求变化的少量术语。
- **预编译热词**：先创建含词语、权重、可选语种的热词列表，请求中引用列表 ID，适合跨请求复用的业务词库。
- **上下文增强**：将对话历史或业务说明作为上下文消息随音频传入，无需提取词条。

### 调用示例（非实时同步）

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: disable" \
  -d '{
    "model": "qwen-audio-3.1-asr-flash",
    "input": {"messages": [{"role": "user", "content": [
      {"type": "input_audio", "input_audio": {"data": "https://.../asr_example.wav"}}
    ]}]},
    "parameters": {"format": "wav", "sample_rate": 16000}
  }'
```

> **注意**：`sample_rate` 在不同原文示例中类型不一致——[非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) 的 cURL 示例写作字符串 `"16000"`，而 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) 与音频理解示例使用整数 `16000`。建议统一按整数传入，并以对应 API 参考为准。

### 连接复用

`run-task` / `finish-task` 协议（Qwen-Audio-ASR-Message/Streaming、Fun-ASR-Realtime、Paraformer）支持串行复用连接：`run-task` → 等 `task-started` → 发送音频 → 同 `task_id` 发 `finish-task` → 等 `task-finished` → 用新 `task_id` 复用连接。同一连接不可并行多任务。Qwen3-ASR-Realtime 使用会话协议，会话结束后需主动断开。参见 [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md)。

## 语音合成（TTS）

### 模型与合成方式

- `qwen-audio-3.1-tts-flash`：低延迟交互（语音助手、客服）。
- `qwen-audio-3.1-tts-plus`：音质与细节表现（有声书、配音）。

| 合成方式 | 文本输入 | 音频输出 |
| --- | --- | --- |
| 非流式 | 一次完整文本 | 合成完成后返回完整音频（`output.audio.url`） |
| 单向流式 | 一次完整文本 | 分段返回音频（SSE `output.audio.data`，Base64） |
| 双向流式 | 持续发送文本片段 | 分段返回音频（WebSocket binary 通道） |

流式输出音频与流式输入文本是两种独立能力，分别对应 [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) 与 [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)。

### 音色

- **系统音色**：直接填 `voice`，如 `longanhuan_v3.1`、`longanlingxin_v3.1`、`xunanchuan_v3.1`。列表见 [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)、[CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)、[Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md)。
- **复刻音色**：提供音频样本，`client.audio.voices.create(target_model=..., prefix=..., url=...)`，返回音色 ID 填入 `voice`。
- **设计音色**：文字描述 `voice_prompt` + `preview_text` + `target_model`，返回 `voice_id`（形如 `{target_model}-vd-{prefix}-{唯一ID}`）与 `preview_audio.data`。

音色创建时绑定 `target_model`，**不能跨模型使用**；合成请求的 `model` 必须与创建时一致。多模型复用同一声音需分别创建音色。详见 [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) 与 [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md)。

> **注意**：`cosyvoice-v3.5-flash` 与 `cosyvoice-v3.5-plus` **不提供系统音色**，必须先复刻或设计音色再合成；这与"系统音色开箱即用"的一般描述不同。此外 `voice` 与 `model` 不匹配会返回 `InvalidParameter`（如 `[cosyvoice:]Engine error [411]: TTS speak operation failed`）。

### 表现力控制

- **指令控制**（`instruction`）：自然语言调整语速、情感、方言，例如 `请讲上海话。`；CosyVoice 部分音色的 Instruct 文本须严格按规定中文格式书写（含结尾句号），情感值限定为 `neutral`/`fearful`/`angry`/`sad`/`surprised`/`happy`/`disgusted`。
- **情感与富语言标签**：在文本中插入标签。
- **SSML / LaTeX**：控制停顿、发音、音高、音量，或朗读中文数学公式。
- **Markdown 过滤**：将含表格等结构的文本转为适合朗读的内容。

SSML 使用约束（见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)）：

- 支持模型：`qwen-audio-3.1-tts-plus/flash`、`qwen-audio-3.0-tts-plus/flash`、`cosyvoice-v3.5-flash/plus`、`cosyvoice-v3-flash/plus`、`cosyvoice-v2`。
- 音色：仅复刻音色，以及音色列表中标注支持 SSML 的系统音色。
- 接口：Java SDK ≥2.20.3、Python SDK ≥2.0.1，仅支持非流式与单向流式；WebSocket/HTTP 需 `enable_ssml=true`，WebSocket 下只允许发送一次 `continue-task`（即不支持分段输入 SSML）。
- 文本必须包裹在 `<speak></speak>` 中，可并列不可嵌套；XML 特殊字符需转义。
- LaTeX 仅 CosyVoice 系列支持，仅中文，公式须在支持的标签与符号范围内，不支持 Markdown `math` 代码块。

### 调用示例（HTTP 非流式）

```python
resp = requests.post(
    'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer',
    headers={"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"},
    json={"model": "qwen-audio-3.1-tts-flash",
          "input": {"text": "你好，欢迎使用阿里云百炼。",
                    "voice": "longanhuan_v3.1",
                    "format": "wav", "sample_rate": 24000}},
    timeout=60)
audio_url = resp.json()["output"]["audio"]["url"]   # 有效期 24 小时
```

流式改为请求头 `X-DashScope-SSE: enable`，逐段解码 `output.audio.data` 追加写入同一文件。

## 音频理解、打标与生成

### 音频理解

`qwen-audio-3.1-understanding` 走多模态 generation 接口，通过提示词控制任务类型：语音转写（ASR）、分角色转写（SD）、语音翻译（S2TT）、音频问答与描述（AU）。消息 `content` 中同时传 `type: text` 的指令与 `type: input_audio` 的音频（`data` + `format`），`parameters` 常用 `sample_rate`、`incremental_output`。

> **注意**：[音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) 中的 `qwen-audio-turbo` / `qwen-audio-turbo-latest` 为旧版模型，**仅供免费体验，免费额度用尽后不可调用且不支持付费**（10 万 Token，开通后 90 天有效；上下文 8,000/8,192，音频按每秒 25 Token 计费）。生产应用请改用 `qwen-audio-3.1-understanding` 或 Qwen-Omni，不要沿用旧文档的模型 ID。

### 音频打标

`qwen-audio-3.1-captioner`，异步接口 `POST /api/v1/services/audio/asr/transcription`，请求头 `X-DashScope-Async: enable`，`input.file_url` 传公网文件 URL，`parameters.channel_id` 指定声道；轮询 `GET /api/v1/tasks/{task_id}`，`task_status` 与 `subtask_status` 均为 `SUCCEEDED` 后从 `transcription_url` 下载结果，`transcripts[].text` 为 JSON 字符串需二次解析。

输入要求：单文件 ≤2 GB、时长 ≤5 分钟、采样率 ≥8 kHz；支持 aac/amr/avi/flac/flv/m4a/mkv/mov/mp3/mp4/mpeg/ogg/opus/wav/webm/wma/wmv；语种为中、英、日、韩、法、德、西。输出含毫秒级时间戳、音效与背景声、场景描述；单声道录音可做说话人/歌声伴奏分离，结果保存为同一多声道 WAV。

> **注意**：音频打标的 5 分钟上限与非实时 ASR 长音频转写的 12 小时 / 2 GB 上限属于不同接口的限制，不要混用。

### 音频生成

一次生成语音、音效与环境音，适合播客、多人对话、有声书、广播剧。提示词需显式描述场景、背景声，以及每个角色的年龄/音色/语速/语气，并在台词中标注停顿、重音与语气变化。同一提示词多次生成结果可能不同。仅需固定文本转人声时使用 TTS 即可。

## 语音转语音（S2S）

S2S 单模型端到端处理，延迟低于 ASR+LLM+TTS 的 Pipeline，且能感知语调与情绪；需要各阶段独立选型时走 Pipeline。

| 场景 | 模型 | API |
| --- | --- | --- |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API |
| 语音助手 / 客服（含 Function Calling、语义 VAD） | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 对话中委派任务、工具执行期间继续对话 | `qwen-audio-3.1-live` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 同声传译 / 直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音 / 播客翻译（文件模式） | `qwen3-livetranslate-flash` | Chat Completions |

**Qwen-Audio-Realtime**（见 [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md)）：

- 事件驱动，典型生命周期：建连 → `session.update` → `input_audio_buffer.append` 持续送音频 / 接收 `response.audio.delta`、`response.done` → 主动关闭。
- 音频：输入 PCM 16 kHz / 16 bit / 单声道；输出 PCM 24 kHz / 16 bit / 单声道。
- 轮次模式：`server_vad`（声学 VAD）、`smart_turn` / `smart_turn_v2`（语义轮次，推荐 v2）、push-to-talk 手动。语义轮次下无意义附和声不打断对话，并支持传入目标说话人预录音频做说话人增强。
- 语种：3.1 系列支持 de/en/es/fr/id/it/ja/ko/pt/ru/zh/th/vi/ar；3.0 系列不含 th/vi/ar。可用 `session.input_audio_transcription.language` 与 `session.output_audio.language` 指定输入/输出语种；后者仅作用于 TTS，不保证生效，也不改变回复文本语种。
- 支持 Function Calling、联网搜索（可与 FC 同时启用）、对话项增删查、系统音色与复刻音色。

**Qwen-Audio-Live**（见 [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)）：前台模型持续对话，任务通过 `delegation` 委派——`client` 模式由应用处理并回传结果，`responses` 模式由百炼调用后台模型处理。连接地址 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live`，会话内 `session.update` 可另行指定会话模型与 `turn_detection: {"type": "duplex"}`。

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 虽仍可用但**不再维护**，新接入与存量应用均应切换到 `/api-ws/v1/live`。另需区分 URL 上的连接模型（`qwen-audio-3.1-live`）与 `session.model` 中的会话模型（原文示例为 `qwen-audio-4.0-realtime-preview`），二者不是同一参数。

## 关键参数速查

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `model` | 请求体 | 模型 ID，须与音色绑定的 `target_model` 一致 |
| `format` / `sample_rate` | ASR `parameters`；TTS `input` | 音频格式与采样率；TTS 最高 48 kHz，示例常用 24000 |
| `voice` | TTS `input` | 系统音色名或复刻/设计音色 ID，不可跨模型 |
| `instruction` | TTS | 自然语言指令，控制情感、语速、方言 |
| `enable_ssml` | HTTP/WebSocket 参数 | 启用 SSML，需一次提交完整文本 |
| `vocabulary` | ASR `parameters` | 即时热词 `{"词": 权重}` |
| `channel_id` | 打标 `parameters` | 待处理声道列表 |
| `incremental_output` | 音频理解 `parameters` | 是否增量输出 |
| `X-DashScope-SSE` | 请求头 | `enable` 开启 SSE 流式 |
| `X-DashScope-Async` | 请求头 | `enable` 提交异步任务（长音频转写、打标） |
| `session.*` / `turn_detection` / `delegation` | Realtime 会话事件 | 语种、轮次检测、任务委派配置 |

## 使用方式

1. 在百炼控制台获取 API Key，配置环境变量 `DASHSCOPE_API_KEY`；获取业务空间 ID 替换示例中的 `{WorkspaceId}`（域名与地域相关，示例为华北2 北京）。
2. 安装 SDK：`pip install -U "dashscope>=2.0.1"`（SSML 场景 Java SDK ≥2.20.3）；HTTP 方式可用 `requests`。
3. 准备音频：用 FFprobe 核对容器/编码/采样率/声道，用 FFmpeg 统一格式，例如
   `ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav`；
   裸 PCM：`ffmpeg -i input.mp3 -ac 1 -ar 16000 -c:a pcm_s16le -f s16le out.pcm`。
4. 选择输入方式：公网 URL（生产建议托管 OSS，确认有效期与可达性）或 Base64 Data URI；SDK 本地文件上传能力需核对接口限制。
5. 实时链路按协议收发事件，非实时链路按需选择同步 / SSE / 异步任务。

## 限制与注意事项

- **能力按模型而异**：热词、文本润色、方言保留、说话人分离、SSML、时间戳等并非全系列支持，使用前核对对应模型与音色的支持范围及地域。
- **音色绑定**：复刻/设计音色绑定 `target_model`，跨模型使用会报参数错误；`text` 语种应属于所选音色支持的语言。
- **URL 时效**：TTS 非流式返回的 `output.audio.url` 有效期 24 小时，需及时下载；过期只能重新合成。
- **流式 WAV 头**：流式返回的 WAV 文件头可能不反映最终长度，需要精确时长时另行计算。
- **结束通知不可省略**：WebSocket TTS 文本发送完毕必须发 `finish-task` 并持续接收音频直到 `task-finished`，否则音频可能不完整；中断当前轮次用取消任务能力。
- **分段时序**：收到 `task-started` 后再按序发送文本片段；间隔过长会增加总时长并导致播放卡顿，单次/累计长度与间隔限制见对应客户端事件文档。
- **长音频转写上限**：非实时异步转写单文件 ≤12 小时、≤2 GB；音频打标 ≤5 分钟、≤2 GB。
- **旧模型与旧路径**：`qwen-audio-turbo` 系列仅免费体验、不可付费；Qwen-Audio-Live 旧 WebSocket 路径不再维护。
- **地域约束**：多数示例基于华北2（北京）业务空间专属域名，跨地域需替换域名与 region 配置。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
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
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)


