# model experience speech and audio

百炼平台的语音与音频能力覆盖语音识别（ASR）、语音合成（TTS）、音频打标、音频生成和语音转语音（S2S）五大方向，均通过 DashScope SDK 或 HTTP/WebSocket API 调用。本文汇总各方向的模型选型、关键参数、调用方式与限制，便于开发者快速定位所需接口。完整目录见 [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md)。

## 一、能力总览与模型选型

| 方向 | 输入 → 输出 | 推荐模型 | 典型场景 |
| --- | --- | --- | --- |
| 语音识别 | 音频 → 文本 | `qwen-audio-3.1-asr-flash-streaming` / `-message` / `-flash` / `-filetrans` | 实时字幕、语音输入、录音转写 |
| 语音合成 | 文本 → 音频 | `qwen-audio-3.1-tts-flash`（低延迟）/ `qwen-audio-3.1-tts-plus`（高音质） | 语音助手、有声书、配音 |
| 音频打标 | 音视频文件 → 结构化标注 | `qwen-audio-3.1-captioner` | 全要素转写、声学场景分析、音轨分离 |
| 音频生成 | 文本描述（+参考音频）→ 声音场景 | 见音频生成文档 | 多人对话、播客、带音效的广播剧 |
| 语音转语音 | 音频流 → 音频流 | `qwen-audio-3.1-realtime-plus/-flash`、`qwen-audio-3.1-live`、`qwen3.8-livetranslate-flash-realtime` | 语音对话、客服、同传 |

### 语音识别：按输入方式选模型

参见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)：

- **实时 · 持续转写**（会议、字幕）：`qwen-audio-3.1-asr-flash-streaming`，边发音频边收中间结果与最终结果。
- **实时 · 短段输入**（输入法、语音消息）：`qwen-audio-3.1-asr-flash-message`，默认只返回句子最终结果，可分别开启中间结果和文本润色。
- **非实时 · ≤5 分钟短音频**：`qwen-audio-3.1-asr-flash`，同步返回，可选 SSE 流式输出。
- **非实时 · 长录音**：`qwen-audio-3.1-asr-flash-filetrans`，异步任务，完成后下载结果文件；单文件上限 **12 小时 / 2 GB**。

增强能力（热词、上下文、文本润色、保留方言表达、说话人分离、时间戳）各模型支持范围不同，需逐项核对。注意「识别某种方言」与「保留方言文本表达」是两种独立能力。

### 语音合成：按交互形态选模型

参见 [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md)。三种合成方式互相独立：

| 方式 | 文本输入 | 音频输出 |
| --- | --- | --- |
| 非流式 | 一次完整文本 | 合成完成后返回完整音频 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 |

音色来源分三类：**系统音色**（直接填 `voice`）、**复刻音色**（提供音频样本）、**设计音色**（用文字描述声音）。音色列表分为 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 三套，不可混用。

### 语音转语音：S2S 还是 Pipeline

参见 [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md)：

- **S2S 单模型**：延迟低、端到端保留语调与情绪信息，适合交互式对话。
- **Pipeline（ASR + LLM + TTS）**：延迟较高、音频细节丢失，但可为每阶段单独选最优模型。

场景对应：语音助手/客服 → `qwen-audio-3.1-realtime-plus`；成本敏感 → `qwen-audio-3.1-realtime-flash`；工具运行期间继续对话 → `qwen-audio-3.1-live`；同传/直播翻译 → `qwen3.8-livetranslate-flash-realtime`；视频配音/播客翻译（文件模式）→ `qwen3-livetranslate-flash`（Chat Completions）。

## 二、关键参数

### 通用

- `DASHSCOPE_API_KEY`：环境变量形式的 API Key，控制台获取。
- `{WorkspaceId}`：业务空间 ID，用于拼接专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`（WebSocket 为 `wss://.../api-ws/v1/inference`）。各地域域名不同。
- `X-DashScope-SSE: enable|disable`：HTTP 流式开关；`X-DashScope-Async: enable`：异步任务提交。

### ASR

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID |
| `format` / `sample_rate` | 音频格式与采样率，示例常用 `wav` / `16000` |
| `input.messages[].content[].input_audio.data` | 音频 URL 或 Base64 Data URI |
| `parameters.vocabulary` | 即时热词，JSON 对象 `{"词语": 权重(integer)}`，示例权重取 4 |
| 预编译热词 | 先创建热词列表（词语、权重、可选语种），请求中引用列表 ID |
| 上下文增强 | 将对话历史/业务说明作为上下文消息随音频传入 |

准确率优化三种方式的选择依据见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)：有术语清单用热词（临时词表用即时热词，跨请求复用用预编译热词）；已有对话历史或领域文本用上下文增强。

### TTS

| 参数 | 说明 |
| --- | --- |
| `model` / `voice` | 模型与音色，二者必须匹配 |
| `text` | 待合成文本，语言需在所选音色支持范围内 |
| `format` / `sample_rate` | `pcm`、`wav`、`mp3`、`opus` 等，最高 48 kHz |
| `instruction` | 自然语言指令，控制语速、情感、方言（如 `请讲上海话。`） |
| `enable_ssml` | WebSocket / HTTP 使用 SSML 时须置 `true` |
| 语速、语调、音量、码率 | 取值范围以对应 API 参数说明为准 |

### 音色定制

- 复刻：`target_model`、`prefix`、`url`（或 Base64 Data URI），返回 `voice_id`。
- 设计：`target_model`、`voice_prompt`（声音描述）、`preview_text`、`prefix`、`language_hints`，返回 `voice_id` 与 `preview_audio.data`（Base64 WAV）。`voice_id` 形如 `{target_model}-vd-{prefix}-{唯一ID}`。

### S2S（Qwen-Audio-Realtime）

- 事件驱动：客户端 `session.update`、`input_audio_buffer.append`；服务端 `response.audio.delta`、`response.done`。
- 轮次检测：`server_vad`（声学 VAD）、`smart_turn` / `smart_turn_v2`（语义轮次，推荐 v2）、push-to-talk（手动）。
- `session.input_audio_transcription.language` / `session.output_audio.language`：分别指定输入源语种与输出目标语种（仅 3.1 系列）。
- 说话人增强：`smart_turn` 模式下传入目标用户预录音频，可锁定目标说话人。

## 三、使用方式

### 前置准备

1. 安装 DashScope SDK（Python ≥ 2.0.1；SSML 场景 Java ≥ 2.20.3）。
2. 控制台获取 API Key 并配置 `DASHSCOPE_API_KEY`。
3. 获取业务空间 ID，替换示例中的 `{WorkspaceId}`。
4. 准备音频：推荐 16 kHz、单声道、16-bit PCM WAV。可用 FFmpeg 统一格式：

```bash
ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav
# 无头 PCM（部分 SDK 示例需要）
ffmpeg -i input.mp3 -ac 1 -ar 16000 -c:a pcm_s16le -f s16le asr-example.pcm
```

### 非实时 ASR（HTTP）

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: disable" \
  -d '{"model":"qwen-audio-3.1-asr-flash","input":{"messages":[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"<音频URL>"}}]}]},"parameters":{"format":"wav","sample_rate":16000}}'
```

### 实时 ASR / TTS（WebSocket SDK）

Java 侧设置 `Constants.baseWebsocketApiUrl = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference"`，ASR 用 `RecognitionParam` + `Recognition` + `ResultCallback` 持续送音频；TTS 用 `SpeechSynthesisParam`（含 `voice`、`format`）+ `SpeechSynthesizer`，在回调中取 `result.getAudioFrame()` 写文件。详见 [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) 与 [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)。

### 非实时 TTS（HTTP）

`POST /api/v1/services/audio/tts/SpeechSynthesizer`，body 为 `{"model":..., "input":{"text":..., "voice":..., "format":"wav", "sample_rate":24000}}`。

- 非流式：从 `output.audio.url` 下载完整音频，**URL 有效期 24 小时**。
- SSE 流式：加 `X-DashScope-SSE: enable`，逐段解码 `output.audio.data`（Base64）追加写入同一文件。

### 音频打标（异步）

`POST /api/v1/services/audio/asr/transcription`，header 带 `X-DashScope-Async: enable`，body 为 `{"model":"qwen-audio-3.1-captioner","input":{"file_url":...},"parameters":{"channel_id":[0]}}`；轮询 `/tasks/{task_id}` 直到 `task_status` 与 `subtask_status` 均为 `SUCCEEDED`，再下载 `transcription_url` 解析各声道标注。详见 [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md)。

### 音色复刻与设计（Python SDK）

```python
client = dashscope.Client(api_key=os.getenv("DASHSCOPE_API_KEY"),
                          workspace="{WorkspaceId}", region="cn-beijing")
voice = client.audio.voices.create(target_model="qwen-audio-3.1-tts-plus",
                                   prefix="myvoice", url="<样本音频URL>")
audio = client.audio.tts.synthesize("文本", model="qwen-audio-3.1-tts-plus",
                                    voice=voice.voice_id, format="wav", sample_rate=24000)
```

设计音色改用 `client.audio.voice_design.create(...)`，流程与试听见 [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md)。

### S2S 接入协议

Realtime API 提供 WebSocket、WebRTC、AOQ（AI over QUIC）三种接入。客户端对接且看重稳定延迟、弱网表现、双工降噪与回声消除时优先 AOQ。Qwen-Audio-Live 支持 Client 模式（应用处理委派任务）与 Responses 模式（百炼调用后台模型），前台模型在任务执行期间可继续对话。

## 四、限制与注意事项

### 输入规格

- **音频打标**：单个公网可下载 URL，≤ 2 GB、≤ 5 分钟，采样率 ≥ 8 kHz；支持 aac/amr/avi/flac/flv/m4a/mkv/mov/mp3/mp4/mpeg/ogg/opus/wav/webm/wma/wmv；语种为中、英、日、韩、法、德、西。
- **长音频转写**：`-filetrans` 支持 ≤ 12 小时、≤ 2 GB。
- **Qwen-Audio-Realtime 音频**：输入 PCM 16 kHz / 16 bit / 单声道，输出 PCM 24 kHz / 16 bit / 单声道。
- **URL 提交**：需保证任务处理期间可下载，检查访问权限、有效期与公网可达性；生产环境建议托管到 OSS。

### 音色约束

- `voice` 必须属于当前 `model` 支持的音色列表，跨模型混用会返回 `InvalidParameter`（如 `[cosyvoice:]Engine error [411]: TTS speak operation failed`）。
- 复刻/设计音色在创建时绑定 `target_model`，**不能跨模型使用**；多个模型要用同一段声音，需分别创建。
- `cosyvoice-v3.5-flash` 与 `cosyvoice-v3.5-plus` **不提供系统音色**，必须先复刻或设计音色。
- 文本语言应在所选音色支持范围内，否则发音异常。

### SSML 与 LaTeX

参见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)：

- SSML 支持模型：qwen-audio-3.1/3.0-tts-plus 与 -flash、cosyvoice-v3.5-flash/plus、v3-flash/plus、v2；音色仅限复刻音色及列表中标注支持 SSML 的系统音色。
- 所有文本置于 `<speak></speak>`，可并列不可嵌套；XML 特殊字符需转义。
- **SSML 必须一次提交完整文本，不支持分段输入**；WebSocket 下 `enable_ssml=true` 且只允许发送一次 `continue-task`。
- LaTeX 公式朗读仅 CosyVoice 系列支持，**仅中文**，不支持 Markdown 数学代码块，分隔符内只放公式。

### 连接与并发

- ASR 的 `run-task` / `finish-task` 协议支持串行复用连接：每次任务生成唯一 `task_id`，收到 `task-finished` 后再用新 `task_id` 发起下一任务，**同一连接不并行跑多任务**。Qwen3-ASR-Realtime 使用会话协议，会话结束需主动断连。
- TTS WebSocket 收到 `task-started` 后再顺序发送文本；文本发完必须发 `finish-task` 并等到 `task-finished`，否则音频可能不完整。
- 实时合成回调运行在 WebSocket 线程，阻塞逻辑会影响音频接收，应写入独立缓冲区交由其他线程处理。
- 流式 WAV 的文件头可能不反映最终长度；需要准确时长时用 `format=pcm`，收完后自行补 WAV 头。

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 虽仍可用但**不再维护**，新接入与存量应用均应使用 `/api-ws/v1/live`。

> **注意**：`session.output_audio.language` 仅作用于语音合成侧，会尽可能让语音输出使用目标语种，但**不保证生效，也不会改变模型回复文本的语种**。需要文本也切换语言时应在提示词或会话配置中另行约束。

> **注意**：文档中同时存在 Qwen-Audio 3.1、3.0、CosyVoice v3/v3.5、Qwen-TTS（`qwen3-tts-flash-realtime`）等多套模型与音色体系，命名与能力集不一致（例如 Qwen-TTS 音色使用 `Cherry`、`Serena` 等英文标识，Qwen-Audio-TTS 使用 `longanhuan_v3.1` 形式）。选型时以对应模型的音色列表为准，不要按名称相似推断兼容性。

> **注意**：Qwen-Audio-Live 快速开始示例中，连接 URL 的 `model` 为 `qwen-audio-3.1-live`，而 `session.update` 内的 `model` 为 `qwen-audio-4.0-realtime-preview`，两者含义不同（前者为接入模型，后者为会话模型），照抄时勿混淆或随意统一。

### 其他

- 马来语不在 Qwen-Audio-Realtime 支持语种内；印尼语、英语、中文俚语建议用 `qwen-audio-3.1-realtime-plus` 并以真实业务语音验证。
- 8 kHz 电话音频需选择匹配的模型与采样率；降噪/AEC 是否启用应用同一组标注音频对比前后识别效果再决定。
- 音频生成同一提示词多次生成结果可能不同；仅需固定文本转人声时用语音合成即可。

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


