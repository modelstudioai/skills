# more about models

本页汇总百炼模型 API 中「更多」类目下的通用能力：临时 API Key、异步任务管理与完成通知、临时文件上传、子业务空间调用，以及 DashScope / AOQ / C# / NUI 各类 SDK 的接入要点。这些能力与具体模型解耦，可与文本、多模态、图像、视频、语音等模型 API 配合使用。内容以开发接入所需的参数、调用方式和限制为主，细节以各原始文档为准。

## 能力总览

| 能力 | 用途 | 参考文档 |
| --- | --- | --- |
| 临时 API Key | 在浏览器 / App 等不可信环境中避免永久 Key 泄露 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| 异步任务管理 | 查询单个/批量任务状态、取消排队任务 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| 任务完成通知 | 通过 EventBridge 推送 HTTP 回调或 RocketMQ，替代轮询 | [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) |
| 临时文件 URL | 上传本地图片/音视频，获取 `oss://` 临时 URL | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| 子业务空间调用 | 模型权限管控与费用分账 | [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) |
| 连接复用 | 高并发下降低连接开销与超时 | [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) |
| 实时多模态 SDK | AOQ SDK（桌面/移动/Web）、C# 语音 SDK、NUI 移动端 SDK | [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) |

## 鉴权与业务空间

### 临时 API Key

由可信后端持永久 API Key 调用令牌接口签发，前端只持有短期令牌。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `expire_in_seconds`：TTL，取值 `[1, 1800]` 秒，默认 **60 秒**。
- 响应：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。
- 临时 Key **继承签发它的全部权限**（含模型/知识库访问限制），签发前应使用权限最小化的永久 Key。
- 无法手动删除，只能等待到期自动失效；各地域 API Key 不通用。

### 子业务空间调用

适用于限制 RAM 用户可调用模型范围、按业务分账两类场景。关键点：

1. 必须使用**该子业务空间创建的 API Key**（环境变量仍为 `DASHSCOPE_API_KEY`）。
2. 调用标准模型（如 `qwen-plus`）前需为该空间授予模型调用权限；在百炼调优并部署的模型无需授权，但只能由其所在空间的 Key 调用。
3. Endpoint：北京 OpenAI 兼容 `https://dashscope.aliyuncs.com/compatible-mode/v1`；新加坡 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`。

> **注意**：调优后的模型**仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式**，与标准模型的调用方式不一致，详见 [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)。

## 异步任务

图像生成、视频生成等长耗时模型采用「创建任务 → 拿 `task_id` → 查结果」两段式调用。

### 查询与状态

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

- 限流 **20 QPS**（主账号及其子账号合计）；查询次数不影响任务执行。
- 状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`（含部分失败场景）。多子任务任务中只要有一个子任务成功，整体标记为成功，失败子任务的 `code`/`message` 在 `output` 中单独返回。
- 可查询同一主账号下任意 API Key 提交的任务，不能跨主账号查询。
- 任务完成后数据通常保留 **24 小时**（以具体任务 API 文档为准），超时自动清理。
- 轮询间隔按任务类型设置：文本向量类可短，图像/视频类应长，避免触发限流。

### 完成通知（推荐用于高并发）

百炼异步任务已接入 EventBridge，任务无论成功失败都会上报「任务完成事件」，可配置两类事件目标：

- **HTTP 回调 URL**：需公网或 VPC 可达、支持 POST，通用场景首选。
- **RocketMQ**：对消息可靠性要求高的场景。

收到通知后解析出 `task_id`，只需查询一次结果接口。通知链路**不限流**、实时性高、不占用业务系统轮询资源，但需额外接入 EventBridge（按其计费规则收费）。选型与配置见 [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)。

## 上传本地文件获取临时 URL

两步流程：调用上传凭证接口上传文件 → 拿到 `oss://` 前缀 URL → **必须按文档步骤二的方式**在模型调用中传入该 URL（跳过会报错）。

关键约束：

| 项 | 限制 |
| --- | --- |
| 有效期 | 48 小时，到期自动清理 |
| 单文件大小 | ≤ 1 GB（模型侧另有更严格的输入限制） |
| 上传限流 | 「主账号 + 模型」维度 100 QPS，不支持扩容 |
| 绑定关系 | 上传时指定的模型必须与调用模型一致；上传与调用的 Key 必须属同一主账号 |
| 文件操作 | 上传后不可查询、修改、下载，只能作为 URL 参数使用 |
| 地域 | 华北2（北京）、新加坡；新加坡需将 `dashscope.aliyuncs.com` 换为 `dashscope-intl.aliyuncs.com` 并使用对应地域 Key |

> **注意**：临时存储为免费试用性质，官方明确**不建议用于生产环境、高并发及压测场景**；生产请使用 OSS 等稳定存储。另注意文件 48 小时有效期与异步任务结果 24 小时保留期不同，长流程需自行保证时序。参见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## SDK 与连接优化

### DashScope SDK 连接复用

- **Java**：内置连接池，默认启用；建议 SDK 版本 ≥ 2.12.0。
- **Python**：通过传入自定义 HTTP 客户端（同步/异步）实现复用。

Java 连接池参数与默认值：

| 参数 | 默认值 | 单位 |
| --- | --- | --- |
| `connectTimeout` | 120 | 秒 |
| `readTimeout` | 300 | 秒 |
| `writeTimeout` | 60 | 秒 |
| `connectionIdleTimeout` | 300 | 秒 |
| `connectionPoolSize` | 32 | 个 |
| `maximumAsyncRequests` | 32 | 个 |
| `maximumAsyncRequestsPerHost` | 32 | 个 |

约束：`maximumAsyncRequestsPerHost ≤ maximumAsyncRequests ≤ connectionPoolSize`，否则可能请求阻塞。低延迟场景缩短连接超时；高并发场景适当延长空闲连接超时、按业务量调大连接数（过大将加重服务端负载）。详见 [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)。

### AOQ SDK（实时多模态）

面向 Realtime API 的实时音视频交互，支持 Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime；**Qwen-Audio-Realtime 不支持视频输入/输出**（SDK 仍暴露通用视频接口）。

- 平台：Windows(C++)、macOS(Objective-C)、Electron(TypeScript，Node.js ≥ 16，macOS x64/arm64 与 Windows x64)、Linux C++/Python、Android(Java)、iOS、HarmonyOS(ArkTS)、Web。
- 设计：声明式 API + 回调，引擎为**全局单例**（`createEngine` / `destroy` / `getVersion` / `connect` / `disconnect`）；异常时 SDK 自动恢复，仅在物理限制或 Token 无效等不可恢复场景回调通知。
- 连接状态机：`Disconnected(0)` → `Connecting(1)` → `Connected(2)`；`Failed(3)` 为瞬态，回调后自动迁移到 `Disconnected`，业务层无需再调 `disconnect`。见 [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)。
- 媒体发送时机：`enableSendMediaStream(trackType, enable)` 必须在 `createEngine` 之后调用；不调用时 connect 成功即开始发送。部分模型要求收到 `session.updated` 后才能接收媒体数据，建议统一采用「连接前禁用 → 收到 `session.updated` 后开启」模式，音视频可独立控制。见 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。
- 自定义采集/播放：音频设 `isExternal=true` 关闭内部设备，外部 PCM 经 `addAudioExternalStream` / `pushAudioExternalStreamData` 注入（可配 `enable3A`、`publishVolume`、`maxBufferDuration`），播放侧通过 `setAudioFrameObserver` + `enableAudioFrameObserver` 取 PCM 自渲染；视频分原始帧（`pushExternalVideoCapturedFrame`，SDK 编码）与编码帧（`pushExternalVideoEncodedFrame`，目前支持 JPEG）两种模式，**同一时间不可混用**。
- 集成：Android 推荐 Maven Central（`com.alibaba.aoq:aoq-client-sdk`，Opus 编解码需额外引入 `aoq-plugin-opus`，Android 5.0/API 21+，`armeabi-v7a`/`arm64-v8a`）；iOS 推荐 CocoaPods（iOS 13.0+，仅 arm64 真机，不支持模拟器）；Web 通过 `npm install aoq-web-sdk`，依赖 WebTransport（HTTP/3 / QUIC）与 HTTPS 安全上下文，可用 `AoqClientEngine.isAoqSupported()` 检测。版本与下载见 [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)。

> **注意**：Linux 平台能力与其他端不一致。[AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) 明确 `startAudioCapture` / `startAudioPlayer` 为空实现、无视频渲染、视频仅支持外部采集；而 [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) 仍按通用语义描述这些接口。Linux 上请自行管理音频设备与视频源，走外部采集/外部播放路径。

> **注意**：视频**采集**默认值为 1280×720、fps 15，而**编码**默认值为 720×1280、fps 5（见 [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)），两者不一致，接入时应显式设置分辨率与帧率，避免画面拉伸或帧率不符预期。

### C# 语音 SDK

- 环境：.NET 8 或 .NET 10；NuGet 包 `Bailian.DashScope`，程序集 `DashScope.dll`，根命名空间 `DashScope`，无原生依赖。可通过解压包的 `packages/` 作本地 NuGet 源安装，或直接引用对应 TFM 的 DLL。
- 公共参数：`ApiKey`（未设置时读 `DASHSCOPE_API_KEY`）、`WorkspaceId`（经 `X-DashScope-WorkSpace` 头发送）、`Url`。
- 按模型系列选择客户端，如 `FunAsrSpeechTranscriber`：`StartAsync` → `SendAudioAsync` → `StopAsync`（等待 `task-finished`，重复调用复用结果），或直接用 `TranscribePcmStreamAsync(stream, frameMilliseconds = 20)`；事件包括 `SentenceBegin` / `PartialResult` / `SentenceEnd` / `Completed` / `Failed`；用量从 `RawPayload.usage` 读取。接口清单见 [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)。

> **注意**：版本存在能力差异——通用语音示例基于 **1.1.1**，而 `QwenLiveConversation`（`qwen-audio-3.1-live`）自 **1.2.0** 起提供，需单独下载 1.2.0 包。另外长期 API Key 只能保存在服务端，不得写入对外分发的桌面/移动/浏览器应用，参见 [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)。

### NUI 移动端语音 SDK

覆盖 Qwen-Audio-TTS/CosyVoice、Sambert、Qwen-Audio-ASR/Fun-ASR、Gummy、Qwen-Livetranslate-Realtime、Qwen-Audio-Realtime 等云端能力。选型需同时看**版本号**（如 2.7.6）与**版本应用号**（端侧能力组合）：

| 版本应用号 | 端侧合成 | 端侧唤醒 | 端侧 AEC / VAD |
| --- | --- | --- | --- |
| `037` | 否 | 否 | 否 |
| `038` | 是 | 否 | 否 |
| `039` | 是 | 是 | 否 |
| `047` | 否 | 否 | 是 |
| `049` | 是 | 是 | 是 |

Android 包名 `com.alibaba.idst.nui`，支持 Android 5.0（API 21）+，架构 `armeabi-v7a` / `arm64-v8a` / `x86_64`；若工程已集成同名 SDK，可用「改名整合包」规避包冲突。

> **注意**：**V2.7.3 及以前版本不支持百炼新版工作空间域名**，使用会初始化或连接失败，必须改用旧版通用地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`（新加坡 `wss://dashscope-intl.aliyuncs.com/api-ws/v1/inference`）；V2.7.4 及以上才支持新域名。详见 [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)。

## 通用限制与注意事项

- **地域隔离**：北京、新加坡、弗吉尼亚、中国香港的 API Key 与 Endpoint 互不通用；跨地域调用需更换域名与 Key。
- **限流汇总**：异步任务查询 20 QPS（账号级）、文件上传凭证 100 QPS（主账号+模型级，不可扩容）、任务完成通知不限流。
- **数据保留**：异步任务结果约 24 小时、临时文件 48 小时、临时 API Key 最长 1800 秒，均需及时消费或落库。
- **权限边界**：临时 Key 继承签发者权限；子业务空间 Key 只能调用本空间已授权模型；异步任务与临时文件均按主账号隔离。
- **生产建议**：不可信端使用临时 Key；文件走 OSS；高并发异步任务走 EventBridge 通知而非轮询；Java 服务显式配置连接池参数。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)


