# more about models

阿里云百炼平台除了核心的模型推理接口外，还提供了一系列辅助功能以优化开发体验和生产环境稳定性。这些功能涵盖异步任务管理、临时资源获取、多语言 SDK 支持（特别是实时音视频 AOQ SDK）以及子业务空间的权限隔离调用。开发者可根据具体场景选择轮询或回调机制处理长耗时任务，利用连接复用提升高并发性能，并通过专用 SDK 快速集成实时交互能力。

## 异步任务管理与通知

对于图像生成、视频生成等耗时较长的模型，百炼采用异步调用机制。开发者需先提交任务获取 `task_id`，再查询结果。为避免频繁轮询导致的限流（查询接口限制为 20 QPS），平台提供了两种主要处理方式：

1.  **主动轮询**：通过 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) 定期查询任务状态。建议根据任务类型设置合理的间隔，较快的任务可短间隔查询，较慢的任务应延长间隔。
2.  **事件通知**：配置 HTTP 回调 URL 或 RocketMQ 接收任务完成通知。这种方式由事件总线主动推送，不占用业务系统轮询资源且实时性更高，适合高并发场景。详见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

> **注意**：异步任务在完成后通常保留 24 小时，超时后系统将自动清理历史数据。查询接口仅支持查询当前主账号下的任务，无法跨主账号查询。

## 文件上传与临时存储

在多模态、图像或音频模型调用中，常需传入文件 URL。百炼提供免费的临时存储空间，允许开发者上传本地文件并获取有效期为 48 小时的临时 URL。

*   **使用限制**：文件大小不得超过 1GB；文件必须与调用的模型绑定，不同模型无法共享；上传凭证接口限流为 100 QPS。
*   **生产建议**：临时 URL 仅限测试或非关键路径使用，**严禁用于生产环境**。生产环境建议使用阿里云 OSS 等稳定存储服务，以规避限流和过期风险。具体操作参见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## 实时音视频 SDK (AOQ)

针对实时交互场景（如语音对话、视频翻译），百炼推出了 AOQ SDK，支持 Windows、macOS、Linux、Android、iOS、HarmonyOS 及 Web 等多平台。

*   **核心能力**：提供引擎生命周期管理、音视频采集与播放、编解码配置、外部流注入及实时消息收发等功能。SDK 采用声明式 API 设计，自动处理状态切换。
*   **媒体控制**：部分模型要求先收到 `session.updated` 确认后才能发送媒体流。开发者可通过 `enableSendMediaStream` 接口精确控制音频和视频轨道的发送时机，避免模型未就绪时发送数据导致错误。详见 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。
*   **自定义输入输出**：支持关闭内部设备管理，通过外部音频流或视频帧接口注入自定义数据，适用于需要二次处理音频或接入虚拟摄像头等高级场景。

> **注意**：`Qwen-Audio-Realtime` 模型不支持视频输入或输出，尽管 AOQ SDK 提供了通用的视频接口。其他模型的媒体能力请以对应接入文档为准。

## 性能优化与连接复用

在高并发调用大模型服务时，网络连接开销可能成为瓶颈。DashScope SDK 支持连接复用机制以优化性能：

*   **Java SDK**：内置连接池，默认启用。开发者可调整 `connectionPoolSize`（默认 32）、`connectTimeout`（默认 120s）等参数。低延迟场景建议缩短超时时间，高并发场景可适当增加连接数但需注意服务端负载。
*   **Python SDK**：支持传入自定义 HTTP 客户端实现同步或异步连接复用。
*   详细配置参数及代码示例请参见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

## 安全与权限管理

### 临时 API Key
在浏览器或移动端等不可信环境中，直接暴露永久 API Key 存在安全风险。百炼支持通过后端服务生成临时 API Key，其权限继承自生成它的永久 Key，默认有效期 60 秒（最长 1800 秒）。临时 Key 到期自动失效，无法手动删除。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

### 子业务空间调用
为实现费用分账和模型权限管控，开发者可在子业务空间中创建独立的 API Key。调用标准模型时需确保该子空间已授权相应模型权限。值得注意的是，调用在百炼上微调并部署的模型时，**无需额外模型调用授权**，但此类模型仅能由其所在业务空间的 API Key 调用。OpenAI 兼容方式不支持调用微调后的模型，需使用 DashScope 原生方式。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

## 其他 SDK 支持

*   **C# SDK**：提供语音识别、合成及实时对话能力的 .NET 封装，支持 NuGet 包或直接引用 DLL 方式集成。
*   **移动端语音 SDK (NUI)**：专为 Android/iOS 设计的语音服务 SDK，支持端侧唤醒、回声消除等能力。需注意版本兼容性，V2.7.3 及以前版本不支持新版工作空间域名，需使用旧版通用地址。详见 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)


