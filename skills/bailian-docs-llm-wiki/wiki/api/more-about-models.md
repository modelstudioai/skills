# more about models

百炼平台在标准模型调用之外，提供了一系列辅助能力，包括异步任务管理、临时 API Key 生成、文件上传、子业务空间调用、SDK 连接复用，以及面向实时多模态场景的 AOQ SDK 和语音 SDK。本文汇总这些能力的核心用法、关键参数与限制，帮助开发者快速定位所需功能。

---

## 一、异步任务管理

图像生成、视频生成等耗时较长的模型采用异步调用机制：先创建任务获取 `task_id`，再通过该 ID 查询结果。百炼提供了通用的异步任务接口，支持单任务查询、批量查询和取消排队中的任务。

### 1.1 查询任务结果

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

- **流量限制**：20 QPS（主账号维度）。
- **任务状态**：`PENDING`（排队）→ `RUNNING`（处理中）→ `SUCCEEDED` / `FAILED`。
- **数据保留**：任务完成后通常保留 **24 小时**，超时自动清理。
- 查询范围覆盖当前 API Key 所属主账号下的所有任务，无法跨主账号查询。

详细接口说明参见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

### 1.2 异步任务完成通知（回调）

频繁轮询会浪费资源并可能触发限流。百炼通过事件总线 EventBridge 支持两种主动推送方案：

| 方案 | 适用场景 | 特点 |
|------|----------|------|
| **HTTP 回调 URL** | 通用场景，需公网或 VPC 可达的 POST 端点 | 接入简单，不限流 |
| **RocketMQ** | 对消息可靠性要求高的场景 | 持久化消费，适合高并发 |

收到通知后只需一次查询即可获取结果，避免无效轮询。配置方式参见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

> **注意**：事件总线有独立计费，使用前请确认费用。

---

## 二、临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 说明 |
|------|------|
| `expire_in_seconds` | 有效期，范围 **[1, 1800]** 秒，默认 60 秒 |
| 返回 `token` | 以 `st-` 为前缀的临时 Key |
| 返回 `expires_at` | UNIX 时间戳（秒） |

**关键限制**：
- 临时 Key **继承**生成它的全部权限（含模型/知识库访问限制）。
- 到期自动失效，**无法提前删除**。
- 各地域 API Key 不互通。

详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

---

## 三、上传本地文件获取临时 URL

调用多模态/图像/视频/音频模型时，可通过百炼免费临时存储上传本地文件，获取 `oss://` 前缀的临时 URL。

### 使用流程

1. **上传文件**：指定目标模型名称，获取临时 URL。
2. **调用模型**：将临时 URL 作为输入参数传入模型调用（此步骤不可跳过）。

### 限制一览

| 约束 | 说明 |
|------|------|
| 文件大小 | ≤ **1 GB**（不同模型可能有更严格的限制） |
| 有效期 | **48 小时**，过期自动清理 |
| 模型绑定 | 上传时指定的模型必须与后续调用的模型一致 |
| 账号绑定 | 上传与调用须属于同一阿里云主账号 |
| 上传限流 | **100 QPS**（主账号 + 模型维度），不支持扩容 |
| 地域 | 仅支持华北2（北京）和新加坡 |

> **注意**：临时 URL 和上传接口均**不建议用于生产环境**。生产环境请使用阿里云 OSS 等稳定存储方案。

详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

---

## 四、子业务空间的模型调用

通过子业务空间实现模型调用的**权限管控**和**费用分账**。

### 准备工作

1. 在子业务空间中创建 API Key 并配置到环境变量。
2. 为该空间设置模型调用权限（调用标准模型如 `qwen-plus` 时需要；调优后部署的模型无需额外授权）。
3. 使用该子业务空间的 API Key 发起调用。

### 调用方式

- **OpenAI 兼容**：北京地域 `base_url` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`；新加坡地域需使用 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`。
- **DashScope 原生**：调优后的模型**仅支持 DashScope 方式**调用，不支持 OpenAI 兼容方式。

详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

---

## 五、DashScope SDK 连接复用

高并发场景下，通过连接复用减少资源消耗和请求超时。

### Java SDK（内置连接池，默认启用）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectTimeout` | 120 秒 | 建立连接超时 |
| `readTimeout` | 300 秒 | 读取数据超时 |
| `writeTimeout` | 60 秒 | 写入数据超时 |
| `connectionIdleTimeout` | 300 秒 | 空闲连接超时 |
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数（需 ≤ 连接数） |
| `maximumAsyncRequestsPerHost` | 32 | 单主机最大并发请求数 |

建议 SDK 版本 ≥ 2.12.0。高并发时适当增大连接数和空闲超时；低延迟场景缩短连接超时。

### Python SDK

通过传入自定义 HTTP 客户端实现连接复用，支持同步和异步两种方式。

详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

---

## 六、AOQ SDK（实时多模态）

AOQ SDK 面向实时多模态交互场景，基于阿里云 Realtime API，支持以下模型：

- **Qwen-Omni-Realtime**：音视频全模态
- **Qwen-Audio-Realtime**：纯音频（不支持视频输入/输出）
- **Qwen-LiveTranslate-Realtime**：实时翻译

### 平台覆盖

| 平台 | 语言/框架 | 备注 |
|------|-----------|------|
| Android | Java | API 21+，armeabi-v7a / arm64-v8a |
| iOS | Objective-C | arm64 真机，iOS 13+ |
| HarmonyOS | ArkTS (NAPI) | — |
| macOS | Objective-C | — |
| Windows | C++ | — |
| Linux | C++ / Python | 音频采集/播放为空实现，需外部输入 |
| Electron | TypeScript | macOS x64/arm64、Windows x64，Node.js ≥ 16 |
| Web | JavaScript | 需 WebTransport (HTTP/3) + HTTPS |

### 核心设计

- **声明式 API**：设置目标状态，SDK 自动完成切换并通过回调反馈进度。
- **单例引擎**：通过 `createEngine` 创建，`destroy` 销毁。
- **连接状态机**：`Disconnected(0)` → `Connecting(1)` → `Connected(2)` / `Failed(3)`。`Failed` 为瞬态，SDK 自动迁移到 `Disconnected`。
- **异常自恢复**：SDK 内部自动重试，仅在物理限制或外部因素（如 Token 无效）导致无法恢复时通知开发者。

### 媒体流发送控制

部分模型要求在收到 `session.updated` 确认后才能接收媒体数据。推荐模式：

```
connect 前 → enableSendMediaStream(.audio, false)
收到 session.updated → enableSendMediaStream(.audio, true)
```

音频和视频可独立控制。若不调用此接口，connect 成功后 SDK 会立即开始发送。

### 自定义音视频

- **自定义音频采集**：设置 `isExternal=true` 关闭内部麦克风，通过 `addAudioExternalStream` + `pushAudioExternalStreamData` 推送 PCM 数据。
- **自定义音频播放**：设置 `isExternal=true` 关闭内部播放，通过 `setAudioFrameObserver` + `enableAudioFrameObserver` 接收解码后 PCM 回调。
- **自定义视频输入**：原始帧模式（`pushExternalVideoCapturedFrame`，支持 BGRA/I420/NV12/NV21）或编码帧模式（`pushExternalVideoEncodedFrame`，目前支持 JPEG）。两种模式不可混用。

AOQ SDK 集成与下载参见 [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)，功能详情参见 [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)。

---

## 七、C# 语音 SDK

NuGet 包名 `Bailian.DashScope`，支持 .NET 8 / .NET 10，无需原生依赖。

### 客户端类

| 类 | 用途 |
|----|------|
| `FunAsrSpeechTranscriber` | 语音识别（Fun-ASR / Qwen-Audio-ASR） |
| `QwenLiveConversation` | 实时语音对话（qwen-audio-3.1-live，需 SDK ≥ 1.2.0） |

### 关键方法（以 FunAsrSpeechTranscriber 为例）

- `StartAsync()` → 建立连接
- `SendAudioAsync(pcmFrame)` → 发送音频帧
- `StopAsync()` → 等待最终结果
- `TranscribePcmStreamAsync(stream, frameMs=20)` → 一站式流式识别

公共参数：`ApiKey`（未设置时读 `DASHSCOPE_API_KEY`）、`WorkspaceId`、`Url`。

> **注意**：长期 API Key 应保存在服务端，不要写入对外分发的客户端应用。

详见 [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)。

---

## 八、移动端语音 SDK（NUI）

NUI SDK 用于百炼语音服务的移动端集成，支持 Android（API 21+）和 iOS。

### 版本应用号与端侧能力

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除/人声检测 |
|-----------|:-----------:|:-----------:|:-------------------:|
| `037` | ✗ | ✗ | ✗ |
| `038` | ✓ | ✗ | ✗ |
| `039` | ✓ | ✓ | ✗ |
| `047` | ✗ | ✗ | ✓ |
| `049` | ✓ | ✓ | ✓ |

所有标准整合包均支持云端能力：Qwen-Audio-TTS/CosyVoice、Sambert、Fun-ASR、Gummy、Qwen-Livetranslate-Realtime、Qwen-Audio-Realtime。

> **注意**：V2.7.3 及以前版本**不支持新版工作空间域名**，需使用旧版通用地址（如 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`）。V2.7.4 及以上版本已支持新域名。

详见 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

## 来源文档

- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)


