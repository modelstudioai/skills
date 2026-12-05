# agent development multimodal sdk

百炼多模态交互开发套件（multimodal-dialog）提供覆盖服务端、移动端和嵌入式设备的实时多模交互 SDK，通过 WebSocket 协议对接千问大模型及后端 Agent，支持语音对话、图像识别（VQA）和音视频端到端交互。本文汇总各平台 SDK 的接入方式、关键参数、核心接口与常见限制，供开发者快速选型和集成。SDK 总体分类见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)。

## SDK 体系与选型

| 类别 | SDK | 适用场景 |
| --- | --- | --- |
| 服务端 | Java / Python / Go | 自有服务端中转音频流，客户端不直连百炼 |
| 移动端（全功能） | Android / iOS / HarmonyOS | App、眼镜等 IoT 设备，支持 AudioOnly 与 AudioAndVideo |
| 移动端（精简版） | Android Lite / iOS Lite | 仅 WebSocket + AudioOnly，包体小、依赖少 |
| 嵌入式 | Linux C++ / C SDK（RTOS） | Linux 设备、MCU/RTOS 芯片平台 |
| AOQ | AOQ SDK | 基于 Realtime API 的接入方式 |

- 服务端 SDK 入口见 [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md)，移动端与嵌入式 SDK 入口见 [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md)。
- AOQ SDK 的下载与接口参考 Realtime API 文档，鉴权和建连步骤参见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) 中链接的接入说明。

## 前提条件

所有 SDK 接入前均需：

1. 开通阿里云百炼实时多模交互应用；
2. 获取 **Workspace ID**、**APP ID** 和 **API Key**；
3. License 计费模式还需在控制台购买 License，并额外集成 License SDK（见下文）。

移动端出于安全考虑，建议由服务端签发短时 Token 下发给客户端，避免 API Key 硬编码在客户端。

## 交互模式

各 SDK 统一支持三种收音/交互模式：

| 对比项 | Push2Talk | Tap2Talk | Duplex（全双工） |
| --- | --- | --- | --- |
| 收音方式 | 长按说话、抬起结束（或点击开始/结束） | 点击开始，服务端 VAD 自动判断结束 | 连接后任意时刻可说话 |
| 音频上传 | 按需上传 | 持续上传 | 持续上传 |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息 | 语音直接打断 |
| 超时约束 | — | Listening 状态超过 20 秒不上传音频报错 | 任何状态超过 20 秒不上传音频报错 |

详细对比见 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md)。视频交互建议使用 Duplex 模式。

> **注意**：`startSpeech` 的调用条件在各端文档中表述不一致——Java/Go 服务端文档写"只需在 Push2Talk 模式下调用"，而 iOS 文档写"push2talk/tap2talk 模式下调用"。集成时请以对应平台最新 Demo 为准。

## 链路与音频格式

- 服务端 SDK 仅支持 **WebSocket** 传输协议；HarmonyOS SDK 额外支持 **RTC 链路**（LiveAI 视频通话），iOS 全功能版初始化参数中也保留 RTC/WebSocket 链路选项。
- WS 链路音频格式：
  - **上行**：pcm（16k 采样率、16bit、单通道）和 opus；
  - **下行**：pcm 和 mp3。
- Linux C++ SDK 有差异：用户只能送入 pcm，opus 由 SDK 内部编码；下行额外支持 opus（SDK 内部解码后回调 pcm），详见 [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md)。
- 移动端数据模式分 **AudioOnly**（音频+文本）与 **AudioAndVideo**（指令进入视频通话，持续上送图像序列）。Lite SDK 仅支持 AudioOnly。

## 关键参数

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 链路传 RTC 地址 |
| `api_key` | 是 | 百炼 API Key 或短时 Token |
| `workspace_id` | 是 | 百炼控制台业务空间 ID |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` | 视平台 | 链路模式（WEBSOCKET / RTC），Android/HarmonyOS/iOS 需要 |
| `dialog_mode` | 是 | PUSH2TALK / TAP2TALK / DUPLEX |
| `dialog_id` | 否 | 传入已有 dialog_id 可承接上下文继续对话（服务端 SDK） |
| `model` | 否 | 指定模型（服务端 SDK 可选参数） |

## 环境要求与安装

| SDK | 环境要求 | 集成方式 |
| --- | --- | --- |
| Java | DashScope SDK ≥ 2.21.16 | Maven/Gradle：`com.alibaba:dashscope-sdk-java` |
| Python | Python ≥ 3.9 | pip 安装 dashscope |
| Go | Go ≥ 1.18 | 源码集成（下载 multimodal-go-sdk 压缩包） |
| Android | — | aar 引入：convsdk、multimodal_dialog_sdk（License 模式另加鉴权 aar） |
| Android（License） | minSdkVersion ≥ 24（Android 7.0） | 同上 + License SDK |
| iOS | — | framework 引入：multimodal_dialog.framework |
| HarmonyOS | — | har 引入：`@ali/convsdk`、`@ali/mmsdk` |
| Android Lite | — | aar + fastjson、Java-WebSocket 1.5.7 |
| iOS Lite | — | DashscopeLite.framework + SocketRocket ~> 0.7.1 |
| Linux C++ | x86_64 / aarch64（gcc-arm-10.2 / 11.2） | 预编译包下载 |
| C SDK | RTOS 芯片平台（安凯、博通、杰理、君正、海思等，当前 v1.3.1） | 按芯片平台下载对应 SDK 包 |

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 文档中版本要求存在矛盾：正文写"版本号 >= 1.24.2"，代码块却写 `dashscope>=2.0.1`。建议安装较新版本并以实际可用接口验证。

## 核心接口与调用流程

各语言 SDK 接口命名风格不同但语义一致，典型流程为：**初始化 → start（回调返回 dialog_id）→ 上传音频 → 接收响应 → stop**。

| 功能 | Java | Python | Go | iOS (Swift) |
| --- | --- | --- | --- | --- |
| 初始化 | `MultiModalDialog(param, callback)` | `MultiModalDialog(...)` | `NewMultiModalDialog(...)` | `init(url:chainMode:...)` |
| 启动对话 | `start()` | `start(dialog_id)` | `Start(dialogID)` | `start(apiKey:params:completion:)` |
| 开始上传音频 | `startSpeech()` | `start_speech()` | `StartSpeech()` | `startSpeech()` |
| 发送音频帧 | `sendAudioData(ByteBuffer)` | `send_audio_data(bytes)` | `SendAudioData([]byte)` | `sendAudioData(data:length:)` |
| 结束上传音频 | `stopSpeech()` | `stop_speech()` | `StopSpeech()` | `stopSpeech()` |
| 打断当前交互 | `interrupt()` | `interrupt()` | `Interrupt()` | `interrupt()` |
| TTS 播放开始/结束通知 | `localRespondingStarted/Ended()` | `local_responding_started/ended()` | `LocalRespondingStarted/Ended()` | `sendLocalRespondingStarted` 等 |
| 结束对话 | `stop()` | `stop()` | — | — |
| 查询状态 | `getDialogState()` | `get_dialog_state()` | — | — |

要点：

- `startSpeech` 必须在 **Listening** 状态下调用；`onStarted` 回调会返回 `dialogId`，后续可通过它续接上下文。
- 客户端播放 TTS 前后需调用 `localRespondingStarted/Ended` 通知服务端，用于状态同步与打断判断。
- Android/HarmonyOS 采用 `createConversation(params, callback)` 创建会话后再 `start`；HarmonyOS 需在 `createConversation` 前先调用 `setContext(UIAbilityContext)`，参见 [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md)。
- Linux C++ 使用 `CreateConversation(onMessage, onEventTrackMessage, user_data)` 创建单例，事件通过 `ConvEvent` 回调获取（`GetDialogId`、`GetRoundId`、`GetBinaryData` 等），销毁用 `DestroyConversation`。
- iOS 全功能版 `start` 的 completion 返回真实建联结果，对话是否就绪以 `onConversationStarted` 回调为准。

完整示例：Python 参考 GitHub alibabacloud-bailian-speech-demo；各移动端 SDK 压缩包内含可直接运行的 Demo（填入 url/api_key/workspace_id/app_id 即可测试）。

## VQA 与视频交互

- 音频模式下支持 VQA（图生文）：语音说"拍照识别 xxx"触发服务端下发拍照意图，客户端上传图片公共链接（如 OSS）或 base64 数据请求识别对话。HarmonyOS Demo 中图片限制 ≤ 180KB。
- 音视频模式通过外部采集输入图像序列，便于眼镜等 IoT 设备接入，参见 [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md)。

## License 模式（设备管控与鉴权）

Android/iOS 支持 License 计费接入，分两种托管模式（详见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)）：

- **半托管**：客户自有云服务负责设备管理。设备端调用 `genRegisterReq` 生成注册签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写入 → `genGetTokenReq` 签名 → 云端取 token → `getToken` 解签获得业务令牌。
- **全托管**：由阿里云管理设备。设备端直接调用 `deviceRegister` 和 `getToken`。

初始化统一调用 `DeviceAuthClient.initialize(appId, appSecret, deviceName, callback)`。注意事项：

- `appSecret` 为敏感凭证，禁止硬编码在客户端，应由服务端运行时下发。
- Android 设备标识必须通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取，内置多级降级策略（CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID）；**FALLBACK_UUID 仅限测试环境**，卸载重装后标识变化会导致重复注册和 Token 失效。
- iOS 设备标识存储于 keychain，通过 `DeviceInfoUtils.shared.getDeviceId()` 获取。

## 错误处理

Android 端错误统一经 `onErrorReceived` 回调，分两类（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

1. **端侧错误**：`header.name == "TaskFailed"`，多为网络问题（DNS 超时、401 等），需重新启动对话。
2. **云端错误**：
   - 错误在 `header` 中（`event == "task-failed"`）：不可恢复，需重连；
   - 错误在 `payload.output` 中（`event == "Error"`）：可恢复，对话自动切回 Listening，可继续交互。

常见云端错误码如 `InternalAsrError`、`InternalLLMError`、`TooManyInterrupt`（短时间发送过多打断指令）。

## 限制与注意事项

- **Lite SDK 不含 AEC**：Android/iOS Lite 使用 Duplex 模式需自行集成回声消除算法，否则应改用全功能 SDK。
- **超时机制**：Tap2Talk/Duplex 模式下 20 秒不上传音频会触发报错，客户端需保证持续送音。
- **打断频率**：短时间大量发送 RequestToSpeak/RequestToRespond 会触发 `TooManyInterrupt` 错误。
- **音频规格**：上行 pcm 必须为 16k/16bit/单通道，规格不符会导致识别异常。
- **凭证安全**：移动端优先使用短时 Token；License 模式的 appSecret 由服务端下发。
- **定位问题**：优先使用 `dialog_id` 和 `round_id`（而非 task_id）向服务端排查。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)


