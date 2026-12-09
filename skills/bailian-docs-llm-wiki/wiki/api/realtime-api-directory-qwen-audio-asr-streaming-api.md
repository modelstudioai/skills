# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台提供的实时流式语音识别服务，支持通过 WebSocket 或 AOQ（基于 WebRTC/MoQ）协议接入。该服务提供双向流式交互能力：客户端持续发送音频数据，服务端实时返回中间结果和最终句子文本，适用于语音输入法、实时字幕、会议转写等低延迟场景。当前支持 `qwen-audio-3.1-asr-flash-streaming` 和 `qwen-audio-3.0-asr-flash-streaming` 两个模型版本。

## 支持的模型与计费方式

| 模型 ID | 计费方式 | 特性差异 |
|---------|---------|---------|
| `qwen-audio-3.1-asr-flash-streaming` | 按 Token 计费（input_tokens + output_tokens） | 支持方言保留（`keep_dialect`）、VAD 模型选择（`vad_model`）、运行中更新上下文（`continue-task`） |
| `qwen-audio-3.0-asr-flash-streaming` | 按音频时长计费（duration，秒） | 基础流式识别功能 |

> **注意**：`usage` 字段为当前任务的累计用量，不要将各事件中的 `usage` 相加。部分中间结果可能不包含该字段。详见 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

## 接入方式

### WebSocket 接入

WebSocket 是最常用的接入方式，适合服务端和桌面端应用。接口地址格式：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference   # 华北2（北京）
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference  # 新加坡
```

请求头需携带 `Authorization: Bearer <your_api_key>`，鉴权在握手阶段完成。详细流程参见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

> **注意**：阿里云百炼已推出业务空间专属域名，建议从旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。部分移动端 SDK 示例仍使用旧域名，实际开发时请替换为新域名。

### AOQ 接入

AOQ 基于 MoQ 传输协议，适合移动端原生应用。客户端通过 Audio Track 上传音频，通过 Data Track 发送任务事件并接收识别结果。需要先在 AppServer 获取连接凭证，再初始化 AOQ SDK 建连。详见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

## 事件交互流程

无论使用哪种接入方式，核心事件流程一致：

1. **启动任务**：发送 `run-task` → 收到 `task-started`
2. **发送音频**：收到 `task-started` 后才能开始发送音频（WebSocket 用二进制帧，AOQ 用 Audio Track）
3. **接收结果**：持续收到 `result-generated`（含中间结果和最终句子）
4. **结束任务**：发送 `finish-task` → 继续接收剩余结果 → 收到 `task-finished`
5. **异常处理**：任务失败时收到 `task-failed`

关键规则：
- `sentence_end=true` 仅表示当前句子结束，不代表整个任务结束
- `heartbeat=true` 的结果为心跳包，可跳过
- 任务是否结束以 `task-finished` 事件为准

完整字段定义参见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 和服务端事件文档。

## 关键参数

### run-task 必填参数

| 参数路径 | 值 | 说明 |
|---------|---|------|
| `header.action` | `run-task` | 固定值 |
| `header.task_id` | UUID 字符串 | 客户端生成，关联后续所有事件 |
| `header.streaming` | `duplex` | 固定值 |
| `payload.task_group` | `audio` | 固定值 |
| `payload.task` | `asr` | 固定值 |
| `payload.function` | `recognition` | 固定值 |
| `payload.model` | 模型 ID | 见上方模型表 |
| `payload.parameters.format` | 音频格式 | `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr` |
| `payload.parameters.sample_rate` | 采样率(Hz) | 支持任意采样率 |
| `payload.input` | `{}` | 无上下文时传空对象 |

### 可选识别参数

| 参数 | 默认值 | 说明 |
|-----|-------|------|
| `max_sentence_silence` | 800 ms | VAD 断句静音阈值，范围 [200, 6000] |
| `multi_threshold_mode_enabled` | false | 防止 VAD 断句过长 |
| `speech_noise_threshold` | — | VAD 灵敏度，范围 [-1.0, 1.0]，建议步长 0.1 调整 |
| `language_hints` | 自动识别 | 语种提示数组，最多 4 个有效值 |
| `vocabulary_id` | — | 预编译热词列表 ID |
| `vocabulary` | — | 即时热词，键为词、值为权重 [1,5] 或 50（超级热词，上限 50 个） |
| `heartbeat` | false | 启用后持续发送静音可保活连接 |
| `special_word_filter` | — | 敏感词过滤 JSON 字符串，最多 32 个词 |
| `keep_dialect` | false | 保留方言表达（仅 3.1） |
| `vad_model` | `far_field_meeting_16k` | 近场 `near_meeting_16k` / 远场（仅 3.1） |

### 上下文增强（input.context）

通过 `payload.input.context` 传入对话历史辅助识别，提升专有词汇准确率：
- `input_text` 和 `text` 类型消息各最多 5 条
- 每轮 user + assistant 文本总长度不超过 400 字符
- 按对话轮次排列，user 在 assistant 之前

## SDK 支持

官方提供多语言 SDK，均封装了上述事件流程：

| 平台 | 核心类/方法 | 备注 |
|------|-----------|------|
| Python | `client.audio.asr.recognize_file` / `recognize` | DashScope SDK |
| Java | `Recognition.call` / 双向流式 | DashScope SDK |
| Node.js | `RecognitionClient.start/sendAudio/finish` | npm 安装包，Node.js ≥ 18 |
| C# | `FunAsrSpeechTranscriber` | 事件驱动 |
| Ruby | `DashScope::Speech::FunAsrSpeechTranscriber` | — |
| Android | NativeNui (AAR) | NUI 回调模式 |
| iOS | nuisdk.xcframework | C 接口 + ObjC 回调 |
| HarmonyOS | neonui.har | ArkTS/C++ |
| Flutter | aliyun_neonui | Dart 封装 |

SDK 参考入口：[SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)

## 限制与注意事项

- **音频必须为单声道**。
- `opus`/`speex` 格式必须使用 Ogg 封装；`wav` 必须为 PCM 编码；`amr` 仅支持 AMR-NB。
- 热词合并后超过 2000 个时随机选取 2000 个使用。
- 移动端应用请勿硬编码长期 API Key，建议由服务端生成临时 API Key 下发。
- AOQ 重连需重新获取连接凭证，不可复用旧 Token。
- `continue-task`（运行中更新上下文）仅 `qwen-audio-3.1-asr-flash-streaming` 支持。
- 未启用 `heartbeat` 时，持续发送静音音频会导致连接超时断开。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)


