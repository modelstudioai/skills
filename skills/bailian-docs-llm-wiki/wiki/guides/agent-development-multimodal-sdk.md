# agent development multimodal sdk

百炼多模态交互开发套件（multimodal-dialog）提供覆盖服务端、移动端与嵌入式设备的 MultiModalDialog SDK，用于接入千问大模型的端到端实时音视频交互能力（语音对话、VQA 图生文、视频通话）。各端 SDK 统一基于 WebSocket（部分平台额外支持 RTC）与 `wss://dashscope.aliyuncs.com/api-ws/v1/inference` 通信，接口语义基本一致：创建对话 → start → 上传音频 → 接收回调 → stop。本页汇总 SDK 选型、关键参数、交互模式、调用流程与已知限制。

## SDK 矩阵与选型

入口见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)，分为服务端、移动端、AOQ 三大类。

| 类别 | SDK | 环境/版本要求 | 链路 | 交互能力 |
| --- | --- | --- | --- | --- |
| 服务端 | Java | dashscope-sdk-java >= 2.21.16（Maven/Gradle） | WebSocket | AudioOnly |
| 服务端 | Python | Python >= 3.9，dashscope（pip） | WebSocket | AudioOnly |
| 服务端 | Go | Go >= 1.18，源码包集成 | WebSocket | AudioOnly |
| 移动端 | Android 全功能 | aar：convsdk / multimodal_dialog_sdk / tongyimetathings，1.0.6.10 | WebSocket | AudioOnly + AudioAndVideo |
| 移动端 | iOS 全功能 | multimodal_dialog.framework，1.0.10 | WebSocket / RTC | AudioOnly + AudioAndVideo |
| 移动端 | HarmonyOS | har：`@ali/convsdk`、`@ali/mmsdk`，V1.4.13-V1.0.0 | WebSocket / RTC | AudioOnly + AudioAndVideo |
| 移动端 | Android Lite / iOS Lite | 1.0.2 / 1.0.1 | 仅 WebSocket | 仅 AudioOnly，不含 AEC |
| 嵌入式 | Linux C++ | x86_64 / aarch64（gcc-arm 10.2、11.2），V1.4.13-02E | WebSocket | 音频（含 opus 编解码） |
| 嵌入式 | C SDK（RTOS） | v1.3.1，按芯片平台分包（杰理、君正、博流、海思等） | WebSocket | 音频，License 计费 |
| 其他 | AOQ SDK | 参考 Realtime API 文档 | AOQ | 见 Realtime API |

- 服务端三端详见 [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) 下的 [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md)、[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md)、[Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md)。
- 需要视频/图像序列输入（如 AI 眼镜）时选全功能移动端 SDK 或 Linux C++ SDK；Lite SDK 仅音频，且 Duplex 需自行集成回声消除（AEC），见 [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md)。
- AOQ 接入的鉴权与建连步骤独立，参见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md)。

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 正文写"dashscope 版本号 >= 1.24.2"，但同页安装代码块为 `dashscope>=2.0.1`，两者不一致。建议按较新的 2.x 版本安装并以实际 SDK 发布说明为准。

## 前提条件与关键参数

所有 SDK 均需先在百炼控制台开通实时多模交互应用，获取 **Workspace ID**、**APP ID**、**API Key**（C SDK 还需完成应用创建与配置）。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 链路传 RTC 地址 |
| `api_key` / `apiKey` | 是 | 百炼 API Key；移动端强烈建议使用服务端下发的临时 API Key |
| `workspace_id` | 是 | 业务空间 ID |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` / `chainMode` | 是（移动端） | `WebSocket` / `RTC`（Android 全功能文档固定为 WebSocket） |
| `dialogMode` / `mode` | 是（移动端） | `push2talk` / `tap2talk` / `duplex` |
| `dialog_id` | 否 | 传入则承接上下文继续对话；`on_started` 回调会返回新的 dialog_id |
| `model` | 否 | 服务端 SDK 可指定模型 |

参数传入位置各端不同：Android/HarmonyOS 在构造函数传 `url/chainMode/workspaceId/appId/dialogMode`，`apiKey` 在 `start`（HarmonyOS 还有 `startTwo`）传入，**不属于** `MultiModalRequestParam`；Java 服务端统一封装在 `MultiModalRequestParam`；Python/Go 在 `MultiModalDialog` / `NewMultiModalDialog` 构造时传入。详见 [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) 与 [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md)。

> **注意**：移动端禁止在客户端硬编码或存储永久 API Key。由应用服务端保存永久 Key 并生成临时 API Key 下发客户端。License 模式的 `appSecret` 同样不得硬编码在 APK 中。

## 交互模式

三种模式的差异（以 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 的对比表最完整）：

| 对比项 | push2talk | tap2talk | duplex |
| --- | --- | --- | --- |
| 类型 | 客户端控制（长按说话/点击开始结束） | 点击开始，服务端判定结束 | 全双工 |
| 音频上传 | 按需 | 持续；Listening 状态超 20s 不上传报错 | 持续；任何状态超 20s 不上传报错 |
| VAD 检测 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息 | 语音打断 |
| 典型场景 | 按键说话 | 自动断句、不支持语音打断 | 随时说话打断，视频交互推荐 |

## 音视频格式

- **上行**：pcm（16 kHz、16 bit、单通道）与 opus。Linux C++ SDK 只接受用户送入 pcm，opus 由 SDK 内部编码。
- **下行**：服务端与移动端为 pcm、mp3；[Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) 额外支持 opus（SDK 内部解码后以 pcm 交付）。
- **视频**：AudioAndVideo 模式下由客户端持续发送图像序列/视频帧（支持外部采集，便于眼镜类 IoT 设备）。
- **VQA（图生文）**：音频模式下说"拍照识别 xxx"触发拍照意图，随后上传图片公网链接或 base64；HarmonyOS Demo 限制单图 ≤ 180 KB。

> **注意**：下行格式在不同文档中不一致——服务端 SDK 只列 pcm/mp3，Linux C++ SDK 列出 pcm/mp3/opus。跨端复用播放逻辑时按各自 SDK 文档实现。

## 通用调用流程与接口

各语言方法名基本一一对应（Python/Java 小驼峰或下划线，Go 大驼峰，C++ 为 `CreateConversation`/`DestroyConversation`）：

1. **构造**：`MultiModalDialog(...)` / `NewMultiModalDialog(...)`，传入参数与回调对象。HarmonyOS 需先 `setContext(UIAbilityContext)`，再 `createConversation`；Android/Lite 为 `createConversation(params, callback)`。
2. **start**：建立 WebSocket 并发送启动请求，回调 `on_started` / `OnStarted` 返回 `dialog_id`。
3. **startSpeech**：仅在 **LISTENING** 状态调用，通知开始上传音频。
4. **sendAudioData**：发送音频帧（Java `ByteBuffer`、Python `bytes`、Go `[]byte`、iOS 指针+长度）。
5. **stopSpeech**：结束本轮音频上传。
6. **interrupt**：发送 RequestToSpeak 打断当前输出，返回 RequestAccepted。
7. **localRespondingStarted / localRespondingEnded**：上报本地 TTS 播放起止，用于状态同步。
8. **stop**：结束当前轮次对话；**getDialogState**：查询状态（IDLE / LISTENING / RESPONDING / THINKING 等）。

> **注意**：`startSpeech` / `stopSpeech` 的适用模式描述不一致：[Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) 写"只需在 Push2Talk 模式下调用"，而 [iOS SDK 集成指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk/multimodal-mobile-sdk/multimodal-sdk-ios-sdk.md) 写 push2talk/tap2talk 均需调用 `startSpeech`、仅 push2talk 需 `stopSpeech`。以所用平台文档为准。

> **注意**：iOS 全功能 SDK 的 `start` completion 语义已更新为返回真实建联结果（失败回调 false 并带错误），对话就绪以 `onConversationStarted` 为准；[iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) 仍只描述 `onConversationStarted`。不要以 completion 成功作为可发送音频的依据。

## License 计费模式（设备鉴权）

Android/iOS 需在多模态 SDK 之外集成 License SDK（`multimodal_dialog_tongyimetathings.aar` / `MultimodalDialogTongyiMetathings.framework`），使用前须在控制台创建应用并购买 License。Android 最低支持 Android 7.0（`minSdkVersion 24`）。

两种托管模式（见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)、[使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md)）：

- **全托管**（无自有云）：设备端 `initialize` → `deviceRegister` → `getToken` → 业务交互。
- **半托管**（有自有云）：`initialize` → `genRegisterReq` 取签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写回 → `genGetTokenReq` 取签名 → 云端换 token → `getToken` 解签得到业务令牌。

`initialize` 入参：`appId`、`appSecret`、`deviceName`、`InitCallBack`（`success()` / `fail(ResultError)`）。`genRegisterReq` 还需 `payMode`（`PAYG` / `LICENSE`）、`reqNonce`（26 位随机串）、`requestTime`。

**设备标识（Android）**：统一通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取，内置历史兼容逻辑。生成优先级：CUSTOM（`setCustomIdentity`）→ MEDIA_DRM → ANDROID_ID → FALLBACK_UUID。`DeviceUUIDUtil.getAndroidId()` 已弃用。

> **注意**：`FALLBACK_UUID` 仅供测试，卸载重装后标识变化会导致重复注册与 Token 链路失效；生产环境检测到该 source 应注入稳定标识或提示设备不兼容。

> **注意**：iOS License 文档中 `deviceName` 说明存在冲突——正文要求用 `DeviceInfoUtils.shared.getDeviceId()`（keychain 持久化），而入参表仍写"使用设备 WIFI MAC 或唯一序列号"。iOS 无法稳定获取 MAC，建议按正文使用 SDK 接口。

## 错误处理

Android 所有错误经 `onErrorReceived(TYError)` 回调，需区分端侧与云端（见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 错误位置 | 判定 | 处理方式 |
| --- | --- | --- |
| `header.name == "TaskFailed"` | 端侧错误（DNS 超时、401 等，status 51/315/301） | 重启对话 |
| `header.event == "task-failed"` | 云端不可恢复错误（如 `InternalAsrError`、`TooManyInterrupt`） | 重启对话 |
| `payload.output.event == "Error"` | 云端可恢复错误（如 `InternalLLMError`） | 自动回到 LISTENING，可继续 |

Linux C++ 通过 `ConvEvent::GetStatusCode()`（正常 0 或 20000000）与 `GetErrorMessage()` 判定；定位问题建议携带 `dialog_id` 与 `round_id`，而非 `task_id`。

## 限制与注意事项

- 服务端 SDK **仅支持 WebSocket**，不支持 RTC；RTC 仅 iOS/HarmonyOS 全功能 SDK 的视频链路可用。
- Lite SDK 不含 AEC，Duplex 需自行集成，否则改用全功能 SDK。
- tap2talk/duplex 存在 **20 秒无音频上传即报错** 的约束，需保证持续送流或及时结束会话。
- 短时间内频繁发送 `RequestToSpeak` / `RequestToRespond` 会触发 `TooManyInterrupt` 并导致任务失败，打断需做节流。
- `startSpeech` 必须在 LISTENING 状态调用；上下文续聊需回传 `on_started` 返回的 `dialog_id`。
- License 模式下 `deviceName` 必须唯一且稳定，`appSecret` 由服务端运行时下发。
- 嵌入式 C SDK 按芯片平台分包（当前 v1.3.1），需下载对应厂商/型号包，不可跨平台复用。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)


