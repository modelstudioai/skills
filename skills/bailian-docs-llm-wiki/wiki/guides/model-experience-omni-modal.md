# model experience omni modal

百炼全模态（Omni）系列模型支持文本、音频、图片和视频的统一理解与生成，覆盖音视频内容分析、实时语音对话、实时翻译和声音复刻等场景。本文汇总各模型的选型建议、接入方式、关键参数和使用限制，帮助开发者快速完成集成。

## 支持的模型与功能

根据 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，按场景选择模型：

| 场景 | 推荐模型 | API 类型 | 输出 |
|------|----------|----------|------|
| 音视频理解与文本生成 | `qwen3.8-omni-flash` | Chat Completions / Responses | 仅文本 |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） | 文本 + 音频 |
| 离线语音输出 | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 文本 + 音频 |
| 实时语音翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） | 文本 + 音频 |
| 音视频文件翻译 | `qwen3-livetranslate-flash` | Chat Completions | 文本 + 音频 |
| 声音复刻 | `qwen3.8-omni-flash-realtime`；`qwen3.5-omni-plus` / `flash` | 对应模型 API | 自定义音色音频 |

### 核心能力矩阵

- **Function Calling**：`qwen3.8-omni-flash`、`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus/flash`（文本输出）、`qwen3.5-omni-*-realtime`、`qwen3-omni-flash` 均支持。
- **联网搜索**：`qwen3.8-omni-flash`、`qwen3.8-omni-flash-realtime`、`qwen3.5-omni` 系列支持。
- **思考模式**：`qwen3.8-omni-flash` 默认开启，返回 `reasoning_content` 字段；`qwen3-omni-flash` 支持；其余模型不支持。
- **MCP 工具**：仅 `qwen3.8-omni-flash-realtime` 支持远程 MCP 工具调用。
- **多通道音频**：`qwen3.8-omni-flash-realtime` WebSocket 接入支持 1/2/4 声道。

## 关键参数

### 非实时模型（Chat Completions）

通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用，详见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "总结这段录音的主要内容。"},
            {"type": "input_audio", "input_audio": {
                "data": "<audio-url-or-base64>",
                "format": "wav",
            }},
        ],
    }],
    stream=True,
    stream_options={"include_usage": True},
)
```

关键参数说明：

| 参数 | 说明 |
|------|------|
| `model` | 模型 ID，如 `qwen3.8-omni-flash`、`qwen3.5-omni-plus` |
| `messages[].content[].type` | `text`、`input_audio`、`image_url`、`video_url` |
| `modalities` | 输出模态：`["text"]` 或 `["text", "audio"]`（仅 Qwen3.5-Omni 支持音频输出） |
| `audio.voice` | 音色名称，如 `Tina`、`Cherry` |
| `audio.format` | 输出音频格式，如 `wav` |
| `stream` | 必须为 `True`（流式输出） |

> **注意**：`qwen3.8-omni-flash` 仅支持文本输出，不支持 `modalities: ["text", "audio"]`。需要语音输出时请使用 `qwen3.5-omni-plus` 或 `qwen3.5-omni-flash`。

### 实时模型（Realtime API）

通过 WebSocket/WebRTC/AOQ 接入，详见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。

连接地址格式：
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime
```

会话配置核心事件 `session.update`：

| 字段 | 说明 |
|------|------|
| `session.modalities` | `["text", "audio"]` |
| `session.turn_detection` | `null`（Manual 模式）或 `{"type": "semantic_vad"}`（语义 VAD） |
| `session.audio.input.format` | `type: "pcm"`, `sample_rate: 16000`, `channels: 1` |
| `session.audio.output.voice` | 音色，默认 `Tina` |
| `session.audio.output.format` | `type: "pcm"`, `sample_rate: 24000` |

交互模式：
- **VAD 模式**：服务端自动检测语音起止并触发回复，支持 `semantic_vad` 过滤附和声。
- **Manual 模式**：客户端发送 `input_audio_buffer.commit` 后再发送 `response.create` 触发回复。

### 翻译模型

根据 [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)，实时翻译的关键配置：

| 字段 | 说明 |
|------|------|
| `session.translation.language` | 目标语种，如 `en`、`ja` |
| `session.output_modalities` | `["text"]` 或 `["text", "audio"]`（默认） |
| `session.translation.corpus.phrases` | 热词列表，建议不超过 1000 个 |
| `session.input_modalities` | 需含图片时设为 `["audio", "video"]` |

文件翻译模型 `qwen3-livetranslate-flash` 通过 `extra_body` 传入翻译选项：
```python
extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}}
```

> **注意**：`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5-livetranslate-flash-realtime` 的会话字段命名不同（如 `session.output_modalities` vs `session.modalities`），响应事件也有差异（`response.text.delta` vs `response.text.text`），请勿混用。

## 使用方式

### 地域与鉴权

- **支持地域**：华北2（北京）、新加坡。各地域 API Key 不互通。
- **调用地址**：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`，需替换为实际业务空间 ID。
- **鉴权**：HTTP Header `Authorization: Bearer <DASHSCOPE_API_KEY>`。

### SDK 要求

| 语言 | SDK | 最低版本 |
|------|-----|----------|
| Python | `openai` | 1.52.0 |
| Node.js | `openai` | 4.68.0 |
| Python（Realtime） | `dashscope` | 2.0.1 |
| Python（WebSocket 原生） | `websocket-client` | — |

### 声音复刻流程

参考 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)：

1. **创建音色**：调用 `qwen-voice-enrollment` 接口上传参考音频，指定 `target_model`。
2. **使用音色**：在 Omni 调用中传入返回的 `voice` 值，模型必须与 `target_model` 一致。

音频要求：WAV/MP3/M4A，10~20 秒（最长 60 秒），≥24 kHz，单声道，＜10 MB，需包含至少 3 秒连续清晰朗读。

## 限制和注意事项

### 输入限制

| 模型 | 音频上限 | 视频上限 | 上下文 |
|------|----------|----------|--------|
| `qwen3.8-omni-flash` | 3 小时 | 2 小时 | 1M Token |
| `qwen3.5-omni-plus/flash` | 3 小时 | 1 小时 | — |
| `qwen3-livetranslate-flash` | — | — | 53,248 Token（最大输入 49,152） |

### 语言支持

- **输入识别**：Qwen3.8-Omni-Flash、Qwen3.8-Omni-Flash-Realtime、Qwen3.5-Omni 支持 113 种语言/方言。
- **语音生成**：Qwen3.8-Omni-Flash-Realtime 支持 36 种语种/方言（与 Qwen3.5-Omni-Realtime 一致）。
- **实时翻译**：Qwen3.8/3.5-LiveTranslate 支持 60 种语言（29 种音频+文本，31 种仅文本）。
- **文件翻译**：Qwen3-LiveTranslate 支持 18 种语言。

### 其他限制

- 所有非实时模型**必须使用流式输出**（`stream=True`）。
- `qwen3-livetranslate-flash` 仅支持单轮翻译，不支持多轮对话和 System Message。
- 声音复刻的 `target_model` 必须与后续调用模型严格一致，否则合成失败。
- 默认音色：Qwen3.8/3.5-Omni 系列为 `Tina`；Qwen3-Omni 系列为 `Cherry`。
- 输出音频采样率固定为 24 kHz PCM（非实时模型可输出 WAV）。
- 输入音频推荐 16 kHz、16-bit、单声道 PCM。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)


