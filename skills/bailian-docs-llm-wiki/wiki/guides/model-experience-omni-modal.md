# model experience omni modal

百炼全模态（Omni）系列模型支持文本、音频、图片、视频的统一理解，可按场景输出文本或语音，覆盖音视频内容分析、实时语音/视频对话、实时同传与音视频文件翻译、声音复刻等能力。调用方式分为两类：非实时走 HTTP（Chat Completions / Responses，OpenAI 兼容），实时走 Realtime API（WebSocket / WebRTC / AOQ）。本文汇总模型选型、关键参数、接入方式与限制，细节以各原始文档为准。

## 支持的模型与功能

选型总览见 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)。

| 场景 | 推荐模型 | API | 输出 |
| --- | --- | --- | --- |
| 音视频理解、会议纪要/字幕、思考、Function Calling、联网搜索 | `qwen3.8-omni-flash` | Chat Completions / Responses | 仅文本 |
| 实时音视频对话、Function Calling、MCP、声音复刻 | `qwen3.8-omni-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 文本 + 音频 |
| 离线语音输出、声音复刻 | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本 + 音频 |
| 实时同传（60 语种，时延低至 2.3s） | `qwen3.8-livetranslate-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 文本（+ 音频） |
| 音视频文件翻译 | `qwen3-livetranslate-flash` | Chat Completions（流式） | 文本（+ 音频） |
| 语义 VAD 端到端语音对话 | `qwen-audio-3.1-realtime-*` / `qwen-audio-3.1-live` | Realtime | 文本 + 音频 |

能力要点：

- **Function Calling**：Qwen3.8-Omni-Flash（含 Realtime）、Qwen3.5-Omni Plus/Flash（仅文本输出，北京地域）、Qwen3.5-Omni-Realtime、`qwen3-omni-flash`、Qwen-Audio Realtime/Live 支持；`qwen3-omni-flash-realtime-2025-09-15` 不支持。
- **联网搜索**：Qwen3.8-Omni-Flash（含 Realtime）、Qwen3.5-Omni、Qwen-Audio Realtime。
- **思考模式**：`qwen3.8-omni-flash` 默认开启（返回 `reasoning_content`，计入 `reasoning_tokens`）；`qwen3-omni-flash` 支持；Qwen3.5-Omni 系列不支持。
- **输入语种**：Qwen3.8-Omni-Flash / -Realtime、Qwen3.5-Omni 支持 113 种语言/方言识别；Qwen3.8-Omni-Flash-Realtime 语音生成为 36 种语种/方言。
- **其他**：离线 Qwen3.8 支持 1M Token 上下文、多通道空间音频、隐式缓存与 Responses Session 缓存；实时侧支持 MCP、多通道音频（WebSocket 1/2/4 声道）、视频聚合、声音复刻。

## 关键参数

### 非实时（Chat Completions，OpenAI 兼容）

参见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。

| 参数 | 说明 |
| --- | --- |
| `messages[].content` | 多模态数组：`text`、`input_audio`（`data` 为 URL 或 Base64，`format` 如 `wav`）、`video_url` |
| `modalities` | `["text"]` 仅文本；`["text","audio"]` 文本 + 音频（需模型支持语音输出） |
| `audio` | `{"voice": "Tina", "format": "wav"}`，输出音频时必填音色 |
| `stream` | 语音输出**必须**为 `true`；建议 `stream_options={"include_usage": true}` |
| `translation_options` | 翻译模型专用：`source_lang` / `target_lang`；Python SDK 需通过 `extra_body` 传入（非 OpenAI 标准参数） |

响应解析：文本读 `chunk.choices[0].delta.content`（思考读 `reasoning_content`）；音频读 `chunk.choices[0].delta.audio["data"]`，为 Base64 分片，PCM 采样率 24 kHz，可拼接后统一解码或逐片实时播放。

### 实时（Realtime API）

参见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。核心事件流：`session.created` → `session.update` → `session.updated` → `input_audio_buffer.append` → （Manual 下 `commit`）→ `response.create` → `response.audio.delta` / `response.audio_transcript.delta` / `response.text.delta` → `response.done`。

| 配置 | 说明 |
| --- | --- |
| `session.modalities` | `["text","audio"]` |
| `session.turn_detection` | `null` 为 Manual（客户端 `commit` 提交）；VAD 自动断句；Qwen3.8 支持 `semantic_vad` 过滤附和声/背景音 |
| `session.audio.input.format` | `pcm`、`sample_rate=16000`、`s16le`、`channels=1`、`packing=interleaved` |
| `session.audio.output` | `voice`（默认 `Tina`）、`format`：`pcm`、`sample_rate=24000` |
| 工具 | 自定义 Function Calling、远程 MCP，或开启联网搜索 |

### 实时翻译参数（3.8 与 3.5 字段不同）

参见 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

| 用途 | `qwen3.8-livetranslate-flash-realtime` | `qwen3.5-livetranslate-flash-realtime` |
| --- | --- | --- |
| 目标语种 | `session.translation.language` | 同左 |
| 源语种 | 自动识别，不可指定 | `session.input_audio_transcription.language` |
| 输出模态 | `session.output_modalities` | `session.modalities` |
| 音频/音色 | `session.audio.input/output.*`，默认音色 `Tina`，输入 16 kHz PCM（可 `opus`），输出固定 24 kHz PCM | `session.sample_rate`、`session.input_audio_format`、`session.output_audio_format`、`session.voice` |
| 原文识别 | 始终开启，`conversation.item.input_audio_transcription.delta/.completed` | `session.input_audio_transcription.model`（`qwen3-asr-flash-realtime` 开启 / `null` 关闭），增量走 `.text` |
| 断句 | `session.audio.input.turn_detection.type = speaker_detection`（默认，支持说话人分离） | `session.turn_detection`：VAD（默认）/ `null`（Manual） |
| 图片输入 | `session.input_modalities = ["audio","video"]` + `input_image_buffer.append` | 同左（图片可选，音频必需） |
| 热词 | `session.translation.corpus.phrases`，建议 ≤ 1000 个 | 同左 |

> **注意**：`qwen3.5-livetranslate-flash-realtime` 的增量文本事件为 `response.text.text` / `response.audio_transcript.text`，而 Omni 与 3.8 翻译模型使用 `response.text.delta` / `response.audio_transcript.delta`，字段结构与语义不同，**不可混用**。3.5 的 `stash` 为临时预测译文，后续可能被改写，字幕需按 `item_id` 更新。

## 使用方式

### 接入准备

1. 获取对应地域（华北2 北京 / 新加坡）的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`；两地域 Key 不通用，API Key 需与 API Host 同地域。
2. 获取业务空间 ID，替换调用地址中的 `{WorkspaceId}`。`qwen3.8-omni-flash-realtime` **必须**使用绑定业务空间的域名。
3. 安装 SDK：OpenAI Python ≥ 1.52.0、Node.js ≥ 4.68.0；实时示例依赖 `websocket-client`、`dashscope`（≥ 2.0.1）、`pyaudio`（Python ≥ 3.10）。

调用地址：

- HTTP：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
- WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model>`（新加坡 `ap-southeast-1`）
- WebRTC：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model>`，`Content-Type: application/sdp`，请求体为 Offer SDP，返回 Answer SDP
- AOQ：由业务 AppServer 通过 HTTP 获取连接凭证

协议选型：WebSocket 适合服务端集成；WebRTC 适合浏览器低延迟（UDP、内置回声消除/降噪）；客户端且看重弱网稳定性与双工降噪时优先 AOQ。

### 非实时：音视频理解（文本输出）

```python
client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"],
                base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "总结这段录音的主要内容。"},
        {"type": "input_audio", "input_audio": {"data": AUDIO_URL, "format": "wav"}},
    ]}],
    stream=True, stream_options={"include_usage": True},
)
```

语音输出改用 `qwen3.5-omni-plus`，加 `modalities=["text","audio"]`、`audio={"voice":"Tina","format":"wav"}`，累加 Base64 后按 24 kHz / 单声道 / 16-bit 写 WAV。

### 非实时：音视频文件翻译

```python
completion = client.chat.completions.create(
    model="qwen3-livetranslate-flash",
    messages=[{"role": "user", "content": [
        {"type": "input_audio", "input_audio": {"data": AUDIO_URL, "format": "wav"}}]}],
    modalities=["text", "audio"], audio={"voice": "Cherry", "format": "wav"},
    stream=True, extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}},
)
```

视频输入改用 `{"type": "video_url", "video_url": {"url": ...}}`。省略 `source_lang` 会启用自动检测，但显式指定语种准确率更高。详见 [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md)。

### 实时：最小音频问答（Manual）

输入需为 16 kHz、16-bit LE、单声道、无头 PCM；按 3200 字节分片 `input_audio_buffer.append`，随后 `commit` + `response.create`；输出 `reply.pcm` 为 24 kHz PCM，需自行封装 WAV 头后播放。完整代码见 realtime 原文。

### 声音复刻

流程为「先创建，后使用」，详见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)：

1. 调用 `POST /api/v1/services/audio/tts/customization`，`model="qwen-voice-enrollment"`，`input.action="create"`，传入 `target_model`、`preferred_name` 与 `audio.data`（data URI Base64），返回 `output.voice`。
2. 在 Omni 调用中传入该 `voice`（实时侧为 `session.audio.output.voice`），**调用模型必须与 `target_model` 完全一致**，否则合成失败。

可驱动的模型：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus/flash-realtime`、`qwen3.5-omni-plus/flash`。系统音色与 `voice` 取值见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。

## 限制和注意事项

**输入与上下文**

- Qwen3.8-Omni-Flash：音频最长 3 小时、视频最长 2 小时；Qwen3.5-Omni（非实时）：音频最长 3 小时、视频最长 1 小时。
- `qwen3-livetranslate-flash`：上下文 53,248 Token，最大输入 49,152、最大输出 4,096。
- 文件翻译模型仅支持**单轮**、**无 System Message**、**仅流式**（OpenAI 兼容协议）；`messages` 中有且仅有一条 `user` 消息。

**音色与语言**

- 默认音色：Qwen3.8-Omni / Qwen3.5-Omni 系列为 `Tina`，Qwen3-Omni 系列为 `Cherry`。
- 各音色语言范围不同：Qwen3.8/3.5 系列多为「中文 + 28 种外语」，Qwen3-Omni 系列仅「中文 + 9 种外语」；部分音色仅适用特定系列（如 `longanlingxin` 仅 Qwen3.8）。
- 翻译输出中「仅文本」语种不生成语音（如 Livetranslate 的粤语、希腊语等）；Qwen3.8/3.5-Livetranslate 60 语种 = 29 种音频+文本 + 31 种仅文本。

**声音复刻音频要求**：WAV(16bit)/MP3/M4A，推荐 10~20 秒（≤60 秒），<10 MB，采样率 ≥24 kHz，单声道；需含 ≥3 秒连续清晰朗读，停顿 ≤2 秒，无背景音乐/噪声/他人人声，不接受歌唱音频。复刻支持的方言范围与系统音色不同。

**域名迁移**：北京地域推荐从 `https://dashscope.aliyuncs.com` 迁移至 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，旧域名仍可用，但 `qwen3.8-omni-flash-realtime` 只支持业务空间专属域名。

> **注意**：[全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) 的语言对照表中 Qwen3-Livetranslate 列出的可翻译语种明显多于 18 种，而 [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) 正文仍写「支持 18 种语言互译」，后者可能为旧版描述；实际语种以模型详情页/控制台为准。

> **注意**：realtime 文档说明 Qwen3.8-Omni-Flash-Realtime 默认音色为 `Tina`，但其「最小音频问答」示例显式使用 `longanlingxin`；示例中的音色并非默认值，未传 `voice` 时按 `Tina` 处理。

> **注意**：`qwen3.8-omni-flash`（非实时）**仅输出文本**，需要语音回复请改用 Qwen3.5-Omni（离线）或 Qwen3.8-Omni-Flash-Realtime（实时）；概述中「全模态模型支持语音输出」的表述需按具体模型区分。

> **注意**：Qwen3.5-Omni 非实时模型的 Function Calling 标注为「支持（北京，文本输出）」，即存在地域与输出模态限制；实时翻译模型 3.8 与 3.5 的会话字段与事件名不兼容，升级模型时需同步改造客户端。

模型价格、上下文、快照版本与并发限流以百炼控制台及限流文档为准。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)


