# model experience omni modal

百炼平台的全模态（Omni Modal）能力旨在提供统一的文本、音频、图像及视频理解与生成接口，支持从离线文件分析到实时音视频对话的多种场景。开发者可根据对时延、交互模式及输出模态的需求，选择 Qwen3.8-Omni 系列进行高精度内容分析与实时交互，或使用 Qwen-Livetranslate 系列实现低延迟的多语言同传与翻译。

## 核心模型与功能选型

全模态模型主要分为“非实时（HTTP API）”和“实时（WebSocket/WebRTC/AOQ）”两类，不同模型在输入输出模态、上下文长度及特定功能上存在差异。

### 1. 推荐模型矩阵

| 场景 | 推荐模型 ID | API 类型 | 关键特性 |
| :--- | :--- | :--- | :--- |
| **音视频理解/文本生成** | `qwen3.8-omni-flash` | Chat Completions / Responses | 支持思考模式、Function Calling、联网搜索；音频最长3小时，视频最长2小时。 |
| **实时音视频对话** | `qwen3.8-omni-flash-realtime` | Realtime API (WS/WebRTC/AOQ) | 双工交互，支持语义 VAD (`smart_turn`)，声音复刻，MCP 工具调用。 |
| **离线语音输出** | `qwen3.5-omni-plus` / `flash` | Chat Completions | 上传文件生成语音回复，支持声音复刻。 |
| **实时语音/视频翻译** | `qwen3.8-livetranslate-flash-realtime` | Realtime API | 60种语言互译，同传时延低至 2.3秒，支持说话人分离。 |
| **音视频文件翻译** | `qwen3-livetranslate-flash` | Chat Completions | 单轮翻译，支持18种语言，结合视觉上下文提升准确率。 |

> **注意**：根据 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)，Qwen3.8-Omni-Flash 默认开启思考模式，计费时思考部分计入 `usage.completion_tokens_details.reasoning_tokens`。若需关闭或调整，请查阅具体模型的参数说明。此外，旧版模型如 `qwen3-omni-flash` 不支持联网搜索且 Function Calling 支持有限，建议新项目优先使用 3.8 或 3.5 系列。

### 2. 接入协议对比

对于实时模型，百炼支持三种接入方式，开发者应根据客户端环境选择：

*   **WebSocket**：适合服务端集成，配置简单，支持多通道音频（1/2/4声道）。
*   **WebRTC**：适合浏览器端，内置回声消除（AEC）和降噪，通过 UDP 传输降低延迟。
*   **AOQ (Audio Over QUIC)**：适合对弱网稳定性、低延迟有极高要求的客户端应用，支持实时双工降噪。

详细协议选型与鉴权流程请参考 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。

## 关键参数与配置指南

### 会话配置 (Session Update)

在实时对话中，通过 `session.update` 事件配置核心行为：

*   **模态控制**：
    *   `modalities`: 指定输出模态，如 `["text", "audio"]`。
    *   `input_modalities`: 指定输入模态，如 `["audio", "video"]`（用于翻译模型启用视觉增强）。
*   **语音活动检测 (VAD)**：
    *   `turn_detection.type`: 设置为 `semantic_vad` 可过滤无意义附和声，减少误触发。
    *   `turn_detection.mode`: `server_vad`（自动检测）或 `manual`（客户端手动提交缓冲区）。
*   **音色设置**：
    *   `voice`: 指定系统音色（如 `Tina`, `Cherry`）或自定义复刻音色 ID。
    *   各模型支持的音色列表及语言范围详见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。

### 翻译模型特有参数

*   **目标语种**：通过 `session.translation.language` 配置（如 `en`）。
*   **热词注入**：通过 `session.translation.corpus.phrases` 配置固定译法，建议不超过 1000 个词，以提升专有名词翻译准确性。
*   **源语种识别**：`qwen3.8-livetranslate` 自动识别源语种；`qwen3.5-livetranslate` 可通过 `session.input_audio_transcription.language` 指定。

## 使用方式示例

### 非实时调用 (OpenAI 兼容模式)

适用于离线文件分析或生成语音回复。以下示例展示如何使用 `qwen3.8-omni-flash` 进行音频总结：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "总结这段录音的主要内容。"},
            {"type": "input_audio", "input_audio": {
                "data": "<accessible-wav-url>", # 替换为可访问的音频URL
                "format": "wav",
            }},
        ],
    }],
    stream=True,
)
```

更多代码细节（包括 JavaScript 和 cURL 示例）参见 [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md)。

### 实时对话最小化示例 (WebSocket)

适用于快速验证连接与基础问答。需安装 `websocket-client` 并准备 16kHz PCM 音频。

```python
import websocket, json, base64, os

url = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime"
ws = websocket.create_connection(url, header=["Authorization: Bearer " + os.environ["DASHSCOPE_API_KEY"]])

# 1. 等待 session.created
while json.loads(ws.recv())["type"] != "session.created": pass

# 2. 更新会话配置
ws.send(json.dumps({
    "type": "session.update",
    "session": {
        "modalities": ["text", "audio"],
        "turn_detection": None, # Manual 模式
        "audio": {
            "input": {"format": {"type": "pcm", "sample_rate": 16000}},
            "output": {"voice": "Tina", "format": {"type": "pcm", "sample_rate": 24000}}
        }
    }
}))

# 3. 发送音频并提交
with open("input.pcm", "rb") as f:
    audio_data = f.read()
    for offset in range(0, len(audio_data), 3200):
        ws.send(json.dumps({
            "type": "input_audio_buffer.append",
            "audio": base64.b64encode(audio_data[offset:offset+3200]).decode()
        }))
ws.send(json.dumps({"type": "input_audio_buffer.commit"}))
ws.send(json.dumps({"type": "response.create"}))

# 4. 接收响应
while True:
    event = json.loads(ws.recv())
    if event["type"] == "response.audio.delta":
        print("Received audio chunk")
    elif event["type"] == "response.done":
        break
```

完整实时交互逻辑及 SDK 封装示例见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。

## 限制与注意事项

1.  **地域与域名**：
    *   目前主要支持华北2（北京）和新加坡地域。
    *   **重要**：建议使用业务空间专属域名 `https://{WorkspaceId}.{region}.maas.aliyuncs.com` 以获得更高稳定性和性能。API Key 必须与域名所属地域一致。
2.  **音频格式要求**：
    *   实时输入通常要求 16kHz, 16-bit, Mono PCM。
    *   非实时输入支持 WAV, MP3, M4A 等常见格式，但需注意文件大小限制（通常 < 10MB 或依据具体模型上下文窗口）。
3.  **声音复刻约束**：
    *   创建音色时的 `target_model` 必须与后续调用 Omni 接口时的模型完全一致，否则合成失败。
    *   参考音频需包含至少 3 秒清晰朗读，避免背景音乐。详见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。
4.  **并发限流**：
    *   实时模型对并发连接数有严格限制，生产环境部署前请务必查阅百炼控制台的 [限流策略](../../raw/get-started-with-models/rate-limit.md)。
5.  **事件字段差异**：
    *   `qwen3.5-livetranslate` 使用 `response.text.text` 返回增量文本，而 Omni 模型使用 `response.text.delta`。混用会导致解析错误，请严格区分模型版本的事件结构。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)


