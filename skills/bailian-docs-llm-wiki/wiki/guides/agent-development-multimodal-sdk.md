# agent development multimodal sdk

百炼实时多模交互（multimodal-dialog）提供服务端、移动端与嵌入式三类 SDK，用于把语音、图像/视频流接入千问大模型及后端 Agent，实现端到端实时对话。所有 SDK 均以 `MultiModalDialog`（或 `Conversation`）为入口，通过 WebSocket（部分平台支持 RTC）与 `wss://dashscope.aliyuncs.com/api-ws/v1/inference` 交互，调用流程与状态机基本一致。本文汇总各 SDK 的能力边界、关键参数、调用方式与已知限制，详见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk/multimodal-sdk.md)。

## 一、SDK 矩阵与能力支持

| SDK | 平台/语言 | 版本 / 环境 | 链路 | 交互模态 |
| --- | --- | --- | --- | --- |
| [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) | 服务端 Java | `dashscope-sdk-java >= 2.21.16`（Maven/Gradle） | 仅 WebSocket | 音频；视频交互建议 duplex |
| [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) | 服务端 Python | Python ≥ 3.9，`dashscope` | 仅 WebSocket | 音频 |
| [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) | 服务端 Go | Go ≥ 1.18，源码集成（zip 包 + examples） | 仅 WebSocket | 音频 |
| [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) | Android 全功能 | `bailian-multimodal-android-sdk-1.0.6.10.zip`（aar） | WebSocket | AudioOnly / AudioAndVideo |
| [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) | iOS 全功能 | `multimodal-dialog-ios-1.0.10.zip`（framework） | WebSocket（`ChainMode` 含 RTC/WebSocket） | AudioOnly / AudioAndVideo |
| [HarmonyOS SDK](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) | HarmonyOS | `V1.4.13-V1.0.0`，har 依赖 `@ali/convsdk`、`@ali/mmsdk` | WebSocket + RTC（LiveAI 视频通话） | AudioOnly / AudioAndVideo |
| [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) | Android 轻量 | `dashscope-lite-android-1.0.2.zip` | 仅 WebSocket | 仅 AudioOnly（支持 VQA 单图） |
| [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) | iOS 轻量 | `dashscope-lite-ios-demo-1.0.1.zip`，SocketRocket ~> 0.7.1 | 仅 WebSocket | 仅 AudioOnly |
| [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) | Linux x86_64 / aarch64（gcc-arm 10.2、11.2） | `V1.4.13-02E-20261209` | WebSocket | 音频（SDK 内置 opus 编解码） |
| [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) | 嵌入式 RTOS | v1.3.1，按芯片平台分包（安凯 V500、ASR1606、BL616CL、BK7258、AV100/AV200、AC7911 等） | 设备侧链路 | 音频，License 计费为主 |
| [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) | 见 Realtime API | — | AOQ | 参考 Realtime API 文档 |

功能层面：语音对话 + 天气/音乐/新闻等 Agent 能力；VQA（图生文，语音说“拍照识别 xxx”触发拍照意图，上传 OSS 公网链接或 base64）；音视频模式下由客户端持续送入图像序列（适合眼镜等 IoT 设备外部采集）。

## 二、前提条件与关键参数

1. 开通百炼实时多模交互应用，完成应用创建与配置。
2. 获取 **Workspace ID**、**APP ID**、**API Key** 三个必备参数。
3. License 计费还需在控制台购买 License，并获取 `appId` / `appSecret`。

通用参数（各语言命名风格不同，语义一致）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 模式传 RTC 地址 |
| `api_key` / `apiKey` | 是 | 百炼 API Key；移动端建议用服务端下发的临时 API Key |
| `workspace_id` | 是 | 业务空间 ID |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` | 是（移动端） | `WebSocket` / `RTC`（Android 文档取值仅 WebSocket） |
| `dialogMode` | 是 | `PUSH2TALK` / `TAP2TALK` / `DUPLEX` |
| `dialog_id` | 否 | 传入则承接上下文继续对话；`start` 后由 `onStarted` 回调返回 |
| `model` | 否 | Python/Go 构造函数可选参数 |

> **注意**：HarmonyOS 明确 `apiKey` 通过 `start`/`startTwo` 传入，不属于 `MultiModalRequestParam`；iOS 同样在 `start(apiKey:params:completion:)` 传入。而 Java/Python/Go 在构造阶段即持有 Key。移植代码时不要照搬参数位置。

## 三、交互模式与超时约束

| 对比项 | Push2Talk | Tap2Talk | Duplex |
| --- | --- | --- | --- |
| 收音方式 | 长按说话、抬起结束（或点击开始/结束） | 点击开始，服务端 VAD 判停 | 任意时刻可说，支持语音打断 |
| 音频上传 | 按需 | 持续 | 持续 |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | `RequestToSpeak` | `RequestToSpeak`（不支持语音打断） | 语音打断 |
| 超时 | — | Listening 状态超 20s 不上传音频报错 | 任何状态超 20s 不上传音频报错 |

超时约束来自 Go SDK 文档，服务端链路通用，建议其他语言接入时同样按此实现保活/送流。视频交互建议使用 Duplex。

> **注意**：`startSpeech` / `stopSpeech` 的适用模式各文档表述不一致——Java/Go 文档写“只需在 Push2Talk 模式下调用”，iOS 文档写 `startSpeech` 在 push2talk/tap2talk 均需调用、`stopSpeech` 仅 push2talk。以目标平台 SDK 的接口注释为准，共同硬性前提是必须处于 **Listening** 状态才能调用 `startSpeech`。

## 四、音频格式

- 上行：pcm（16k 采样率、16bit、单通道）与 opus。
- 下行：pcm、mp3。
- Linux C++ SDK：仅接受用户送入 pcm，opus 由 SDK 内部编码；下行额外支持 opus，SDK 内部解码后回吐 pcm。

> **注意**：服务端 Java/Python/Go 文档下行仅列 pcm 与 mp3，Linux C++ 文档列出 pcm/mp3/opus，属平台差异而非全局能力，跨端复用播放器逻辑时需确认。

## 五、使用方式

### 5.1 通用调用流程

```
构造 MultiModalDialog(param, callback)
  → start()            // onStarted 回调返回 dialogId
  → [Push2Talk] startSpeech()
  → sendAudioData(frame)  // 循环送流
  → [Push2Talk] stopSpeech()
  → localRespondingStarted() / localRespondingEnded()  // 上报本地 TTS 播放起止
  → interrupt()        // RequestToSpeak，返回 RequestAccepted
  → stop()             // 结束本轮对话
```

状态查询：Java 提供 `getDialogState`；打断与播放状态上报是全双工体验正确性的关键，不要省略 `localResponding*`。

### 5.2 服务端

- Java：Maven 引入 `com.alibaba:dashscope-sdk-java:2.21.16`，入口 `MultiModalDialog(MultiModalRequestParam, MultiModalDialogCallback)`，音频帧为 `ByteBuffer`。
- Python：入口 `dashscope.multimodal.MultiModalDialog(workspace_id, app_id, request_params, multimodal_callback, url=None, api_key=None, dialog_id=None, model=None)`，`send_audio_data(bytes)`；完整示例见官方 GitHub `alibabacloud-bailian-speech-demo`。
- Go：`NewMultiModalDialog(requestParams, callback, appID, workspaceID, url, apiKey, dialogID, model)`，`Start(dialogID)` 新对话传空串；`SendAudioData([]byte)`。

> **注意**：Python 文档正文要求 `dashscope >= 1.24.2`，但安装代码块写的是 `dashscope>=2.0.1`，两者矛盾。建议按不低于 2.0.1 的实际可用版本安装并验证 `dashscope.multimodal` 模块存在。

### 5.3 移动端

- Android：`app/src/main/libs` 放入 `convsdk-release_*.aar`、`multimodal_dialog_sdk.aar`，License 模式另加 `multimodal_dialog_tongyimetathings.aar`；依赖 okhttp/okio/logging-interceptor/core-ktx。Demo 入口 `EntranceActivity`（填 url/api_key/app_id），会话页 `MultimodalDialogActivity`，录音 `TYAudioRecorder`、播放 `AudioPlayer` 均可替换为自有实现。
- iOS：`multimodal_dialog.framework` + License 用 `MultimodalDialogTongyiMetathings.framework`；`init(url:chainMode:workSpaceId:appId:mode:)`。`start` 的 `completion` 返回真实建联结果（失败回调 false 并携带错误），**对话是否就绪以 `onConversationStarted` 为准**。
- HarmonyOS：har 接入，`createConversation` 前必须先 `setContext(UIAbilityContext)`；页面为 `ConfigPage` / `MultimodalSessionPage`。VQA 上传图片 **≤ 180KB**。
- Lite 版：仅 WebSocket + AudioOnly，构造函数不含 `chainMode`；Android Lite 依赖 `fastjson:1.1.76.android`、`Java-WebSocket:1.5.7`。

> **注意**：Lite SDK **不提供回声消除（AEC）**，使用 Duplex 需自行集成 AEC，否则改用全功能移动端 SDK。

### 5.4 License 模式（设备管控与鉴权）

分半托管（客户自有云 + 双向通道）与全托管（阿里云托管设备管理）：

- 半托管设备端：`genRegisterReq` 取签名 → 调用自有云端注册（云端集成 POP SDK）→ `writeDeviceInfo` → `genGetTokenReq` → 自有云端换 token → `getToken` 解签得到业务令牌。
- 全托管设备端：`deviceRegister` → `getToken`，无需服务端开发。
- 初始化：`DeviceAuthClient.initialize(InitParams(appId, appSecret, deviceName), InitCallBack)`；`payMode` 取 `PAYG` / `LICENSE`，`reqNonce` 长度 26 位。
- Android 环境要求 minSdkVersion ≥ 24（Android 7.0）。

设备标识：Android 统一用 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()`，降级顺序 CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID；`DeviceUUIDUtil.getAndroidId()` 已弃用。

> **注意**：**FALLBACK_UUID 仅限测试环境**，卸载重装后标识变化会导致重复注册与 Token 链路失效；生产环境检测到该 source 应通过 `setCustomIdentity()` 注入稳定标识。
>
> **注意**：iOS License 文档一方面要求用 `DeviceInfoUtils.shared.getDeviceId()`（keychain 持久化），另一方面在 `initialize`/`genRegisterReq` 参数表中仍写“使用设备 WIFI MAC 或唯一序列号”，属过时表述；应统一走 SDK 提供的 deviceId 接口以保证唯一性与历史兼容。

### 5.5 服务端代理接入（密钥防泄漏）

参见 [使用服务端代理访问方式接入移动端SDK](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md)：客户端 `url` 填 `wss://客户域名/api-ws/v1/inference`（443），`api_key` 填任意非空占位值（如 `placeholder`）；代理侧 `.env.local` 配置 `UPSTREAM_URL=wss://dashscope.aliyuncs.com/api-ws/v1/inference` 与 `DASHSCOPE_API_KEY=真实Key`，并通过 `TLS_CERT_FILE`/`TLS_KEY_FILE` 提供证书。示例包提供 Node.js、Python、Go、Java、Nginx 五种实现。

代理行为：一手机连接对应一条上游连接；原样转发文本/音频，不校验 `Start`、`app_id`、`workspace_id`；不自动重连或重发；HeartBeat 仍由 SDK 发送。Nginx 示例为字节转发通道，不能照搬应用示例的消息大小与心跳限制。排障对照：502/504 查上游可达性与真实 Key，429 为并发连接上限，1009 为消息过大；`/healthz` 正常不代表上游已连通。

## 六、错误处理

Android 所有错误经 `onErrorReceived(TYError)` 回调，分两类（见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 类型 | 判定 | 处理 |
| --- | --- | --- |
| 端侧错误 | `header.name == "TaskFailed"`（如 status 51/315/301，DNS 超时、401） | 不可恢复，重启对话 |
| 云端不可恢复 | `header.event == "task-failed"`（如 `InternalAsrError`、`TooManyInterrupt`） | 重启对话 |
| 云端可恢复 | 错误在 `payload.output`（如 `InternalLLMError`、`SOCKET_TIMEOUT_EXCEPTION`） | 自动切回 Listening，可继续 |

Linux C++ 通过 `ConvEvent.GetStatusCode()` 判断（正常 0 或 20000000），定位问题建议使用 `GetDialogId()` + `GetRoundId()` 而非 `GetTaskId()`。

## 七、限制与注意事项

- **禁止在客户端硬编码永久 API Key / appSecret**。优先服务端代理或临时 API Key；同时使用独立业务空间与独立 Key、开启免费额度用完即停、设置预算与达量即停。
- 服务端接入仅支持 WebSocket，不支持 HTTP 流式；移动端 RTC 仅 HarmonyOS/iOS 文档明确支持。
- Duplex/Tap2Talk 必须持续送音频，否则 20s 触发报错；短时间内频繁发送 `RequestToSpeak`/`RequestToRespond` 会返回 `TooManyInterrupt`。
- 音视频模式的图像序列依赖外部采集，SDK 不负责摄像头采集；VQA 单图有大小限制（HarmonyOS 标注 ≤180KB）。
- 嵌入式 C SDK 需按芯片平台下载对应包，且强依赖应用创建/配置与 License 计费流程。

> **注意**：Android/iOS/Linux 包页面标注“更新时间 2026-12-09”，而 Lite SDK 下载链接仍为 2025 年产物（Android Lite 1.0.2、iOS Lite 1.0.1），版本号与日期不能用于判断新旧关系；集成前请以下载页实际包版本与接口注释为准。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [使用服务端代理访问方式接入移动端SDK](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-server-proxy)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)


