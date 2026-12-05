# agent development multimodal sdk

百炼多模态交互开发套件（multimodal-dialog）提供覆盖服务端、移动端与嵌入式设备的实时多模交互 SDK，通过 WebSocket 链路与千问大模型及后端 Agent 对接，实现语音对话、图像识别（VQA）和音视频端到端交互。所有平台 SDK 共享统一的交互模式（Push2Talk / Tap2Talk / Duplex）和核心接口设计（初始化 → start → 音频收发 → stop），开发者可按目标运行环境选择对应语言/平台的实现。SDK 体系总览见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)。

## SDK 矩阵与选型

| 类别 | SDK | 运行环境 / 版本要求 | 链路能力 |
| --- | --- | --- | --- |
| 服务端 | Java SDK | dashscope-sdk-java ≥ 2.21.16（Maven/Gradle） | WebSocket，AudioOnly |
| 服务端 | Python SDK | Python ≥ 3.9，dashscope pip 包 | WebSocket，AudioOnly |
| 服务端 | Go SDK | Go ≥ 1.18，源码集成（zip 下载） | WebSocket，AudioOnly |
| 移动端 | Android SDK | AAR 集成，当前版本 1.0.6.9 | WebSocket，AudioOnly + AudioAndVideo |
| 移动端 | iOS SDK | framework 集成，当前版本 1.0.9.1 | WebSocket，AudioOnly + AudioAndVideo |
| 移动端 | HarmonyOS SDK | HAR 集成，V1.4.9-V1.0.0 | WebSocket + RTC（LiveAI 视频通话） |
| 移动端 | Android Lite SDK | AAR，1.0.2 | 仅 WebSocket，仅 AudioOnly |
| 移动端 | iOS Lite SDK | DashscopeLite.framework，1.0.1 | 仅 WebSocket，仅 AudioOnly |
| 嵌入式/IoT | Linux C++ SDK | Linux x86_64 / aarch64（gcc-arm-10.2 / 11.2） | WebSocket，opus 编解码由 SDK 内部完成 |
| 嵌入式/IoT | C SDK（RTOS） | v1.3.1，已适配安凯 V500、博流 BL616CL、杰理 AC7911、君正等多款芯片 | License 计费接入，全托管/半托管 |
| 其他 | AOQ SDK | 参考 Realtime API 文档 | 鉴权建连走 AOQ 接入流程 |

服务端三语言 SDK 入口分别为 [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md)、[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 和 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md)，接口命名一一对应（如 `sendAudioData` / `send_audio_data` / `SendAudioData`）。

> **注意**：Python SDK 文档中版本号存在矛盾——正文要求 dashscope ≥ 1.24.2，但安装示例代码块写的是 `dashscope>=2.0.1`。建议以较新版本为准并在实际环境中验证。

## 前提条件与关键参数

所有 SDK 接入前需开通百炼实时多模交互应用，并获取三个必要凭证：**Workspace ID**、**APP ID**、**API Key**。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；HarmonyOS RTC 链路传 RTC 地址 |
| `api_key` | 是 | 百炼 API Key。移动端建议由服务端签发短时 Token 下发给客户端，避免长期密钥泄露 |
| `workspace_id` | 是 | 百炼管控台业务空间 ID |
| `app_id` | 是 | 管控台创建的应用 ID |
| `dialog_mode` | 是 | `push2talk` / `tap2talk` / `duplex` |
| `chain_mode` | 移动端 | `WebSocket`（HarmonyOS 另支持 `RTC`） |
| `dialog_id` | 否 | 传入已有 dialog_id 可承接上下文继续对话；新对话传空 |
| `model` | 否 | 服务端 SDK 可选指定模型 |

## 交互模式

三种模式的差异在 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 文档中有最完整的对比：

| 对比项 | Push2Talk | Tap2Talk | Duplex |
| --- | --- | --- | --- |
| 收音方式 | 长按说话/点击开始结束，客户端控制 | 点击开始，服务端 VAD 判断结束 | 全双工，任意时刻可说话 |
| 音频上传 | 按需 | 持续（Listening 状态超 20 秒不上传即报错） | 持续（任何状态超 20 秒不上传都报错） |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息 | 语音打断 |
| 适用场景 | 按键说话类交互 | 自动检测语音活动，不支持语音打断输出 | 自然对话；**视频交互建议使用此模式** |

## 音频格式

- **上行**：pcm（16k 采样率、16bit、单通道）和 opus。Linux C++ SDK 只接受用户送入 pcm，opus 编码由 SDK 内部完成。
- **下行**：pcm 和 mp3；Linux C++ SDK 额外支持 opus 下行（SDK 内部解码后以 pcm 交付）。
- 服务端接入方式仅支持 WebSocket 传输协议。

## 核心接口与调用流程

各平台 SDK 的接口高度一致，典型调用序列：

1. **构造 `MultiModalDialog`**：传入 url、workspace_id、app_id、dialog_mode 等全局参数，设置回调对象。
2. **`start()`**：建立 WebSocket 连接并启动对话，`onStarted` 回调返回 `dialogId`（用于后续续聊和问题定位）。
3. **`startSpeech()`**：通知服务端开始上传音频，**必须在 Listening 状态调用**，主要用于 Push2Talk 模式。
4. **`sendAudioData()`**：持续发送音频帧（Java 为 `ByteBuffer`，Python 为 `bytes`，Go 为 `[]byte`，iOS 为指针+长度）。
5. **`stopSpeech()`**：结束音频上传，仅 Push2Talk 模式需要调用。
6. **`interrupt()`**：请求打断当前模型输出，服务端返回 RequestAccepted。
7. **`localRespondingStarted()` / `localRespondingEnded()`**：通知服务端本地 TTS 播放的开始与结束，用于状态同步。
8. **`stop()`**：结束当前轮次对话。
9. **`getDialogState()`**：查询当前状态（IDLE / LISTENING / RESPONDING 等枚举）。

> **注意**：`startSpeech` 的适用模式在各文档中描述不一致——Java/Go 文档写"只需在 Push2Talk 模式下调用"，而 [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) 写"push2talk/tap2talk 模式下调用"。接入时请以目标平台 SDK 的实际行为为准。

移动端（Android/HarmonyOS/Lite）在构造之后还需先调用 `createConversation(params, callback)` 创建会话再 `start(apiKey)`；HarmonyOS 额外要求在 `createConversation` 前先调用 `setContext(UIAbilityContext)`。Linux C++ SDK 使用 `CreateConversation` / `DestroyConversation` 静态接口，事件通过 `ConvEvent` 回调透出（含 `GetDialogId`、`GetRoundId`、二进制音频数据等）。

## 移动端特有能力

- **AudioAndVideo 模式**：全功能 Android/iOS/HarmonyOS SDK 支持在交互中通过指令进入视频通话模式，客户端持续发送图像序列，适合眼镜等 IoT 设备的外部采集接入。详见 [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md)。
- **VQA（图生文）**：音频模式下语音说"拍照识别xxx"触发拍照意图，随后上传图片公共链接或 base64 数据完成单图识别对话。HarmonyOS 文档明确图片限制 ≤ 180KB。
- **Lite SDK 取舍**：仅 WebSocket + AudioOnly，包体更小，但 **Duplex 模式需自行集成回声消除（AEC）算法**，Lite SDK 不提供该模块；需要开箱即用全双工请使用全功能 SDK。参见 [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md)。

## License 计费模式接入

Android/iOS/C SDK 支持 License 计费，需额外集成 License SDK（Android 最低支持 API 24），分两种托管模式：

- **全托管**：无自有云服务，由阿里云管理设备。设备端直接调用 `deviceRegister` → `getToken`。
- **半托管**：客户自有云端负责设备管理。设备端 `genRegisterReq` 生成签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写回 → `genGetTokenReq` → 云端换 token → `getToken` 解签后用于业务交互。

关键约束（详见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)）：

- `appSecret` 为敏感凭证，禁止硬编码在客户端，应由服务端运行时下发。
- deviceName 统一通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取，标识生成采用 CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID 多级降级策略。**FALLBACK_UUID 仅限测试环境**，卸载重装后标识变化会导致重复注册和 Token 链路失效。

> **注意**：iOS License 文档中 deviceName 仍描述为"使用设备 WIFI MAC 或唯一序列号"，与 Android 新版统一由 `DeviceIdentityManager` 生成的策略不一致，iOS 侧应优先使用 `DeviceInfoUtils.shared.getDeviceId()`（keychain 持久化）保证唯一性。

## 错误处理

Android 端错误统一通过 `onErrorReceived` 回调，分两类（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 错误位置 | 判定条件 | 处理方式 |
| --- | --- | --- |
| 端侧错误 | header 中 `name == "TaskFailed"`（如 DNS 超时 status=315、401 status=301） | 不可恢复，需重新启动对话 |
| 云端不可恢复错误 | header 中 `event == "task-failed"`（如 InternalAsrError、TooManyInterrupt） | 需重新启动对话 |
| 云端可恢复错误 | payload.output 中 `event == "Error"`（如 InternalLLMError） | 对话自动切回 Listening，可继续执行 |

常见坑：短时间内频繁发送 RequestToSpeak/RequestToRespond 会触发 `TooManyInterrupt`，打断逻辑需做节流。

## 限制与注意事项汇总

- 服务端 SDK 仅支持 WebSocket，不支持 RTC；RTC 链路目前仅 HarmonyOS SDK 文档明确支持。
- Tap2Talk/Duplex 模式有 20 秒音频上传超时限制，静音场景需持续送帧（如静音 pcm）。
- 移动端不要将长期 API Key 打包进客户端，使用短时 Token 方案。
- 问题定位建议使用回调中的 `dialog_id` 和 `round_id`，而非 task_id。
- AOQ SDK 的下载与接口参考位于 Realtime API 文档体系，鉴权建连步骤见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) 引用的 AOQ 接入文档，与本文 WebSocket 直连流程不同。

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


