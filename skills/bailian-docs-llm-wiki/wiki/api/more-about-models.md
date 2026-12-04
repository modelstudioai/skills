# [more](more.md) about models

本页汇总百炼平台模型调用的辅助能力，包括临时 API Key、异步任务管理、文件上传、子业务空间调用、连接复用优化，以及面向实时多模态场景的 AOQ SDK 和语音 SDK。这些工具和机制帮助开发者在生产环境中安全、高效地集成百炼模型服务。

## 认证与安全

### 临时 API Key

在浏览器、移动 App 等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。

- **有效期**：默认 60 秒，可通过 `expire_in_seconds` 参数设置，范围 [1, 1800] 秒
- **权限继承**：临时 Key 继承生成它的永久 Key 的全部权限（含模型/知识库访问限制）
- **生命周期**：到期自动失效，无法手动删除或提前撤销
- **请求方式**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800`，Header 携带 `Authorization: Bearer $DASHSCOPE_API_KEY`

返回字段：`token`（以 `st-` 为前缀）和 `expires_at`（UNIX 时间戳）。

### 子业务空间的模型调用

通过子业务空间实现模型调用权限管控和费用分账。详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

关键要点：
- 必须使用**该子业务空间的 API Key** 进行调用
- 调用标准模型（如 `qwen-plus`）前需为空间设置模型调用权限
- 调优后部署的模型无需额外授权，但仅能由其所在空间的 Key 调用
- 调优模型仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式

> **注意**：北京地域的 OpenAI 兼容 base_url 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`；新加坡等其他地域需使用 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` 格式。

## 异步任务管理

图像生成、视频生成等耗时模型采用异步调用机制。百炼提供通用异步任务接口，支持查询单个任务结果、批量查询状态及取消排队中的任务。详见 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

### 核心参数

| 项目 | 说明 |
|------|------|
| 查询接口 | `GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` |
| 流量限制 | 20 QPS（主账号维度，含子账号） |
| 任务保留 | 完成后通常保留 24 小时，超时自动清理 |
| 任务状态 | PENDING / RUNNING / SUCCEEDED / FAILED / UNKNOWN |

### 事件通知（替代轮询）

对于高并发场景，推荐通过 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 接收任务完成通知，避免频繁轮询触发限流。详见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

| 对比维度 | 主动轮询 | 事件通知 |
|----------|----------|----------|
| 限流 | 20 QPS | 不限流 |
| 实时性 | 依赖轮询频率 | 任务完成后立即推送 |
| 适用场景 | 低并发、小规模 | 高并发、大规模 |

## 文件上传与临时 URL

调用多模态模型时，可通过百炼免费临时存储上传本地文件获取 URL。详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

### 限制与注意事项

- **有效期**：48 小时，过期自动清理
- **文件大小**：单文件不超过 1 GB
- **绑定关系**：文件与指定模型绑定，不同模型无法共享；文件与主账号绑定
- **上传限流**：100 QPS（主账号+模型维度），不支持扩容
- **支持地域**：华北2（北京）、新加坡

> **注意**：临时 URL 和上传接口均不适用于生产环境。生产环境建议使用阿里云 OSS 等稳定存储方案。

## 连接复用优化

高并发场景下可通过 DashScope SDK 的连接复用减少资源消耗。详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

### Java SDK 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| connectTimeout | 120s | 建立连接超时 |
| readTimeout | 300s | 读取数据超时 |
| connectionPoolSize | 32 | 最大连接数 |
| maximumAsyncRequests | 32 | 全局最大并发请求数 |
| connectionIdleTimeout | 300s | 空闲连接超时 |

Python SDK 通过传入自定义 HTTP 客户端（同步/异步）实现连接复用。建议 Java SDK 版本 ≥ 2.12.0。

## 实时多模态 SDK（AOQ）

AOQ SDK 面向实时音视频交互场景，支持 Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime 等模型。详见 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

### 支持平台

Windows (C++) · macOS (ObjC) · Electron (TypeScript) · Linux C++ · Linux Python · Android (Java) · iOS (ObjC) · HarmonyOS (ArkTS) · Web (TypeScript)

### 核心能力

- **引擎生命周期**：createEngine → connect → disconnect → destroy（全局单例）
- **音频**：采集/播放、编解码配置、外部音频流注入、文件混音、帧回调
- **视频**：采集/渲染、编码配置、外部视频输入（原始帧/编码帧两种模式）、屏幕采集
- **媒体流控制**：通过 `enableSendMediaStream` 精确控制发送时机，部分模型要求收到 `session.updated` 后才能接收媒体数据
- **连接状态机**：Disconnected → Connecting → Connected / Failed（Failed 为瞬态，自动回到 Disconnected）

> **注意**：Qwen-Audio-Realtime 不支持视频输入或输出，尽管 SDK 提供了通用视频接口。Linux 平台的音频采集/播放为空实现，需使用外部模式。

### Web SDK 特殊要求

Web SDK 基于 WebTransport（HTTP/3 / QUIC），需要 HTTPS 安全上下文和支持 WebTransport 的浏览器。可通过 `AoqClientEngine.isAoqSupported()` 检查兼容性。

## 语音 SDK

### C# SDK（Bailian.DashScope）

支持 .NET 8 / .NET 10，覆盖语音识别（FunAsrSpeechTranscriber）、语音合成、实时对话与翻译。NuGet 包名 `Bailian.DashScope`，当前版本 1.1.1（Qwen-Audio-Live 需 1.2.0）。

### 移动端 NUI SDK

支持 Android / iOS，按版本应用号选择能力组合：

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除 |
|-----------|-------------|-------------|-------------|
| 037 | ✗ | ✗ | ✗ |
| 038 | ✓ | ✗ | ✗ |
| 039 | ✓ | ✓ | ✗ |
| 047 | ✗ | ✗ | ✓ |
| 049 | ✓ | ✓ | ✓ |

> **注意**：NUI SDK V2.7.3 及以前版本不支持百炼新版工作空间域名，需使用旧版通用地址（如 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`）。V2.7.4 及以上版本已支持。

## 来源文档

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
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)


