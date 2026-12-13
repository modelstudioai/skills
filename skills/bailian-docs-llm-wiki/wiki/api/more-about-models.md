# more about models

本页汇总百炼模型 API 的辅助能力：临时 API Key、异步任务管理与完成通知、子业务空间调用、临时文件上传、SDK 连接复用，以及 AOQ 实时多模态 SDK、C# 语音 SDK、移动端 NUI 语音 SDK 的选型要点。这些能力不属于某个具体模型的推理接口，但决定了鉴权方式、任务生命周期管理和客户端集成方案。内容面向开发者，重点给出参数、调用方式和限制。

## 能力总览

| 能力 | 用途 | 参考文档 |
| --- | --- | --- |
| 临时 API Key | 不可信环境（浏览器/App）短期鉴权 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| 异步任务管理 | 查询/批量查询/取消图像、视频等长耗时任务 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| 任务完成通知 | 通过 EventBridge 推送 HTTP 回调或 RocketMQ | [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) |
| 子业务空间调用 | 模型权限管控与费用分账 | [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) |
| 临时文件 URL | 本地文件上传换取 `oss://` URL 供多模态调用 | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| 连接复用 | 高并发下降低超时与资源消耗 | [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) |
| AOQ SDK | 实时音视频多模态客户端接入 | [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) |
| C# 语音 SDK | .NET 语音识别/合成/实时对话 | [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) |
| 移动端 NUI SDK | Android/iOS 语音能力整合包 | [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) |

## 鉴权：临时 API Key

在浏览器、移动 App 等不可信环境中，应由后端用永久 API Key 生成临时 Key 下发，避免永久 Key 泄露。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

关键参数与响应：

- `expire_in_seconds`：TTL，取值范围 `[1, 1800]` 秒，默认 60 秒。
- 响应 `token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。
- 失败返回 `code` / `message` / `request_id`，如 `InvalidApiKey`。

注意事项：

- 临时 Key **继承生成它的关键 Key 的全部权限**，包括模型、知识库的访问限制，不要把它当作降权手段。
- 无法手动删除，只能等待到期自动失效。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）的 API Key 不通用。

> **注意**：文档正文说明默认有效期为 60 秒，而请求示例使用 `expire_in_seconds=1800`。集成时请显式传参，不要依赖默认值。

## 异步任务：查询、取消与完成通知

图像生成、视频生成等长耗时模型采用「创建任务 → 拿 `task_id` → 查询结果」的异步机制。

### 查询接口

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

- 限流 **20 QPS**（按阿里云主账号，含子账号）。
- 可查询同一主账号下任意 API Key 提交的任务，不能跨主账号查询。
- 任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`（另有部分失败场景）。多子任务任务中只要有一个子任务成功，整体标记为成功，失败子任务的错误在 `output` 中体现。
- 任务完成后通常保留 **24 小时**（以具体模型 API 文档为准），超时自动清理。
- 另提供批量查询与取消接口，取消仅对**排队中尚未处理**的任务有效。

轮询间隔建议按任务类型区分：文本向量等快任务可短间隔，图像/视频生成建议长间隔，避免触发 20 QPS 限流。

### 完成通知（推荐高并发场景）

百炼异步任务已接入 EventBridge，任务无论成功或失败都会上报「任务完成事件」，可路由到：

- **HTTP 回调 URL**：需支持公网或 VPC 访问、接受 POST，通用场景首选。
- **RocketMQ**：对消息可靠性要求高的场景。

收到通知后解析出 `task_id`，只查询一次结果即可。相比轮询：不限流、实时性高、不占用业务系统资源，但接入更复杂且 EventBridge 单独计费。文生图、文生视频等 SDK 已内置轮询，低并发场景可直接使用。

## 子业务空间的模型调用

适用场景：限制 RAM 用户可调用的模型范围；按业务/场景独立出账做费用分账。

要点：

1. 在子业务空间创建 API Key 并配置到 `DASHSCOPE_API_KEY`，**必须使用该空间的 Key**。
2. 调用标准模型（如 `qwen-plus`）前需为该空间设置模型调用权限；调用百炼调优后部署的模型**无需授权**，但只能由所在空间的 Key 调用。
3. Endpoint：
   - 北京：`https://dashscope.aliyuncs.com/compatible-mode/v1`
   - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`

> **注意**：调优后的模型仅支持 DashScope 方式调用，**不支持 OpenAI 兼容方式**；若代码统一走 `compatible-mode`，切换到微调模型时会失败。

## 上传本地文件获取临时 URL

多模态、图像、视频、音频模型通常需要文件 URL。百炼提供免费临时存储，上传后得到 `oss://` 前缀 URL。

流程分两步，缺一不可：先调用上传凭证接口（`https://dashscope.aliyuncs.com/api/v1/uploads`，新加坡替换为 `dashscope-intl.aliyuncs.com`）上传文件，再按文档规定的方式在模型调用中传入该 URL；跳过第二步的规范用法会报错。

限制：

| 项 | 限制 |
| --- | --- |
| 有效期 | 48 小时，到期自动清理 |
| 单文件大小 | ≤ 1 GB（模型自身另有更严格的输入限制） |
| 绑定关系 | 上传时指定的模型必须与调用模型一致；上传与调用的 Key 必须属于同一主账号 |
| 可操作性 | 不可查询、修改、下载，只能作为 URL 参数使用 |
| 限流 | 凭证接口 100 QPS（主账号 + 模型维度），不支持扩容 |
| 地域 | 仅华北2（北京）与新加坡 |

> **注意**：该功能明确**不建议用于生产环境、高并发及压测场景**。生产请使用阿里云 OSS 等稳定存储。

## DashScope SDK 连接复用

- **Java SDK**：内置连接池，默认启用，建议版本 ≥ 2.12.0。
- **Python SDK**：通过传入自定义 HTTP 客户端实现复用，支持同步与异步。

Java 连接池参数：

| 参数 | 默认值 | 单位 | 说明 |
| --- | --- | --- | --- |
| `connectTimeout` | 120 | 秒 | 建连超时，低延迟场景应调小 |
| `readTimeout` | 300 | 秒 | 读超时 |
| `writeTimeout` | 60 | 秒 | 写超时 |
| `connectionIdleTimeout` | 300 | 秒 | 空闲连接超时，高并发可适当延长 |
| `connectionPoolSize` | 32 | 个 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 个 | 全局最大并发请求数，需 ≤ 最大连接数 |
| `maximumAsyncRequestsPerHost` | 32 | 个 | 单主机最大并发，需 ≤ 全局并发数 |

调优原则：连接数过低会阻塞/超时或频繁建连，过高会加重服务端负载；三个并发/连接参数需保持大小关系一致。

## AOQ SDK（实时多模态）

AOQ SDK 面向实时多模态交互，配合 Realtime API 使用，支持模型：Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime。

设计特点：

- **声明式 API**：只设置目标状态，SDK 自行判断时机完成切换，通过回调反馈进度，无需重复调用。
- **自动异常恢复**：仅在无法自愈时回调通知，不可恢复错误分为物理限制（网络中断、设备故障、CPU/内存不足）与外部因素（Token 无效）。
- **单例引擎**：`createEngine` / `destroy` / `getVersion` / `connect` / `disconnect`，各平台命名风格不同（Linux Python 为 `create_engine` 等 snake_case）。

平台覆盖：Windows（C++）、macOS（Objective-C）、Electron（TypeScript，macOS x64/arm64 与 Windows x64，Node.js ≥ 16）、Linux C++、Linux Python、Android（Java）、iOS、HarmonyOS（ArkTS）、Web。

### 连接状态机

| 状态 | 枚举值 | 说明 |
| --- | --- | --- |
| Disconnected | 0 | 初始/主动断开/异常后的终态 |
| Connecting | 1 | `connect` 后建连中 |
| Connected | 2 | 可收发音视频与数据消息 |
| Failed | 3 | 鉴权失败/超时/服务端拒绝，瞬态 |

`connect(config)` 传入 AppServer allocate 返回的鉴权凭证，返回 `0` 表示调用成功（异步建连），`< 0` 失败。`Failed` 触发 `onConnectionStatusChange` 后 SDK 自动迁移到 `Disconnected`，业务层无需再调 `disconnect`。详见 [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)。

### 媒体流发送时机

`enableSendMediaStream(trackType, enable)` 控制是否向 AI 服务发送音频/视频。部分模型要求先收到 `session.updated` 才能接收媒体数据，推荐统一采用「connect 前禁用 → 收到 `session.updated` 后开启」模式：

```swift
engine.enableSendMediaStream(.audio, enable: false)
engine.enableSendMediaStream(.video, enable: false)
engine.connect(config)
// onDataMsg 中解析 type == "session.updated" 后再 enable: true
```

必须在 `createEngine` 之后调用；不调用该接口时，connect 成功后 SDK 会立即发送媒体流。音视频可独立控制。

### 音视频自定义

- **自定义采集**：`startAudioCapture` 设 `isExternal=true` 关闭内部麦克风，连接成功后 `addAudioExternalStream(streamId, config)` 并推送 PCM。外部流会与内部采集混音后推流；`enable3A` 控制回声消除/降噪/增益，`publishVolume`/`playoutVolume` 取值 0–100，`maxBufferDuration` 单位毫秒。
- **自定义播放**：`startAudioPlayer` 设 `isExternal=true`，通过 `setAudioFrameObserver` + `enableAudioFrameObserver`（`AoqAudioSourcePlayback`）拿解码后 PCM 自行渲染。
- **自定义视频输入**：两种模式**不可混用**——原始帧模式（BGRA/I420/NV12/NV21）走 `pushExternalVideoCapturedFrame`，由 SDK 编码；编码帧模式（目前仅 JPEG）走 `pushExternalVideoEncodedFrame`，跳过内部编码器。
- 采集默认参数：音频单声道、`isVoipMode=false`（移动端硬件 AEC）；视频 1280×720、15 fps、前置摄像头。

> **注意**：AOQ SDK 各平台均提供通用视频接口，但 **Qwen-Audio-Realtime 不支持视频输入或输出**，实际可用媒体能力以对应模型的 AOQ 接入文档为准。

> **注意**：Linux C++ 参考中 `startAudioCapture` / `startAudioPlayer` 标注为「空实现/无效果」，视频仅支持外部采集且无渲染实现；而 Linux Python 参考将同名接口描述为正常打开麦克风/播放。Linux 端集成前请以实际 SDK 行为验证，优先按外部采集/外部播放方案设计。

> **注意**：视频采集默认 1280×720、15 fps，而视频编码参数表默认 `width=720`、`height=1280`、`fps=5`。两处默认值不一致，自定义视频输入时请显式设置编码宽高与帧率，避免画面旋转或比例异常。

### 集成与版本

- Android：Android 5.0（API 21）+，`armeabi-v7a` / `arm64-v8a`；推荐 Maven Central，`com.alibaba.aoq:aoq-client-sdk` 与 `aoq-plugin-opus` 版本需一致（示例 1.4.2），仅使用 Opus 编解码时需要插件。
- iOS：仅 arm64 真机 framework，**不支持模拟器**；CocoaPods 集成，屏幕共享才需引入 `AoqScreenShare`。
- Web：`aoq-web-sdk`，基于 WebTransport（HTTP/3 / QUIC）+ Worker，需 HTTPS 安全上下文与支持 WebTransport 的浏览器，可用 `AoqClientEngine.isAoqSupported()` 检测。
- Electron：npm 包 `aoq-electron-sdk`。

## C# 语音 SDK

NuGet 包 `Bailian.DashScope`，程序集 `DashScope.dll`，根命名空间 `DashScope`，无原生依赖。需 .NET 8 或 .NET 10 SDK，API Key 从 `DASHSCOPE_API_KEY` 读取。

```bash
dotnet add package Bailian.DashScope --version 1.1.1 \
  --source "/path/to/Bailian.DashScope-1.1.1/packages"
```

也可直接引用 `sdk/net8.0/DashScope.dll` 或 `sdk/net10.0/DashScope.dll`，同目录放置 `DashScope.xml` 可获得 IDE 注释；包内提供 `SHA256SUMS.txt` 校验。

公共连接参数：`ApiKey`、`WorkspaceId`（通过 `X-DashScope-WorkSpace` 头发送）、`Url`（完整接口地址）。

以 `FunAsrSpeechTranscriber` 为例的典型生命周期：`StartAsync`（等待 `task-started`）→ `SendAudioAsync` 逐帧发送 → `StopAsync`（发 `finish-task`，等待最终结果与 `task-finished`，重复调用复用结果）→ `DisposeAsync`；`CancelAsync` 立即关闭连接且可重复调用。便捷方法 `TranscribePcmStreamAsync(stream, frameMilliseconds = 20)` 直接返回定稿句子。事件包括 `TranscriberStarted`、`SentenceBegin`、`PartialResult`、`SentenceEnd`、`Completed`、`Failed`。用量字段从 `RawPayload.usage` 读取，完成事件不一定包含兼容的时长字段。`SendContextAsync` 仅适用于 Qwen-Audio-ASR-Message 系列。

> **注意**：基础安装示例为 1.1.1，但 `QwenLiveConversation`（`qwen-audio-3.1-live`，Qwen-Audio-Live）**要求 1.2.0 及以上**，需单独下载 1.2.0 包。长期 API Key 只能保存在服务端，不得写入对外分发的桌面/移动/浏览器应用。

## 移动端 NUI 语音 SDK 选型

版本号（如 `2.7.6`）表示发布版本，**版本应用号**（`037`/`038`/`039`/`047`/`049`）表示整合包的端侧能力组合：

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除与人声检测 |
| --- | --- | --- | --- |
| `037` | 不支持 | 不支持 | 不支持 |
| `038` | 支持 | 不支持 | 不支持 |
| `039` | 支持 | 支持 | 不支持 |
| `047` | 不支持 | 不支持 | 支持 |
| `049` | 支持 | 支持 | 支持 |

标准整合包统一支持的云端能力：Qwen-Audio-TTS/CosyVoice、Sambert、Qwen-Audio-ASR/Fun-ASR（含录音文件识别）、Gummy 识别/翻译、Qwen-Livetranslate-Realtime、Qwen-Audio-Realtime。

Android 包名 `com.alibaba.idst.nui`，支持 Android 5.0（API 21）+，架构 `armeabi-v7a`、`arm64-v8a`、`x86_64`。工程中已存在同名 SDK 时，可使用**改名整合包**规避包冲突。

> **注意**：V2.7.3 及以前版本**不支持百炼新版工作空间域名**，使用会导致初始化或连接失败，必须改用旧版通用地址：北京 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`、新加坡 `wss://dashscope-intl.aliyuncs.com/api-ws/v1/inference`。V2.7.4 及以上才支持新版工作空间域名。

## 通用限制与建议

- **地域隔离**：各地域 API Key 不通用；临时文件上传仅支持北京与新加坡；Endpoint 与 `WorkspaceId` 需与实际业务空间匹配。
- **权限边界**：临时 Key 继承父 Key 权限；异步任务查询限本主账号；子业务空间标准模型需显式授权。
- **生命周期**：临时 Key 最长 1800 秒且不可撤销；临时文件 48 小时；异步任务结果通常保留 24 小时。所有依赖这些资源的流程都应在有效期内完成，并做失效重建。
- **限流**：任务查询 20 QPS、文件上传凭证 100 QPS（不可扩容）。高并发场景改用 EventBridge 完成通知 + 单次查询，文件存储改用 OSS。
- **生产就绪**：临时文件 URL 与临时存储明确不适用于生产；客户端应用一律通过后端下发临时凭证，不下发永久 API Key。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)


