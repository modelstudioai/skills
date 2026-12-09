# more about models

本页汇总百炼模型 API 的辅助能力：临时 API Key、异步任务管理与回调通知、子业务空间调用、临时文件 URL、DashScope SDK 连接复用，以及 AOQ / C# / NUI 三类客户端 SDK。这些能力不属于某个具体模型的推理接口，但在鉴权、长耗时任务、多租户隔离和端侧接入场景中经常需要配合使用。

## 功能总览

| 能力 | 用途 | 参考文档 |
| --- | --- | --- |
| 临时 API Key | 在浏览器/App 等不可信环境中替代永久 Key | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| 异步任务管理 | 查询/批量查询/取消图像、视频等长耗时任务 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| 任务完成通知 | 通过 EventBridge 推送 HTTP 回调或 RocketMQ，替代轮询 | [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) |
| 子业务空间调用 | 按空间限制可用模型、分账 | [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) |
| 临时文件 URL | 上传本地图片/音视频，获取 `oss://` 前缀 URL | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| 连接复用 | Java/Python SDK 连接池与超时调优 | [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) |
| AOQ SDK | 实时多模态（Realtime API）端侧接入 | [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) |
| C# 语音 SDK | .NET 语音识别/合成/实时对话 | [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) |
| NUI 移动端 SDK | Android/iOS 语音能力整合包 | [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) |

## 鉴权与业务空间

### 临时 API Key

由后端服务持永久 Key 调用 tokens 接口签发，前端只拿短期凭证：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `expire_in_seconds`：TTL，取值 `[1, 1800]` 秒，默认 **60 秒**。
- 响应：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。
- 临时 Key **继承签发它的全部权限**（含模型/知识库访问限制），因此签发前应使用权限最小化的永久 Key。
- 无法手动删除，只能等待到期自动失效。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）的 API Key 互不通用。

### 子业务空间调用

适用于两类需求：限制 RAM 用户可调用的模型范围；按业务/场景独立出账。

要点：

1. 必须使用**该子业务空间自己的 API Key**，默认空间的 Key 不能代替。
2. 调用标准模型（如 `qwen-plus`）前需为该空间设置模型调用权限；调用在本平台调优并部署的模型**无需授权**，但只能由其所在空间的 Key 调用。
3. Endpoint：
   - 北京 OpenAI 兼容：`https://dashscope.aliyuncs.com/compatible-mode/v1`
   - 新加坡 OpenAI 兼容：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`

> **注意**：调优后部署的模型仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式；不要按标准模型的写法直接套用。

## 异步任务

图像生成、视频生成等模型采用「创建任务 → 拿 task_id → 查结果」两段式调用。

### 查询与管理

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

- 限流：**20 QPS**（主账号及其子账号合计）。
- 可查询同一主账号下任意 API Key 提交的任务，跨主账号不可见。
- 任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`（另有取消相关状态）。多子任务场景下只要有一个子任务成功，整体标记为成功，失败子任务的 `code`/`message` 在 `output` 中单独返回。
- 任务完成后数据通常保留 **24 小时**，之后自动清理。

> **注意**：24 小时保留期是通用说明，实际以各任务自身的 API 文档为准；不要把任务查询接口当作长期结果存储。

轮询间隔应按任务类型区分：文本向量类可短，图像/视频类应放长，避免触发 20 QPS 限流。部分模型（文生图、文生视频）的 SDK 已内置轮询逻辑，可直接使用。

### 用回调替代轮询

任务完成事件会上报到事件总线 EventBridge，再路由到你配置的事件目标：

| 维度 | 主动轮询 | 回调通知 |
| --- | --- | --- |
| 限流 | 受 20 QPS 限制 | 不限流 |
| 接入成本 | 低 | 需配置 EventBridge + 解析事件 |
| 资源消耗 | 占用业务系统资源 | 由事件总线推送 |
| 实时性 | 取决于轮询频率 | 任务完成即推送 |

两种常见目标：HTTP 回调 URL（需公网或 VPC 可达、支持 POST）、云消息队列 RocketMQ（可靠性要求高的场景）。收到通知后解析出 task_id，只需查询一次结果接口。EventBridge 单独计费。

## 临时文件 URL

多模态、图像、视频、音频模型通常需要文件 URL，平台提供免费临时存储：

1. 调用 uploads 接口获取上传凭证并上传，得到 `oss://` 前缀的临时 URL；
2. 按文档规定的方式把该 URL 传入模型调用（此步不可跳过，否则报错）。

关键约束：

- 上传时必须指定 `model_name`，且**与后续调用的模型一致**，不同模型不能共享文件。
- 单文件 ≤ **1 GB**；模型自身还有更小的输入限制。
- 上传与调用的 API Key 必须属于**同一阿里云主账号**。
- 有效期 **48 小时**，到期自动清理；文件不可查询、修改或下载。
- 上传凭证接口限流 **100 QPS**（主账号 + 模型维度），不支持扩容。
- 支持地域：华北2（北京）、新加坡。新加坡需把 `dashscope.aliyuncs.com` 换成 `dashscope-intl.aliyuncs.com`，并使用该地域的 Key。

> **注意**：临时 URL 与上传接口明确不建议用于生产环境、高并发及压测场景，生产请使用 OSS 等稳定存储。

## DashScope SDK 连接复用

Java SDK 内置连接池（默认启用），Python SDK 通过传入自定义 HTTP 客户端（同步/异步）实现复用。Java 侧建议 SDK ≥ 2.12.0。

| 参数 | 含义 | 默认值 |
| --- | --- | --- |
| `connectTimeout` | 建连超时 | 120 秒 |
| `readTimeout` | 读超时 | 300 秒 |
| `writeTimeout` | 写超时 | 60 秒 |
| `connectionIdleTimeout` | 空闲连接超时 | 300 秒 |
| `connectionPoolSize` | 最大连接数 | 32 |
| `maximumAsyncRequests` | 全局最大并发请求数 | 32 |
| `maximumAsyncRequestsPerHost` | 单主机最大并发请求数 | 32 |

约束关系：`maximumAsyncRequestsPerHost ≤ maximumAsyncRequests ≤ connectionPoolSize`，否则可能出现请求阻塞。低延迟场景缩短建连超时；高并发场景适当延长空闲超时并按需放大连接数，但过大可能加重服务端负载。

## AOQ SDK（实时多模态）

面向 Realtime API 的端侧 SDK，覆盖 Windows(C++)、macOS(Objective-C)、Electron(TypeScript)、Linux C++/Python、Android(Java)、iOS、HarmonyOS(ArkTS)、Web。支持的实时模型包括 Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime。

设计特点：声明式 API——设置目标状态，SDK 自行判断时机完成切换并通过回调反馈；异常时自动尝试恢复，仅在物理限制（网络中断、设备故障、资源不足）或外部因素（Token 无效）等无法自愈的情况下才回调给开发者。

### 核心接口分组

引擎生命周期（`createEngine` / `destroy` / `getVersion` / `connect` / `disconnect`）、音频采集与播放、音视频编解码配置、屏幕采集（桌面端）、媒体流发送控制、音频文件播放、外部音频流、帧数据回调、实时消息。各平台命名风格不同（Linux Python 为 snake_case），语义一致。

### 连接状态机

| 状态 | 枚举值 | 说明 |
| --- | --- | --- |
| Disconnected | 0 | 初始态 / 主动或异常断开后的终态 |
| Connecting | 1 | `connect` 后建连中 |
| Connected | 2 | 可收发音视频与数据消息 |
| Failed | 3 | 鉴权失败/超时/服务端拒绝等 |

`Failed` 是瞬态，SDK 触发回调后自动迁移到 `Disconnected`，业务层无需再调 `disconnect`。`connect` 需传入 AppServer allocate 接口返回的鉴权凭证，返回 `0` 表示调用成功（异步建连）。

### 媒体流发送时机

`enableSendMediaStream(trackType, enable)` 控制是否向 AI 服务发送音频/视频。部分模型要求收到 `session.updated` 后才能接收媒体数据，推荐统一采用「connect 前禁用 → 收到 `session.updated` 后开启」模式。必须在 `createEngine` 之后调用；不调用时 connect 成功即开始发送；音视频可独立控制。详见 [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)。

### 自定义采集与播放

- **音频采集**：`isExternal=true` 关闭内部麦克风，通过 `addAudioExternalStream` + `pushAudioExternalStreamData` 注入 PCM；外部流会与内部采集混音后推流。可配 `sampleRate`、`channels`、`publishVolume`/`playoutVolume`(0–100)、`maxBufferDuration`、`enable3A`。
- **音频播放**：`startAudioPlayer(isExternal=true)` 关闭内部渲染，用 `setAudioFrameObserver` + `enableAudioFrameObserver`（源 `AoqAudioSourcePlayback`）拿解码后 PCM 自行渲染。
- **视频输入**：两种互斥模式——原始帧（BGRA/I420/NV12/NV21，走 `pushExternalVideoCapturedFrame`，SDK 负责编码）与编码帧（目前支持 JPEG，走 `pushExternalVideoEncodedFrame`，跳过内部编码器）。同一时间只能用一种。
- 采集默认 1280×720@15fps、前置摄像头；编码默认 H264、起始码率 500 kbps、最小 128 kbps、关键帧间隔 2 秒。

> **注意**：视频编码参数的默认宽高在不同文档中不一致——[视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) 的采集默认为 1280×720，而 [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) 的编码参数表列出 width=720、height=1280、fps=5。建议显式设置宽高与帧率，不要依赖默认值。

### 平台差异与集成

- **Linux**：音频采集/播放为空实现，视频仅支持外部采集，无本地/远端渲染实现；Python 版所有回调在 native 线程触发，需自行保证线程安全。
- **Android**：≥ 5.0（API 21），`armeabi-v7a` / `arm64-v8a`；推荐 Maven Central：`com.alibaba.aoq:aoq-client-sdk:1.4.2`，使用 Opus 时额外引入 `aoq-plugin-opus:1.4.2`（手动集成需保证 SDK 与插件 ABI 一致）。
- **iOS**：≥ 13.0，仅 arm64 真机 framework，**不支持模拟器**；CocoaPods `AoqClientSdk`；屏幕共享需额外引入 `AoqScreenShare`。
- **Electron**：npm `aoq-electron-sdk`，macOS x64/arm64 与 Windows x64，Node.js ≥ 16。
- **Web**：npm `aoq-web-sdk`，基于 WebTransport（HTTP/3 / QUIC）+ Worker，需 HTTPS 安全上下文和支持 WebTransport 的浏览器，可用 `AoqClientEngine.isAoqSupported()` 做能力检测。

> **注意**：AOQ SDK 提供的是通用视频接口，**Qwen-Audio-Realtime 不支持视频输入或输出**。实际可用的媒体能力以各模型的 AOQ 接入文档为准，不要按 SDK 接口清单推断模型能力。

## C# 语音 SDK

NuGet 包 `Bailian.DashScope`，程序集 `DashScope.dll`，根命名空间 `DashScope`，无原生库依赖。需 .NET 8 或 .NET 10 SDK，API Key 从 `DASHSCOPE_API_KEY` 读取。

```bash
dotnet add package Bailian.DashScope --version 1.1.1 --source "/path/to/Bailian.DashScope-1.1.1/packages"
```

也可按目标框架直接引用 `sdk/net8.0/DashScope.dll` 或 `sdk/net10.0/DashScope.dll`；解压包内可用 `shasum -a 256 -c SHA256SUMS.txt` 校验完整性。

公共参数：`ApiKey`、`WorkspaceId`（通过 `X-DashScope-WorkSpace` 头发送）、`Url`。

以 `FunAsrSpeechTranscriber` 为例的典型流程：`StartAsync`（等待 `task-started`）→ `SendAudioAsync` 逐帧发送 → `StopAsync`（发 `finish-task`，等最终结果，重复调用复用结果）；`CancelAsync` 立即关连接；`TranscribePcmStreamAsync` 可直接消费 PCM 流（默认 20 ms 分帧）。事件包括 `TranscriberStarted`、`SentenceBegin`、`PartialResult`、`SentenceEnd`、`Completed`、`Failed`。用量字段从 `RawPayload.usage` 读取。

> **注意**：版本能力有差异——`QwenLiveConversation`（`qwen-audio-3.1-live`）自 **1.2.0** 起提供，Qwen-Audio-Live 也要求 1.2.0；`SendContextAsync` 仅适用于 Qwen-Audio-ASR-Message 系列。使用 1.1.1 时不要按最新接口文档编写代码。

长期 API Key 只能保存在服务端，不得写入对外分发的桌面端、移动端或浏览器应用。

## 移动端 NUI 语音 SDK

包名 `com.alibaba.idst.nui`，Android ≥ 5.0（API 21），架构 `armeabi-v7a` / `arm64-v8a` / `x86_64`。版本号（如 `2.7.6`）表示发布版本，**版本应用号**（`037`/`038`/`039`/`047`/`049`）表示整合包的能力组合：

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除与人声检测 |
| --- | --- | --- | --- |
| `037` | ✗ | ✗ | ✗ |
| `038` | ✓ | ✗ | ✗ |
| `039` | ✓ | ✓ | ✗ |
| `047` | ✗ | ✗ | ✓ |
| `049` | ✓ | ✓ | ✓ |

最新标准整合包均支持云端能力：Qwen-Audio-TTS/CosyVoice、Sambert、Qwen-Audio-ASR/Fun-ASR（含录音文件识别）、Gummy 识别/翻译、Qwen-Livetranslate-Realtime、Qwen-Audio-Realtime。工程中已存在同名 SDK 时可选用改名整合包避免包冲突。

> **注意**：V2.7.3 及更早版本**不支持新版工作空间域名**，使用会导致初始化或连接失败，必须改用旧版通用地址：北京 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`，新加坡 `wss://dashscope-intl.aliyuncs.com/api-w

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-media-stream-control)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-audio-features)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-playback)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-audio-capture)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-video-features)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-custom-video-input)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-speech-sdk)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md) · [官网](https://help.aliyun.com/zh/model-studio/csharp-sdk-methods-and-events)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) · [官网](https://help.aliyun.com/zh/model-studio/sdk-selection-and-download)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)


