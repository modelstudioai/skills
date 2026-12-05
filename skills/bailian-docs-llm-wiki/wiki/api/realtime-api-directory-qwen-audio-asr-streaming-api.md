# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台提供的实时流式语音识别服务，支持通过 WebSocket 或 AOQ 协议接入，实现低延迟的音频转文字能力。该服务提供 `qwen-audio-3.1-asr-flash-streaming` 和 `qwen-audio-3.0-asr-flash-streaming` 两个模型版本，覆盖多语种识别、热词增强、上下文辅助等高级功能，适用于会议转写、实时字幕、语音助手等场景。

## 支持的模型与功能

### 模型版本

| 模型 ID | 计费方式 | 特性差异 |
|---------|---------|---------|
| `qwen-audio-3.1-asr-flash-streaming` | 按 Token 计费 | 支持方言保留（`keep_dialect`）、VAD 模型选择（`vad_model`）、运行中更新上下文（`continue-task`） |
| `qwen-audio-3.0-asr-flash-streaming` | 按时长计费 | 基础流式识别能力 |

详细参数说明参见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)。

### 核心功能

- **多格式音频输入**：支持 PCM、WAV、MP3、Opus、Speex、AAC、AMR 格式，任意采样率
- **多语种识别**：支持中文、英文、日语、韩语等 30+ 语种，可通过 `language_hints` 指定（最多 4 个），不设置时自动识别
- **热词增强**：预编译热词列表（`vocabulary_id`）和即时热词（`vocabulary`），合并后上限 2000 个
- **上下文辅助**：传入对话历史提升专有词汇识别准确率，每轮文本总长度不超过 400 字符
- **敏感词过滤**：通过 `special_word_filter` 将指定词替换为星号或移除，最多 32 个
- **VAD 调优**：断句静音阈值（`max_sentence_silence`，200–6000ms）、多阈值模式、噪音灵敏度调节

## 关键参数

### run-task 必填字段

```json
{
  "header": {
    "action": "run-task",
    "task_id": "<UUID>",
    "streaming": "duplex"
  },
  "payload": {
    "task_group": "audio",
    "task": "asr",
    "function": "recognition",
    "model": "qwen-audio-3.1-asr-flash-streaming",
    "parameters": {
      "format": "pcm",
      "sample_rate": 16000
    },
    "input": {}
  }
}
```

### 常用可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `max_sentence_silence` | int | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `heartbeat` | bool | false | 静音保活，开启后持续发送静音可保持连接 |
| `language_hints` | string[] | 无 | 语种提示，最多前 4 个生效 |
| `vocabulary_id` | string | 无 | 预编译热词列表 ID |
| `vocabulary` | object | 无 | 即时热词，键为词文本，值为权重 [1,5] 或 50（超级热词） |
| `keep_dialect` | bool | false | 保留方言表达（仅 3.1 版本） |
| `vad_model` | string | far_field_meeting_16k | 近场/远场 VAD（仅 3.1 版本） |
| `speech_noise_threshold` | float | 无 | VAD 灵敏度 [-1.0, 1.0]，建议步长 0.1 调整 |

完整字段定义参见 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) 中的 usage 字段说明。

## 使用方式

### 接入协议

#### WebSocket 接入

接口地址（业务空间专属域名）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头需携带 `Authorization: Bearer <API_KEY>`。音频通过二进制帧发送（单声道）。

交互流程：建连 → `run-task` → 收到 `task-started` → 发送音频 + 接收 `result-generated` → `finish-task` → 收到 `task-finished` → 关闭连接。

详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

#### AOQ 接入

通过 Audio Track 上传音频，Data Track 收发任务事件。需先在 AppServer 获取连接凭证，再用 AOQ SDK 建连。适用于移动端原生集成场景。

详见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

### SDK 支持

官方提供以下语言的 SDK，均基于 WebSocket 协议封装：

| 语言/平台 | 核心类/方法 | 备注 |
|-----------|------------|------|
| Python | `client.audio.asr.recognize_file` / `recognize` | DashScope SDK |
| Java | `Recognition.call` / `streamCall` | DashScope SDK |
| Node.js | `RecognitionClient.start/sendAudio/finish` | npm 包，Node 18+ |
| C# | `FunAsrSpeechTranscriber.StartAsync/SendAudioAsync/StopAsync` | — |
| Ruby | `FunAsrSpeechTranscriber.transcribe_pcm_file` | — |
| Android | NativeNui (`startDialog/updateAudio/stopDialog`) | AAR 包 |
| iOS | nui_dialog_start / nui_update_audio_data | xcframework |
| HarmonyOS | NativeNui (`startDialog/updateAudio/stopDialog`) | HAR 包 |
| Flutter | `nui.dialogStart/sendAudio/dialogStop` | 本地依赖 |

Python 快速示例：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

for event in client.audio.asr.recognize_file(
        'audio.wav',
        model='qwen-audio-3.1-asr-flash-streaming',
        format='wav',
        sample_rate=16000):
    sentence = (event.get('payload') or {}).get('output', {}).get('sentence', {})
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

## 限制和注意事项

> **注意**：部分旧版文档和 SDK 示例仍使用 `dashscope.aliyuncs.com` 域名，官方已推荐迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，以获得更好的性能和稳定性。Node.js SDK 的 `baseUrl` 默认值仍为旧域名，使用时需显式指定新域名。

- **音频必须为单声道**。Opus/Speex 必须使用 Ogg 封装，WAV 必须为 PCM 编码，AMR 仅支持 AMR-NB。
- **收到 `task-started` 后才能发送音频**，`run-task` 不携带音频数据。
- **`sentence_end=true` 仅表示当前句子结束**，不代表任务结束；任务结束以 `task-finished` 事件为准。
- **usage 字段为累计值**，不要将各事件中的 usage 相加。3.0 版本返回 `duration`（秒），3.1 版本返回 `input_tokens`/`output_tokens`/`total_tokens`。
- **热词合并上限 2000 个**，超出时随机选取；超级热词（权重 50）最多 50 个。
- **上下文消息限制**：`input_text` 和 `text` 类型各最多 5 条，每轮 user+assistant 文本总长不超过 400 字符。
- **移动端安全**：不要在客户端硬编码长期 API Key，建议由服务端生成临时 API Key 下发。
- **心跳机制**：默认关闭，长时间静音会导致连接超时断开；如需保活，设置 `heartbeat=true` 并持续发送静音音频。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)


