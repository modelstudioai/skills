# agent development multimodal sdk

百炼多模态交互开发套件（multimodal-dialog）提供覆盖服务端、移动端与嵌入式的实时多模交互 SDK，通过 WebSocket/RTC 链路对接千问大模型及后端 Agent，实现语音对话、图像识别（VQA）和音视频端到端交互。本文汇总各平台 SDK 的能力边界、关键参数、调用流程与限制，供开发者选型和接入参考。SDK 总入口见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)。

## SDK 体系与能力矩阵

| 类别 | SDK | 链路 | 交互能力 | 说明 |
| --- | --- | --- | --- | --- |
| 服务端 | Java / Python / Go | WebSocket | AudioOnly | 详见 [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) |
| 移动端 | Android / iOS / HarmonyOS | WebSocket（HarmonyOS 另支持 RTC） | AudioOnly + AudioAndVideo | 全功能版，内置录音/播放/AEC 相关模块 |
| 移动端轻量版 | Android Lite / iOS Lite | 仅 WebSocket | 仅 AudioOnly | 不含 AEC，Duplex 需自行集成回声消除 |
| IoT / 嵌入式 | Linux C++ SDK、C SDK（RTOS） | WebSocket | 音频为主 | C SDK 已适配安凯、博通、杰理、君正等多款芯片平台 |
| AOQ | AOQ SDK | Realtime API | — | 下载与接口参考 Realtime API 文档，见 [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) |

- **AudioOnly**：音频 + 文本对话；支持 VQA（图生文），通过语音"拍照识别 xxx"触发拍照意图后上传图片链接或 base64 数据。
- **AudioAndVideo**：客户端持续向服务端发送图像序列/视频帧，实现端到端音视频多模交互，适合眼镜等 IoT 设备外部采集接入。视频交互建议使用 Duplex 模式。

## 前提条件与关键参数

所有 SDK 接入前均需开通百炼实时多模交互应用，获取三个必要凭证：**Workspace ID**、**APP ID**、**API Key**。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 链路传 RTC 地址 |
| `api_key` | 是 | 百炼 API Key。移动端出于安全考虑，建议由服务端签发短时 Token 下发给客户端 |
| `workspace_id` | 是 | 百炼控制台业务空间 ID |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` | 视平台 | 链路模式（WebSocket / RTC），Android、iOS、HarmonyOS 需要 |
| `dialog_mode` | 是 | 交互模式：`push2talk` / `tap2talk` / `duplex` |
| `dialog_id` | 否 | 传入已有 dialog_id 可承接上下文继续对话；新对话传空 |

## 交互模式

三种模式的差异在 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 中描述最完整：

| 对比项 | Push2Talk | Tap2Talk | Duplex |
| --- | --- | --- | --- |
| 收音方式 | 长按说话/点击开始结束，按需上传音频 | 点击开始，持续上传，服务端 VAD 判断结束 | 持续上传，任意时刻可说话 |
| VAD 检测方 | 客户端 | 服务端 | 服务端 |
| 打断方式 | RequestToSpeak 消息 | RequestToSpeak 消息（不支持语音打断） | 语音打断 |
| 超时限制 | 无 | Listening 状态超过 20 秒不上传音频报错 | 任何状态超过 20 秒不上传音频报错 |

> **注意**：`startSpeech` 的适用模式在各文档中不一致——[Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) 标注"只需在 Push2Talk 模式下调用"，而 [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) 标注"push2talk/tap2talk 模式下调用"。接入时请以对应平台最新 Demo 为准。

## 音频格式

- **上行**：pcm（16k 采样率、16bit、单通道）和 opus。Linux C++ SDK 仅接受用户送入 pcm，opus 编码由 SDK 内部完成。
- **下行**：pcm 和 mp3；Linux C++ SDK 额外支持 opus（SDK 内部解码后以 pcm 交付）。
- 服务端 SDK 仅支持 WebSocket 传输协议。

## 使用方式

### 环境要求与安装

| SDK | 版本要求 | 集成方式 |
| --- | --- | --- |
| Java | dashscope-sdk-java ≥ 2.21.16 | Maven / Gradle |
| Python | Python ≥ 3.9 | pip 安装 dashscope |
| Go | Go ≥ 1.18 | 源码集成（下载 multimodal-go-sdk 压缩包） |
| Android | License 模式最低 Android 7.0（minSdkVersion 24） | aar 导入（convsdk、multimodal_dialog_sdk 等） |
| iOS | — | framework 导入（multimodal_dialog.framework） |
| HarmonyOS | — | har 依赖（@ali/convsdk、@ali/mmsdk） |
| Linux C++ | x86_64 / aarch64（gcc-arm-10.2 / 11.2） | tar.gz 包 |

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 正文要求 dashscope ≥ 1.24.2，但示例代码块写的是 `dashscope>=2.0.1`，两处版本号矛盾，建议安装较新版本并以 GitHub 示例仓库为准。

### 通用调用流程

各语言 SDK 接口高度一致，核心类为 `MultiModalDialog`（C++ 为 `Conversation`）：

1. **构造**：传入 url、workspace_id、app_id、dialog_mode 及回调对象。
2. **start**：建立连接并启动对话，`onStarted` 回调返回 `dialog_id`（用于续聊和问题定位）。
3. **startSpeech → sendAudioData → stopSpeech**：上传音频帧；startSpeech 需在 LISTENING 状态调用，stopSpeech 仅 Push2Talk 需要。
4. **interrupt**：发送 RequestToSpeak 打断当前交互（Push2Talk/Tap2Talk 场景）。
5. **localRespondingStarted / localRespondingEnded**：通知服务端本地 TTS 播放的开始与结束。
6. **getDialogState**：查询状态机（IDLE / LISTENING / RESPONDING / THINKING 等）。
7. **stop**：结束当前轮次对话。

移动端（Android/HarmonyOS）在 start 前多一步 `createConversation`（HarmonyOS 还须先 `setContext` 注入 UIAbilityContext）。完整示例参考各 SDK 压缩包内 Demo 及 [GitHub 示例代码](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。

### License 计费模式（设备管控与鉴权）

Android/iOS 及 C SDK 支持 License 计费，分两种托管模式（详见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)）：

- **半托管**：客户自有云服务负责设备管理。设备端调用 `genRegisterReq` 生成注册签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写入 → `genGetTokenReq` + 云端换取 → `getToken` 解签获得业务令牌。
- **全托管**：无自有云服务，直接调用 SDK 的 `deviceRegister` 和 `getToken`，由阿里云完成设备管理与鉴权。

初始化需 `appId`、`appSecret`、`deviceName`。**appSecret 为敏感凭证，禁止硬编码在客户端**，应由服务端运行时下发。

## 错误处理

Android 端错误统一经 `onErrorReceived` 回调，分两类（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

- **端侧错误**：header 中 `name=TaskFailed`（如 DNS 超时 status=315、401 鉴权失败 status=301），需重新启动对话。
- **云端错误**：
  - 错误在 **header**（`event=task-failed`，如 InternalAsrError、TooManyInterrupt）：不可恢复，需重连。
  - 错误在 **payload.output**（`event=Error`，如 InternalLLMError）：可恢复，对话自动切回 Listening，可继续交互。

## 限制和注意事项

- **Lite SDK 不含 AEC**：Android Lite / iOS Lite 使用 Duplex 模式必须自行集成回声消除算法，否则改用全功能移动端 SDK。
- **Lite SDK 仅支持 AudioOnly + WebSocket**，无视频交互能力。
- **20 秒音频超时**：Tap2Talk/Duplex 模式下持续上传音频是硬性要求，静默超时会导致连接报错。
- **VQA 图片大小**：HarmonyOS Demo 要求图片 ≤ 180KB（base64 或公共链接均可）。
- **设备唯一标识（Android License）**：统一通过 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()` 获取；降级策略为 CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID。**FALLBACK_UUID 仅限测试环境**，卸载重装后标识变化会导致重复注册和 Token 链路失效，生产环境应通过 `setCustomIdentity()` 注入稳定标识。`DeviceUUIDUtil.getAndroidId()` 已弃用。
- **iOS 建联结果判定**：新版 iOS SDK 的 `start` completion 返回真实建联结果，对话是否就绪以 `onConversationStarted` 回调为准，不要以 completion 成功作为对话就绪依据。
- **问题定位**：优先使用 `dialog_id` + `round_id`，而非 task_id。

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
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)


