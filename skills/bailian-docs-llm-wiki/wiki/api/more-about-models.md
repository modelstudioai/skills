# more about models

本页汇总百炼模型 API 的周边能力：临时凭证、子业务空间调用、异步任务管理与回调、临时文件 URL、SDK 连接复用，以及实时多模态（AOQ）与语音类 SDK。这些能力不改变模型本身的推理接口，但决定了鉴权方式、任务生命周期管理、文件输入方式和客户端集成方案。内容按"凭证 → 任务 → 文件 → 性能 → SDK"组织，便于按需查阅。

## 能力总览

| 能力 | 用途 | 参考文档 |
| --- | --- | --- |
| 临时 API Key | 不可信环境（浏览器/App）调用模型 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| 异步任务管理 | 查询/批量查询/取消长耗时任务 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| 任务完成通知 | 通过 EventBridge 推送 HTTP 回调或 RocketMQ | [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) |
| 子业务空间调用 | 模型权限管控与费用分账 | [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) |
| 临时文件 URL | 上传本地文件供多模态模型使用 | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| 连接复用 | 高并发下降低超时与资源消耗 | [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) |
| AOQ SDK | 实时音视频多模态客户端接入 | [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) |
| C# 语音 SDK | .NET 语音识别/合成/实时对话 | [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md) |
| 移动端 NUI SDK | Android/iOS 语音能力与端侧能力 | [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) |

## 凭证与访问控制

### 临时 API Key

用于浏览器、移动 App 等不可信环境：由可信后端持永久 API Key 换取短期 token 下发给客户端。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

关键参数与约束：

- `expire_in_seconds`：TTL，取值 `[1, 1800]` 秒，**默认仅 60 秒**。
- 响应：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。
- 临时 Key **继承生成它的永久 Key 的全部权限**，包括模型/知识库访问限制，因此后端应使用最小权限的 Key 生成。
- **无法手动删除**，只能等待到期自动失效。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）API Key 不通用。

### 子业务空间的模型调用

适用于两类场景：限制 RAM 用户可调用的模型范围；按业务/场景独立出账。

要点：

1. 必须使用**该子业务空间自己的 API Key**（默认空间 Key 权限过大）。
2. 调用标准模型（如 `qwen-plus`）前，需为该空间设置模型调用权限。
3. 在百炼调优并部署的模型**无需模型调用授权**，但只能由其所在空间的 Key 调用，且**仅支持 DashScope 方式，不支持 OpenAI 兼容方式**。

> **注意**：Endpoint 形式在不同文档中不一致。[子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) 中北京地域 OpenAI 兼容 `base_url` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而新加坡地域为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`；临时 API Key 与异步任务接口则统一使用 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。集成时请以目标接口所属文档为准，不要跨接口套用域名。

## 异步任务

图像生成、视频生成等长耗时模型采用"创建任务拿 `task_id` → 用 `task_id` 查结果"的两段式调用。

### 查询与管理

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

- 限流 **20 QPS**（主账号及其子账号合计）。
- 可查询当前 API Key 所属**主账号下的全部任务**（含该主账号其他 Key 提交的任务），不能跨主账号查询。
- 任务完成后结果通常保留 **24 小时**（以具体任务 API 文档为准），超时自动清理。
- 任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`（含部分失败场景）。
- 多子任务场景：**只要有一个子任务成功，整体标记为成功**，失败子任务的 `code`/`message` 在 `output` 中单独返回——业务侧需自行遍历子任务结果，不能只看总状态。
- 支持批量查询与取消**排队中尚未处理**的任务。
- 查询次数不影响任务执行；快任务（文本向量）可短间隔轮询，慢任务（图像/视频）应放长间隔以避免触发限流。

### 用回调替代轮询

百炼异步任务已接入事件总线 EventBridge，任务完成（无论成功或失败）会上报"任务完成事件"，可路由到 HTTP 回调 URL 或 RocketMQ。收到通知后只需查询一次结果接口。

| 维度 | 主动轮询 | 回调通知 |
| --- | --- | --- |
| 限流 | 受 20 QPS 限制 | 不限流 |
| 接入成本 | 低（部分模型 SDK 已内置轮询） | 需配置事件目标并解析事件 |
| 实时性 | 取决于轮询频率 | 任务完成即推送 |
| 适用 | 低并发、小规模 | 高并发、大规模、低延迟 |

HTTP 回调需支持公网或 VPC 访问的 POST 接口；对消息可靠性要求高的场景选 RocketMQ。EventBridge 单独计费。

## 上传本地文件获取临时 URL

多模态/图像/视频/音频模型需要文件 URL 时，可使用百炼提供的免费临时存储，流程为：获取上传凭证 → 上传文件 → 得到 `oss://` 前缀 URL → **按文档步骤二的方式**在模型调用中传入（该步骤不可跳过，否则报错）。

硬性限制：

- 上传时必须指定 `model_name`，且**与后续调用的模型一致**，不同模型不能共享文件。
- 单文件 **≤ 1 GB**；模型自身对输入大小另有更严格限制。
- 上传与调用的 API Key 必须属于**同一阿里云主账号**。
- 有效期 **48 小时**，到期自动清理。
- 文件上传后**不可查询、修改、下载**，只能作为 URL 参数使用。
- 上传凭证接口限流 **100 QPS**（主账号 + 模型维度），**不支持扩容**。
- 仅支持华北2（北京）与新加坡；新加坡需将 `dashscope.aliyuncs.com` 换为 `dashscope-intl.aliyuncs.com` 并使用对应地域 Key。

> **注意**：该功能官方明确标注**请勿用于生产环境、高并发及压测场景**（48 小时过期 + 100 QPS 不可扩容）。生产环境请使用阿里云 OSS 等稳定存储。详见 [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)。

## 连接复用与性能调优

DashScope Java SDK 内置连接池且默认启用；Python SDK 通过传入自定义 HTTP 客户端（同步/异步）实现复用。Java 侧建议 SDK 版本 ≥ 2.12.0。

| 参数 | 默认值 | 单位 | 调优方向 |
| --- | --- | --- | --- |
| `connectTimeout` | 120 | 秒 | 低延迟场景调小 |
| `readTimeout` | 300 | 秒 | 低延迟场景调小 |
| `writeTimeout` | 60 | 秒 | 低延迟场景调小 |
| `connectionIdleTimeout` | 300 | 秒 | 高并发适当延长，减少重建连接 |
| `connectionPoolSize` | 32 | 个 | 过低阻塞/超时，过高增加服务端负载 |
| `maximumAsyncRequests` | 32 | 个 | 全局并发上限，需 ≤ 连接池大小 |
| `maximumAsyncRequestsPerHost` | 32 | 个 | 需 ≤ `maximumAsyncRequests` |

约束关系务必满足：`maximumAsyncRequestsPerHost ≤ maximumAsyncRequests ≤ connectionPoolSize`，否则可能出现请求阻塞。

## 实时多模态：AOQ SDK

AOQ SDK 面向实时多模态场景，基于 Realtime API 构建实时交互应用，支持 Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime。

**设计特点**

- 声明式 API：只设置期望目标状态，SDK 自行判断时机完成切换，通过回调反馈进度，无需重复调用。
- 异常自动恢复，仅在无法恢复时回调通知（物理限制如网络/设备/CPU 内存不足，外部因素如 Token 无效）。
- 引擎为**全局单例**（`createEngine` / `destroy` / `getVersion` / `connect` / `disconnect`）。

**平台覆盖**：Windows(C++)、macOS(Objective-C)、Electron(TypeScript)、Linux C++、Linux Python、Android(Java)、iOS(Objective-C)、HarmonyOS(ArkTS)、Web。

**连接状态机**（见 [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)）：

| 状态 | 枚举值 |
| --- | --- |
| Disconnected | 0 |
| Connecting | 1 |
| Connected | 2 |
| Failed | 3 |

`Failed` 为瞬态，SDK 触发 `onConnectionStatusChange(Failed)` 后自动迁移到 `Disconnected`，**业务层无需再调用 disconnect**。`connect` 需传入 AppServer allocate 接口返回的鉴权凭证，返回 `0` 表示异步建连已发起。

**媒体流发送时机**：`enableSendMediaStream(trackType, enable)` 控制音/视频是否上行。部分模型要求先收到 `session.updated` 才能接收媒体数据，推荐统一采用"connect 前禁用 → 收到 `session.updated` 后开启"模式。不调用该接口时，connect 成功后会立即发送媒体流；必须在 `createEngine` 之后调用。

**音视频自定义**

- 音频采集/播放均支持 `isExternal=true` 的外部模式：外部采集通过 `addAudioExternalStream` + `pushAudioExternalStreamData` 推 PCM（可配 `enable3A`、`publishVolume`、`playoutVolume`、`maxBufferDuration`）；外部播放通过 `setAudioFrameObserver` + `enableAudioFrameObserver` 拿解码后 PCM 自行渲染。外部音频流会与内部采集数据混音后推流。
- 视频输入两种模式**不可混用**：原始帧模式（BGRA/I420/NV12/NV21，`pushExternalVideoCapturedFrame`，SDK 内部编码）与编码帧模式（目前仅 JPEG，`pushExternalVideoEncodedFrame`，跳过内部编码器）。
- 采集默认 1280×720@15fps、前置摄像头；音频默认单声道、`isVoipMode=false`（硬件 AEC，移动端有效）。

**集成方式**（见 [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)）：

- Android：≥ 5.0（API 21），`armeabi-v7a`/`arm64-v8a`；Maven Central `com.alibaba.aoq:aoq-client-sdk:1.4.2`，使用 Opus 时额外引入 `aoq-plugin-opus`（手动集成需按 ABI 放置 `libPluginOpus.so`）。
- iOS：≥ 13.0，CocoaPods `AoqClientSdk`；安装包**仅 arm64 真机 framework，不支持模拟器**；屏幕共享需额外引入 `AoqScreenShare`。
- Electron：npm `aoq-electron-sdk`，macOS x64/arm64 与 Windows x64，Node.js ≥ 16。
- Web：npm `aoq-web-sdk`，基于 **WebTransport（HTTP/3 / QUIC）**，需 HTTPS 安全上下文，先用 `AoqClientEngine.isAoqSupported()` 检测浏览器能力。

> **注意**：Linux 平台能力受限。[AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) 明确 `startAudioCapture`/`startAudioPlayer` 为空实现、`setLocalView`/`setRemoteView` 无渲染实现、视频仅支持外部采集；而 [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) 的接口表仍按"打开麦克风/摄像头"描述。Linux 场景请按 C++ 文档的能力边界设计，音视频采集与渲染需自行实现。

> **注意**：视频默认值在不同文档中不一致——[视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md) 的采集默认为 1280×720@15fps，而 [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md) 的编码配置默认列为 width=720、height=1280、fps=5。建议显式设置采集与编码参数，不要依赖默认值。

> **注意**：AOQ SDK 提供的是**通用视频接口**，Qwen-Audio-Realtime 不支持视频输入或输出；实际可用媒体能力以各模型的 AOQ 接入文档为准。

## C# 语音 SDK

NuGet 包 `Bailian.DashScope`，程序集 `DashScope.dll`，根命名空间 `DashScope`，无原生库依赖。要求 .NET 8 或 .NET 10。

```bash
dotnet add package Bailian.DashScope --version 1.1.1 --source "/path/to/Bailian.DashScope-1.1.1/packages"
```

也可按目标框架直接引用 `sdk/net8.0/DashScope.dll` 或 `sdk/net10.0/DashScope.dll`（同目录放 `DashScope.xml` 可在 IDE 查看注释）；解压包内可用 `shasum -a 256 -c SHA256SUMS.txt` 校验完整性。

公共参数：`ApiKey`（未设置时读 `DASHSCOPE_API_KEY`）、`WorkspaceId`（通过 `X-DashScope-WorkSpace` 头发送）、`Url`（完整接口地址）。

以 `FunAsrSpeechTranscriber` 为例的典型生命周期：`StartAsync`（等待 `task-started`）→ `SendAudioAsync` 逐帧发送 → `StopAsync`（发 `finish-task`，等待最终结果与 `task-finished`，重复调用复用结果）；`CancelAsync` 立即关闭连接且可重复调用；`TranscribePcmStreamAsync` 可直接读 PCM 流分帧（默认 20 ms）并返回定稿句子。事件包括 `TranscriberStarted`、`SentenceBegin`、`PartialResult`、`SentenceEnd`、`Completed`、`Failed`。用量字段从 `RawPayload.usage` 读取，完成事件中不一定包含兼容的时长字段。`SendContextAsync` 仅适用于 Qwen-Audio-ASR-Message 系列。

> **注意**：版本能力有差异。`QwenLiveConversation`（调用 `qwen-audio-3.1-live`）与 Qwen-Audio-Live 需要 **1.2.0**，1.1.1 不支持；使用相关能力时请单独下载 1.2.0 包。参见 [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)。

> **注意**：长期 API Key 只能保存在服务端，不要写入对外分发的桌面端、移动端或浏览器应用；客户端场景请配合上文的临时 API Key 方案。

## 移动端语音 SDK（NUI）选型

包名 `com.alibaba.idst.nui`，Android ≥ 5.0（API 21），架构 `armeabi-v7a`/`arm64-v8a`/`x86_64`。

**两个版本号含义不同**：版本号（如 `2.7.6`）是 SDK 发布版本；版本应用号（如 `037`、`047`）决定整合包的端侧能力组合。

| 版本应用号 | 端侧语音合成 | 端侧语音唤醒 | 端侧回声消除与人声检测 |
| --- | --- | --- | --- |
| `037` | 不支持 | 不支持 | 不支持 |
| `038` | 支持 | 不支持 | 不支持 |
| `039` | 支持 | 支持 | 不支持 |
| `047` | 不支持 | 不支持 | 支持 |
| `049` | 支持 | 支持 | 支持 |

最新标准整合包统一支持的云端能力：Qwen-Audio-TTS/CosyVoice、Sambert 语音合成；Qwen-Audio-ASR/Fun-ASR 语音识别与录音文件识别；Gummy 识别/翻译；Qwen-Livetranslate-Realtime 实时音频翻译；Qwen-Audio-Realtime 实时语音对话。

若工程中已集成同名 SDK 造成包冲突，可改用**改名整合包**。

> **注意**：**V2.7.3 及以前版本不支持百炼新版工作空间域名**，使用会导致初始化或连接失败，必须改用旧版通用地址：北京 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`、新加坡 `wss://dashscope-intl.aliyuncs.com/api-ws/v1/inference`。V2.7.4 及以上才支持新版工作空间域名。

## 限制与注意事项速查

- **限流**：异步任务查询 20 QPS（账号级）；文件上传凭证 100 QPS（账号+模型级，不可扩容）；回调通知不限流。
- **有效期**：临时 API Key 默认 60 秒、最长 1800 秒且不可提前删除；临时文件 URL 48 小时；异步任务结果通常保留 24 小时。
- **隔离边界**：临时 Key 继承父 Key 权限；临时文件绑定主账号 + 模型；调优部署模型绑定所在业务空间且只能走 DashScope。
- **地域**：北京、新加坡、弗吉尼亚、中国香港的 API Key 与 Endpoint 互不通用，跨地域调用需同时更换域名与 Key。
- **生产可用性**：临时文件存储不适合生产；客户端不下发长期 Key；高并发场景务必配置连接池与并发上限，并优先用回调替代轮询。

## 来源文档

- [更多](../../raw/model-api-reference/more-about-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-about-models)
- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-temporary-api-key)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/manage-asynchronous-tasks)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) · [官网](https://help.aliyun.com/zh/model-studio/async-task-api)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) · [官网](https://help.aliyun.com/zh/model-studio/model-calling-in-sub-workspace)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) · [官网](https://help.aliyun.com/zh/model-studio/get-temporary-file-url)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-api)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-desc)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-macos-sdk-reference)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-electron-sdk-reference)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-cpp-sdk-reference)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-linux-python-sdk-reference)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-android-sdk-reference)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-ios-sdk-reference)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-harmony-sdk-reference)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-web-sdk-reference)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-aoq-sdk-function)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-connection-management)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-sdk-download)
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
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/aoq-windows-sdk-reference)


