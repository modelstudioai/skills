# more about models

本页汇总百炼平台模型调用的辅助能力，包括临时 API Key 生成、异步任务管理、文件上传、子业务空间调用、SDK 连接复用，以及面向实时多模态场景的 AOQ SDK 和 C#/移动端语音 SDK。这些工具和机制帮助开发者在安全、性能和集成便利性方面更好地使用模型服务。

## 安全与权限

### 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。临时 Key 继承生成它的全部权限，默认有效期 60 秒，可通过 `expire_in_seconds` 参数设置（范围 1–1800 秒）。到期后自动失效，无法提前删除。

详细接口说明参见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

### 子业务空间的模型调用

通过子业务空间可实现模型调用权限管控和费用分账。调用标准模型前需为子空间设置模型调用权限；调优并部署的模型无需额外授权，但仅能由其所在空间的 API Key 调用。

> **注意**：调优后的模型仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式。

详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

## 异步任务管理

图像生成、视频生成等耗时模型采用异步调用机制：先创建任务获取 `task_id`，再查询结果。平台提供统一的异步任务接口，支持单任务查询、批量状态查询和取消排队中的任务。

- **查询限流**：20 QPS（账号维度）
- **任务保留**：完成后通常保留 24 小时
- **任务状态**：PENDING → RUNNING → SUCCEEDED / FAILED / UNKNOWN

为避免频繁轮询触发限流，可配置 HTTP 回调 URL 或 RocketMQ 接收任务完成通知（基于事件总线 EventBridge），收到通知后仅需一次查询即可获取结果。

详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) 和 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

## 文件上传与临时 URL

调用多模态模型时，可将本地文件上传至百炼免费临时存储空间，获取 `oss://` 前缀的临时 URL（有效期 48 小时）。

关键限制：
- 文件与模型绑定，不同模型无法共享
- 单文件不超过 1 GB
- 上传凭证接口限流 100 QPS（主账号+模型维度），不支持扩容
- 仅限北京和新加坡地域

> **注意**：临时 URL 和上传接口均不适用于生产环境。生产环境建议使用阿里云 OSS 等稳定存储。

详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## SDK 连接复用

高并发场景下，DashScope SDK 支持连接复用以减少资源消耗：

| SDK | 机制 | 关键参数 |
|-----|------|----------|
| Java | 内置连接池，默认启用 | `connectionPoolSize`(32)、`connectTimeout`(120s)、`readTimeout`(300s) |
| Python | 传入自定义 HTTP 客户端 | 同步/异步两种方式 |

建议根据业务并发量调整连接数和超时时间。详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

## AOQ SDK（实时多模态）

AOQ SDK 面向实时音视频交互场景，支持以下模型接入：
- **Qwen-Omni-Realtime**：音频+视频输入输出
- **Qwen-Audio-Realtime**：仅音频（不支持视频）
- **Qwen-LiveTranslate-Realtime**：实时翻译

覆盖平台：Windows (C++)、macOS (ObjC)、Electron (TS)、Linux (C++/Python)、Android (Java)、iOS (ObjC)、HarmonyOS (ArkTS)、Web (JS/WebTransport)。

核心设计：
- **声明式 API**：设置目标状态，SDK 自动完成切换并通过回调反馈进度
- **自动异常恢复**：仅在无法自行恢复时通知开发者
- **媒体流控制**：通过 `enableSendMediaStream` 精确控制发送时机，建议在收到 `session.updated` 后再开启

Web SDK 要求支持 WebTransport 的浏览器及 HTTPS 上下文，通过 npm 安装：
```bash
npm install aoq-web-sdk@1.0.1-60040320
```

## C# 语音 SDK

NuGet 包名 `Bailian.DashScope`，支持 .NET 8 / .NET 10，无需原生依赖。提供以下客户端：
- `FunAsrSpeechTranscriber`：语音识别
- 语音合成客户端
- `QwenLiveConversation`（1.2.0+）：实时语音对话

公共参数通过 `ApiKey`、`WorkspaceId`、`Url` 配置连接。长期 API Key 应保存在服务端，不要写入客户端应用。

## 移动端语音 SDK（NUI）

按版本应用号选择能力组合：

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除/人声检测 |
|-----------|------------|------------|-------------------|
| 039 | ✓ | ✓ | ✗ |
| 049 | ✓ | ✓ | ✓ |
| 047 | ✗ | ✗ | ✓ |
| 037 | ✗ | ✗ | ✗ |

> **注意**：V2.7.3 及以前版本不支持新版工作空间域名，需使用旧版通用地址（如 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`）。V2.7.4+ 已支持。

支持 Android 5.0+（armeabi-v7a / arm64-v8a / x86_64）和 iOS。

## 来源文档

- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)


