# more about models

阿里云百炼平台提供多样化的模型调用能力，覆盖同步/异步任务、多地域/多业务空间隔离、临时凭证安全分发、文件上传与媒体流管理等核心场景。本文档面向开发者，系统梳理模型调用的关键技术路径、参数约束与最佳实践，帮助构建稳定、高效、安全的 AI 应用集成方案。

## 支持的模型/功能

百炼支持三类主要模型调用模式：

- **标准大模型（如 `qwen-plus`）**：通过 RESTful API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，适用于文本生成、推理等通用任务；需注意子业务空间调用时必须使用该空间专属 API Key，并提前配置模型调用权限 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。
- **多模态与生成类模型（如文生图、文生视频、语音合成/识别）**：依赖异步任务机制，因处理耗时长，需先创建任务再轮询或订阅事件获取结果；同时需配合临时文件 URL 上传输入资源 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **实时交互模型（如 `Qwen-Omni-Realtime`、`Qwen-Audio-Realtime`）**：通过 AOQ SDK 实现低延迟音视频/数据流双向通信，支持自定义采集、播放、编码及帧级回调，适用于实时对话、翻译、虚拟人等场景 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

> **注意**：文档 28 明确指出，V2.7.3 及以前版本的移动端语音 SDK **不支持新版工作空间域名**，若强行使用会导致初始化或连接失败；必须降级至旧版通用 WebSocket 地址（如 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`），而 V2.7.4+ 版本已修复此兼容性问题。

## 关键参数

| 参数 | 作用域 | 必填 | 说明 |
|------|--------|------|------|
| `task_id` | 异步任务查询 | 是 | 由创建任务接口返回，用于 `GET /api/v1/tasks/{task_id}` 查询状态与结果 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| `model` | 文件上传、AOQ 连接 | 是 | 上传文件时必须指定所用模型名（如 `qwen3-vl-plus`），且后续调用必须一致；AOQ WebSocket 连接 URL 中也需通过 `model` 查询参数传递模型标识 |
| `expire_in_seconds` | 临时 API Key | 否（默认 60） | 范围为 `[1, 1800]` 秒，用于控制临时凭证生命周期，避免长期暴露风险 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| `isExternal` | AOQ 音视频采集/播放 | 否（默认 `false`） | 设为 `true` 时禁用 SDK 内部设备管理，启用外部 PCM 帧注入或渲染，是实现自定义音频采集/播放的前提条件 |

## 使用方式

- **异步任务**：优先采用 **事件总线回调** 方式接收完成通知，而非轮询。轮询受 20 QPS 限流，且实时性差；而 HTTP 回调或 RocketMQ 接收事件无调用频次限制，可显著降低服务端压力并提升响应速度 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。
- **子业务空间调用**：必须使用该空间生成的 API Key，并确保已为其授权目标模型；调优部署的私有模型仅限其所在空间调用，且不支持 OpenAI 兼容方式。
- **连接复用**：高并发场景下，Java SDK 默认启用连接池，建议根据负载调整 `connectionPoolSize`（默认 32）和 `readTimeout`（默认 300 秒）；Python SDK 需传入自定义 `httpx.Client` 实现复用。
- **实时流控制**：对于 AOQ 实时模型，**必须**在 `connect` 前调用 `enableSendMediaStream(.audio, false)` 和 `enableSendMediaStream(.video, false)` 暂停发送，待收到 `session.updated` 数据消息后再开启，否则模型可能因未就绪而丢弃初始帧 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。

## 限制和注意事项

- **临时文件 URL**：有效期严格为 **48 小时**，且与主账号及模型强绑定；文件上传接口限流为 **100 QPS（按主账号+模型维度）**，不可扩容；生产环境严禁使用，应迁移至 OSS 等持久化存储 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **临时 API Key**：无法手动删除，到期自动失效；其权限完全继承自生成它的永久 API Key，包括对特定模型或知识库的访问限制。
- **AOQ 平台差异**：
  - Linux C++ SDK 的 `startAudioCapture`/`startAudioPlayer` 为空实现，仅支持外部音频流；
  - iOS/Android/HarmonyOS 均支持 `switchCamera` 切换前后置摄像头，但 Windows/macOS/Electron/Linux 未提供该接口；
  - Web SDK 依赖 WebTransport（HTTP/3），需 HTTPS 安全上下文，且浏览器需显式支持。
- **错误处理**：AOQ SDK 在物理限制（如设备故障、内存不足）或外部因素（如 Token 失效）导致无法恢复时，才通过 `onError` 回调通知开发者介入；其他异常由 SDK 自动重试恢复。

## 来源文档

- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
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
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)


