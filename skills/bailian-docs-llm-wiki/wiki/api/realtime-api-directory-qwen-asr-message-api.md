# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼平台提供的实时语音识别模型，支持通过 WebSocket 和 AOQ（Audio over QUIC）协议接入。该模型具备流式中间结果返回、上下文增强、热词优化及多方言保留等高级功能，适用于智能客服、会议记录及车载语音交互等场景。开发者需严格遵循“先启动任务、后发送音频”的事件交互流程，并注意采样率与音频格式的特定约束。

## 支持的模型与接入方式

### 核心模型
当前主要使用的模型 ID 为 `qwen-audio-3.1-asr-flash-message`。在部分 SDK 示例中，也可能涉及 `qwen-audio-3.0-asr-flash-streaming` 或 `fun-asr-realtime`，但本文档聚焦于 Message 系列模型的特性。

### 接入协议
1.  **WebSocket**：标准的长连接方式，音频数据通过二进制帧传输。详见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。
2.  **AOQ (Audio over QUIC)**：基于 WebRTC/MOQ 的低延迟接入方式，音频通过 Audio Track 上传，控制信令通过 Data Track 传输。详见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

> **注意**：不同接入方式的鉴权和建连流程略有差异。WebSocket 使用 HTTP Header 中的 `Authorization: Bearer <API_KEY>`；AOQ 需先调用 REST API 获取连接凭证（Token, SID, Relay Endpoints），再初始化 SDK 建连。

## 关键参数配置

在发起识别任务时，需在 `run-task` 事件的 `payload.parameters` 中配置以下核心参数。详细字段定义请参考 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md)。

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `model` | string | 是 | 固定为 `qwen-audio-3.1-asr-flash-message`。 |
| `format` | string | 是 | 音频格式。支持 `pcm`, `wav`, `mp3`, `opus`, `speex`, `aac`, `amr`。<br>**约束**：<br>- `opus`/`speex` 必须使用 Ogg 封装。<br>- `wav` 必须为 PCM 编码。<br>- `amr` 仅支持 AMR-NB。 |
| `sample_rate` | integer | 是 | 采样率。**仅支持 16000 Hz**。 |
| `intermediate_result_enabled` | boolean | 否 | 是否返回流式中间结果。默认 `false`。开启后可实时看到未定稿文本。 |
| `disfluency_removal_enabled` | boolean | 否 | 是否过滤语气词并润色输出。默认 `false`。 |
| `keep_dialect` | boolean | 否 | 是否保留方言表达。默认 `false`（转写为普通话）。<br>**注意**：仅在最终结果 (`sentence_end=true`) 生效。 |
| `vad_model` | string | 否 | VAD 模型选择。<br>- `near_meeting_16k`：近场拾音（如耳麦、手机）。<br>- `far_field_meeting_16k`：远场拾音（如音箱、会议室）。默认值。 |
| `max_sentence_silence` | integer | 否 | VAD 断句静音阈值 (ms)。范围 `[200, 6000]`，默认 `800`。 |
| `speech_noise_threshold` | float | 否 | VAD 灵敏度阈值。范围 `[-1.0, 1.0]`。越接近 -1 噪音越易被识别为语音，越接近 +1 语音越易被过滤。建议小幅度调整（步长 0.1）。 |
| `vocabulary_id` | string | 否 | 预编译热词列表 ID。需预先创建。 |
| `vocabulary` | object | 否 | 即时热词。键值对形式 `{ "热词": 权重 }`。权重 `[1, 5]` 或 `50`（超级热词，最多 50 个）。 |
| `language_hints` | array[string] | 否 | 语种提示。如 `zh`, `en`, `ja` 等。不设置则自动识别。仅在最终结果生效。 |
| `heartbeat` | boolean | 否 | 是否启用心跳包以维持连接。默认 `false`。若设为 `true`，需在无语音时持续发送静音音频。 |
| `input.context` | array[object] | 否 | 对话上下文，用于提升专有词汇准确率。包含 `role` (user/assistant) 和 `content`。每种角色最多 5 条消息，总字符数不超过 400。 |

## 使用方式与事件流程

### 标准交互时序
无论使用何种语言 SDK 或原生 WebSocket，核心逻辑均遵循以下状态机：

1.  **建立连接**：完成握手与鉴权。
2.  **发送 `run-task`**：携带上述配置参数。
3.  **接收 `task-started`**：**重要**，收到此事件后方可开始发送音频数据。
4.  **发送音频流**：
    *   WebSocket：发送二进制帧。
    *   AOQ：通过 Audio Track 发送。
5.  **接收 `result-generated`**：
    *   若 `intermediate_result_enabled=true`，会收到多次中间结果（`sentence_end=false`）。
    *   句子结束时收到最终结果（`sentence_end=true`）。
    *   心跳包表现为 `heartbeat=true`，可忽略。
6.  **更新上下文（可选）**：在任务运行期间，可通过 `continue-task` 事件动态更新 `input.context`。
7.  **发送 `finish-task`**：通知服务端音频输入结束。
8.  **接收 `task-finished`**：确认任务完全结束，此时 `usage` 字段包含累计 Token 用量。
9.  **关闭连接**。

### SDK 快速集成
各语言 SDK 已封装底层协议细节，推荐优先使用 SDK。

*   **Python**: 使用 `dashscope.Client.audio.asr.recognize_file()` 处理本地文件，或 `recognize()` 进行双向流式调用。
*   **Java**: 使用 `Recognition` 类，通过 `RecognitionParam.builder()` 配置模型和格式。
*   **Node.js**: 使用 `RecognitionClient`，监听 `sentenceEnd` 事件获取结果。
*   **移动端 (Android/iOS/HarmonyOS/Flutter)**: 通常基于 NUI SDK 封装，需申请麦克风权限，并通过回调函数 `onNuiEventCallback` 处理 `EVENT_SENTENCE_END` 等事件。

具体代码示例请参见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) 下的各语言子文档。

## 限制与注意事项

1.  **采样率硬性限制**：所有 Qwen-Audio-ASR-Message 请求必须指定 `sample_rate=16000`。其他采样率将导致报错或识别失败。
2.  **音频通道要求**：必须为**单声道**音频。立体声需预处理合并为单声道。
3.  **中间结果处理**：
    *   中间结果的文本可能会随后续音频输入而修正。
    *   前端展示时，应根据 `sentence_id` 替换同一句子的内容，而不是简单拼接。
    *   最终结果以 `sentence_end=true` 的文本为准。
4.  **用量统计**：`result-generated` 事件中的 `usage` 是累计值。**不要**将各个事件的 usage 相加。请以 `task-finished` 事件中的最终 usage 为准。
5.  **热词冲突**：若同时配置了 `vocabulary_id`（预编译）和 `vocabulary`（即时），系统会合并两者。若合并后总数超过 2000 个，系统将随机选取 2000 个使用。
6.  **域名迁移**：阿里云百炼推荐使用业务空间专属域名以获得更好性能。
    *   北京地域：从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
    *   新加坡地域：从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。
7.  **安全建议**：移动端应用严禁硬编码长期 API Key。应通过服务端生成临时 API Key 下发给客户端。

## 来源文档

- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)


