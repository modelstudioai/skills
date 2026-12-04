# more about models

本页汇总百炼平台模型调用的辅助能力，包括临时 API Key 生成、异步任务管理、子业务空间调用、文件上传、SDK 连接复用，以及面向实时多模态场景的 AOQ SDK 和语音 SDK。这些功能围绕核心模型推理接口提供安全、效率和端侧集成方面的补充支持。

---

## 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

**关键参数：**

| 参数 | 说明 |
|------|------|
| `expire_in_seconds` | 有效期，范围 [1, 1800] 秒，默认 60 秒 |

**请求示例（北京地域）：**

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**注意事项：**
- 临时 Key 继承生成它的主 Key 的全部权限（含模型/知识库访问限制）。
- 到期自动失效，无法提前手动删除。
- 各地域 API Key 不互通。

---

## 异步任务管理

图像生成、视频生成等耗时模型采用异步机制：先创建任务获取 `task_id`，再查询结果。详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

### 查询任务

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

**任务状态枚举：** `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`

**限制：**
- 查询接口限流 **20 QPS**（账号维度）。
- 任务完成后数据保留约 **24 小时**，超时自动清理。
- 可查询同一主账号下所有 API Key 提交的任务。

### 回调通知（替代轮询）

通过事件总线 EventBridge 配置 HTTP 回调 URL 或 RocketMQ，任务完成后主动推送通知，收到后仅需一次查询即可获取结果。适合高并发、大规模或对实时性要求高的场景。

> **注意**：轮询方案受 20 QPS 限流约束；回调方案不限流但需额外配置事件总线，且会产生事件总线费用。

---

## 子业务空间的模型调用

通过子业务空间实现模型权限管控和费用分账。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

**核心要点：**
- 必须使用**该子业务空间的 API Key** 发起调用。
- 调用标准模型前需为空间设置模型调用权限。
- 调优并部署的模型无需额外授权，但仅能由其所在空间的 Key 调用。

**Endpoint 差异：**

| 地域 | base_url |
|------|----------|
| 北京 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` |

> **注意**：调优后的模型仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式。

---

## 上传文件获取临时 URL

为多模态模型调用提供免费的临时文件存储，上传后获得 `oss://` 前缀的 URL。详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

**关键限制：**

| 维度 | 限制 |
|------|------|
| 文件大小 | ≤ 1 GB |
| 有效期 | 48 小时 |
| 上传限流 | 100 QPS（主账号+模型维度），不支持扩容 |
| 绑定关系 | 文件与指定模型绑定，不同模型不可共享 |
| 账号隔离 | 仅限同一主账号使用 |

**使用流程：**
1. 调用上传凭证接口，指定 `model_name` 和文件，获取临时 URL。
2. 将临时 URL 作为模型输入参数调用对应模型（此步骤不可跳过）。

> **注意**：临时 URL 和上传接口均不适用于生产环境。生产环境请使用阿里云 OSS 等稳定存储。

---

## DashScope SDK 连接复用

高并发场景下通过连接池优化网络效率。详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

### Java SDK（内置连接池，默认启用）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectTimeout` | 120s | 建连超时 |
| `readTimeout` | 300s | 读取超时 |
| `writeTimeout` | 60s | 写入超时 |
| `connectionIdleTimeout` | 300s | 空闲连接超时 |
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数 |
| `maximumAsyncRequestsPerHost` | 32 | 单主机最大并发请求数 |

建议 SDK 版本 ≥ 2.12.0。`maximumAsyncRequests` 需 ≤ `connectionPoolSize`，否则可能阻塞。

### Python SDK

通过传入自定义 HTTP 客户端（同步/异步）实现连接复用。

---

## AOQ SDK（实时多模态）

AOQ SDK 面向实时交互场景，基于阿里云 Realtime API 构建，支持以下模型：

- **Qwen-Omni-Realtime** — 音视频多模态
- **Qwen-Audio-Realtime** — 纯音频（不支持视频输入/输出）
- **Qwen-LiveTranslate-Realtime** — 实时翻译

详见 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

### 支持平台

| 平台 | 语言/框架 | 最低要求 |
|------|-----------|----------|
| Android | Java | API 21 (Android 5.0) |
| iOS | Objective-C | iOS 13.0, arm64 真机 |
| HarmonyOS | ArkTS (.ets) | NAPI 桥接 C++ |
| macOS | Objective-C | — |
| Windows | C++ | — |
| Electron | TypeScript | Node.js ≥ 16, macOS/Windows x64 |
| Linux | C++ / Python | 音频采集/播放为空实现，需外部模式 |
| Web | JavaScript | 需支持 WebTransport (HTTP/3) + HTTPS |

### 核心 API 模式

所有平台遵循统一的声明式设计：

```
createEngine → connect(config) → startAudioCapture/startVideoCapture → ... → disconnect → destroy
```

**连接状态机：** `Disconnected(0)` → `Connecting(1)` → `Connected(2)` / `Failed(3)` → `Disconnected(0)`

**媒体流控制：** 部分模型要求收到 `session.updated` 后才能接收媒体数据，建议采用"先禁用、后开启"模式：

```swift
engine.enableSendMediaStream(.audio, enable: false)
engine.connect(config)
// 收到 session.updated 回调后
engine.enableSendMediaStream(.audio, enable: true)
```

### 自定义采集与播放

- **音频**：设置 `isExternal=true` 关闭内部设备，通过 `addAudioExternalStream` + `pushAudioExternalStreamData` 注入 PCM 数据；播放侧通过 `setAudioFrameObserver` 获取解码后 PCM 自行渲染。
- **视频**：原始帧模式（BGRA/I420/NV12/NV21）通过 `pushExternalVideoCapturedFrame` 推送；编码帧模式（JPEG）通过 `pushExternalVideoEncodedFrame` 直推。两种模式不可混用。

### 安装示例（Android Maven Central）

```groovy
dependencies {
    implementation 'com.alibaba.aoq:aoq-client-sdk:1.4.2'
    implementation 'com.alibaba.aoq:aoq-plugin-opus:1.4.2'  // 仅 Opus 编解码时需要
}
```

Web SDK：`npm install aoq-web-sdk@1.0.1-60040320`

---

## C# 语音 SDK

NuGet 包名 `Bailian.DashScope`，支持 .NET 8 / .NET 10。详见 [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)。

**支持的客户端类：**

| 类 | 用途 |
|----|------|
| `FunAsrSpeechTranscriber` | 语音识别（流式） |
| `QwenLiveConversation` | 实时语音对话（≥ 1.2.0） |

**基本流程：** `StartAsync` → `SendAudioAsync` (循环) → `StopAsync` → 读取结果

> **注意**：Qwen-Audio-Live 模型需要 SDK 1.2.0 版本；1.1.1 不支持该模型。长期 API Key 不应写入对外分发的客户端应用。

---

## 移动端语音 SDK（NUI）

面向 Android/iOS 的传统语音 SDK，支持语音合成、识别、唤醒、回声消除等端侧能力。详见 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

**版本应用号选型：**

| 应用号 | 端侧合成 | 端侧唤醒 | 端侧 AEC/VAD |
|--------|----------|----------|--------------|
| 037 | ✗ | ✗ | ✗ |
| 038 | ✓ | ✗ | ✗ |
| 039 | ✓ | ✓ | ✗ |
| 047 | ✗ | ✗ | ✓ |
| 049 | ✓ | ✓ | ✓ |

> **注意**：V2.7.3 及以前版本不支持新版工作空间域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），会导致连接失败。请升级至 V2.7.4+，或使用旧版通用地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)



