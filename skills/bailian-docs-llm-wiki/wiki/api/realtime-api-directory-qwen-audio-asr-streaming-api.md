# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台提供的实时语音识别 API，支持通过 WebSocket 或 AOQ（Audio over QUIC）协议进行低延迟的双向流式音频传输与识别。该服务主要面向需要即时反馈的场景，如智能客服、会议记录和车载语音交互，支持多种音频格式及高级 VAD（语音活动检测）配置。开发者可通过官方 SDK 或直接调用底层协议接入，实现高精度的实时转写。

## 支持的模型与功能

目前 Qwen-Audio-ASR-Streaming 系列主要包含以下模型，不同模型在计费方式和部分参数支持上存在差异：

*   **qwen-audio-3.1-asr-flash-streaming**：推荐使用的最新模型，按 Token 计费。支持方言保留、更精细的 VAD 控制以及对话上下文增强。
*   **qwen-audio-3.0-asr-flash-streaming**：上一代模型，按音频时长计费。部分高级参数（如 `keep_dialect`、`vad_model`）可能不支持或行为不同。

核心功能包括：
*   **多格式支持**：支持 PCM, WAV, MP3, Opus, Speex, AAC, AMR 等常见音频格式。注意 Opus/Speex 需使用 Ogg 封装，WAV 需为 PCM 编码 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)。
*   **热词优化**：支持预编译热词列表 ID (`vocabulary_id`) 和即时热词 (`vocabulary`)，可显著提升专有名词识别准确率。
*   **敏感词过滤**：通过 `special_word_filter` 参数配置规则，对识别结果中的特定词汇进行星号替换或移除。
*   **心跳保活**：支持 `heartbeat` 参数，在静音期间保持连接活跃，防止超时断开。

## 关键参数说明

在发起任务时，需在 `run-task` 事件的 `payload.parameters` 中配置以下关键参数：

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `format` | string | 是 | 音频格式，如 `pcm`, `wav`, `mp3` 等。 |
| `sample_rate` | integer | 是 | 采样率（Hz），支持任意采样率，常用值为 16000。 |
| `model` | string | 是 | 模型名称，如 `qwen-audio-3.1-asr-flash-streaming`。 |
| `max_sentence_silence` | integer | 否 | VAD 断句静音阈值（ms），默认 800，范围 [200, 6000]。 |
| `speech_noise_threshold` | float | 否 | 语音与噪音判定阈值，范围 [-1.0, 1.0]。值越大越严格，建议小幅度调整。 |
| `language_hints` | array[string] | 否 | 指定待识别语种代码（如 `zh`, `en`），不设置则自动识别。 |
| `context` | array[object] | 否 | 对话上下文，用于辅助识别。最多传入最近 5 轮 user/assistant 消息，每轮文本总长不超过 400 字符 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)。 |

> **注意**：`keep_dialect` 和 `vad_model` 仅适用于 `qwen-audio-3.1-asr-flash-streaming` 模型。若使用其他模型，请勿传入这些参数，否则可能导致请求失败或参数被忽略。

## 使用方式

### 1. WebSocket 接入

WebSocket 是最通用的接入方式，适用于后端服务或桌面应用。

**接口地址**：
*   华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
*   新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`
*   德国（法兰克福）：`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`

**鉴权**：
在 HTTP 握手阶段添加 Header：`Authorization: Bearer <your_api_key>`。

**交互流程**：
1.  建立 WebSocket 连接。
2.  发送 `run-task` 事件启动任务。
3.  等待接收 `task-started` 事件。**收到此事件前严禁发送音频数据**。
4.  持续发送二进制音频帧，同时接收 `result-generated` 事件获取中间和最终结果。
5.  音频发送完毕后，发送 `finish-task` 事件。
6.  继续接收剩余结果，直到收到 `task-finished` 事件。
7.  关闭连接。

详细的事件字段定义请参见 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

### 2. AOQ 接入

AOQ (Audio over QUIC) 专为移动端和低带宽高延迟网络优化，通过 Audio Track 上传音频，Data Track 交换控制信令。

**准备工作**：
*   下载对应平台的 AOQ SDK。
*   通过 POST 请求获取连接凭证（Token, SID, Relay Endpoints 等）。

**建连与任务处理**：
1.  初始化 SDK 并建立连接，发布 Audio 和 Data 轨。
2.  通过 Data 轨发送 `run-task` JSON 消息。
3.  收到 `task-started` 后，启用 Audio 轨发送 (`enableSendMediaStream(true)`)。
4.  从 Data 轨接收 `result-generated` 消息解析识别结果。
5.  任务结束时发送 `finish-task` 并等待 `task-finished`。

具体代码示例请参考 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

### 3. SDK 快速集成

百炼提供了 Python, Java, Node.js, C#, Ruby, Android, iOS, HarmonyOS, Flutter 等多语言 SDK。以 Python 为例：

```python
import dashscope

client = dashscope.Client(
    api_key="sk-xxx",
    workspace="{WorkspaceId}",
    region="cn-beijing"
)

# 非流式文件识别
for event in client.audio.asr.recognize_file(
        'audio.wav',
        model='qwen-audio-3.1-asr-flash-streaming',
        format='wav',
        sample_rate=16000):
    sentence = event.get('payload', {}).get('output', {}).get('sentence', {})
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

更多语言 SDK 用法详见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)。

## 限制与注意事项

1.  **音频通道要求**：WebSocket 模式下，音频必须通过**二进制帧**发送，不能嵌入在 JSON 事件中。AOQ 模式下通过 Audio Track 发送。
2.  **单声道限制**：虽然文档未明确强制所有模型仅支持单声道，但示例代码和最佳实践均建议使用**单声道**音频以获得最佳性能和兼容性。立体声可能需要预处理转为单声道。
3.  **结果读取优先级**：
    *   识别正文优先读取 `payload.output.sentence.text`。
    *   `payload.output.text` 是拼接后的完整文本，可能与分句结果略有差异，建议以 `sentence` 对象为准。
    *   `stash` 字段提供下一句的预览，可用于 UI 实时展示，但不要直接追加到最终正文，需根据后续正式结果覆盖。
4.  **用量统计**：
    *   `qwen-audio-3.1-asr-flash-streaming` 返回 `input_tokens`, `output_tokens`, `total_tokens`。
    *   `qwen-audio-3.0-asr-flash-streaming` 返回 `duration`（秒）。
    *   不要累加每个事件中的 `usage`，应取最后一个有效事件中的累计值。
5.  **域名迁移**：阿里云百炼已推出业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比通用域名 `dashscope.aliyuncs.com` 具有更好的稳定性和性能，强烈建议新接入项目使用专属域名 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)


