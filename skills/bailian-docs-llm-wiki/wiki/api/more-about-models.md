# more about models

百炼平台提供多样化的模型调用能力，覆盖标准大模型、多模态、实时音视频、语音处理等场景。本文档面向开发者，系统梳理模型调用的核心机制，包括支持的模型类型与功能边界、关键参数配置、主流使用方式（同步/异步/实时流式），以及必须注意的限制与兼容性事项。所有内容均基于当前平台稳定接口，不包含预发布或实验性功能。

## 支持的模型/功能

百炼平台模型能力分为三类：**标准模型**（如 `qwen-plus`、`qwen3-vl-plus`）、**多模态生成模型**（文生图、文生视频）和**实时交互模型**（`Qwen-Omni-Realtime`、`Qwen-Audio-Realtime` 等）。标准模型主要通过 HTTP 同步 API 调用；图像/视频生成类模型因耗时较长，强制采用[异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)；实时模型则依赖专用 SDK（如 AOQ SDK）通过 WebSocket 或 WebTransport 进行低延迟双向流式交互。

> **注意**：文档 2 和文档 1 均描述异步任务通知机制，但存在关键差异：文档 2 明确指出“任务完成事件”由事件总线推送，且支持 HTTP 回调和 RocketMQ 两种目标；而文档 1 仅描述轮询查询接口，未提及事件驱动方案。实际开发应以文档 2 的事件总线方案为首选，因其规避了 20 QPS 的轮询限流，符合高并发生产要求。

实时模型能力高度依赖 AOQ SDK，该 SDK 提供跨平台（Windows/macOS/Android/iOS/Web 等）一致的音视频采集、编码、播放及外部流注入接口。值得注意的是，`Qwen-Audio-Realtime` 模型明确不支持视频输入或输出，此限制在所有 AOQ SDK 平台参考文档（如 [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)、[AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)）中均有统一说明。

## 关键参数

模型调用的关键参数依场景而异：
- **通用认证参数**：`Authorization: Bearer <API Key>` 必须携带，且主账号下不同地域（北京/新加坡/弗吉尼亚/中国香港）的 API Key 不互通。
- **异步任务标识**：所有异步任务（图像/视频生成）返回唯一 `task_id`，用于后续查询结果，其有效期通常为 24 小时（具体以对应模型文档为准）。
- **实时模型连接参数**：需通过 `connect` 方法传入由服务端分配的鉴权凭证（`AoqConnectConfig`），而非直接使用 API Key；媒体流发送需显式调用 `enableSendMediaStream(trackType, enable)` 控制，避免模型未就绪即发送数据。
- **文件上传绑定参数**：调用多模态模型前，上传本地文件获取临时 URL 时，必须指定 `model` 参数（如 `qwen3-vl-plus`），且该模型名须与后续模型调用完全一致，否则调用失败。

## 使用方式

- **标准模型（同步）**：使用 DashScope SDK 或 OpenAI 兼容方式（`base_url` 配置为 `https://dashscope.aliyuncs.com/compatible-mode/v1`）直接发起请求。子业务空间调用需使用该空间专属的 API Key，并确保已授权对应模型权限。
- **多模态生成（异步）**：分两步操作：1) 调用模型创建任务，获取 `task_id`；2) 通过 `GET /api/v1/tasks/{task_id}` 查询结果。推荐采用[事件总线回调方案](../../raw/model-api-reference/more-about-models/async-task-api.md)替代轮询，以提升实时性并规避限流。
- **实时交互（流式）**：必须使用 AOQ SDK。典型流程为：创建引擎 → 连接 Relay 服务器 → （可选）禁用媒体流发送 → 收到 `session.updated` 事件后启用音频/视频流 → 开始采集与播放。自定义音频/视频采集需通过 `addAudioExternalStream` 或 `pushExternalVideoCapturedFrame` 等接口实现。
- **文件输入**：对于需文件输入的模型（如 VL 模型），优先使用阿里云 OSS 等长期存储；若用平台临时存储，需通过 `POST /api/v1/uploads?action=getPolicy&model=<model_name>` 获取上传凭证，所得 URL 有效期仅 48 小时，且严格绑定模型与主账号。

## 限制和注意事项

- **异步任务限流**：查询任务结果接口限流为 20 QPS（每账号），频繁轮询易触发限流；文件上传凭证接口限流为 100 QPS（按“主账号+模型”维度），且不支持扩容。[上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) 文档明确警告：“请勿用于生产环境、高并发及压测场景”，生产环境务必使用 OSS。
- **临时 API Key**：通过 `/api/v1/tokens` 接口生成，有效期 TTL 范围为 [1, 1800] 秒，到期自动失效，无法手动删除。其权限继承自生成它的永久 API Key，需谨慎控制永久 Key 的权限范围。
- **SDK 连接复用**：高并发场景下，DashScope SDK 支持连接池配置（如 Java SDK 的 `connectionPoolSize`、`readTimeout`）。Python SDK 需传入自定义 HTTP 客户端实现复用，避免连接耗尽。
- **平台兼容性**：AOQ SDK 各平台能力存在细微差异。例如，Linux C++ SDK 的 `startAudioCapture` 为“空实现”，而 Android/iOS/macOS 均为真实设备操作；Web SDK 依赖 WebTransport（HTTP/3）和 HTTPS 安全上下文，需调用 `isAoqSupported()` 检查浏览器兼容性。

## 来源文档

- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)


