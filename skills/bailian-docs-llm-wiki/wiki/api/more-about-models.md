# more about models

百炼平台提供多样化的模型调用能力，覆盖同步/异步任务、多模态文件处理、实时音视频交互及跨地域/子空间的权限管控场景。本文档面向开发者，系统梳理核心能力、关键参数、使用方式及限制条件，帮助构建稳定、安全、高性能的模型集成方案。

## 支持的模型/功能

百炼支持三类主要模型调用路径：

- **标准大模型（如 `qwen-plus`, `qwen3-vl-plus`）**：通过 HTTP API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，适用于文本生成、多模态理解等场景。调用前需确保模型已在业务空间中授权（[子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)）。
- **异步生成模型（如文生图、文生视频）**：采用任务制工作流，需先创建任务获取 `task_id`，再轮询或通过事件总线接收结果通知。该机制避免长连接阻塞，适合耗时较长的媒体生成任务（[异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)）。
- **实时多模态模型（如 `Qwen-Omni-Realtime`, `Qwen-Audio-Realtime`）**：基于 AOQ SDK 提供低延迟音视频流接入能力，支持自定义采集/播放、外部帧注入、屏幕共享等高级控制，适用于实时对话、直播翻译等场景（[AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)）。

> **注意**：文档 30 中提到的移动端 NUI SDK（如 `039`/`049` 应用号）与 AOQ SDK 功能定位不同：前者聚焦端侧语音合成/识别/唤醒等轻量能力，后者专注端到端实时音视频流与 AI 模型的深度协同。二者不可互换使用，选型需严格依据业务需求。

## 关键参数

| 参数 | 作用 | 取值范围/说明 | 文档依据 |
|------|------|----------------|----------|
| `expire_in_seconds` | 临时 API Key 有效期 | `[1, 1800]` 秒，默认 60 秒 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| `model` | 文件上传绑定模型名 | 必须与后续模型调用一致，如 `qwen3-vl-plus` | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| `task_id` | 异步任务唯一标识 | 由创建任务接口返回，用于查询状态 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| `isExternal` | AOQ 音视频采集/播放模式开关 | `true` 表示关闭 SDK 内部设备，启用自定义流 | [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)、[自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) |
| `trackType` | 媒体流控制目标类型 | `.audio` 或 `.video`，用于 `enableSendMediaStream` | [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) |

## 使用方式

- **临时凭证与安全调用**：在浏览器、App 等不可信环境，应通过后端服务调用 `/api/v1/tokens` 接口生成临时 API Key，而非直接暴露永久 Key（[生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)）。该 Key 继承源 Key 的全部权限，包括模型访问限制。
- **异步任务结果获取**：推荐优先使用 **事件总线回调**（HTTP URL 或 RocketMQ）替代轮询。轮询受 20 QPS 限流，且资源消耗高；事件通知无此限制，实时性更高（[通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)）。
- **多模态文件上传**：调用图像/视频模型前，需先通过 `/api/v1/uploads` 获取临时 OSS URL（有效期 48 小时），并在模型请求中传入该 URL。文件与模型强绑定，且必须与调用 Key 属于同一主账号（[上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)）。
- **实时音视频流控制**：对于 `Qwen-Omni-Realtime` 等模型，必须遵循“先禁用、后开启”流程：`connect` 前调用 `enableSendMediaStream(.audio, false)`，收到 `session.updated` 消息后再启用，以确保模型已就绪（[媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)）。

## 限制和注意事项

- **临时文件存储**：`get-temporary-file-url` 接口限流为 **100 QPS（按主账号+模型维度）**，且不支持扩容。其 48 小时有效期及不可下载特性，明确禁止用于生产环境。生产场景必须使用阿里云 OSS 等长期可靠存储（[上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)）。
- **子业务空间权限**：在子空间调用标准模型（如 `qwen-plus`）前，必须显式为其配置模型调用权限；而调优部署的模型则无需额外授权，但仅限该空间的 API Key 调用（[子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)）。
- **AOQ 平台差异**：各平台 AOQ SDK 对基础功能的支持存在差异。例如，Linux C++ SDK 的 `startAudioCapture` 为空实现，而 Android/iOS 则完整支持；Windows/macOS SDK 支持屏幕采集，Web SDK 则不支持。开发时务必查阅对应平台的 API 参考（[AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)、[AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) 等）。
- **连接复用配置**：高并发下，应启用 DashScope SDK 连接复用。Java SDK 默认启用连接池；Python SDK 需传入自定义 HTTP 客户端。关键参数如 `connectionPoolSize`（默认 32）和 `maximumAsyncRequestsPerHost`（默认 32）需根据实际 QPS 调整，避免阻塞或服务端过载（[DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)）。

## 来源文档

- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)


