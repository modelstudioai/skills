# more about models

百炼平台提供多样化的模型调用能力，覆盖同步/异步推理、实时多模态交互、临时凭证安全管控及跨业务空间权限隔离等核心场景。开发者需根据模型类型（如文本生成、图像/视频生成、实时语音对话）选择匹配的调用机制与 SDK，并严格遵循各环节的权限、时效与资源限制要求。

## 支持的模型/功能

- **标准大模型**：支持 `qwen-plus`、`qwen3-vl-plus` 等文本与多模态模型，可通过 [OpenAI 兼容接口](../concepts/openai-compatibility.md)或 DashScope 原生 API 调用；子业务空间可独立管控模型权限与费用分账 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。
- **异步生成类模型**：图像生成（文生图）、视频生成（文生视频）等长耗时任务采用异步模式，需先创建任务获取 `task_id`，再轮询或通过事件总线接收完成通知 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。
- **实时多模态模型**：`Qwen-Omni-Realtime`、`Qwen-Audio-Realtime`、`Qwen-LiveTranslate-Realtime` 等需通过 AOQ SDK 接入，支持音视频流、屏幕共享、自定义采集/播放等深度控制能力 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。
- **语音专用模型**：提供 C# 语音 SDK 及移动端 NUI SDK，覆盖语音识别（ASR）、语音合成（TTS）、实时对话与翻译等全链路能力 [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)。

> **注意**：文档 30 明确指出 V2.7.3 及以前版本不支持百炼新版工作空间域名，而文档 28 的 C# SDK 安装说明中未提及此兼容性限制，实际集成时应以文档 30 的域名要求为准。

## 关键参数

- **临时 API Key 有效期**：默认 60 秒，`expire_in_seconds` 参数可设为 \[1, 1800\] 秒，超时后自动失效且不可手动删除 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **文件临时 URL 有效期**：上传至百炼临时存储的文件 URL 有效期为 **48 小时**，过期后无法使用，且不支持生产环境高并发场景 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **异步任务保留期**：任务完成后通常保留 **24 小时**（具体以对应任务文档为准），超时后系统自动清理 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。
- **连接复用参数（Java SDK）**：`connectionPoolSize` 默认 32，`maximumAsyncRequestsPerHost` 默认 32；高并发下需按业务负载调整，避免阻塞或服务端过载 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

## 使用方式

- **安全调用不可信环境**：在浏览器或移动 App 中，必须通过后端服务生成临时 API Key，而非直接暴露永久 Key；临时 Key 继承生成者的全部权限（含模型/知识库访问限制） [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **异步任务结果获取**：
  - *轮询*：调用 `GET /api/v1/tasks/{task_id}`，限流 20 QPS，建议按任务类型设置合理查询间隔（如图像生成宜拉长间隔）；
  - *事件通知*：通过事件总线配置 HTTP 回调 URL 或 RocketMQ，任务完成后主动推送事件，规避轮询限流与资源浪费 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。
- **实时模型媒体流控制**：必须使用 `enableSendMediaStream` 精确控制音频/视频发送时机，典型流程为 `connect` 前禁用 → 收到 `session.updated` 后启用，否则模型可能因未就绪而丢弃数据 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。
- **文件输入处理**：调用多模态模型前，需先通过 `POST /api/v1/uploads` 获取临时 OSS URL；文件与模型强绑定（指定 `model_name`），且上传与调用必须使用同一主账号的 API Key [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## 限制和注意事项

- **地域与 Key 隔离**：北京、新加坡、弗吉尼亚、中国香港等地域的 API Key **完全独立**，不可混用；Endpoint 地址也需严格匹配地域（如北京用 `cn-beijing.maas.aliyuncs.com`） [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **临时存储非生产方案**：文件上传功能仅提供 48 小时临时 URL，且上传限流为 100 QPS（不支持扩容），**严禁用于生产环境、高并发及压测场景**；生产环境必须使用阿里云 OSS 等稳定存储 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **AOQ 模型能力差异**：`Qwen-Audio-Realtime` **明确不支持视频输入或输出**，所有平台 SDK 文档均重复强调此限制，调用前务必核对对应模型的接入文档 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。
- **SDK 初始化兼容性**：移动端 NUI SDK V2.7.3 及以前版本不支持新版工作空间域名，若强制使用将导致初始化或连接失败；必须降级至旧版通用地址或升级至 V2.7.4+ [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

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
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)


