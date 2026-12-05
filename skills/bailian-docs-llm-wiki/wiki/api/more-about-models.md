# more about models

本页汇总百炼平台模型调用的辅助能力，包括临时 API Key 生成、异步任务管理、文件上传、子业务空间调用、SDK 连接复用，以及面向实时多模态和语音场景的客户端 SDK。这些功能围绕核心模型推理 API 提供安全管控、性能优化和多端接入支持。

## 安全与权限

### 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

- **请求方式**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800`
- **有效期**：默认 60 秒，可通过 `expire_in_seconds` 设置，范围 [1, 1800] 秒
- **权限继承**：临时 Key 继承生成它的永久 Key 的全部权限（含模型/知识库访问限制）
- **生命周期**：到期自动失效，无法提前删除

### 子业务空间调用

通过子业务空间实现模型调用权限管控和费用分账。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

关键要点：
- 必须使用**该子业务空间的 API Key** 发起调用
- 调用标准模型前需为空间设置模型调用权限；调优后部署的模型无需额外授权，但仅能由所在空间的 Key 调用
- 调优后的模型**仅支持 DashScope 方式调用**，不支持 OpenAI 兼容方式

> **注意**：北京地域的 OpenAI 兼容 base_url 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`（不含 WorkspaceId），而新加坡等其他地域需在 URL 中包含 `{WorkspaceId}`。

## 异步任务管理

图像生成、视频生成等耗时模型采用异步调用机制：先创建任务获取 `task_id`，再查询结果。

### 查询与取消

详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

| 操作 | 接口 | 限流 |
|------|------|------|
| 查询单个任务 | `GET /api/v1/tasks/{task_id}` | 20 QPS（账号级） |
| 批量查询 | 对应批量接口 | 同上 |
| 取消排队任务 | 对应取消接口 | — |

任务状态枚举：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。完成后数据通常保留 **24 小时**。

### 回调通知（替代轮询）

高并发场景建议通过事件总线 EventBridge 接收任务完成通知，避免轮询限流。支持两种方案：

1. **HTTP 回调 URL**：配置公网/VPC 可达的 POST 接口
2. **RocketMQ**：适用于消息可靠性要求高的场景

回调通知不限流，任务完成后立即推送，收到通知后仅需一次查询即可获取结果。

## 文件上传与临时 URL

调用多模态模型时，可将本地文件上传至百炼免费临时存储获取 `oss://` 前缀的 URL。

| 约束 | 说明 |
|------|------|
| 文件大小 | ≤ 1 GB |
| 有效期 | 48 小时 |
| 绑定关系 | 文件与指定模型绑定，不同模型不可共享 |
| 账号隔离 | 仅限同一主账号使用 |
| 上传限流 | 100 QPS（主账号+模型维度），不支持扩容 |
| 支持地域 | 华北2（北京）、新加坡 |

> **注意**：临时 URL 和上传接口**不适用于生产环境**。生产环境请使用阿里云 OSS 等稳定存储。

## SDK 连接复用

DashScope SDK 支持连接池复用，减少高并发下的资源消耗和超时问题。

### Java SDK 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数（需 ≤ 连接数） |
| `maximumAsyncRequestsPerHost` | 32 | 单主机最大并发数 |
| `connectTimeout` | 120s | 建连超时 |
| `readTimeout` | 300s | 读取超时 |
| `connectionIdleTimeout` | 300s | 空闲连接超时 |

Python SDK 通过传入自定义 HTTP 客户端（同步/异步）实现连接复用。

## 实时多模态 SDK（AOQ）

AOQ SDK 面向实时音视频交互场景，支持以下模型接入：
- **Qwen-Omni-Realtime**（音频+视频）
- **Qwen-Audio-Realtime**（仅音频，不支持视频输入/输出）
- **Qwen-LiveTranslate-Realtime**（实时翻译）

### 平台覆盖

Windows (C++) · macOS (ObjC) · Electron (TS) · Linux C++ · Linux Python · Android (Java) · iOS (ObjC) · HarmonyOS (ArkTS) · Web (JS/WebTransport)

### 核心设计

- **声明式 API**：设置目标状态，SDK 自动完成切换并通过回调反馈进度
- **单例引擎**：`createEngine` → `connect` → 音视频操作 → `disconnect` → `destroy`
- **媒体流控制**：通过 `enableSendMediaStream` 精确控制发送时机，部分模型要求收到 `session.updated` 后才能接收媒体数据
- **自定义采集/播放**：支持外部音频流注入（PCM）和外部视频帧推送（原始帧/编码帧两种模式，不可混用）

### Web SDK 特殊要求

- 依赖 WebTransport（HTTP/3 / QUIC），需 HTTPS 安全上下文
- 通过 `AoqClientEngine.isAoqSupported()` 检查浏览器兼容性
- npm 包名：`aoq-web-sdk`

### Linux 平台限制

Linux C++ SDK 中音频采集/播放设备接口为空实现，视频仅支持外部采集模式，无本地渲染。适用于服务端推流场景。

## 语音 SDK

### C# SDK（Bailian.DashScope）

NuGet 包名 `Bailian.DashScope`，支持 .NET 8 / .NET 10，无需原生依赖。

主要客户端类：
- `FunAsrSpeechTranscriber`：语音识别（Fun-ASR / Qwen-Audio-ASR）
- `QwenLiveConversation`（≥ 1.2.0）：实时语音对话（qwen-audio-3.1-live）

公共参数：`ApiKey`（默认读环境变量）、`WorkspaceId`、`Url`。

### 移动端 NUI SDK

支持 Android（API 21+）和 iOS，按版本应用号选择能力组合：

| 版本应用号 | 端侧合成 | 端侧唤醒 | 端侧 AEC/VAD |
|-----------|---------|---------|-------------|
| 037 | ✗ | ✗ | ✗ |
| 038 | ✓ | ✗ | ✗ |
| 039 | ✓ | ✓ | ✗ |
| 047 | ✗ | ✗ | ✓ |
| 049 | ✓ | ✓ | ✓ |

云端能力统一支持：CosyVoice/Qwen-Audio-TTS 合成、Fun-ASR/Gummy 识别、Qwen-Livetranslate-Realtime 翻译、Qwen-Audio-Realtime 对话。

> **注意**：NUI SDK V2.7.3 及以前版本不支持新版工作空间域名（含 WorkspaceId 的 URL），需使用旧版通用地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。V2.7.4 起已支持。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)



