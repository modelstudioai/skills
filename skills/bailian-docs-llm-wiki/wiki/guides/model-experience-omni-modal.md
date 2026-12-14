# model experience omni modal

百炼平台的全模态（Omni Modal）能力旨在提供统一的文本、音频、图片及视频理解与生成接口，覆盖从离线音视频分析到实时语音对话、同传翻译等复杂场景。开发者可根据对时延、交互模式及输出模态的需求，选择 Qwen3.8-Omni 系列或 Qwen-Livetranslate 系列模型进行集成。

## 核心模型与功能选型

全模态模型主要分为“非实时（HTTP API）”和“实时（WebSocket/WebRTC/AOQ）”两大类，不同模型在输入输出能力及适用场景上存在显著差异。

### 1. 非实时模型 (Chat Completions / Responses)
适用于音视频文件分析、会议纪要生成、字幕提取及离线语音合成。

*   **Qwen3.8-Omni-Flash**：推荐用于高精度的音视频内容分析与文本生成。支持思考模式、Function Calling 和联网搜索。输入支持文本、音频、图片、视频；输出仅支持文本。详见 [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md)。
*   **Qwen3.5-Omni Plus / Flash**：支持离线音频输出（即上传文件后生成语音回复），适用于需要语音反馈的非实时场景。
*   **Qwen3-LiveTranslate-Flash**：专用于音视频文件翻译，支持 18 种语言互译，可结合视觉上下文提升准确率，输出文本与语音。

### 2. 实时模型 (Realtime API)
适用于低延迟的语音助手、智能客服、实时同传及交互式视频问答。

*   **Qwen3.8-Omni-Flash-Realtime**：旗舰级实时模型，支持音视频双工交互。具备语义 VAD（Voice Activity Detection）、多通道音频处理、MCP 工具调用及声音复刻能力。详见 [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md)。
*   **Qwen3.8-LiveTranslate-Flash-Realtime**：专为实时翻译设计，支持 60 种语言，同传时延低至 2.3 秒，支持说话人分离及热词配置。
*   **Qwen-Audio Realtime**：专注于纯语音对话，支持端到端语义轮次检测，适合对视觉信息无需求的语音助手场景。

> **注意**：
> *   **版本迭代**：文档中提及 `qwen3.8` 系列为最新推荐模型，部分旧版文档可能仍引用 `qwen3.5` 或 `qwen3` 系列。若需使用最新特性（如语义 VAD、AOQ 协议），请务必确认模型 ID 是否为 `qwen3.8-omni-flash-realtime` 或 `qwen3.8-livetranslate-flash-realtime`。
> *   **地域限制**：实时模型目前主要支持华北2（北京）和新加坡地域，调用时需确保 API Key 与 Endpoint 地域一致。

## 关键参数与接入方式

### 接入协议对比
实时模型支持三种协议，开发者应根据客户端环境选择：

| 协议 | 适用场景 | 特点 |
| :--- | :--- | :--- |
| **WebSocket** | 服务端集成、快速原型开发 | 通用性强，适合后端服务直接对接。 |
| **WebRTC** | 浏览器端、移动端 App | 内置回声消除（AEC）和降噪，通过 UDP 传输，延迟更低。 |
| **AOQ** | 高稳定性要求的客户端 | 阿里云自研协议，针对弱网优化，提供更稳定的实时双工体验。 |

### 核心配置参数
在初始化会话（`session.update`）时，以下参数至关重要：

*   **`modalities`**：指定输出模态。例如 `["text", "audio"]` 表示同时返回文本和语音。
*   **`voice`**：设置输出音色。默认音色因模型而异（如 Qwen3.8 默认为 `Tina`，Qwen3 默认为 `Cherry`）。完整列表见 [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md)。
*   **`turn_detection`**：控制语音轮次检测。
    *   `semantic_vad`：推荐用于 Qwen3.8-Omni-Realtime，能过滤附和声和背景噪音，减少误触发。
    *   `null`：手动模式，由客户端发送 `input_audio_buffer.commit` 触发响应。
*   **`translation_options`**：仅在翻译模型中使用，需指定 `source_lang` 和 `target_lang`。

## 使用示例与最佳实践

### 非实时调用示例 (Python)
使用 OpenAI 兼容 SDK 调用 Qwen3.8-Omni-Flash 进行音频总结：

```python
from openai import OpenAI
import os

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
                "data": "https://example.com/audio.wav", # 替换为可访问的音频URL
                "format": "wav",
            }},
        ],
    }],
    stream=True,
)
```

### 实时调用示例 (WebSocket)
建立连接并配置会话以启用语音输出：

```python
import websocket
import json
import os

url = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-omni-flash-realtime"
headers = ["Authorization: Bearer " + os.environ["DASHSCOPE_API_KEY"]]

ws = websocket.create_connection(url, header=headers)

# 等待 session.created
while True:
    event = json.loads(ws.recv())
    if event["type"] == "session.created":
        break

# 更新会话配置：开启文本+音频输出，使用 Tina 音色
ws.send(json.dumps({
    "type": "session.update",
    "session": {
        "modalities": ["text", "audio"],
        "audio": {
            "output": {"voice": "Tina"}
        },
        "turn_detection": {"type": "semantic_vad"} # 启用语义VAD
    }
}))
```

### 声音复刻流程
若需使用自定义音色，需遵循“先创建，后使用”的流程：
1.  调用 `qwen-voice-enrollment` 接口上传参考音频（要求：10-20秒，单声道，≥24kHz，无背景音）。
2.  获取返回的 `voice_id`。
3.  在 Omni 模型的 `session.update` 中传入该 `voice_id`。
详细步骤参见 [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。

## 限制与注意事项

1.  **输入长度限制**：
    *   Qwen3.8-Omni-Flash：音频最长 3 小时，视频最长 2 小时。
    *   Qwen3.5-Omni：音频最长 3 小时，视频最长 1 小时。
    *   超出限制的文件建议分段处理或使用专用长文档解析模型。
2.  **语言支持差异**：
    *   **识别**：Qwen3.8 系列支持 113 种语种/方言的语音识别。
    *   **生成**：Qwen3.8 系列支持 36 种语种的语音生成。并非所有支持的输入语言都能输出对应语言的语音，具体请查阅各模型的音色支持表。
3.  **计费说明**：
    *   思考模式（Reasoning）产生的 Token 计入 `completion_tokens_details.reasoning_tokens`，会产生额外费用。
    *   音频输入和输出均按时长或 Token 数计费，具体费率请参考控制台。
4.  **域名迁移**：
    *   阿里云百炼已推出业务空间专属域名（如 `WorkspaceId.cn-beijing.maas.aliyuncs.com`），相比通用域名 `dashscope.aliyuncs.com` 具有更高的稳定性和性能，建议新应用直接使用专属域名。

## 来源文档

- [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-modal)
- [全模态概述](../../raw/model-user-guide/model-experience/omni-modal/omni.md) · [官网](https://help.aliyun.com/zh/model-studio/omni)
- [Qwen-Omni-Realtime](../../raw/model-user-guide/model-experience/omni-modal/realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime)
- [Qwen-Omni](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni)
- [音视频文件翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-livetranslate-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash)
- [实时语音/音视频翻译-千问](../../raw/model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime)
- [音色列表](../../raw/model-user-guide/model-experience/omni-modal/omni-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-voice-list)
- [Omni 声音复刻用户指南](../../raw/model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning-user-guide)


