# more about models

本页汇总百炼平台模型调用中的辅助能力，包括临时 API Key 生成、异步任务管理、子业务空间调用、文件上传、SDK 连接复用，以及面向实时多模态和语音场景的客户端 SDK。这些功能围绕核心模型推理 API 提供安全、效率和端侧集成支持。

## 安全与权限

### 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

- **请求方式**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800`
- **有效期**：默认 60 秒，可设置范围 [1, 1800] 秒
- **权限继承**：临时 Key 继承生成它的永久 Key 的全部权限（含模型/知识库访问限制）
- **生命周期**：到期自动失效，无法手动提前删除

### 子业务空间调用

通过子业务空间实现模型调用权限管控和费用分账。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

关键要点：
- 必须使用**该子业务空间的 API Key** 发起调用
- 调用标准模型前需为空间设置模型调用权限；调优后部署的模型无需额外授权，但仅限所在空间的 Key 调用
- 调优模型仅支持 DashScope 协议调用，不支持 OpenAI 兼容方式

> **注意**：北京地域的 OpenAI 兼容 `base_url` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`（不含 WorkspaceId），而新加坡地域需在 URL 中包含 `{WorkspaceId}`，两者格式不一致，接入时需注意区分。

## 异步任务管理

图像生成、视频生成等耗时模型采用异步机制：先创建任务获取 `task_id`，再查询结果。

### 轮询查询

参考 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)：

| 接口 | 方法 | 限流 |
|------|------|------|
| 查询单个任务 | `GET /api/v1/tasks/{task_id}` | 20 QPS（账号级） |
| 批量查询任务 | `GET /api/v1/tasks` | 20 QPS |
| 取消排队任务 | `POST /api/v1/tasks/{task_id}/cancel` | — |

任务状态枚举：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。完成后数据通常保留 **24 小时**。

### 事件通知（推荐高并发场景）

通过 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 接收任务完成通知，避免无效轮询。参考 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

| 维度 | 主动轮询 | 事件通知 |
|------|----------|----------|
| 限流 | 20 QPS | 不限流 |
| 实时性 | 依赖轮询频率 | 任务完成即推送 |
| 适用场景 | 低并发/小规模 | 高并发/大规模 |

## 文件上传与临时 URL

调用多模态模型时，可通过免费临时存储上传本地文件获取 `oss://` 前缀的 URL。参考 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

**核心限制：**
- 文件大小上限 **1 GB**
- 有效期 **48 小时**，过期自动清理
- 文件与上传时指定的模型绑定，不同模型不可共享
- 文件与主账号绑定，跨账号不可用
- 上传凭证接口限流 **100 QPS**（按主账号+模型维度），不支持扩容
- 支持地域：华北2（北京）、新加坡

> **注意**：官方明确标注此功能**不适用于生产环境、高并发及压测场景**。生产环境应使用阿里云 OSS 等稳定存储。

## SDK 连接复用

高并发场景下通过连接池优化网络效率。参考 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

### Java SDK 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数（≤ 连接数） |
| `maximumAsyncRequestsPerHost` | 32 | 单主机最大并发数 |
| `connectTimeout` | 120s | 建连超时 |
| `readTimeout` | 300s | 读取超时 |
| `connectionIdleTimeout` | 300s | 空闲连接超时 |

Python SDK 通过传入自定义 `httpx.Client` / `httpx.AsyncClient` 实现连接复用。

## 实时多模态 SDK（AOQ）

AOQ SDK 面向实时音视频交互场景，基于阿里云 Realtime API 构建。参考 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

### 支持的模型

| 模型 | 音频 | 视频 |
|------|------|------|
| Qwen-Omni-Realtime | ✓ | ✓ |
| Qwen-Audio-Realtime | ✓ | ✗ |
| Qwen-LiveTranslate-Realtime | ✓ | — |

### 支持平台

Windows (C++)、macOS (ObjC)、Electron (TS)、Linux C++、Linux Python、Android (Java)、iOS (ObjC)、HarmonyOS (ArkTS)、Web (JS/WebTransport)。

### 核心设计

- **声明式 API**：设置目标状态，SDK 自动完成切换并通过回调反馈进度
- **自动异常恢复**：仅在物理限制或外部因素导致无法恢复时通知开发者
- **媒体流控制**：通过 `enableSendMediaStream` 精确控制发送时机，建议采用"connect 前禁用 → 收到 `session.updated` 后开启"模式
- **自定义采集/播放**：支持外部音频流注入（PCM）和外部视频帧推送（原始帧/编码帧两种模式，不可混用）

### Web SDK 特殊要求

- 需要支持 WebTransport (HTTP/3) 的浏览器
- 必须在 HTTPS 安全上下文中运行
- 通过 `AoqClientEngine.isAoqSupported()` 检测兼容性

## C# 语音 SDK

NuGet 包名 `Bailian.DashScope`，支持 .NET 8 / .NET 10。参考 [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)。

主要客户端类：
- `FunAsrSpeechTranscriber`：语音识别（流式 PCM 输入，事件驱动输出句子）
- 语音合成、实时对话、实时翻译等客户端

自 **1.2.0** 起新增 `QwenLiveConversation` 支持 `qwen-audio-3.1-live` 模型。

## 移动端语音 SDK（NUI）

参考 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

支持 Android 5.0+ / iOS，通过版本应用号区分端侧能力组合：

| 版本应用号 | 端侧 TTS | 端侧唤醒 | 端侧 AEC/VAD |
|-----------|----------|----------|--------------|
| 037 | ✗ | ✗ | ✗ |
| 038 | ✓ | ✗ | ✗ |
| 039 | ✓ | ✓ | ✗ |
| 047 | ✗ | ✗ | ✓ |
| 049 | ✓ | ✓ | ✓ |

> **注意**：V2.7.3 及以前版本不支持百炼新版工作空间域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），会导致初始化失败。需升级至 V2.7.4+ 或使用旧版通用地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)


