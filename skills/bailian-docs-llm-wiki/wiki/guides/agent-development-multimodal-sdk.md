# agent development multimodal sdk

百炼多模态交互开发套件（MultiModalDialog SDK）提供端到端的实时音视频交互能力，通过 WebSocket/RTC 链路对接千问大模型及后端 Agent，支持语音对话、VQA（图生文）、视频通话等场景。SDK 覆盖服务端（Java/Python/Go）、移动端（Android/iOS/HarmonyOS）、嵌入式（Linux C++/RTOS C）以及 AOQ 接入方式，各端接口设计保持一致的会话生命周期。本文汇总各 SDK 的环境要求、关键参数、核心接口与接入注意事项，供开发者选型和集成参考。

## SDK 体系与选型

整体入口见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)，分为三大类：

| 类别 | SDK | 适用场景 |
| --- | --- | --- |
| 服务端 | Java / Python / Go | 自有服务端中转音频流，客户端不直连百炼 |
| 移动端全功能 | Android / iOS / HarmonyOS | 手机 App、眼镜等 IoT 设备，支持 AudioOnly 与 AudioAndVideo |
| 移动端轻量 | Android Lite / iOS Lite | 仅 WebSocket + AudioOnly，包体小、依赖少 |
| 嵌入式 | Linux C++ / C SDK（RTOS） | Linux 设备、MCU/RTOS 芯片平台 |
| AOQ | AOQ SDK | 通过 Realtime API 方式接入，详见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) |

选型要点：

- **需要视频交互**：选全功能移动端 SDK 或 Linux C++ SDK；Lite SDK 仅支持音频模式。
- **需要 Duplex 全双工**：Lite SDK 不内置回声消除（AEC），需自行集成 AEC 算法，否则改用全功能 SDK（见 [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md)）。
- **License 计费/设备管控**：Android、iOS 需额外集成 License SDK，C SDK 面向 RTOS 设备原生支持全托管/半托管。

## 前提条件与关键参数

所有 SDK 接入前均需开通百炼实时多模交互应用，并获取三个必要凭证：**Workspace ID**、**APP ID**、**API Key**。

通用连接参数（以移动端为例）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；HarmonyOS RTC 链路传 RTC 地址 |
| `api_key` | 是 | 百炼 API Key；移动端建议由服务端生成临时 API Key 下发 |
| `workspace_id` | 是 | 百炼控制台业务空间 ID |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` / `chainMode` | 视 SDK | 链路模式：WebSocket / RTC（HarmonyOS 支持双链路） |
| `dialog_mode` / `mode` | 是 | 交互模式：push2talk / tap2talk / duplex |
| `dialog_id` | 否 | 传入已有对话 ID 可承接上下文继续对话 |

> **注意**：移动端文档一致强调**禁止在客户端硬编码或存储永久 API Key**，应由服务端保存永久 Key 并生成临时 API Key 下发给客户端。License 模式的 `appSecret` 同样不应硬编码在 APK 中，建议运行时由服务端安全下发。

## 环境要求与安装

| SDK | 环境要求 | 集成方式 |
| --- | --- | --- |
| Java | DashScope SDK ≥ 2.21.16 | Maven/Gradle：`com.alibaba:dashscope-sdk-java` |
| Python | Python ≥ 3.9 | pip 安装 `dashscope` |
| Go | Go ≥ 1.18 | 源码集成，下载 multimodal-go-sdk 压缩包，示例见包内 examples |
| Android | aar 引入（convsdk + multimodal_dialog_sdk，License 模式另加 tongyimetathings） | 当前版本 1.0.6.10 |
| Android（License） | minSdkVersion ≥ 24（Android 7.0） | 额外集成 License SDK |
| iOS | framework 引入（multimodal_dialog.framework） | 当前版本 1.0.10 |
| HarmonyOS | har 引入（`@ali/convsdk` + `@ali/mmsdk`） | V1.4.13-V1.0.0；初始化前必须先 `setContext(UIAbilityContext)` |
| Android Lite | aar + fastjson、Java-WebSocket 依赖 | dashscope-lite-android-1.0.2 |
| iOS Lite | DashscopeLite.framework + SocketRocket ~> 0.7.1 | dashscope-lite-ios-demo-1.0.1 |
| Linux C++ | x86_64 / aarch64（gcc-arm-10.2 / 11.2） | V1.4.13 预编译包 |
| C SDK（RTOS） | 按芯片平台适配（安凯、翱捷、博流、海思、杰理、君正等） | 当前版本 v1.3.1，按硬件平台下载对应包 |

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 文档中版本描述存在矛盾——正文写"版本号 >= 1.24.2"，而代码块给出 `dashscope>=2.0.1`。建议以较新的 `dashscope>=2.0.1` 为准，并使用最新版本验证接口可用性。

## 交互模式

三种模式在所有 SDK 中语义一致，[Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 给出了最完整的对比：

| 对比项 | Push2Talk | Tap2Talk | Duplex |
| --- | --- | --- | --- |
| 收音方式 | 长按说话/点击开始结束 | 点击开始，自动判断说话结束 | 任意时刻可说话 |
| 音频上传 | 按需上传 | 持续上传（Listening 状态超 20 秒不上传报错） | 持续上传（任何状态超 20 秒不上传报错） |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息 | 语音打断 |

- `startSpeech` / `stopSpeech` 仅在 Push2Talk 模式下必须调用（需在 LISTENING 状态）。
- **视频交互建议使用 Duplex 模式**。
- Duplex 下客户端需具备 AEC 能力（Lite SDK 不含）。

## 音频格式

服务端接入仅支持 WebSocket 传输协议：

- **上行**：pcm（16k 采样率、16bit、单通道）和 opus。
- **下行**：pcm 和 mp3。

[Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) 有额外约定：用户只能送入 pcm，opus 编码由 SDK 内部完成；下行额外支持 opus，SDK 内部解码后以 pcm 交付上层。

## 核心接口与会话生命周期

各语言 SDK 的入口类均为 `MultiModalDialog`（C++ 为 `Conversation`），方法命名风格随语言而异但流程一致：

1. **构造/初始化**：传入 workspace_id、app_id、url、api_key、交互模式及回调对象；可选传入 `dialog_id` 续接上下文、`model` 指定模型。
2. **start**：建立 WebSocket 连接并启动对话，`onStarted` 回调返回 `dialog_id`（新对话传空即可）。iOS 全功能 SDK 的 `completion` 返回真实建联结果，对话就绪以 `onConversationStarted` 为准。
3. **startSpeech → sendAudioData → stopSpeech**：Push2Talk 模式下的音频上传三段式；`sendAudioData` 接收二进制音频帧（Python `bytes`、Java `ByteBuffer`、Go `[]byte`）。
4. **interrupt**：发送 RequestToSpeak 打断当前模型输出（Duplex 下可直接语音打断）。
5. **localRespondingStarted / localRespondingEnded**：通知服务端本地 TTS 播放的开始与结束，用于状态同步。
6. **stop**：结束当前轮次对话。
7. **getDialogState**：查询状态机（IDLE / LISTENING / RESPONDING 等）。

移动端（Android/HarmonyOS/Lite）在 start 之前多一步 `createConversation(params, callback)` 创建会话；HarmonyOS 还需先 `setContext`。C++ SDK 使用 `CreateConversation` / `DestroyConversation` 配对管理生命周期，事件通过 `ConvEvent` 回调获取（`GetDialogId`、`GetRoundId`、`GetBinaryData` 等）。

完整示例代码：Python 参考 [GitHub 示例](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)，其余 SDK 下载包内均附带 Demo（如 Android 的 EntranceActivity/MultimodalDialogActivity、HarmonyOS 的 ConfigPage/MultimodalSessionPage）。

## 图像与视频能力

- **VQA（图生文）**：音频模式下通过语音"拍照识别 xxx"触发服务端下发拍照意图，客户端可上传图片公共链接（OSS）或 base64 数据请求识别对话。HarmonyOS Demo 限制图片 ≤ 180KB。
- **音视频交互（AudioAndVideo）**：通过指令进入视频通话模式，客户端持续发送图像序列/视频帧；支持外部采集输入，便于眼镜等 IoT 设备接入。详见 [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md)。

## License 模式（设备管控与鉴权）

Android/iOS 支持 License 计费接入，分两种托管模式（参见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)）：

- **全托管**：无自有云服务，由阿里云负责设备管理。设备端直接调用 `deviceRegister` → `getToken`。
- **半托管**：客户自有云服务负责设备管理。设备端 `genRegisterReq` 生成签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写入 → `genGetTokenReq` → 云端取 token → `getToken` 解签后用于业务交互。

初始化统一调用 `DeviceAuthClient.initialize(appId, appSecret, deviceName, callback)`，使用前需在控制台创建应用并购买 License。

设备标识注意事项（Android）：

- 统一通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取 deviceName，内置历史兼容逻辑；`DeviceUUIDUtil.getAndroidId` 已弃用。
- 标识生成采用多级降级：CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID。**FALLBACK_UUID 仅限测试环境**，卸载重装后标识变化会导致重复注册和 Token 链路失效，生产环境应通过 `setCustomIdentity()` 注入稳定标识。

> **注意**：iOS License 文档中 deviceName 描述为"使用设备 WIFI MAC 或唯一序列号"，同时又说明 SDK 已封装唯一标识生成逻辑（存储于 keychain，经 `DeviceInfoUtils.shared.getDeviceId()` 获取）。建议优先使用 SDK 内置接口，避免自行拼接 MAC 导致的唯一性问题。

## 错误处理

Android 端错误统一经 `onErrorReceived` 回调，分两类（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 错误位置 | 判定特征 | 处理方式 |
| --- | --- | --- |
| 端侧错误 | header 中 `name == "TaskFailed"`（如 DNS 超时、401） | 不可恢复，需重新启动对话 |
| 云端不可恢复错误 | header 中 `event == "task-failed"`（如 InternalAsrError、TooManyInterrupt） | 需重新启动对话 |
| 云端可恢复错误 | payload.output 中 `event == "Error"`（如 InternalLLMError） | 对话自动切回 Listening，可继续 |

常见陷阱：短时间内频繁发送 RequestToSpeak/RequestToRespond 会触发 `TooManyInterrupt`，打断逻辑需做节流。

## 限制与注意事项汇总

- 服务端 SDK 仅支持 WebSocket 协议；RTC 链路目前见于 HarmonyOS（LiveAI 视频通话）与 AOQ 接入。
- Tap2Talk/Duplex 模式有 20 秒音频上传超时约束，静音场景也需持续送流（或静音帧）。
- Lite SDK 不支持视频模式且不内置 AEC；全双工体验受限。
- 移动端与 License 场景严禁硬编码永久 API Key / appSecret。
- C SDK（RTOS）需按已适配芯片平台选择对应包，且要求先完成应用创建、配置与 License 计费开通。
- 定位问题时优先使用 `dialog_id` 和 `round_id`，而非 task_id（C++ SDK 文档明确建议）。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)


