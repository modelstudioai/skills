# model experience omni modal

百炼全模态（Omni）模型支持文本、音频、图片和视频的统一理解与生成，覆盖音视频分析、实时语音对话、同声传译和声音复刻等场景。开发者可通过 Chat Completions API（非实时）或 Realtime API（WebSocket / WebRTC / AOQ）接入，按需选择文本输出或语音输出模式。

## 支持的模型与功能

根据[全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，核心模型按场景分为以下几类：

| 场景 | 推荐模型 | API 类型 |
|------|----------|----------|
| 音视频理解与文本生成 | `qwen3.8-omni-flash` | Chat Completions / Responses |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） |
| 离线语音输出 | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions |
| 实时翻译（60 种语言） | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 音视频文件翻译（18 种语言） | `qwen3-livetranslate-flash` | Chat Completions |
| 声音复刻 | `qwen3.8-omni-flash-realtime`；`qwen3.5-omni-plus/flash` | Realtime / Chat Completions |

**关键能力差异：**

- **Function Calling**：`qwen3.8-omni-flash`、`qwen3.8-omni-flash-realtime`、`qwen3.5-omni` 系列均支持；`qwen3-omni-flash-realtime` 不支持。
- **联网搜索**：`qwen3.8-omni-flash` 及其实时版本、`qwen3.5-omni` 系列支持。
- **思考模式**：仅 `qwen3.8-omni-flash`（默认开启）和 `qwen3-omni-flash` 支持。
- **MCP 工具调用**：仅 `qwen3.8-omni-flash-realtime` 支持远程 MCP。

## 关键参数

### 输入限制

| 模型 | 最大音频时长 | 最大视频时长 | 上下文长度 |
|------|-------------|-------------|-----------|
| `qwen3.8-omni-flash` | 3 小时 | 2 小时 | 1M Token |
| `qwen3.5-omni` 系列 | 3 小时 | 1 小时 | — |
| `qwen3-livetranslate-flash` | — | — | 53,248 Token（输入上限 49,152） |

### 音频格式

- **实时模型输入**：PCM 16 kHz、16-bit、单声道（默认），也支持 Opus。
- **实时模型输出**：PCM 24 kHz。
- **非实时语音输出**：WAV 24 kHz（通过 `audio.format` 指定）。
- **多通道音频**：`qwen3.8-omni-flash-realtime` WebSocket 接入支持 1、2、4 声道。

### 语种支持

- 输入识别：113 种语言和方言（Qwen3.8 / Qwen3.5-Omni）。
- 语音生成：36 种语言和方言（Qwen3.8-Omni-Flash-Realtime）。
- 实时翻译：60 种语言（29 种音频+文本，31 种仅文本）。

### 音色配置

默认音色为 `Tina`（Qwen3.8 / Qwen3.5 系列）或 `Cherry`（Qwen3 系列）。完整音色列表见[音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。实时模型通过 `session.audio.output.voice` 设置；非实时模型通过 `audio.voice` 参数设置。

## 使用方式

### 非实时调用（Chat Completions）

通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，详见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。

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
            {"type": "input_audio", "input_audio": {"data": "<audio_url>", "format": "wav"}},
        ],
    }],
    stream=True,
    stream_options={"include_usage": True},
)
```

需要语音输出时使用 `qwen3.5-omni-plus`，添加 `modalities=["text", "audio"]` 和 `audio={"voice": "Tina", "format": "wav"}`。

### 实时调用（Realtime API）

通过 WebSocket / WebRTC / AOQ 接入，详见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。

**连接地址格式：**
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime
```

**交互模式：**
- **VAD 模式**：服务端自动检测语音起止，支持 `semantic_vad` 过滤无意义附和声。
- **Manual 模式**：客户端手动提交音频缓冲区后请求回复。

**协议选型建议：**
- WebSocket：服务端集成，快速接入。
- WebRTC：浏览器端低延迟场景，内置回声消除和降噪。
- AOQ：客户端对接，弱网稳定性优先。

### 实时翻译

详见[实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。核心流程：

1. 建立 WebSocket 连接，指定 `model=qwen3.8-livetranslate-flash-realtime`。
2. 通过 `session.update` 配置目标语种（`session.translation.language`）、输出模态（`session.output_modalities`）和音色。
3. 持续发送 `input_audio_buffer.append` 事件，服务端自动检测说话人并生成翻译。
4. 接收 `response.text.delta`（文本）或 `response.audio.delta`（音频）。

支持热词配置（`session.translation.corpus.phrases`，建议不超过 1000 个）和声音复刻。

### 声音复刻

详见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。流程为"先创建音色，后使用音色"：

1. 调用创建音色接口（模型 `qwen-voice-enrollment`），上传参考音频，指定 `target_model`。
2. 在后续 Omni 调用中传入返回的 `voice` 值，**模型必须与 `target_model` 一致**。

**音频要求：** WAV/MP3/M4A，推荐 10~20 秒（最长 60 秒），≥24 kHz 单声道，＜10 MB，需包含至少 3 秒连续清晰朗读。

## 限制和注意事项

- **地域**：支持华北2（北京）和新加坡，各地域 API Key 不互通。
- **业务空间域名**：`qwen3.8-omni-flash-realtime` 必须使用绑定业务空间的调用地址（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）。
- **文件翻译限制**：`qwen3-livetranslate-flash` 仅支持单轮翻译，不支持多轮对话和 System Message，仅支持流式输出。
- **SDK 版本**：OpenAI Python SDK ≥ 1.52.0，Node.js SDK ≥ 4.68.0；DashScope Python SDK ≥ 2.0.1。
- **思考模式计费**：`qwen3.8-omni-flash` 默认开启思考，思考部分计入 `reasoning_tokens`。

> **注意**：`qwen3.5-livetranslate-flash-realtime` 与 `qwen3.8-livetranslate-flash-realtime` 的事件字段存在差异——前者使用 `response.text.text` 返回增量文本，后者使用 `response.text.delta`；前者的输出模态字段为 `session.modalities`，后者为 `session.output_modalities`。两者不可混用，迁移时需对照各自文档调整。

> **注意**：概述文档中提到 Qwen3.8-Omni-Flash 支持视频最长 2 小时，而 Qwen3.5-Omni 系列视频上限为 1 小时。选型时请根据实际视频时长选择合适模型。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)


