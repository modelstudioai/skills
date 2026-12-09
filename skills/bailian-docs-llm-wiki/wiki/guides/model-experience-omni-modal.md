# model experience omni modal

百炼全模态（Omni）模型支持文本、音频、图片和视频的统一理解，覆盖音视频内容分析、实时语音/视频对话、实时与离线翻译、声音复刻等场景。调用方式分为两类：非实时的 HTTP 接口（Chat Completions / Responses，OpenAI 兼容）和实时的 Realtime API（WebSocket / WebRTC / AOQ）。本页汇总模型选型、关键参数、接入方式和限制，详细流程见各原始文档。

## 支持的模型与功能

按场景选择模型（完整清单见 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)）：

| 场景 | 推荐模型 | API | 输出 |
| --- | --- | --- | --- |
| 音视频理解与文本生成（会议纪要、字幕、内容打标） | `qwen3.8-omni-flash` | Chat Completions / Responses | 仅文本 |
| 实时语音/视频对话（语音助手、智能客服、视觉问答） | `qwen3.8-omni-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） | 文本 + 音频 |
| 离线语音输出（上传文件生成语音回复） | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本 + 音频 |
| 实时语音/音视频翻译（同传，时延低至 2.3 秒，60 种语言） | `qwen3.8-livetranslate-flash-realtime` | Realtime API | 文本或文本 + 音频 |
| 音视频文件翻译（视频配音、播客翻译） | `qwen3-livetranslate-flash` | Chat Completions | 文本或文本 + 音频 |
| 实时语音对话（语义 VAD、Function Calling） | `qwen-audio-3.1-realtime-plus` / `-flash` 等 Qwen-Audio 系列 | Realtime API（WebSocket） | 文本 + 音频 |

能力要点：

- **输入模态**：Omni 系列均接受文本、音频、图片、视频；LiveTranslate 系列接受音频（Realtime 版可选图片增强）。
- **思考模式**：`qwen3.8-omni-flash` 默认开启，响应含 `reasoning_content`，思考 token 计入 `usage.completion_tokens_details.reasoning_tokens`；Qwen3.5-Omni 系列不支持思考模式。
- **Function Calling**：Qwen3.8-Omni-Flash / -Realtime、Qwen3.5-Omni（北京地域、文本输出）、Qwen-Audio Realtime 等支持；Realtime 版还支持远程 MCP 工具。
- **联网搜索**：Qwen3.8-Omni-Flash / -Realtime、Qwen3.5-Omni、Qwen-Audio Realtime 支持。
- **上下文与缓存**：`qwen3.8-omni-flash` 支持 1M Token 上下文、多通道空间音频、隐式缓存和 Responses Session 缓存。
- **语言**：Qwen3.8-Omni-Flash / -Realtime 与 Qwen3.5-Omni 支持 113 种输入语种/方言；语音生成支持 36 种语种/方言。LiveTranslate 3.8/3.5 支持 60 种语言（29 种音频+文本，31 种仅文本）。

> **注意**：[全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) 中写 Qwen3.8-Omni-Flash 支持"音频最长 3 小时、视频最长 2 小时"，而 Qwen3.5-Omni 为"音频 3 小时、视频 1 小时"，两代模型的视频时长上限不同，选型时勿混用。另外 `qwen3-livetranslate-flash` 在 [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) 中标称支持 18 种语言互译，与概述页语言表中该列的覆盖范围存在出入，以实际调用验证为准。

## 关键参数

### 非实时（Chat Completions）

- `model`：模型 ID，如 `qwen3.8-omni-flash`。
- `messages[].content`：多模态数组，元素类型为 `text`、`input_audio`（`data` 为 URL 或 Base64，`format` 如 `wav`）、`video_url` 等。
- `modalities`：`["text"]` 或 `["text", "audio"]`；需要语音输出时使用 Qwen3.5-Omni 并设置 `audio={"voice": "...", "format": "wav"}`。
- `stream`：语音输出**必须**为 `true`；建议加 `stream_options={"include_usage": True}` 获取用量。
- 翻译专用：`translation_options={"source_lang": "zh", "target_lang": "en"}`（非 OpenAI 标准参数，Python SDK 需经 `extra_body` 传入；省略 `source_lang` 启用自动检测）。

### 实时（Realtime API）

- 连接：查询参数 `?model=<模型ID>`，请求头 `Authorization: Bearer DASHSCOPE_API_KEY`。
- `session.update` 核心字段（以 `qwen3.8-omni-flash-realtime` 为例）：
  - `modalities`：`["text", "audio"]`。
  - `turn_detection`：`null` 为 Manual 模式（客户端 `input_audio_buffer.commit` + `response.create`）；`semantic_vad` 可过滤附和声、背景音，减少轮次误触发。
  - `audio.input.format`：PCM，16 kHz、s16le、单声道；WebSocket 支持 1/2/4 声道。
  - `audio.output`：`voice`（默认 `Tina`）、`format`（PCM，24 kHz）。
- 事件流：输入用 `input_audio_buffer.append`（Base64）；输出读 `response.audio.delta`（音频）、`response.audio_transcript.delta` / `response.text.delta`（文本），`response.done` 表示结束。

> **注意**：`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5-livetranslate-flash-realtime` 的会话字段不兼容：前者用 `session.output_modalities`、`session.translation.language`、`session.audio.*`，后者用 `session.modalities`、`session.voice`、`session.sample_rate` 等；且 3.5 版增量文本事件为 `response.text.text`（含 `stash` 预测文本），与 Omni 的 `response.text.delta` 结构和语义不同，请勿混用。详见 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

## 使用方式

### 非实时调用（OpenAI 兼容）

前提：API Key 与 API Host 同地域；OpenAI Python SDK ≥ 1.52.0，Node.js SDK ≥ 4.68.0。最小示例（音频总结，摘自 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)）：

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
        {"type": "input_audio", "input_audio": {"data": "<wav-url>", "format": "wav"}},
    ]}],
    stream=True,
    stream_options={"include_usage": True},
)
```

语音输出改用 `qwen3.5-omni-plus`，加 `modalities=["text","audio"]` 和 `audio={"voice":"Tina","format":"wav"}`，拼接 `delta.audio["data"]` 后 Base64 解码，按 24 kHz、16-bit、单声道保存为 WAV。

### 实时调用

三种协议选型（见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)）：

- **WebSocket**：服务端集成、快速接入。地址 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=...`（新加坡：`ap-southeast-1`）。
- **WebRTC**：浏览器端低延迟场景，音频走 UDP，内置回声消除与降噪。`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime`，Content-Type 为 `application/sdp`，请求体为 Offer SDP，响应返回 Answer SDP。
- **AOQ**：客户端对接，弱网稳定性、双工降噪优先时选用；通过业务 AppServer 获取连接凭证。

典型流程：等待 `session.created` → 发送 `session.update` → 等待 `session.updated` → 分片发送音频（每片约 3200 字节，即 100 ms @16 kHz）→ Manual 模式下 `commit` + `response.create`，或 VAD 模式下由服务端自动触发 → 接收音频/文本增量直至 `response.done`。麦克风实时对话可用 DashScope Python SDK（≥ 2.0.1）+ pyaudio，Python ≥ 3.10。

### 翻译

- **文件翻译**：`qwen3-livetranslate-flash` 仅支持单轮、无 system message、仅流式输出；`messages` 中有且仅有一条 user 消息传入待翻译文件。上下文 53,248 token（最大输入 49,152 / 输出 4,096）。
- **实时翻译**：`qwen3.8-livetranslate-flash-realtime` 源语种自动识别，默认 `speaker_detection` 自动检测语音起止并区分说话人；图片输入需将 `session.input_modalities` 设为 `["audio","video"]`；热词通过 `session.translation.corpus.phrases` 配置（建议 ≤ 1000 个）。

### 声音复刻

流程为"先创建，后使用"（见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)）：

1. 调用创建音色接口（`model="qwen-voice-enrollment"`），上传参考音频，**必须指定 `target_model`**。
2. 调用 Omni 接口时传入返回的 `voice`，且模型必须与 `target_model` 一致，否则合成失败。

支持的驱动模型：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus/flash-realtime`、`qwen3.5-omni-plus/flash`。参考音频要求：WAV(16bit)/MP3/M4A，推荐 10~20 秒（≤60 秒），<10 MB，采样率 ≥24 kHz，单声道，含至少 3 秒连续清晰朗读，无背景音乐/噪音，不接受唱歌音频。

## 音色

系统音色通过 `voice` 参数指定，完整列表与试听见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)：

- Qwen3.8-Omni / Qwen3.5-Omni 系列默认音色 `Tina`；Qwen3-Omni 系列默认 `Cherry`。
- 多数音色支持中文（普通话或方言）+ 28 种外语；Qwen3-Omni 系列音色仅支持中文 + 9 种外语（英法德俄意西葡日韩）。
- 方言音色示例：四川话 `Sunny`/`Eric`、北京话 `Dylan`、天津话 `Peter`、粤语 `Rocky`/`Kiki`、南京话 `Li`、陕西话 `Marcus`、闽南话 `Joseph Chen`。
- 系统音色与声音复刻支持的方言范围不同，复刻前需核对语言要求。

## 限制和注意事项

- **地域与域名**：支持北京、新加坡，各地域 API Key 不通用。`qwen3.8-omni-flash-realtime` 必须使用绑定业务空间的专属域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧域名 `dashscope.aliyuncs.com` 对其他模型仍可用但建议迁移。
- **音频格式**：Realtime 输入默认 16 kHz / 16-bit / 单声道 PCM（无文件头），输出 24 kHz PCM——收到的 `reply.pcm` 不是 WAV，播放前需自行封装文件头。LiveTranslate 3.8 也支持 Opus 输入。
- **文件时长**：Qwen3.8-Omni-Flash 音频 ≤3 小时、视频 ≤2 小时；Qwen3.5-Omni 音频 ≤3 小时、视频 ≤1 小时。
- **翻译模型约束**：`qwen3-livetranslate-flash` 不支持多轮对话和 system message，仅支持 OpenAI 兼容流式调用。
- **Function Calling 地域限制**：Qwen3.5-Omni 非实时模型的 Function Calling 仅北京地域、文本输出时可用。
- **计费**：思考模式的 reasoning token 计入 completion 用量；并发限流参见控制台与限流文档。
- **旧版模型**：`qwen3-omni-flash-realtime-2025-09-15` 不支持 Function Calling、联网搜索和思考模式，新项目建议直接使用 Qwen3.8 系列。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)


