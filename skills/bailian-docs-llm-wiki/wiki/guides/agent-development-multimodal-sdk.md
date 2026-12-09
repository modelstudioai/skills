# agent development multimodal sdk

百炼多模态交互开发套件（MultiModalDialog SDK）提供端到端的实时音视频交互能力，通过 WebSocket/RTC 链路对接千问大模型及后端 Agent，支持语音对话、VQA（图生文）、视频通话等场景。SDK 覆盖服务端（Java/Python/Go）、移动端（Android/iOS/HarmonyOS）、嵌入式（Linux C++/RTOS C）以及 AOQ 接入方式，各端接口命名和调用流程基本一致。本文汇总各 SDK 的接入前提、交互模式、关键参数与常见限制，便于开发者快速选型和集成。

## SDK 体系与选型

整体入口见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)，分为三大类：

| 类别 | SDK | 适用场景 |
| --- | --- | --- |
| 服务端 | Java / Python / Go | 自有服务端中转音频流，客户端不直连百炼 |
| 移动端全功能 | Android / iOS / HarmonyOS | App、眼镜等 IoT 设备，支持 AudioOnly 与 AudioAndVideo |
| 移动端精简版 | Android Lite / iOS Lite | 仅 WebSocket + AudioOnly，包体小、依赖少 |
| 嵌入式 | Linux C++ / C SDK（RTOS） | Linux 设备、MCU/RTOS 芯片平台 |
| AOQ | AOQ SDK | 通过 Realtime API（AOQ）方式接入多模态交互套件 |

- 服务端 SDK 列表见 [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md)。
- 移动端 SDK 列表见 [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md)。
- AOQ 方式的下载与接口参考 Realtime API 文档，鉴权建连步骤见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md)。

## 前提条件

所有 SDK 均需先在百炼控制台开通实时多模交互应用，并获取三个必要参数：

- **Workspace ID**：业务空间 ID
- **APP ID**：控制台创建的应用 ID
- **API Key**：百炼服务鉴权密钥

> **注意**：移动端集成请勿在客户端硬编码或存储永久 API Key。推荐由应用服务端保存永久 Key，运行时生成临时 API Key 下发给客户端；License 计费模式下 `appSecret` 同样不应硬编码在 APK/IPA 中。

## 环境与版本要求

| SDK | 环境/版本要求 | 集成方式 |
| --- | --- | --- |
| Java | `com.alibaba:dashscope-sdk-java` >= 2.21.16 | Maven / Gradle |
| Python | Python >= 3.9，dashscope 依赖 | pip |
| Go | Go >= 1.18 | 源码集成（下载 zip，参考 examples） |
| Android | aar 包（convsdk、multimodal_dialog_sdk 等），当前版本 1.0.6.10 | libs 导入 |
| Android License | minSdkVersion >= 24（Android 7.0） | 额外集成 License SDK |
| iOS | framework，当前版本 1.0.10 | 工程导入 |
| iOS Lite | DashscopeLite.framework + SocketRocket ~> 0.7.1 | CocoaPods / 手动 |
| HarmonyOS | har 包（`@ali/convsdk`、`@ali/mmsdk`），V1.4.13-V1.0.0 | oh-package.json5 |
| Linux C++ | x86_64 / aarch64（gcc-arm-10.2 / 11.2），V1.4.13 | tar.gz 下载 |
| C SDK（RTOS） | v1.3.1，已适配安凯、翱捷、博流、博通、海思、杰理、君正等多家芯片平台 | 按芯片平台下载对应包 |

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 正文要求 dashscope 版本 >= 1.24.2，但同页安装示例写的是 `dashscope>=2.0.1`，两处版本号不一致。建议以较新版本为准，并参考官方 GitHub 示例（alibabacloud-bailian-speech-demo）验证。

## 链路与音频格式

- 服务端 SDK（Java/Python/Go）**仅支持 WebSocket** 协议，默认地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`。
- 移动端全功能 SDK 支持两种数据模式：
  - **AudioOnly**：音频 + 文本对话；
  - **AudioAndVideo**：通过指令进入视频通话模式，客户端持续上传图像序列，实现音视频多模交互。视频交互建议使用 Duplex 模式。
- HarmonyOS SDK 支持双链路：`ChainMode.WEBSOCKET`（AudioOnly / AudioAndVideo）与 `ChainMode.RTC`（LiveAI 视频通话）。
- Lite SDK（Android/iOS）仅支持 WebSocket + AudioOnly。

音频格式（WebSocket 链路）：

| 方向 | 支持格式 | 说明 |
| --- | --- | --- |
| 上行 | pcm、opus | pcm 要求 16k 采样率、16bit、单通道 |
| 下行 | pcm、mp3 | Linux C++ SDK 额外支持 opus 下行（SDK 内部解码为 pcm 后回调） |

Linux C++ SDK 中用户只需送入 pcm，opus 编码由 SDK 内部完成，详见 [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md)。

## 三种交互模式

各端 SDK 统一支持 Push2Talk、Tap2Talk、Duplex 三种模式。[Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 给出了最完整的对比：

| 对比项 | Push2Talk | Tap2Talk | Duplex |
| --- | --- | --- | --- |
| 类型 | 客户端控制（长按说话/点击开始结束） | 点击开始，自动判断说话结束 | 全双工，任意时刻可说话 |
| 音频上传 | 按需上传 | 持续上传；Listening 状态超 20 秒不上传即报错 | 持续上传；任何状态超 20 秒不上传都报错 |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息（不支持语音打断） | 语音打断 |

要点：

- `startSpeech` / `stopSpeech` 仅在 Push2Talk 模式下需要显式调用，且必须在 **Listening** 状态下调用 `startSpeech`。
- Duplex 模式需要回声消除（AEC）。**Lite SDK 不提供 AEC 模块**，需自行集成，或改用全功能移动端 SDK（见 [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md)）。

> **注意**：iOS 全功能/Lite SDK 文档中 `startSpeech` 描述为"push2talk/tap2talk 模式下调用"，而 Java/Go 服务端文档明确"只需在 Push2Talk 模式下调用"。集成时请以对应端的最新接口说明和 Demo 为准。

## 关键参数

各端构造/启动参数基本一致：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| url | 是 | WebSocket 地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 链路传 RTC 地址 |
| api_key / apiKey | 是 | 百炼 API Key，移动端推荐临时 Key |
| workspace_id | 是 | 业务空间 ID |
| app_id | 是 | 控制台应用 ID |
| dialogMode / mode | 是 | PUSH2TALK / TAP2TALK / DUPLEX |
| chain_mode / chainMode | 视端而定 | WebSocket（Android 固定 WebSocket；HarmonyOS/iOS 可选 RTC） |
| dialog_id | 否 | 传入已有 dialogId 可承接上下文继续对话；新会话传空 |
| model | 否 | 指定模型（服务端 SDK 支持） |

注意参数传入位置因端而异：HarmonyOS 中 `apiKey` 通过 `start`/`startTwo` 传入，不属于 `MultiModalRequestParam`；iOS 中 `apiKey` 也在 `start` 时传入。

## 核心接口与调用流程

各语言 SDK 的入口类均为 `MultiModalDialog`（Linux C++ 为 `Conversation`），典型生命周期：

1. **构造/初始化**：传入 url、workspaceId、appId、mode 及回调对象。
   - Java：`new MultiModalDialog(param, callback)`
   - Python：`dashscope.multimodal.MultiModalDialog(...)`
   - Go：`NewMultiModalDialog(...)`
   - Android/HarmonyOS：构造后调用 `createConversation(params, callback)`
   - Linux C++：`CreateConversation(onMessage, onEventTrackMessage, user_data)`，销毁用 `DestroyConversation`
2. **start**：建立连接并启动会话，`onStarted` 回调返回 `dialogId`（后续续聊可用）。iOS 的 completion 返回真实建联结果，对话就绪以 `onConversationStarted` 为准。
3. **startSpeech → sendAudioData → stopSpeech**：Push2Talk 模式的收音流程；Tap2Talk/Duplex 持续调用 `sendAudioData` 即可。
4. **interrupt**：发送 RequestToSpeak 打断当前交互（Duplex 下也可直接语音打断）。
5. **localRespondingStarted / localRespondingEnded**：通知服务端本地 TTS 播放的开始与结束，用于状态同步。
6. **getDialogState**：查询状态机（IDLE / LISTENING / RESPONDING / THINKING 等）。
7. **stop**：结束当前会话。

完整接口签名参见 [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md)、[iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) 与 [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md)。

### VQA（图生文）

移动端 Demo 在音频交互模式下支持语音触发拍照意图（如说"拍照识别xxx"），随后：

- 上传照片到 OSS 等生成公共链接后送图片 URL；或
- 直接上传图片 base64 数据。HarmonyOS Demo 要求图片 ≤ 180KB。

音视频模式下通过外部采集输入图像序列，便于眼镜等 IoT 设备接入。

## License 计费模式（设备管控与鉴权）

Android/iOS 及嵌入式 C SDK 支持 License 计费，分两种托管模式（详见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)）：

- **半托管**：客户自有云服务负责设备管理与鉴权。设备端调用 `genRegisterReq` 生成注册签名 → 经自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写入设备信息 → `genGetTokenReq` / `getToken` 获取业务令牌。
- **全托管**：无自有云服务，由阿里云托管。设备端直接调用 `deviceRegister` 和 `getToken`。

两种模式均需先调用 `initialize(appId, appSecret, deviceName, callback)`，且需已在控制台创建应用并购买 License。

设备唯一标识（deviceName）注意事项：

- Android 统一通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取，内置多级降级策略：CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID，并兼容存量设备旧 ID。
- **FALLBACK_UUID 仅限测试环境**：卸载重装后标识变化，会导致重复注册和 Token 链路失效；生产环境应通过 `setCustomIdentity()` 注入稳定标识。
- iOS 通过 `DeviceInfoUtils.shared.getDeviceId()` 获取，持久化到 keychain。

> **注意**：iOS License 文档的 initialize 入参表将 deviceName 描述为"设备 WIFI MAC 或唯一序列号"，与正文推荐的 SDK 内置 `getDeviceId()` 获取方式表述不一致，建议统一使用 SDK 提供的接口以保证唯一性与兼容性。

## 错误处理

Android 端错误统一通过 `onErrorReceived` 回调，分两类（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 错误位置 | 判定特征 | 处理方式 |
| --- | --- | --- |
| 端侧错误 | header 中 `name=TaskFailed`（如 DNS 超时 status=315、401 status=301） | 不可恢复，需重新启动对话 |
| 云端不可恢复错误 | header 中 `event=task-failed`（如 InternalAsrError、TooManyInterrupt） | 需重新启动对话 |
| 云端可恢复错误 | payload.output 中 `event=Error`（如 InternalLLMError） | 对话自动切回 Listening，可继续交互 |

其他端可参考各自错误码文档；Linux C++ 通过 `ConvEvent.GetStatusCode()`（正常为 0 或 20000000）与 `GetErrorMessage()` 获取错误信息，问题定位建议使用 `dialog_id` + `round_id`。

## 限制与注意事项汇总

- 服务端接入仅支持 WebSocket；RTC 链路仅部分移动端 SDK（HarmonyOS/iOS）支持。
- Tap2Talk/Duplex 有 20 秒无音频上传的超时报错机制，客户端需保证持续送流。
- 短时间内频繁发送 RequestToSpeak/RequestToRespond 会触发 `TooManyInterrupt` 错误。
- Lite SDK 不含 AEC，Duplex 体验依赖自行集成回声消除。
- 移动端务必使用临时 API Key 方案；License 模式下 appSecret 由服务端安全下发。
- C SDK（RTOS）需按芯片平台选择对应 SDK 包，且必须先完成应用创建与配置。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)


