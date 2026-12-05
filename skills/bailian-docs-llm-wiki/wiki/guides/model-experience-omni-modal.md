# model experience omni modal

百炼全模态（Omni）系列模型支持文本、音频、图片和视频的统一理解与生成，覆盖音视频内容分析、实时语音对话、实时/离线翻译和声音复刻等场景。开发者可通过 OpenAI 兼容的 Chat Completions API（非实时）或 Realtime API（WebSocket / WebRTC / AOQ）接入，按输出需求选择仅文本或文本+语音的模型。

## 支持的模型与功能

根据 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，核心模型按场景划分如下：

| 场景 | 推荐模型 | API | 输入 → 输出 |
| --- | --- | --- | --- |
| 音视频理解、文本生成（会议纪要、字幕、内容打标） | `qwen3.8-omni-flash` | Chat Completions / Responses | 文本/音频/图片/视频 → 仅文本 |
| 实时音视频对话（语音助手、智能客服、视觉问答） | `qwen3.8-omni-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） | 文本/音频/图片/视频 → 文本+音频 |
| 离线语音输出（上传文件生成语音回复） | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本/音频/图片/视频 → 文本+音频 |
| 实时语音/音视频翻译（同传） | `qwen3.8-livetranslate-flash-realtime` | Realtime API | 音频/图片 → 目标语种文本+音频 |
| 音视频文件翻译（配音、播客翻译） | `qwen3-livetranslate-flash` | Chat Completions | 音频/视频 → 目标语种文本+音频 |
| 纯语音实时对话（语义 VAD） | Qwen-Audio Realtime 系列 | Realtime API（WebSocket） | 音频 → 文本+音频 |

关键能力差异：

- **思考模式**：`qwen3.8-omni-flash` 默认开启，响应含 `reasoning_content` 字段，思考 token 计入 `usage.completion_tokens_details.reasoning_tokens`；Qwen3.5-Omni 系列不支持。
- **Function Calling**：Qwen3.8-Omni 两个型号均支持；Qwen3.5-Omni 非实时版仅在北京地域、文本输出时支持；`qwen3-omni-flash-realtime-2025-09-15` 不支持。
- **联网搜索**：Qwen3.8-Omni 系列、Qwen3.5-Omni 系列支持；Qwen3-Omni 系列不支持。
- **MCP 工具**：仅 `qwen3.8-omni-flash-realtime` 支持远程 MCP 工具。
- **上下文**：`qwen3.8-omni-flash` 支持 1M Token 上下文、多通道空间音频、隐式缓存和 Responses Session 缓存。

## 关键参数

### 非实时调用（Chat Completions）

- `model`：模型 ID，如 `qwen3.8-omni-flash`。
- `messages[].content`：多模态数组，元素类型为 `text`、`input_audio`（含 `data` URL/Base64 与 `format`）、`video_url` 等。
- `modalities`：`["text"]` 或 `["text", "audio"]`；需要语音输出时使用 Qwen3.5-Omni 并设置 `audio={"voice": ..., "format": "wav"}`。
- `stream=True`：**语音输出必须流式**；建议加 `stream_options={"include_usage": True}` 获取用量。
- 翻译专用参数 `translation_options`（`source_lang` / `target_lang`）：非 OpenAI 标准参数，Python SDK 需通过 `extra_body` 传入。

### 实时调用（Realtime API）

- 连接地址绑定业务空间：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=...`，请求头 `Authorization: Bearer DASHSCOPE_API_KEY`。
- `session.update` 配置会话：`modalities`、`turn_detection`（VAD / `semantic_vad` / `null` 即 Manual 模式）、输入输出音频格式与音色。
- 音频格式：输入默认 16 kHz、16-bit、单声道 PCM（可配 Opus、1/2/4 声道）；输出固定 24 kHz PCM。
- 事件流：`input_audio_buffer.append` → `commit`（Manual）→ `response.create`；接收 `response.audio.delta`（Base64 音频）、`response.audio_transcript.delta` / `response.text.delta`（文本），以 `response.done` 结束。

> **注意**：LiveTranslate 不同版本的会话字段不一致——`qwen3.8-livetranslate-flash-realtime` 使用 `session.output_modalities`、`session.audio.*`，且原文识别始终开启不可关闭；`qwen3.5-livetranslate-flash-realtime` 使用 `session.modalities`、`session.voice` 等旧字段，增量文本事件为 `response.text.text`（而非 Omni 的 `response.text.delta`），两者不可混用。详见 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

### 音色与声音复刻

- 默认音色：Qwen3.8 / Qwen3.5-Omni 系列为 `Tina`，Qwen3-Omni 系列为 `Cherry`。各音色的语言范围（普通话/方言 + 28 种或 9 种外语）见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。
- 声音复刻流程为"先创建、后使用"：调用 `qwen-voice-enrollment` 创建音色时必须指定 `target_model`，后续对话调用的模型必须与之一致，否则合成失败。参考音频要求：WAV(16bit)/MP3/M4A，推荐 10~20 秒（≤60 秒），<10 MB，≥24 kHz 单声道，含至少 3 秒连续清晰朗读，不接受歌曲。详见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。

## 使用方式

### 非实时：OpenAI 兼容接口

按 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) 的说明，安装 OpenAI SDK（Python ≥1.52.0，Node.js ≥4.68.0），将 `base_url` 指向业务空间专属域名：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "总结这段录音的主要内容。"},
        {"type": "input_audio", "input_audio": {"data": AUDIO_URL, "format": "wav"}},
    ]}],
    stream=True,
    stream_options={"include_usage": True},
)
```

语音输出改用 `qwen3.5-omni-plus`，设置 `modalities=["text","audio"]` 与 `audio` 参数，拼接 `delta.audio["data"]` 的 Base64 片段后按 24 kHz 解码保存。

### 实时：WebSocket / WebRTC / AOQ

[Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) 提供三种协议：WebSocket 适合服务端集成；WebRTC 适合浏览器低延迟场景（UDP 传输、内置回声消除与降噪）；客户端对接且看重弱网稳定性时优先 AOQ。最小可用流程（Manual 模式）：

1. 建立 WebSocket 连接，等待 `session.created`；
2. 发送 `session.update` 配置模态、音频格式与音色，等待 `session.updated`；
3. 分片发送 `input_audio_buffer.append`（Base64 PCM），再 `commit`；
4. 发送 `response.create`，循环接收音频/文本增量直至 `response.done`。

持续麦克风交互可使用 DashScope Python SDK（≥2.0.1）+ pyaudio，选择 VAD 模式由服务端自动检测语音起止。

### 文件翻译

`qwen3-livetranslate-flash` 仅支持单轮、无 system message、OpenAI 兼容流式调用；`messages` 中有且仅有一条 user 消息，content 为待翻译文件 URL 或 Base64。上下文 53,248 token（最大输入 49,152 / 输出 4,096）。

## 限制和注意事项

- **地域与鉴权**：支持北京、新加坡，各地域 API Key 不通用，且必须与 API Host 同地域；`qwen3.8-omni-flash-realtime` 必须使用绑定业务空间的专属域名。
- **输入时长**：`qwen3.8-omni-flash` 支持音频最长 3 小时、视频最长 2 小时；Qwen3.5-Omni 非实时支持音频 3 小时、视频 1 小时。
- **语言范围**：Omni 系列支持 113 种输入语种/方言，但语音生成仅 36 种（Qwen3.8-Realtime 与 Qwen3.5-Realtime 一致）；LiveTranslate 支持 60 种语言互译（29 种音频+文本，31 种仅文本）；`qwen3-livetranslate-flash` 仅 18 种语言。选型时勿把输入语种数当作输出语种数。
- **输出模态**：`qwen3.8-omni-flash` 仅输出文本，需要语音回复请选 Realtime 版或 Qwen3.5-Omni。
- **热词**：LiveTranslate 通过 `session.translation.corpus.phrases` 配置固定译法，建议不超过 1000 个。
- **音频文件处理**：Realtime 输出的 `reply.pcm` 是裸 PCM（24 kHz），需自行封装 WAV 头才能播放。

> **注意**：[全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) 的场景表将"离线音频输出"推荐为 Qwen3.5-Omni，而 Qwen3.8-Omni-Flash 虽为最新旗舰但只输出文本；同时旧版 `qwen3-omni-flash-realtime-2025-09-15` 不支持 Function Calling 和联网搜索，与新版能力差异较大，迁移时请以模型列表为准，不要假设同名系列能力一致。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)


