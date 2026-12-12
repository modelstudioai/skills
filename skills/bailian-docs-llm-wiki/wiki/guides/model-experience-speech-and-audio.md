# model experience speech and audio

百炼平台的语音与音频能力覆盖六大方向：语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成、语音转语音（S2S）。当前主推 Qwen-Audio 3.1 系列模型，统一通过业务空间专属域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）以 HTTP 或 WebSocket 方式调用。本页汇总各方向的模型选型、关键参数、调用方式与已知限制，便于开发者快速定位对应文档。

## 能力总览

| 方向 | 典型任务 | 主推模型 | 入口文档 |
| --- | --- | --- | --- |
| 语音识别 | 实时字幕、录音转写 | `qwen-audio-3.1-asr-flash-*` | [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) |
| 语音合成 | 文本转语音、音色定制 | `qwen-audio-3.1-tts-flash` / `-plus` | [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) |
| 音频理解 | 提示词驱动的转写/问答/翻译 | `qwen-audio-3.1-understanding` | [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) |
| 音频打标 | 异步全要素标注、音轨分离 | `qwen-audio-3.1-captioner` | [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) |
| 音频生成 | 多人对话、播客、音效场景 | 见原文 | [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) |
| 语音转语音 | 实时语音对话、同传 | `qwen-audio-3.1-realtime-*` / `-live` | [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) |

## 通用调用约定

- 在控制台获取 API Key 并配置环境变量 `DASHSCOPE_API_KEY`；获取业务空间 ID，替换示例中的 `{WorkspaceId}`。
- HTTP：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...`；WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`（Live 为 `/api-ws/v1/live`）。
- 流式开关：HTTP 用请求头 `X-DashScope-SSE: enable|disable`；异步任务用 `X-DashScope-Async: enable`，随后轮询 `GET /api/v1/tasks/{task_id}`。
- SDK：DashScope Python ≥ 2.0.1；SSML 场景 Java SDK ≥ 2.20.3。

## 语音识别（ASR）

### 模型选型

按音频输入方式与结果返回需求选择，详见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)：

| 类型 | 场景 | 模型 | 结果特点 |
| --- | --- | --- | --- |
| 实时 | 会议、字幕等持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 中间结果 + 最终结果 |
| 实时 | 输入法、语音消息 | `qwen-audio-3.1-asr-flash-message` | 默认仅句子最终结果，可分别开启中间结果与文本润色 |
| 非实时 | ≤5 分钟短音频 | `qwen-audio-3.1-asr-flash` | 同步返回，可选 SSE |
| 非实时 | 长录音、后台转写 | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务，完成后下载结果文件 |

### 关键参数

- `model`、`input.messages[].content[].input_audio.data`（音频 URL 或 Base64 Data URI）。
- `parameters.format`（如 `wav`）、`parameters.sample_rate`（如 `16000`）。
- `parameters.vocabulary`：即时热词，JSON 对象 `{"词语": 权重}`；预编译热词改为引用热词列表 ID。
- 上下文增强：把业务背景/历史对话作为上下文消息随音频传入。
- 其他能力：文本润色、保留方言表达、敏感词过滤、说话人分离、句子/字词时间戳。

最小同步调用（摘自 [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md)）：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: disable" \
  -d '{"model":"qwen-audio-3.1-asr-flash","input":{"messages":[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"https://.../sample.wav"}}]}]},"parameters":{"format":"wav","sample_rate":16000}}'
```

### 准确率优化与工程实践

- 有术语清单用热词（临时词用即时热词，跨请求复用用预编译热词）；有对话历史/业务说明用上下文增强。参见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。
- 音频预处理：`ffprobe` 检查格式/采样率/声道，`ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav` 统一为 16 kHz 单声道 16-bit WAV；8 kHz 电话音频需选匹配模型与采样率。
- 连接复用：`run-task` → 等 `task-started` → 发音频 → `finish-task` → 等 `task-finished` → 同一连接用新 `task_id` 发起下一任务；同一连接不并行多任务。详见 [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md)。
- 长音频异步转写上限：单文件时长 ≤ 12 小时、大小 ≤ 2 GB。

> **注意**：最佳实践文档仍描述 Fun-ASR-Realtime、Paraformer、Qwen3-ASR-Realtime 等旧模型的协议（Qwen3-ASR-Realtime 使用会话协议，需主动断连，不能按 `run-task`/`finish-task` 复用）。新项目按概述推荐选用 Qwen-Audio 3.1 系列，旧模型协议不要混用。

> **注意**：不同示例中 `sample_rate` 分别写作字符串 `"16000"` 与整数 `16000`，建议统一按对应 API 参考的类型传参，避免解析差异。

## 语音合成（TTS）

### 模型与合成方式

| 需求 | 模型 |
| --- | --- |
| 语音助手、实时对话、低延迟客服 | `qwen-audio-3.1-tts-flash` |
| 有声书、配音、音质与细节优先 | `qwen-audio-3.1-tts-plus` |

合成方式分三种（区别在于文本是否分段输入、音频是否边合成边返回）：非流式、单向流式（一次文本 + 流式音频）、双向流式（持续文本 + 流式音频）。HTTP 一次提交完整文本见 [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md)；分段/持续输入见 [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)。

### 关键参数

- `model`、`input.text`、`input.voice`、`input.format`（`pcm`/`wav`/`mp3`/`opus`）、`input.sample_rate`（最高 48 kHz，常用 24000）。
- 表现力：自然语言 `instruction`（语速、情感、方言）、文本内情感与富语言标签、SSML（`enable_ssml: true`）、Markdown 过滤。
- HTTP 非流式返回 `output.audio.url`（有效期 24 小时）；SSE 流式返回 `output.audio.data`（Base64 音频片段，按序解码追加）。

```python
resp = requests.post(
    'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer',
    headers={"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"},
    json={"model": "qwen-audio-3.1-tts-flash",
          "input": {"text": "你好，欢迎使用阿里云百炼。", "voice": "longanhuan_v3.1",
                    "format": "wav", "sample_rate": 24000}})
audio_url = resp.json()["output"]["audio"]["url"]
```

### 音色

- 系统音色：`voice` 必须属于当前 `model` 的音色列表，不能跨模型混用，否则返回 `InvalidParameter`；`text` 语种需在音色支持范围内。列表见 [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)、[CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)、[Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md)。
- 复刻音色：提供音频样本，`client.audio.voices.create(target_model=..., prefix=..., url=...)`，返回音色 ID 填入 `voice`。参见 [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)。
- 设计音色：用文字描述创建，`client.audio.voice_design.create(target_model=..., voice_prompt=..., preview_text=..., language_hints=["zh"])`，可保存 `preview_audio.data` 试听。参见 [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md)。
- 复刻/设计音色在创建时绑定 `target_model`，**合成请求的模型必须与之一致**；多模型共用同一段声音需分别创建音色。

### SSML 与 LaTeX

- SSML 支持模型：`qwen-audio-3.1/3.0-tts-plus/flash`、`cosyvoice-v3.5-flash/plus`、`cosyvoice-v3-flash/plus`、`cosyvoice-v2`；仅复刻音色或标注支持 SSML 的系统音色可用。
- 所有文本置于 `<speak></speak>`，可并列不可嵌套；XML 特殊字符需转义。
- WebSocket/HTTP 需 `enable_ssml=true`，且 WebSocket 只允许发送一次 `continue-task`（即 SSML 必须一次提交完整文本，不支持分段）。
- LaTeX 公式朗读仅 CosyVoice 系列、仅中文，公式需在支持的标签符号范围内，不支持 Markdown `math` 代码块。详见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

> **注意**：`cosyvoice-v3.5-flash` 与 `cosyvoice-v3.5-plus` **不提供系统音色**，必须先复刻或设计音色再合成；而 SSML 支持模型列表中包含这两个模型，容易误以为可直接用系统音色调用。

### 工程实践要点

- WebSocket 收到 `task-started` 后再按序发送文本；服务端自动分句，完整句立即合成，不完整句暂存至语句完整或 `finish-task`。
- 文本发送完毕必须发 `finish-task` 并继续接收音频直到 `task-finished`，否则音频可能不完整；需要打断时使用取消任务能力。
- 分段间隔过长会增加总时长并造成播放卡顿；流式 WAV 的文件头可能不反映最终长度。
- 播放异常排查：先落地为完整文件，能播则问题在流式播放实现，不能播则检查格式/采样率与后缀一致性。详见 [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md)。

## 音频理解与音频打标

**音频理解**（`qwen-audio-3.1-understanding`）走多模态 generation 接口，用提示词控制任务：语音转写（ASR）、分角色转写（SD）、语音翻译（S2TT）、音频问答与描述（AU）。提示词中可显式声明「指定语种」「方言转写策略」「是否文本润色/归一化」，参数常用 `sample_rate`、`incremental_output`。

**音频打标**（`qwen-audio-3.1-captioner`）为异步任务，接口 `/services/audio/asr/transcription` + `X-DashScope-Async: enable`，输入 `input.file_url`、`parameters.channel_id`；完成后从 `output.transcription_url` 下载结果，`transcripts[].text` 为 JSON 字符串形式的标注。能力包括全要素转写与摘要、声学场景分析、音轨分离（人声/伴奏分离到同一多声道 WAV）、毫秒级时间戳。

打标输入限制：单个公网可下载 URL；≤2 GB、≤5 分钟；采样率 ≥8 kHz；支持 aac/amr/avi/flac/flv/m4a/mkv/mov/mp3/mp4/mpeg/ogg/opus/wav/webm/wma/wmv；语种为中、英、日、韩、法、德、西。

> **注意**：[音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) 描述的 `qwen-audio-turbo` / `qwen-audio-turbo-latest` 属于旧版免费体验模型（额度用完不可调用、不支持付费，官方建议改用 Qwen-Omni），与当前 [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) 使用的 `qwen-audio-3.1-understanding` 不是同一条路线。新接入请勿基于 `qwen-audio-turbo` 设计生产链路。

## 音频生成

面向「一次生成完整声音场景」：多人对话、播客、有声书、广播剧，并可同时生成音效与环境音。输入为文本描述（可带参考音频），提示词需显式刻画场景、背景声、每个角色的年龄/音色/语速/语气，以及逐句台词与停顿、重音、非语言动作（笑声、吸气声等）。同一提示词多次生成结果可能不同。仅需固定文本转人声时改用 TTS。参见 [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md)。

## 语音转语音（S2S）

### 路线选择

- **S2S 单模型**：延迟低、端到端保留语调与情绪信息，适合交互式对话。
- **Pipeline（ASR + LLM + TTS）**：各阶段可分别选最优模型，但串行延迟高、音频细节丢失。

### 场景与模型

| 场景 | 模型 | API |
| --- | --- | --- |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API |
| 语音助手 / 客服（含 Function Calling、语义 VAD） | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 对话中委派任务、工具运行期间继续对话 | `qwen-audio-3.1-live` | Realtime API |
| 同声传译 / 直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音 / 播客翻译（文件模式） | `qwen3-livetranslate-flash` | Chat Completions |

Realtime API 提供 WebSocket、WebRTC、AOQ 三种接入；客户端场景若更看重稳定延迟、弱网表现、双工降噪与回声消除，优先考虑 AOQ。

### Qwen-Audio-Realtime 要点

- 事件驱动：`session.update` 配置会话 → `input_audio_buffer.append` 持续送音频 → 接收 `response.audio.delta` / `response.done` → 主动关闭连接。
- 音频规格：输入 PCM 16 kHz / 16 bit / 单声道；输出 PCM 24 kHz / 16 bit / 单声道。
- 轮次检测：`server_vad`（声学）、`smart_turn` / `smart_turn_v2`（语义轮次，推荐 v2，无意义附和不打断）、push-to-talk 手动。
- 说话人增强：`smart_turn*` 模式下传入目标用户预录音频，可锁定目标说话人、屏蔽旁人与噪声。
- 语种指定：`session.input_audio_transcription.language`、`session.output_audio.language`（后者作用于 TTS，不保证生效，也不改变回复文本语种）。3.1 系列比 3.0 系列多支持泰语、越南语、阿拉伯语。
- 支持 Function Calling、联网搜索（可与 FC 同时启用）、对话项增删查、系统音色与复刻音色。

详见 [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md)。

### Qwen-Audio-Live 要点

前台模型负责听与说，任务可委派：`delegation.type = client`（应用自行处理并回传结果）或 Responses 模式（百炼调用配置的后台模型）。工具执行期间前台仍可继续对话、接收补充信息并播报进展。

```python
WEBSOCKET_URL = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live"
session = {
    "model": "qwen-audio-4.0-realtime-preview",   # 会话模型，与 URL 上的接入模型区分
    "modalities": ["text", "audio"],
    "turn_detection": {"type": "duplex"},
    "delegation": {"type": "client"},
}
```

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 虽仍可用但不再维护，应迁移到 `/api-ws/v1/live`。另外 URL 查询参数中的接入模型（`qwen-audio-3.1-live`）与 `session.update` 中的会话模型（示例为 `qwen-audio-4.0-realtime-preview`）是两个不同字段，不要混填。参见 [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)。

## 限制与注意事项汇总

1. **地域与域名**：示例均为华北2（北京），需使用同地域的 API Key 与业务空间 ID；Qwen-Audio-Live 仅支持业务空间专属域名。旧版 `qwen-audio-turbo` 仅限中国内地部署模式。
2. **音色与模型强绑定**：系统音色不可跨模型使用；复刻/设计音色绑定 `target_model`，合成时模型必须一致。
3. **输入规格**：ASR 实时示例为 16 kHz 单声道 16-bit PCM WAV；长音频异步 ≤12 h / ≤2 GB；音频打标 ≤5 min / ≤2 GB、采样率 ≥8 kHz。
4. **URL 可达性**：提交音频 URL 需保证任务处理期间公网可下载，注意权限与有效期；生产环境建议托管到 OSS 并复用已上传文件。
5. **结果时效**：TTS 非流式返回的音频 URL 有效期 24 小时，需及时下载；异步转写/打标结果需轮询任务状态（同时校验 `task_status` 与 `subtask_status`）后下载。
6. **协议不可省略结束事件**：ASR/TTS 的 WebSocket 调用必须发送 `finish-task` 并等待 `task-finished`；SSML 场景只能发送一次 `continue-task`。
7. **能力按模型/音色核对**：多语言与方言、时间戳、SSML、指令控制、文本润色等在不同模型与音色上的支持范围不同，接入前逐项核对对应 API 参数说明。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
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
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)


