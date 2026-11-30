# more about models

百炼平台提供多样化的模型调用能力，覆盖标准大模型、多模态、实时音视频、语音识别与合成等场景。本文档面向开发者，系统梳理模型调用的核心机制，包括支持的模型类型与功能边界、关键参数配置、主流使用方式（同步/异步/实时流式）、以及必须注意的限制与安全约束。

## 支持的模型/功能

百炼平台支持三类主要模型调用范式：

- **标准模型**：如 `qwen-plus`、`qwen3-vl-plus` 等文本与多模态模型，通过 RESTful API 或 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用，适用于生成、理解、向量计算等通用任务 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。
- **异步模型**：如图像生成（文生图）、视频生成（文生视频）等长耗时任务，采用“提交任务 → 查询结果”两阶段模式，需通过专用异步任务管理 API 操作 [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。
- **实时模型**：如 `Qwen-Omni-Realtime`、`Qwen-Audio-Realtime`、`Qwen-LiveTranslate-Realtime`，依赖 AOQ SDK 实现低延迟音视频流式交互，不适用传统 HTTP 请求 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

> **注意**：文档 29 中提到的移动端 NUI SDK（如 `039`、`047` 版本应用号）与文档 7–25 所述的 AOQ SDK 是两套独立技术栈：前者面向端侧轻量语音能力（TTS/ASR），后者面向服务端驱动的实时多模态会话。二者模型接入方式、协议和 SDK 接口均不兼容，不可混用。

## 关键参数

不同调用路径涉及的关键参数如下：

- **临时凭证有效期**：生成临时 API Key 时，`expire_in_seconds` 参数控制 TTL，合法范围为 `[1, 1800]` 秒（30 分钟），默认 60 秒 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **异步任务查询频率**：单账号对 `/api/v1/tasks/{task_id}` 接口的查询上限为 **20 QPS**，超出将触发限流；建议按任务类型设置合理轮询间隔（如文生图建议 ≥2s） [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)。
- **文件上传绑定参数**：上传本地文件获取临时 URL 时，必须指定 `model` 参数，且该值必须与后续模型调用所用模型名称**完全一致**；文件与主账号强绑定，跨账号或跨模型不可复用 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **连接复用配置（Java SDK）**：`connectionPoolSize`（默认 32）、`maximumAsyncRequestsPerHost`（默认 32）等参数直接影响高并发下的吞吐与稳定性，需根据实际负载调整 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

## 使用方式

### 同步调用（标准模型）
- 使用永久或临时 API Key，通过 `POST /chat/completions`（OpenAI 兼容）或百炼原生 Endpoint 发起请求。
- 子业务空间调用需使用该空间专属 API Key，并确保已授权对应模型权限 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

### 异步调用（长耗时任务）
- 第一步：调用模型创建接口（如文生图），获取 `task_id`。
- 第二步：轮询 `/api/v1/tasks/{task_id}` 获取结果，或配置事件总线 HTTP 回调/MQ 接收完成通知，避免轮询 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

### 实时流式调用（AOQ 模型）
- 集成 AOQ Client SDK（Windows/macOS/Electron/Android/iOS/Web 等多平台），通过 `connect()` 建立 WebSocket 连接。
- 必须遵循媒体流控制规范：`connect` 前调用 `enableSendMediaStream(.audio, false)` 禁用发送，待收到 `session.updated` 消息后再启用，否则模型可能拒绝接收数据 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。

## 限制和注意事项

- **临时凭证不可删除**：临时 API Key 生命周期固定，到期自动失效，**无法手动撤销或提前删除** [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **文件存储非生产就绪**：临时文件 URL 有效期仅 48 小时，且上传接口限流严格（100 QPS），明确标注“**请勿用于生产环境、高并发及压测场景**”，生产环境应使用 OSS 等持久化存储 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。
- **地域隔离**：北京、新加坡、弗吉尼亚、中国香港等地域的 API Key **完全独立且不可互换**；Endpoint、WorkspaceId、临时凭证生成地址均需与所用 API Key 地域严格匹配 [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)。
- **实时模型视频能力限制**：`Qwen-Audio-Realtime` 明确**不支持视频输入或输出**，仅处理音频流；其他实时模型（如 `Qwen-Omni-Realtime`）才支持完整音视频能力，需在接入前确认模型文档 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)。

## 来源文档

- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)


