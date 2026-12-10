# model experience omni modal

百炼全模态（Omni）系列模型支持文本、音频、图片、视频的统一理解，可按场景输出文本或语音，覆盖音视频内容分析、实时语音/视频对话、实时同传与音视频文件翻译等场景。本页汇总模型选型、接入协议、关键会话参数与调用限制，供开发者快速定位对应文档。模型能力与选型的完整说明见 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)。

## 模型与能力矩阵

| 模型 ID | API | 输入 | 输出 | 典型场景 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash` | Chat Completions / Responses | 文本、音频、图片、视频 | 仅文本 | 音视频理解、会议纪要、字幕、思考模式、Function Calling、联网搜索 |
| `qwen3.8-omni-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 文本、音频、图片、视频 | 文本 + 音频 | 实时音视频对话、Function Calling、MCP、声音复刻 |
| `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本、音频、图片、视频 | 文本 + 音频 | 离线语音输出、声音复刻 |
| `qwen3.5-omni-*-realtime` | Realtime（WebSocket） | 文本、音频、图片、视频 | 文本 + 音频 | 上一代实时对话 |
| `qwen3-omni-flash` / `qwen3-omni-flash-realtime-2025-09-15` | Chat Completions / Realtime | 同上 | 文本（+音频） | 存量兼容 |
| `qwen3.8-livetranslate-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 音频、图片 | 文本 + 音频 | 实时同传，60 语种，时延低至 2.3 秒 |
| `qwen3-livetranslate-flash` | Chat Completions（流式） | 音频、视频 | 文本 + 音频 | 音视频文件翻译 |

要点：

- **思考模式**：`qwen3.8-omni-flash` 默认开启，响应含 `reasoning_content`，思考 token 计入 `usage.completion_tokens_details.reasoning_tokens`；Qwen3.5-Omni 系列不支持思考模式。
- **Function Calling**：Qwen3.8-Omni-Flash（含 Realtime）、Qwen3.5-Omni（仅文本输出、北京地域）、Qwen3.5-Omni-Realtime、`qwen3-omni-flash` 支持；`qwen3-omni-flash-realtime-2025-09-15` 不支持。
- **联网搜索**：Qwen3.8-Omni-Flash / Realtime、Qwen3.5-Omni 系列支持。
- **上下文与时长**：`qwen3.8-omni-flash` 支持 1M Token 上下文、多通道空间音频、隐式缓存与 Responses Session 缓存，音频最长 3 小时、视频最长 2 小时；Qwen3.5-Omni 非实时音频最长 3 小时、视频最长 1 小时。
- **语种**：Qwen3.8/3.5-Omni 支持 113 种输入语言/方言；Qwen3.8-Omni-Flash-Realtime 语音生成覆盖 36 种语种和方言。

> **注意**：`qwen3.8-omni-flash`（非实时）**只输出文本**。需要语音输出时，实时场景选 `qwen3.8-omni-flash-realtime`，文件场景选 `qwen3.5-omni-plus/flash`，不要按"全模态=可输出语音"直接选型。

## 非实时调用（HTTP / OpenAI 兼容）

参见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。"非实时"指 HTTP 请求式调用，并非延后处理。

- Base URL：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 替换为业务空间 ID；API Key 必须与 API Host 同地域。
- SDK 最低版本：OpenAI Python SDK 1.52.0、Node.js SDK 4.68.0。
- 多模态输入通过 `messages[].content` 数组传入：`{"type":"text"}`、`{"type":"input_audio","input_audio":{"data":<URL 或 Base64>,"format":"wav"}}`、`{"type":"video_url","video_url":{"url":...}}`。
- 语音输出（Qwen3.5-Omni）关键参数：`modalities=["text","audio"]`、`audio={"voice":"Tina","format":"wav"}`、`stream=True`（**必须为 True**）。
- 音频从 `chunk.choices[0].delta.audio["data"]` 取 Base64 分片，拼接后解码为 24 kHz、单声道、16-bit PCM，再封装 WAV。

```python
completion = client.chat.completions.create(
    model="qwen3.5-omni-plus",
    messages=[{"role": "user", "content": "你是谁"}],
    modalities=["text", "audio"],
    audio={"voice": "Tina", "format": "wav"},
    stream=True,
    stream_options={"include_usage": True},
)
```

## 实时调用（Realtime API）

参见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。支持地域：北京、新加坡，需使用各地域独立的 API Key。

协议选型：

| 协议 | 适用 | 说明 |
| --- | --- | --- |
| WebSocket | 服务端集成、快速验证 | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=...` |
| WebRTC | 浏览器端低延迟语音 | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=...`，`Content-Type: application/sdp`，请求体为 Offer SDP，响应为 Answer SDP |
| AOQ | 客户端对接、弱网/稳定延迟 | 由业务 AppServer 通过 HTTP 获取连接凭证；内置降噪与回声消除 |

鉴权统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。`qwen3.8-omni-flash-realtime` 必须使用绑定业务空间的专属域名。

最小事件流（Manual 模式）：

```
session.created → session.update → session.updated
→ input_audio_buffer.append (Base64 PCM，按 3200 字节分片)
→ input_audio_buffer.commit → input_audio_buffer.committed
→ response.create
→ response.audio.delta / response.audio_transcript.delta / response.text.delta
→ response.done
```

关键会话参数：

- `session.modalities`：`["text","audio"]`。
- `session.turn_detection`：`null` 为 Manual 模式；VAD 模式由服务端检测语音起止；Qwen3.8-Omni-Flash-Realtime 支持 `semantic_vad`，可过滤附和声与背景音，减少误触发。
- `session.audio.input.format`：`type=pcm`、`sample_rate=16000`、`sample_format=s16le`、`channels`（WebSocket 支持 1/2/4 声道）、`packing=interleaved`。
- `session.audio.output`：`voice`（默认 `Tina`）、`format.sample_rate=24000`。
- 视频聚合可在不需要细粒度视觉信息时降低计算开销。

> **注意**：语义轮次检测的参数名在不同模型族中不一致——Omni-Realtime 使用 `semantic_vad`，而 Qwen-Audio-Realtime 使用 `smart_turn` / `smart_turn_v2`（推荐后者）。跨模型迁移时不要直接复用参数。

## 翻译场景

### 实时同传

参见 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。支持 60 种语言互译（29 种音频+文本、31 种仅文本），具备视觉增强、说话人分离、热词注入与声音复刻能力。

`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5-livetranslate-flash-realtime` 的会话字段**不兼容**，接入时务必区分：

| 配置项 | qwen3.8-livetranslate-flash-realtime | qwen3.5-livetranslate-flash-realtime |
| --- | --- | --- |
| 输出模态 | `session.output_modalities` | `session.modalities` |
| 源语种 | 自动识别，不可指定 | `session.input_audio_transcription.language` |
| 原文识别 | 始终开启，由同传模型直接输出 | 由独立 ASR 生成，`session.input_audio_transcription.model` 设为 `qwen3-asr-flash-realtime` 开启、`null` 关闭 |
| 音频/音色 | `session.audio.input.format` / `session.audio.output.voice` | `session.sample_rate`、`session.input_audio_format`、`session.output_audio_format`、`session.voice` |
| 轮次检测 | 默认 `session.audio.input.turn_detection.type = speaker_detection` | `session.turn_detection`（VAD 默认 / `null` 为 Manual） |
| 增量文本事件 | `response.text.delta` / `response.audio_transcript.delta` | `response.text.text` / `response.audio_transcript.text` |

其他要点：

- 目标语种：`session.translation.language`（如 `en`）。
- 图片输入需先设 `session.input_modalities=["audio","video"]`，否则只处理音频；通过 `input_image_buffer.append` 发送。
- 热词：`session.translation.corpus.phrases`，建议不超过 1000 个。
- 默认输入 16 kHz PCM（可选 Opus），输出固定 24 kHz PCM，默认音色 `Tina`。

> **注意**：`qwen3.5-livetranslate-flash-realtime` 的 `response.text.text` 与 Omni 对话模型的 `response.text.delta` 字段结构与语义不同，**请勿混用**。3.5 版本的 `stash` 为临时预测译文，后续可能被改写，字幕需按 `item_id` 更新。

### 音视频文件翻译

参见 [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md)。`qwen3-livetranslate-flash`（当前等同 `qwen3-livetranslate-flash-2025-12-01`）上下文 53,248 Token，最大输入 49,152、最大输出 4,096。

```python
completion = client.chat.completions.create(
    model="qwen3-livetranslate-flash",
    messages=[{"role": "user", "content": [
        {"type": "input_audio", "input_audio": {"data": "<url>", "format": "wav"}}
    ]}],
    modalities=["text", "audio"],
    audio={"voice": "Cherry", "format": "wav"},
    stream=True,
    extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}},
)
```

- `translation_options` 非 OpenAI 标准参数，Python SDK 需通过 `extra_body` 传入；省略 `source_lang` 启用自动检测，但显式指定可提升准确率。
- 输出音频采样率 24 kHz，读取 `chunk.choices[0].delta.audio["data"]`。

> **注意**：该文档正文称支持 **18 种语言**，而 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) 的语种对照表中 Qwen3-Livetranslate 列出的可用语种明显多于 18 种（含泰语、印尼语等"仅文本"语种）。以概述页的语种表与控制台为准，18 种可能为旧版描述。

## 音色与声音复刻

- 默认音色：Qwen3.8-Omni / Qwen3.5-Omni 系列为 `Tina`；Qwen3-Omni 系列为 `Cherry`。
- 音色与 `voice` 取值、试听、各音色语言范围见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。多数音色覆盖"中文（某种口音）+ 28 种外语"，Qwen3-Omni 系列仅覆盖"中文 + 9 种外语"。
- Realtime 通过 `session.audio.output.voice` 设置音色；非实时通过 `audio.voice` 设置。

声音复刻流程见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)，遵循"先创建、后使用"：

1. 调用 `qwen-voice-enrollment`（`POST /api/v1/services/audio/tts/customization`，`input.action=create`）上传参考音频，**必须指定 `target_model`**。
2. 调用 Omni 接口时传入返回的 `voice`，且模型必须与 `target_model` **完全一致**，否则合成失败。

可驱动的 `target_model`：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`、`qwen3.5-omni-plus`、`qwen3.5-omni-flash`。

参考音频要求：WAV(16bit)/MP3/M4A，推荐 10~20 秒（≤60 秒），文件 <10 MB，采样率 ≥24 kHz，单声道；至少 3 秒连续清晰朗读，停顿 ≤2 秒，无背景音乐/噪声/他人人声，不接受歌唱音频。

> **注意**：系统音色与复刻音色支持的方言范围不同（复刻支持东北话、河南话、长沙话等，系统音色不一定覆盖），复刻前需核对语言要求。另外，Omni 声音复刻接口与语音合成模型的声音复刻接口是两套，不可互换。

## 限制与注意事项

- **地域与域名**：北京、新加坡的 API Key 不通用。北京地域已推出业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，`qwen3.8-omni-flash-realtime` 强制使用；旧域名 `https://dashscope.aliyuncs.com` 仍可用但建议迁移。
- **流式强制**：Qwen3.5-Omni 语音输出、`qwen3-livetranslate-flash` 均只支持流式（`stream=True`）。
- **文件翻译模型的对话限制**：`qwen3-livetranslate-flash` 仅支持单轮翻译，`messages` 中只能有一条 `user` 消息，不支持 `system` 角色与多轮对话。
- **音频格式**：Realtime 输入为无文件头 PCM（16 kHz、16-bit、单声道），输出为 24 kHz PCM，需自行封装 WAV 才能播放；WAV 直接当 PCM 发送会引入噪声。
- **Function Calling 地域限制**：Qwen3.5-Omni 非实时的工具调用仅在北京地域、且仅文本输出时可用。
- **限流与计费**：并发与限流条件以控制台和限流文档为准；思考 token 单独计费统计，长音视频输入需关注 `prompt_tokens_details.audio_tokens`。

> **注意**：文档中出现的 `qwen3.8-*`、`qwen3.5-omni-*-2026-03-15` 等版本与快照信息可能随迭代变化，模型的上下文长度、价格、可用快照请以百炼控制台为准，不要硬编码文档中的版本号。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)


