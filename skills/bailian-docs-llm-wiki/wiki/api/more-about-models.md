# more about models

阿里云百炼平台除了核心的模型推理接口外，还提供了一系列辅助功能以优化开发体验、保障安全性及提升系统性能。这些功能涵盖[异步任务管理](../concepts/async-task-management.md)、临时文件存储、子业务空间隔离、SDK 连接复用以及实时[多模态交互](../concepts/multimodal-interaction.md)（AOQ）等关键场景，旨在帮助开发者构建更稳定、高效且合规的大模型应用。

## 1. 异步任务管理与通知

对于图像生成、视频生成等耗时较长的模型调用，百炼采用异步机制。开发者需先提交任务获取 `task_id`，再查询结果。

### 核心 API
*   **查询任务状态**：通过 `GET /api/v1/tasks/{task_id}` 接口查询。支持查询当前主账号下所有任务，但无法跨主账号查询。
    *   **限流**：20 QPS。建议根据任务类型设置合理的轮询间隔，避免触发限流。
    *   **数据保留**：任务完成后通常保留 24 小时，超时后自动清理。
    *   详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

### 优化方案：事件驱动通知
频繁轮询会消耗资源并可能触发限流。百炼支持通过 **EventBridge** 接收异步任务完成通知，实现“推送式”结果获取。
*   **HTTP 回调 URL**：配置公网或 VPC 可访问的 HTTP 端点，任务完成后由事件总线主动 POST 通知。
*   **RocketMQ**：适用于对消息可靠性要求较高的场景。
*   **优势**：相比轮询，该方案不限流、不占用业务系统轮询资源、实时性更高。
    *   详见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

> **注意**：部分 SDK（如文生图、文生视频）已内置轮询逻辑，若未提供 SDK 则需自行实现。在高并发场景下，强烈建议使用事件通知替代轮询。

## 2. 文件上传与临时 URL

多模态模型（如 Qwen-VL、Wanx 等）通常需要传入图片、视频或音频文件的 URL。百炼提供免费临时存储空间。

### 使用流程
1.  **上传文件**：调用接口上传本地文件，指定目标模型名称，获取以 `oss://` 为前缀的临时 URL。
2.  **调用模型**：在模型请求参数中使用该临时 URL。**必须**确保上传时指定的模型与实际调用的模型一致。

### 关键限制
*   **有效期**：48 小时。过期后文件自动清理，不可恢复。
*   **大小限制**：单次上传不超过 1GB。具体模型可能有更小的输入限制。
*   **绑定关系**：文件与“主账号 + 模型”绑定，不同模型或不同主账号无法共享同一临时文件。
*   **限流**：上传凭证接口限流为 100 QPS（按主账号+模型维度）。
*   **生产环境警告**：临时 URL 仅用于测试或低频场景。**生产环境、高并发或压测场景严禁使用此功能**，应接入阿里云 OSS 等稳定存储服务。
    *   详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## 3. 安全与权限管理

### 生成临时 API Key
在浏览器、移动端等不可信环境中，为避免永久 API Key 泄露，后端服务可生成短期有效的临时 Key。
*   **有效期**：默认 60 秒，可通过 `expire_in_seconds` 参数设置为 1-1800 秒。
*   **权限继承**：临时 Key 完全继承生成它的永久 Key 的所有权限（包括模型访问限制）。
*   **不可删除**：到期自动失效，不支持手动提前删除。
    *   详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

### 子业务空间模型调用
为了实现费用分账和细粒度权限控制，可在子业务空间中调用模型。
*   **适用场景**：管控特定用户可调用的模型范围；区分不同业务线的账单。
*   **调用方式**：
    *   **标准模型**：需为子空间 API Key 授予模型调用权限。支持 OpenAI 兼容模式和 DashScope 模式。
    *   **微调部署模型**：**无需**额外授权，但**仅支持** DashScope 模式调用，不支持 OpenAI 兼容模式。且只能由所在空间的 API Key 调用。
    *   详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

## 4. SDK 性能优化：连接复用

在高并发场景下，频繁建立 TCP/TLS 连接会导致延迟增加和资源浪费。DashScope SDK 支持连接复用。

*   **Java SDK**：内置连接池，默认启用。关键参数包括 `connectionPoolSize`（默认 32）、`connectTimeout`（默认 120s）、`readTimeout`（默认 300s）。建议根据业务负载调整最大连接数和空闲超时时间。
*   **Python SDK**：支持通过传入自定义 HTTP 客户端（如 `httpx.Client` 或 `requests.Session`）实现连接复用。
    *   详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

## 5. 实时多模态交互 (AOQ SDK)

AOQ (Audio & Video over QUIC/WebRTC) SDK 面向实时语音、视频对话场景，支持 Windows, macOS, Linux, Android, iOS, HarmonyOS, Web 等多平台。

### 核心能力
*   **引擎生命周期**：单例模式管理 `createEngine`, `destroy`, `connect`, `disconnect`。
*   **音视频控制**：支持采集、播放、静音、音量调节、前后置摄像头切换、屏幕共享（桌面端）。
*   **编解码配置**：支持自定义音频/视频编码参数（如 Opus, H.264, JPEG 等）。
*   **外部数据注入**：支持通过 `pushExternalVideoCapturedFrame` 或 `addAudioExternalStream` 注入自定义音视频数据，适用于 AI 生成内容推流或设备被占用场景。
*   **媒体流发送控制**：通过 `enableSendMediaStream` 精确控制何时开始向服务端发送音视频流，常用于等待 `session.updated` 信号后再开启发送，以避免模型未就绪时的数据丢失。
    *   详见 [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) 及各平台具体 API 参考文档。

### 注意事项
*   **Qwen-Audio-Realtime 限制**：该模型**不支持**视频输入或输出，仅处理音频。其他模型（如 Qwen-Omni-Realtime）支持视频。
*   **Web SDK**：依赖 WebTransport (HTTP/3)，需 HTTPS 环境和浏览器支持。
*   **Linux C++/Python**：部分设备管理接口（如 `startAudioCapture`）在 Linux 上为空实现或无效果，主要依赖外部数据注入。

## 6. 其他 SDK 选型

*   **C# 语音 SDK**：适用于 .NET 8/10 环境，支持语音识别、合成及实时对话。需注意版本兼容性，Qwen-Audio-Live 需要 v1.2.0+。
*   **移动端语音 SDK (NUI)**：提供整合包下载，不同版本号对应不同的端侧能力（如唤醒、回声消除）。V2.7.4+ 支持新版工作空间域名，旧版本需使用通用地址。
    *   详见 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

## 来源文档

- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)


