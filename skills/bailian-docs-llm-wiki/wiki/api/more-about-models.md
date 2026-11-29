# more about models

百炼平台提供多样化的模型调用能力，覆盖同步/异步推理、实时多模态交互、子空间隔离、安全凭证管理及连接优化等核心场景。开发者需根据模型类型（如文本、图像、音视频）、部署环境（服务端/客户端/移动端）和业务需求（低延迟/高并发/长任务）选择适配的调用方式与 SDK。本文档结构化梳理关键能力、参数、使用方法及限制，便于快速集成。

## 支持的模型/功能

百炼支持三类主要模型调用路径：

- **标准大模型（如 `qwen-plus`）**：通过 RESTful API 或 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用，支持文本生成、嵌入、重排等；可部署在默认或[子业务空间](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)中实现权限与费用隔离。
- **异步多模态模型（如文生图、文生视频）**：采用任务制调用，需先创建任务获取 `task_id`，再轮询或通过[事件总线接收回调](../../raw/model-api-reference/more-about-models/async-task-api.md)获取结果；任务状态保留 24 小时。
- **实时音视频模型（如 `Qwen-Omni-Realtime`, `Qwen-Audio-Realtime`）**：基于 AOQ 协议，通过专用 SDK 实现毫秒级双向流式交互；[Qwen-Audio-Realtime 不支持视频输入或输出](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)，其他模型需按接入文档确认媒体能力。

> **注意**：文档 30 中提到的移动端语音 SDK（如 `Qwen-Audio-ASR`）与 AOQ SDK 属不同技术栈——前者为传统 NUI SDK，后者为新一代 Realtime API 的 AOQ Client SDK，二者不兼容，选型时需严格区分。

## 关键参数

| 参数 | 作用 | 取值范围/说明 | 来源 |
|------|------|----------------|------|
| `expire_in_seconds` | 临时 API Key 有效期 | `[1, 1800]` 秒，默认 60 秒 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| `task_id` | 异步任务唯一标识 | 字符串，由创建任务接口返回 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| `model_name` | 文件上传绑定模型名 | 必须与后续模型调用一致，如 `qwen3-vl-plus` | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| `trackType` | AOQ 媒体流控制类型 | `.audio` 或 `.video`，用于 `enableSendMediaStream` | [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) |

## 使用方式

- **凭证安全**：在浏览器或移动 App 等不可信环境，必须通过后端服务生成[临时 API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)，避免永久 Key 泄露；临时 Key 继承源 Key 全部权限。
- **异步任务**：对耗时任务（>1s），优先采用[HTTP 回调或 RocketMQ 接收事件通知](../../raw/model-api-reference/more-about-models/async-task-api.md)，而非轮询，以规避 20 QPS 限流并提升实时性。
- **文件上传**：调用多模态模型需传入文件 URL，可使用平台提供的免费临时存储（48 小时有效期），但**仅限开发测试**；生产环境必须使用 OSS 等持久化存储。
- **AOQ 实时流控**：连接 AI 服务前，应调用 `enableSendMediaStream(.audio, false)` 和 `enableSendMediaStream(.video, false)` 暂停发送，待收到 `session.updated` 事件后再开启，确保模型侧已就绪。
- **连接复用**：高并发场景下，Java SDK 默认启用连接池，Python SDK 需传入自定义 HTTP 客户端；合理配置 `connectionPoolSize`（默认 32）与 `maximumAsyncRequests` 避免阻塞或资源浪费。

## 限制和注意事项

- **临时资源时效性**：临时 API Key 最长 1800 秒，临时文件 URL 仅 48 小时，均不可续期；过期后请求将失败，需重新生成。
- **地域隔离**：北京、新加坡、弗吉尼亚、中国香港四地 API Key **完全独立**，Endpoint 和 Key 不可混用；上传文件与模型调用必须使用同一地域的 Key。
- **文件绑定约束**：上传文件时指定的 `model_name` 必须与后续调用模型完全一致，且文件仅限该主账号下该模型使用，跨模型或跨账号不可共享。
- **AOQ 平台差异**：
  - Linux C++ SDK 的 `startAudioCapture`/`startAudioPlayer` 为空实现，需依赖外部流；
  - Web SDK 依赖 WebTransport（HTTP/3）和 HTTPS，需调用 `isAoqSupported()` 检查浏览器兼容性；
  - iOS/macOS SDK 需额外集成 Opus 插件才能启用默认音频编解码。
- **生产环境禁用项**：
  - 临时文件上传接口限流 100 QPS 且不可扩容，**严禁用于生产、压测或高并发场景**；
  - 临时 API Key 不可用于长期运行的服务，因其生命周期短且无法主动撤销。

## 来源文档

- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)


