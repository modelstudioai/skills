# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼平台提供的实时语音识别模型，支持通过 WebSocket 和 AOQ（Audio over QUIC）协议接入。该模型具备流式中间结果返回、上下文增强、热词定制及多方言保留等高级功能，适用于智能客服、会议记录及车载语音交互等场景。开发者可通过多种语言的 SDK 或原生协议快速集成，实现低延迟的语音转文字服务。

## 支持的模型与接入方式

### 核心模型
当前主要使用的模型 ID 为 `qwen-audio-3.1-asr-flash-message`。该模型专为消息类实时识别设计，区别于 Streaming 系列，它更强调在对话场景下的上下文理解和最终结果的准确性。

### 接入协议
根据 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)，服务提供两种主要的传输通道：
1.  **WebSocket**：传统的文本/二进制帧通信，音频数据通过二进制帧发送，控制指令通过 JSON 文本发送。
2.  **AOQ (Audio over QUIC)**：基于 WebRTC/MOQ 协议的新一代接入方式，音频通过 Audio Track 传输，控制事件通过 Data Track 传输，具有更好的抗弱网能力和连接稳定性。

> **注意**：不同文档中对于接口地址的描述略有差异。[WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) 推荐使用业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更高性能，而部分旧版 SDK 示例可能仍指向通用域名 `dashscope.aliyuncs.com`。建议优先使用专属域名。

## 关键参数配置

在启动任务时，需通过 `run-task` 事件配置识别参数。以下是核心参数的说明，详细定义参见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md)。

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `model` | string | 是 | - | 固定为 `qwen-audio-3.1-asr-flash-message`。 |
| `format` | string | 是 | - | 音频格式。支持 `pcm`, `wav`, `mp3`, `opus`, `speex`, `aac`, `amr`。<br>**约束**：<br>- `opus`/`speex` 必须使用 Ogg 封装。<br>- `wav` 必须为 PCM 编码。<br>- `amr` 仅支持 AMR-NB。 |
| `sample_rate` | integer | 是 | - | 采样率。**仅支持 16000 Hz**。 |
| `intermediate_result_enabled` | boolean | 否 | false | 是否返回流式中间结果。开启后，服务端会持续推送未定稿的文本片段。 |
| `disfluency_removal_enabled` | boolean | 否 | false | 是否过滤语气词（如“嗯”、“啊”）并对结果进行润色。 |
| `keep_dialect` | boolean | 否 | false | 是否保留方言表达。若为 `false`，方言将转写为普通话；若为 `true`，保留原方言词汇。仅在最终结果生效。 |
| `vad_model` | string | 否 | far_field_meeting_16k | VAD 模型选择。<br>- `near_meeting_16k`：近场拾音（如耳机、手机）。<br>- `far_field_meeting_16k`：远场拾音（如音箱、会议室）。 |
| `max_sentence_silence` | integer | 否 | 800 | VAD 断句静音阈值（ms），范围 [200, 6000]。超过此静音时长判定句子结束。 |
| `vocabulary_id` | string | 否 | - | 预编译热词列表 ID，用于提升特定领域词汇识别率。 |
| `vocabulary` | object | 否 | - | 即时热词键值对。权重 [1,5] 或 50（超级热词）。最多 50 个超级热词。 |
| `language_hints` | array[string] | 否 | - | 指定语种代码（如 `zh`, `en`）。不设置则自动识别。 |
| `heartbeat` | boolean | 否 | false | 启用心跳包。设为 `true` 时，即使发送静音音频也能保持连接不断开。 |

### 上下文增强 (Context)
为了提升专有名词或连续对话中的识别准确率，可在 `input.context` 中传入历史对话信息。
*   **限制**：`user` 和 `assistant` 类型的消息各最多 5 条。
*   **长度**：每轮文本总长度不超过 400 字符。
*   **顺序**：按对话轮次排列，`user` 必须在对应的 `assistant` 之前。

## 使用方式与交互流程

无论使用哪种协议，基本的生命周期遵循以下状态机逻辑，具体事件字段定义请查阅 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

1.  **建立连接**：客户端与服务端建立 WebSocket 或 AOQ 连接。
2.  **启动任务 (`run-task`)**：
    *   客户端发送包含模型、格式、采样率等配置的 `run-task` 事件。
    *   **重要**：此时**不发送**音频数据。
    *   等待服务端返回 `task-started` 事件。
3.  **发送音频与接收结果**：
    *   收到 `task-started` 后，开始通过二进制帧（WebSocket）或 Audio Track（AOQ）发送音频流。
    *   服务端持续返回 `result-generated` 事件。
    *   **中间结果处理**：若启用 `intermediate_result_enabled`，`sentence_end=false` 的事件包含临时文本，应按 `sentence_id` 更新展示内容，而非直接拼接。
    *   **心跳处理**：若启用 `heartbeat`，可能会收到 `heartbeat=true` 的空结果，可跳过处理。
4.  **动态更新上下文 (`continue-task`)**：
    *   在任务运行期间，若对话上下文发生变化，可发送 `continue-task` 事件更新 `context` 字段。
5.  **结束任务 (`finish-task`)**：
    *   音频发送完毕后，客户端发送 `finish-task` 事件。
    *   继续接收剩余的 `result-generated` 事件，直到收到 `task-finished`。
6.  **关闭连接**：收到 `task-finished` 或发生错误后，关闭连接。

### SDK 调用示例
官方提供了 Python, Java, Node.js, C#, Ruby, Android, iOS, HarmonyOS, Flutter 等多语言 SDK。以 Python 为例，使用 `recognize_file` 进行非流式文件识别或使用 `recognize` 进行双向流式识别。

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}", # 替换为实际业务空间ID
    region="cn-beijing",
)

# 双向流式调用示例
with client.audio.asr.recognize(
        model='qwen-audio-3.1-asr-flash-message',
        format='pcm',
        sample_rate=16000,
        intermediate_result_enabled=True
) as session:
    # 发送音频帧
    session.send_audio_frame(audio_bytes)
    
    # 迭代接收事件
    for event in session.events():
        sentence = event['payload']['output']['sentence']
        if not sentence.get('heartbeat'):
            print(f"Text: {sentence['text']}, End: {sentence['sentence_end']}")
```

## 限制与注意事项

1.  **采样率严格限制**：所有接入方式均**仅支持 16000 Hz** 采样率。输入其他采样率的音频会导致识别失败或严重偏差。
2.  **音频格式约束**：
    *   WAV 文件必须是 PCM 编码。
    *   Opus/Speex 必须封装在 Ogg 容器中。
    *   AMR 仅支持 NB 模式。
3.  **中间结果语种限制**：虽然最终结果支持全球多种语言，但**中间结果**仅支持中文、英文、日语、韩语、葡萄牙语、西班牙语、印尼语及其组合。若指定其他语种，中间结果将不可用。
4.  **用量统计**：`result-generated` 事件中的 `usage` 字段表示**累计用量**，请勿累加每个事件的 usage。应以 `task-finished` 事件中的最终 usage 为准。
5.  **移动端安全**：在 Android/iOS/HarmonyOS/Flutter 等移动端 SDK 中，严禁硬编码长期 API Key。建议由后端生成临时 API Key 下发给客户端，详见 [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) 的前提条件说明。
6.  **VAD 灵敏度调整**：`speech_noise_threshold` 为高级参数，调整不当可能导致噪音被误识为语音或语音被过滤。建议小幅度调整（步长 0.1）并充分测试。

## 来源文档

- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)


