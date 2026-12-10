# model experience omni modal

百炼全模态（Omni）模型支持文本、音频、图片和视频的统一理解与生成，覆盖音视频内容分析、实时语音对话、实时翻译和声音复刻等场景。开发者可通过 OpenAI 兼容的 Chat Completions API（非实时）或 Realtime API（WebSocket / WebRTC / AOQ）接入，根据输出需求选择仅文本或文本+语音模式。

## 支持的模型与功能

根据[全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，当前推荐模型如下：

| 模型 | API 类型 | 核心能力 |
|------|----------|----------|
| `qwen3.8-omni-flash` | Chat Completions / Responses | 音视频理解、文本生成、思考模式（默认开启）、Function Calling、联网搜索 |
| `qwen3.8-omni-flash-realtime` | Realtime API（WebSocket / WebRTC / AOQ） | 实时音视频对话、Function Calling、MCP、声音复刻、语义 VAD |
| `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | Chat Completions | 离线语音输出、声音复刻、Function Calling（北京，文本输出） |
| `qwen3.8-livetranslate-flash-realtime` | Realtime API | 实时翻译，60 种语言，同传时延低至 2.3 秒 |
| `qwen3-livetranslate-flash` | Chat Completions | 音视频文件翻译，18 种语言互译 |

**输入限制：**
- Qwen3.8-Omni-Flash：音频最长 3 小时，视频最长 2 小时，上下文 1M Token
- Qwen3.5-Omni：音频最长 3 小时，视频最长 1 小时
- Qwen3-LiveTranslate-Flash：上下文 53,248 Token，最大输入 49,152 Token，最大输出 4,096 Token

**语音识别与生成语种：** Qwen3.8-Omni-Flash 和 Qwen3.5-Omni 均支持 113 种输入语言/方言；语音生成支持 36 种语种和方言（含中文方言如粤语、四川话、北京话等）。

## 关键参数

### 非实时调用（Chat Completions）

参考 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) 调用指南：

```python
completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",       # 或 qwen3.5-omni-plus（需语音输出时）
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "总结这段录音"},
            {"type": "input_audio", "input_audio": {"data": "<url_or_base64>", "format": "wav"}},
        ],
    }],
    stream=True,                       # 必须为 True
    stream_options={"include_usage": True},
    # 语音输出时添加以下参数（仅 Qwen3.5-Omni）：
    # modalities=["text", "audio"],
    # audio={"voice": "Tina", "format": "wav"},
)
```

- **`modalities`**：`["text"]` 仅文本；`["text", "audio"]` 文本+语音（Qwen3.5-Omni 系列）
- **`audio.voice`**：音色名称，默认 `Tina`（Qwen3.8/3.5 系列）或 `Cherry`（Qwen3 系列）
- **`stream`**：必须设为 `True`，所有 Omni 模型仅支持流式输出
- **思考模式**：Qwen3.8-Omni-Flash 默认开启，返回 `reasoning_content` 字段

### 实时调用（Realtime API）

参考 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)：

- **连接地址**：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime`
- **鉴权**：`Authorization: Bearer DASHSCOPE_API_KEY`
- **会话配置**（`session.update`）：
  - `modalities`：`["text", "audio"]`
  - `turn_detection`：`semantic_vad`（语义轮次检测）或 `null`（Manual 模式）
  - `audio.input.format`：PCM 16kHz / Opus
  - `audio.output.voice`：音色，`audio.output.format.sample_rate`：24000
- **多通道音频**：WebSocket 支持 1、2、4 声道

### 翻译专用参数

参考[音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md)：

```python
extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}}
```

- `source_lang`：源语种，省略则自动检测（指定可提升准确率）
- `target_lang`：目标语种
- 实时翻译通过 `session.translation.language` 设置目标语种
- 热词配置：`session.translation.corpus.phrases`（建议不超过 1000 个）

## 使用方式

### 协议选型

| 协议 | 适用场景 |
|------|----------|
| WebSocket | 服务端集成、快速接入 |
| WebRTC | 浏览器端低延迟语音，内置回声消除和降噪 |
| AOQ | 客户端对接，弱网稳定性优先，实时双工降噪 |

### 地域与域名

支持华北2（北京）和新加坡两个地域，API Key 需与调用地域一致。推荐使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1   # HTTP
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime     # WebSocket
```

### 声音复刻

参考 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)，流程为"先创建音色，后使用音色"：

1. 调用 `qwen-voice-enrollment` 接口上传参考音频，指定 `target_model`
2. 在后续 Omni 调用中传入返回的 `voice` 值，**模型必须与 `target_model` 一致**

音频要求：WAV/MP3/M4A，≥24kHz 单声道，推荐 10~20 秒（最长 60 秒），＜10MB，需包含至少 3 秒连续清晰朗读。

## 限制和注意事项

- **仅流式输出**：所有 Omni 和 LiveTranslate 模型必须设置 `stream=True`
- **翻译模型限制**：`qwen3-livetranslate-flash` 不支持多轮对话、不支持 System Message，`messages` 中有且仅有一条 user 消息
- **输出音频采样率**：统一为 24kHz PCM
- **Function Calling 地域限制**：Qwen3.5-Omni 非实时模型的 Function Calling 仅在北京地域、文本输出模式下支持
- **SDK 版本要求**：OpenAI Python SDK ≥ 1.52.0，Node.js SDK ≥ 4.68.0；DashScope Python SDK ≥ 2.0.1

> **注意**：`qwen3.5-livetranslate-flash-realtime` 使用 `response.text.text` 事件返回增量文本，而 `qwen3.8-livetranslate-flash-realtime` 和 Omni-Realtime 使用 `response.text.delta`，两者字段结构和语义不同，请勿混用。

> **注意**：Qwen3.8-Omni-Flash 的输出为**仅文本**（不含语音），需要语音输出时应选用 Qwen3.5-Omni 系列（非实时）或 Qwen3.8-Omni-Flash-Realtime（实时）。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)


