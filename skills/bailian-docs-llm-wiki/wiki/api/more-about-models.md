# more about models

本页汇总百炼模型调用中的通用配套能力：鉴权（临时 API Key、子业务空间）、异步任务管理、临时文件上传、SDK 连接复用，以及实时多模态 AOQ SDK、C# 语音 SDK 和移动端 NUI SDK 的选型与关键参数。这些能力与具体模型无关，但直接决定调用能否成功、并发是否稳定以及生产环境的可用性。文中仅保留开发者需要的接口、参数与限制，模型自身的能力清单请参见对应模型 API 文档。

## 能力总览

| 主题 | 用途 | 参考文档 |
| --- | --- | --- |
| 临时 API Key | 浏览器/移动端等不可信环境调用 | [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md) |
| 子业务空间调用 | 模型权限管控、费用分账 | [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) |
| 异步任务 | 图像/视频等长耗时任务的查询、批量查询、取消 | [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md) |
| 任务完成通知 | 用事件推送替代轮询 | [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md) |
| 临时文件 URL | 多模态输入文件托管 | [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md) |
| 连接复用 | 高并发下的超时与资源优化 | [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md) |
| 实时多模态客户端 | 实时音视频交互 | [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md) |
| 语音客户端 | .NET / 移动端语音接入 | [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)、[移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md) |

## 鉴权与业务空间

### 临时 API Key

由后端持永久 API Key 换取短期凭证，下发给不可信客户端。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `expire_in_seconds`：TTL，取值 `[1, 1800]` 秒，默认 **60 秒**。
- 响应：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。
- 临时 Key **继承签发它的全部权限**，包括模型/知识库访问限制；因此签发用的永久 Key 应先做最小权限收敛。
- 无法手动删除或提前吊销，只能等待到期。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）API Key 与 Endpoint 不通用。

### 子业务空间调用

- 必须使用**该子业务空间自己的 API Key**；默认空间 Key 权限过大，不适合下发给 RAM 用户。
- 调用标准模型（如 `qwen-plus`）前需为该空间授予模型调用权限；调用在百炼调优并部署的模型**无需授权**，但只能由其所在空间的 Key 调用。
- Endpoint：
  - 北京：`https://dashscope.aliyuncs.com/compatible-mode/v1`
  - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`

> **注意**：[子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md) 明确说明调优后的模型**仅支持 DashScope 方式调用，不支持 OpenAI 兼容方式**。若代码使用 OpenAI SDK 的 `base_url` 调用微调模型，会失败，需切换到 DashScope SDK/HTTP 接口。

## 异步任务管理

图像生成、视频生成等长耗时模型采用「创建任务 → 拿 `task_id` → 查结果」两段式调用。

### 查询与限流

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

- 限流 **20 QPS**（按阿里云主账号计，含子账号）。
- 可查询同一主账号下任意 API Key 提交的任务，不能跨主账号查询。
- 任务完成后结果通常保留 **24 小时**（以具体任务 API 文档为准），超时自动清理。
- `output.task_status`：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `UNKNOWN`。
- 含多个子任务时，**只要有一个子任务成功，整体即标记为成功**，失败子任务的 `code`/`message` 在 `output` 中单独返回——不能仅凭 `SUCCEEDED` 判定全部成功。
- 另提供批量查询状态与取消排队中（未开始处理）任务的接口。

### 用事件通知替代轮询

百炼异步任务已接入 EventBridge，任务完成（无论成败）会上报「任务完成事件」，可推送到 HTTP 回调 URL（需公网或 VPC 可达、支持 POST）或 RocketMQ。收到通知后只需查询一次结果。

| 维度 | 主动轮询 | 事件通知 |
| --- | --- | --- |
| 限流 | 受 20 QPS 限制 | 不限流 |
| 接入成本 | 低（部分模型 SDK 已内置轮询） | 需配置事件目标并解析事件 |
| 实时性 | 取决于轮询间隔 | 完成即推送 |
| 适用 | 低并发、小规模 | 高并发、大规模、低延迟 |

事件总线单独计费。轮询时按任务类型设置间隔：文本向量类可短，图像/视频类应长。

## 上传本地文件获取临时 URL

两步流程：获取上传凭证并上传 → 用返回的 `oss://` 前缀 URL 调用模型。**第二步的特殊调用方式不可跳过**，否则接口报错。

```python
url = "https://dashscope.aliyuncs.com/api/v1/uploads"   # 新加坡：dashscope-intl.aliyuncs.com
params = {"action": "getPolicy", "model": model_name}
headers = {"Authorization": f"Bearer {api_key}"}
```

关键限制：

- 文件与**模型绑定**：上传时指定的模型必须与后续调用的模型一致，不同模型不能共享文件。
- 文件与**主账号绑定**：上传与调用的 API Key 必须属于同一主账号。
- 单文件 ≤ **1 GB**；模型自身另有更严格的输入大小限制。
- 有效期 **48 小时**，到期自动清理；上传后不可查询、修改、下载。
- 凭证接口限流 **100 QPS**（主账号 + 模型维度），**不支持扩容**。
- 仅支持华北2（北京）与新加坡，两地域 API Key 不同。

> **注意**：临时存储明确**不建议用于生产环境、高并发及压测场景**（48 小时过期 + 100 QPS 不可扩容）。生产环境请使用阿里云 OSS 等自有稳定存储，临时 URL 仅用于快速验证。

## DashScope SDK 连接复用

- **Java SDK**：内置连接池，默认启用，建议 DashScope SDK ≥ 2.12.0。
- **Python SDK**：通过传入自定义 HTTP 客户端实现复用，支持同步与异步两种方式。

Java 可配置参数（`ConnectionConfigurations`）：

| 参数 | 含义 | 默认值 |
| --- | --- | --- |
| `connectTimeout` | 建连超时 | 120 秒 |
| `readTimeout` | 读超时 | 300 秒 |
| `writeTimeout` | 写超时 | 60 秒 |
| `connectionIdleTimeout` | 空闲连接超时 | 300 秒 |
| `connectionPoolSize` | 最大连接数 | 32 |
| `maximumAsyncRequests` | 全局最大并发请求数 | 32 |
| `maximumAsyncRequestsPerHost` | 单主机最大并发请求数 | 32 |

调优约束：`maximumAsyncRequestsPerHost ≤ maximumAsyncRequests ≤ connectionPoolSize`，否则会出现请求阻塞。低延迟场景缩短超时；高并发场景适当延长空闲超时并按需扩大连接数，但过大将加重服务端负载。

## 实时多模态：AOQ SDK

AOQ SDK 面向 Realtime API 的实时音视频交互，覆盖 Qwen-Omni-Realtime、Qwen-Audio-Realtime、Qwen-LiveTranslate-Realtime。采用**声明式 API**：设置目标状态，SDK 自行判断时机完成切换并通过回调反馈；异常时自动恢复，仅在物理限制（网络、设备、CPU/内存）或外部因素（Token 无效）等不可恢复错误时回调开发者。

### 平台与集成

| 平台 | 语言/包 | 要点 |
| --- | --- | --- |
| Android | Java，`com.alibaba.aoq:aoq-client-sdk:1.4.2` | Android 5.0+（API 21），`armeabi-v7a`/`arm64-v8a`；Opus 需 `aoq-plugin-opus` |
| iOS | Objective-C，`pod 'AoqClientSdk', '1.4.2'` | iOS 13.0+，仅 arm64 真机，**不支持模拟器**；屏幕共享需 `AoqScreenShare`（主 App 与 Extension 均需） |
| macOS / Windows | Objective-C / C++ | Windows 头文件 `AoqClientEngine.h`，命名空间 `AoqClientSdk` |
| Electron | TypeScript，`aoq-electron-sdk` | macOS x64/arm64、Windows x64，Node.js ≥ 16 |
| Linux | C++ / Python（`aoq_client_sdk`） | 音频采集/渲染为空实现，视频仅外部采集、无渲染；Python 回调在 native 线程触发，需自行保证线程安全 |
| HarmonyOS | ArkTS（NAPI 桥接 C++） | — |
| Web | `aoq-web-sdk@1.0.1-60040320` | WebTransport（HTTP/3 / QUIC）+ Worker，需 HTTPS 安全上下文，先用 `AoqClientEngine.isAoqSupported()` 探测 |

引擎为**全局单例**：`createEngine` → `connect` → 媒体/消息操作 → `disconnect` → `destroy`。Windows 端所有 `const char*` 由调用方保证生命周期至少到调用返回。

> **注意**：各平台 API 参考中的视频接口是 SDK 的**通用能力**，不代表模型支持。**Qwen-Audio-Realtime 不支持视频输入或输出**，实际可用媒体类型以对应模型的 AOQ 接入文档为准（见 [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)）。

### 连接状态机

| 状态 | 枚举值 | 说明 |
| --- | --- | --- |
| Disconnected | 0 | 初始态 / 主动或异常断开后的终态 |
| Connecting | 1 | `connect` 后建连中 |
| Connected | 2 | 可收发音视频与数据消息 |
| Failed | 3 | 鉴权失败/超时/服务端拒绝，**瞬态** |

`connect(AoqConnectConfig)` 传入 AppServer allocate 返回的鉴权凭证，返回 `0` 表示调用成功（异步建连），`< 0` 失败。`Failed` 后 SDK 自动迁移到 `Disconnected`，业务层**无需手动 disconnect**；`disconnect` 不释放引擎，可直接重连，未连接时调用也安全。详见 [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)。

### 媒体流发送时机

`enableSendMediaStream(trackType, enable)` 控制是否向 AI 服务发送音频/视频，音视频可独立控制。

- 必须在 `createEngine` 之后调用。
- 不调用时，`connect` 成功后 SDK **立即开始发送**。
- 部分模型要求先收到 `session.updated` 才能接收媒体数据，推荐统一采用「connect 前禁用 → `onDataMsg` 收到 `session.updated` 后开启」模式（[媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)）。

### 音频关键参数

采集/播放配置：`isExternal`（默认 `false`，`true` 时 SDK 不打开设备）、`isVoipMode`（默认 `false`，硬件 AEC，移动端有效，采集与播放以先设置的为准）、`channel`（默认 1）、`isDefaultSpeaker`（默认 `true`，非 VoIP 时无效）。

外部音频流 `addAudioExternalStream(streamId, config)`（需在 `Connected` 后调用，`streamId` 唯一）：

| 参数 | 示例/说明 |
| --- | --- |
| `sampleRate` | 48000，必须与实际 PCM 一致 |
| `channels` | 1 |
| `publishVolume` | 推流音量 `[0,100]` |
| `playoutVolume` | 本地播放音量 `[0,100

## 来源文档

- [生成临时API Key](../../raw/model-api-reference/more-about-models/generate-temporary-api-key.md)
- [异步任务管理 API](../../raw/model-api-reference/more-about-models/manage-asynchronous-tasks.md)
- [通过HTTP回调URL或MQ接收异步任务完成通知](../../raw/model-api-reference/more-about-models/async-task-api.md)
- [子业务空间的模型调用](../../raw/model-api-reference/more-about-models/model-calling-in-sub-workspace.md)
- [DashScope SDK连接复用配置](../../raw/model-api-reference/more-about-models/connection-multiplexing-configuration.md)
- [AOQ SDK](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api.md)
- [AOQ SDK 简介](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-desc.md)
- [SDK 下载](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)
- [AOQ Client SDK Windows API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-windows-sdk-reference.md)
- [AOQ Client SDK macOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-macos-sdk-reference.md)
- [AOQ Client SDK Electron API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-electron-sdk-reference.md)
- [AOQ Client SDK Linux C++ API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-cpp-sdk-reference.md)
- [AOQ Client SDK Linux Python API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-linux-python-sdk-reference.md)
- [AOQ Client SDK Android API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)
- [上传本地文件获取临时URL](../../raw/model-api-reference/more-about-models/get-temporary-file-url.md)
- [AOQ Client SDK OHOS (HarmonyOS) API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-harmony-sdk-reference.md)
- [AOQ Web SDK API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-web-sdk-reference.md)
- [功能参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
- [连接状态管理](../../raw/_short/aoq-connection-management-b3a43f4f91587453.md)
- [媒体流发送管理](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-media-stream-control.md)
- [音频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-audio-features.md)
- [自定义音频播放](../../raw/_short/aoq-custom-audio-playback-7832b33ccf014535.md)
- [自定义音频采集](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-audio-capture.md)
- [视频常用功能介绍](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-video-features.md)
- [自定义视频输入](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function/aoq-custom-video-input.md)
- [C# 语音 SDK](../../raw/model-api-reference/more-about-models/csharp-speech-sdk.md)
- [AOQ Client SDK iOS API 参考](../../raw/model-api-reference/more-about-models/realtime-api-aoq-api/aoq-ios-sdk-reference.md)
- [SDK 简介](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk.md)
- [C# SDK 接口与事件](../../raw/model-api-reference/more-about-models/csharp-speech-sdk/csharp-sdk-methods-and-events.md)
- [移动端语音 SDK 选型与下载](../../raw/model-api-reference/more-about-models/sdk-selection-and-download.md)


