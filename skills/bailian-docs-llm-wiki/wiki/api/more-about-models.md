# more about models

本页汇总百炼平台模型调用的辅助能力，包括临时 API Key 生成、异步任务管理、文件上传、子业务空间调用、连接复用优化，以及面向实时多模态场景的 AOQ SDK 和语音 SDK。这些工具和接口帮助开发者在安全管控、性能优化和多端接入等方面更高效地使用模型服务。

## 安全与权限管理

### 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

- **有效期**：默认 60 秒，可通过 `expire_in_seconds` 参数设置，范围 [1, 1800] 秒。
- **权限继承**：临时 Key 继承生成它的永久 Key 的全部权限（含模型/知识库访问限制）。
- **不可提前删除**：到期自动失效，无法手动撤销。

请求示例：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 子业务空间的模型调用

通过子业务空间实现模型调用权限管控和费用分账。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

关键要点：
- 调用标准模型前需为子空间设置模型调用权限。
- 调优并部署的模型无需额外授权，但仅能由其所在空间的 API Key 调用。
- 调优后的模型仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式。

> **注意**：北京地域的 OpenAI 兼容 `base_url` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而新加坡地域需使用 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`，两者格式不同。

## 异步任务管理

图像生成、视频生成等耗时较长的模型采用异步调用机制。平台提供通用的异步任务接口，支持查询单个任务结果、批量查询状态及取消排队中的任务。详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

| 操作 | 说明 |
|------|------|
| 查询任务 | `GET /api/v1/tasks/{task_id}`，限流 20 QPS |
| 任务状态 | PENDING → RUNNING → SUCCEEDED / FAILED / UNKNOWN |
| 数据保留 | 完成后通常保留 24 小时，超时自动清理 |

### 事件通知替代轮询

对于高并发场景，推荐通过 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 接收任务完成通知，避免频繁轮询触发限流。详见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

| 对比维度 | 主动轮询 | 事件通知 |
|----------|----------|----------|
| 限流 | 20 QPS | 不限流 |
| 实时性 | 依赖轮询频率 | 任务完成后立即推送 |
| 适用场景 | 低并发、小规模 | 高并发、大规模 |

## 文件上传与临时 URL

调用多模态模型时，可将本地文件上传至百炼免费临时存储空间获取 URL。详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

核心限制：
- **有效期 48 小时**，过期自动清理。
- **文件与模型绑定**：上传时指定的模型须与后续调用模型一致。
- **文件大小上限 1 GB**。
- **上传限流 100 QPS**（按主账号+模型维度），不支持扩容。
- 支持北京和新加坡地域。

> **注意**：临时 URL 和上传接口均不适用于生产环境。生产环境建议使用阿里云 OSS 等稳定存储。

## 连接复用优化

高并发场景下，通过 DashScope SDK 的连接复用减少资源消耗。详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

**Java SDK** 内置连接池，关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数 |
| `connectTimeout` | 120s | 建连超时 |
| `readTimeout` | 300s | 读取超时 |
| `connectionIdleTimeout` | 300s | 空闲连接超时 |

**Python SDK** 支持传入自定义 HTTP 客户端（同步/异步）实现连接复用。

建议：`maximumAsyncRequests` ≤ `connectionPoolSize`，否则可能出现请求阻塞。

## 实时多模态 AOQ SDK

AOQ SDK 面向实时多模态交互场景，支持以下模型接入：
- **Qwen-Omni-Realtime**：音视频全模态
- **Qwen-Audio-Realtime**：纯音频（不支持视频输入/输出）
- **Qwen-LiveTranslate-Realtime**：实时翻译

详见 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

### 支持平台

| 平台 | 语言/框架 | 最低版本要求 |
|------|-----------|-------------|
| Android | Java | API 21 (Android 5.0) |
| iOS | Objective-C | iOS 13.0，仅 arm64 真机 |
| macOS | Objective-C | — |
| Windows | C++ | — |
| Linux | C++ / Python | — |
| HarmonyOS | ArkTS (NAPI) | — |
| Electron | TypeScript | Node.js ≥ 16 |
| Web | JavaScript | 需支持 WebTransport + HTTPS |

### 核心设计

- **声明式 API**：设置目标状态，SDK 自动完成切换并通过回调反馈进度。
- **异常自恢复**：仅在物理限制或外部因素导致无法恢复时通知开发者。
- **单例引擎**：通过 `createEngine` 创建，`destroy` 销毁。

### 媒体流发送控制

部分模型要求在收到 `session.updated` 确认后才能接收媒体数据。推荐流程：

1. `connect` 前调用 `enableSendMediaStream(.audio, false)` 禁用发送。
2. 收到 `session.updated` 回调后调用 `enableSendMediaStream(.audio, true)` 开启。

详见 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。

### 自定义音视频输入/输出

- **自定义音频采集**：设置 `isExternal=true` 关闭内部麦克风，通过 `addAudioExternalStream` + `pushAudioExternalStreamData` 推送 PCM 数据。
- **自定义音频播放**：设置 `isExternal=true` 关闭内部播放设备，通过 `onPlaybackAudioFrame` 回调获取解码后 PCM。
- **自定义视频输入**：支持原始帧模式（BGRA/I420/NV12/NV21）和编码帧模式（JPEG），两种模式不可混用。

> **注意**：Linux 平台的音频采集/播放设备管理和视频渲染为空实现，需使用外部采集模式自行管理设备和渲染。

## 语音 SDK

### C# SDK（Bailian.DashScope）

适用于 .NET 8 / .NET 10，提供语音识别（`FunAsrSpeechTranscriber`）、语音合成、实时对话等客户端类。NuGet 包名 `Bailian.DashScope`，当前版本 1.1.1（Qwen-Audio-Live 需 1.2.0）。

关键接口模式：`StartAsync` → `SendAudioAsync` → `StopAsync`，通过事件（`SentenceEnd`、`Completed`、`Failed`）获取结果。

### 移动端 NUI SDK

适用于 Android / iOS 的语音服务整合包，支持云端语音合成、识别、翻译及端侧唤醒/回声消除等能力。

> **注意**：NUI SDK V2.7.3 及以前版本不支持百炼新版工作空间域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），会导致初始化失败。请升级至 V2.7.4 及以上，或使用旧版通用地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。

版本应用号决定端侧能力组合：`049` 支持端侧合成+唤醒+回声消除，`037` 仅支持云端能力。按需选择以避免包体积浪费。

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
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)


