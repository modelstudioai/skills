# model experience omni modal

百炼全模态（Omni）系列模型支持文本、图片、音频、视频的统一理解，并按模型不同输出文本或文本+语音，覆盖音视频内容分析、实时语音/视频对话、实时同传与音视频文件翻译等场景。调用方式分为两类：HTTP 请求式的 Chat Completions / Responses（文档中称"非实时"，指请求式调用而非延后处理），以及基于 WebSocket / WebRTC / AOQ 的 Realtime API。本页汇总模型选型、关键参数、接入方式与限制，细节以各原始文档为准。

## 支持的模型与功能

选型总览见 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，目录结构见 [全模态](../../raw/model-user-guide/model-experience/omni-modal.md)。

| 模型 ID | API | 输入 | 输出 | Function Calling | 联网搜索 | 思考模式 |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash` | Chat Completions / Responses | 文本、音频、图片、视频 | 仅文本 | 支持 | 支持 | 默认开启 |
| `qwen3.8-omni-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 文本、音频、图片、视频 | 文本 + 音频 | 支持（含 MCP） | 支持 | — |
| `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本、音频、图片、视频 | 文本 + 音频 | 支持（仅北京、仅文本输出） | 支持 | 不支持 |
| `qwen3.5-omni-*-realtime` | Realtime（WebSocket） | 文本、音频、图片、视频 | 文本 + 音频 | 支持 | 支持 | 不支持 |
| `qwen3-omni-flash` | Chat Completions | 文本、音频、图片、视频 | 文本 + 音频 | 支持 | 不支持 | 支持 |
| `qwen3-omni-flash-realtime-2025-09-15` | Realtime（WebSocket） | 文本、音频、图片、视频 | 文本 + 音频 | 不支持 | 不支持 | 不支持 |
| `qwen3.8-livetranslate-flash-realtime` | Realtime（WebSocket / WebRTC / AOQ） | 音频、图片 | 文本（+音频） | — | — | — |
| `qwen3.5-livetranslate-flash-realtime` | Realtime（WebSocket） | 音频、图片 | 文本（+音频） | — | — | — |
| `qwen3-livetranslate-flash` | Chat Completions | 音频、视频 | 文本（+音频） | — | — | — |

按任务选择：

- **音视频理解 / 会议纪要 / 字幕 / 打标**：`qwen3.8-omni-flash`（1M Token 上下文、多通道空间音频、隐式缓存与 Responses Session 缓存）。
- **实时语音/视频对话**：`qwen3.8-omni-flash-realtime`，支持 `semantic_vad` 语义轮次检测（过滤附和声、背景音）、多通道音频（WebSocket 支持 1/2/4 声道）、视频聚合、MCP、声音复刻。
- **需要语音输出的离线调用**：`qwen3.5-omni-plus` / `qwen3.5-omni-flash`。
- **实时同传**：`qwen3.8-livetranslate-flash-realtime`，60 种语言（29 种音频+文本、31 种仅文本），时延低至 2.3 秒，支持说话人分离、热词、声音复刻。
- **音视频文件翻译**：`qwen3-livetranslate-flash`。
- **纯语音对话（语义 VAD）**：Qwen-Audio Realtime 系列（`smart_turn` / `smart_turn_v2`，推荐后者），属于语音目录，不在本目录内。

> **注意**：`qwen3.8-omni-flash`（非实时）**只输出文本**。需要语音回复时不要选它，应改用 `qwen3.5-omni-*`（离线）或 `qwen3.8-omni-flash-realtime`（实时）。

## 关键参数

### 非实时（Chat Completions，OpenAI 兼容）

详见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。

| 参数 | 说明 |
| --- | --- |
| `messages[].content[].type` | `text` / `input_audio`（`data` 为 URL 或 Base64，`format` 如 `wav`）/ `image_url` / `video_url` |
| `modalities` | `["text"]` 或 `["text","audio"]`；输出音频时必填 |
| `audio` | `{"voice": "Tina", "format": "wav"}`，输出采样率 24 kHz |
| `stream` | 输出音频时**必须**为 `true`；建议配 `stream_options={"include_usage": true}` |
| `extra_body.translation_options` | 翻译模型专用：`source_lang` / `target_lang`（非 OpenAI 标准参数，Python SDK 需走 `extra_body`） |

响应解析：文本读 `chunk.choices[0].delta.content`；思考内容读 `delta.reasoning_content`（`qwen3.8-omni-flash` 默认开启思考，思考 Token 计入 `usage.completion_tokens_details.reasoning_tokens`）；音频读 `delta.audio["data"]`，拼接 Base64 后按 24 kHz、单声道、16-bit 解码保存。

### 实时（Realtime API）

详见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。核心事件：`session.update` → `input_audio_buffer.append` →（Manual 模式）`input_audio_buffer.commit` → `response.create`；服务端返回 `response.audio.delta`、`response.audio_transcript.delta` / `response.text.delta`、`response.done`。

`session.update` 常用字段（`qwen3.8-omni-flash-realtime`）：

```json
{
  "type": "session.update",
  "session": {
    "modalities": ["text", "audio"],
    "turn_detection": null,
    "audio": {
      "input": {"format": {"type": "pcm", "sample_rate": 16000,
        "sample_format": "s16le", "channels": 1,
        "packing": "interleaved", "channel_layout": "mono"}},
      "output": {"voice": "longanlingxin",
        "format": {"type": "pcm", "sample_rate": 24000}}
    }
  }
}
```

- `turn_detection: null` 为 Manual 模式（客户端 commit 后 `response.create`）；设为 `semantic_vad` 由服务端判定轮次。
- 输入音频推荐 16 kHz / 16-bit / 单声道 / 无文件头 PCM；输出为 24 kHz PCM（**不是 WAV**，播放前需自行封装 WAV 头）。
- 音色通过 `session.audio.output.voice` 设置，默认 `Tina`。

### 实时翻译的会话参数

详见 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。两代模型字段不同：

| 配置项 | `qwen3.8-livetranslate-flash-realtime` | `qwen3.5-livetranslate-flash-realtime` |
| --- | --- | --- |
| 目标语种 | `session.translation.language` | 同左 |
| 源语种 | 自动识别，不可指定 | `session.input_audio_transcription.language`（省略则自动） |
| 输出模态 | `session.output_modalities` | `session.modalities` |
| 音频格式/采样率 | `session.audio.input.format` / `audio.output.format`（支持 `opus` 输入） | `session.sample_rate`、`session.input_audio_format`、`session.output_audio_format` |
| 音色 | `session.audio.output.voice`（默认 `Tina`） | `session.voice`（默认 `Tina`） |
| 原文识别 | 始终开启，同传模型直出，不可关闭 | 由 `session.input_audio_transcription.model` 控制（`qwen3-asr-flash-realtime` 开启 / `null` 关闭） |
| 轮次检测 | 默认 `session.audio.input.turn_detection.type = speaker_detection` | `session.turn_detection`（VAD 默认 / `null` 为 Manual） |
| 图片输入 | 需将 `session.input_modalities` 设为 `["audio","video"]` | — |
| 热词 | `session.translation.corpus.phrases`，建议 ≤ 1000 个 | 同左 |

> **注意**：增量文本事件名两代不同——3.8 用 `response.text.delta` / `response.audio_transcript.delta`，3.5 用 `response.text.text` / `response.audio_transcript.text`（含 `text` 已确认文本与 `stash` 预测文本）。字段结构与语义均不同，**请勿混用**；Omni 对话模型统一使用 `.delta`。

### 音色与语言范围

音色 `voice` 取值、试听与语言范围见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。

- 默认音色：Qwen3.8-Omni / Qwen3.5-Omni 系列为 `Tina`；Qwen3-Omni 系列为 `Cherry`。
- Qwen3.8/3.5 系列多数音色覆盖「中文（含方言口音）+ 28 种外语」；Qwen3-Omni 系列仅「中文 + 9 种外语」。
- 模型整体支持 113 种输入语种/方言、36 种语音生成语种/方言，但**单个音色的可用语言范围小于模型整体范围**，选音色前需核对该表。

## 使用方式

### 接入地址与鉴权

统一使用 Bearer Token（`Authorization: Bearer $DASHSCOPE_API_KEY`），API Key 必须与 API Host 同地域（北京 / 新加坡的 Key 不通用）。

| 方式 | 地址（华北2 北京） |
| --- | --- |
| Chat Completions | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Realtime WebSocket | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>` |
| Realtime WebRTC | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<模型名>`，`Content-Type: application/sdp`，请求体为 Offer SDP，返回 Answer SDP |
| Realtime AOQ | 由业务 AppServer 通过 HTTP 获取连接凭证 |

`{WorkspaceId}` 为业务空间 ID（控制台「业务空间详情」查看）。协议选型：WebSocket 适合服务端集成；WebRTC 适合浏览器端低延迟（UDP 传输、内置回声消除与降噪）；客户端且看重弱网稳定性、双工降噪时优先 AOQ。

### 最小示例：非实时音频理解

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "总结这段录音的主要内容。"},
        {"type": "input_audio", "input_audio": {"data": os.environ["AUDIO_URL"], "format": "wav"}},
    ]}],
    stream=True,
    stream_options={"include_usage": True},
)
```

SDK 版本要求：OpenAI Python SDK ≥ 1.52.0，Node.js SDK ≥ 4.68.0；DashScope 实时示例需 Python ≥ 3.10 及 `pyaudio`、`websocket-client`。

### 文件翻译

参见 [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md)：`messages` 中**有且仅有一条 `user` 消息**，`content` 传音频/视频 URL 或 Base64；`translation_options` 设置源/目标语种（省略 `source_lang` 会启用自动检测，但显式指定准确率更高）；`modalities=["text","audio"]` 时必须设置 `audio.voice`。

### 声音复刻

参见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。流程为「先创建，后使用」：

1. 调用 `qwen-voice-enrollment`（`POST /api/v1/services/audio/tts/customization`，`input.action=create`）上传参考音频，**必须指定 `target_model`**，返回 `output.voice`。
2. 在 Omni 实时/非实时调用中传入该 `voice`，**调用模型必须与 `target_model` 完全一致**，否则合成失败。

可驱动的 `target_model`：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`、`qwen3.5-omni-plus`、`qwen3.5-omni-flash`。

参考音频要求：WAV(16bit)/MP3/M4A，推荐 10~20 秒（≤60 秒），< 10 MB，采样率 ≥ 24 kHz，单声道；至少 3 秒连续清晰朗读、无背景音乐/噪声/他人人声，不接受唱歌音频。

## 限制和注意事项

- **时长上限**：`qwen3.8-omni-flash` 音频最长 3 小时、视频最长 2 小时；Qwen3.5-Omni（非实时）音频最长 3 小时、视频最长 1 小时。
- **上下文**：`qwen3.8-omni-flash` 支持 1M Token；`qwen3-livetranslate-flash` 上下文 53,248 / 最大输入 49,152 / 最大输出 4,096 Token。
- **翻译模型限制**：`qwen3-livetranslate-flash` 仅支持单轮翻译，不支持多轮对话、不支持 `system` 消息，且仅支持 OpenAI 兼容协议的**流式**输出。
- **地域**：Realtime 支持北京、新加坡；Qwen3.5-Omni 非实时的 Function Calling 仅在北京地域、且仅文本输出时可用。
- **输出音频格式**：Realtime 与翻译模型输出均为 24 kHz PCM/Base64 分片，需自行拼接解码或封装 WAV；不要直接当 WAV 文件播放。
- **旧域名迁移**：北京地域建议从 `https://dashscope.aliyuncs.com` 迁移到 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；`qwen3.8-omni-flash-realtime` **必须**使用绑定业务空间的地址。
- **计费**：思考内容计入 `reasoning_tokens`；音频输入/输出分别统计 `audio_tokens`，需按模态核算成本。

> **注意**：语种数量口径不一致。[音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) 正文称 `qwen3-livetranslate-flash` 支持 18 种语言互译，而 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) 的语言对照表中该模型列出的可用语种明显多于 18 项（部分标注"仅文本"）。以模型详情页与控制台的实际语种列表为准，跨语言链路建议先做小样本验证。

> **注意**：概述的"所有模型"章节在 Qwen3.5-Livetranslate 表格处内容被截断（`qwen3.5-livetranslate-flash` 的 API 信息不完整），且部分模型（如 `qwen3.5-omni-*-2026-03-15` 快照版）仅在概述中出现。模型名称、上下文、价格、快照版本与并发限流请以百炼控制台及限流文档为准，避免在代码中硬编码未确认的快照版本号。

> **注意**：`semantic_vad`（Qwen-Omni-Realtime）与 `smart_turn` / `smart_turn_v2`（Qwen-Audio-Realtime）属于不同模型系列的轮次检测配置，参数名不可互换；LiveTranslate 3.8 默认使用 `speaker_detection`，与前两者也不同。

## 来源文档

- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)


