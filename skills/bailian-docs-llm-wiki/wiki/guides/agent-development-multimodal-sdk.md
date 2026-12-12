# agent development multimodal sdk

百炼实时多模交互（MultiModalDialog）SDK 用于把语音、图像/视频流接入百炼多模态应用，实现端到端的实时对话与 Agent 能力调用（天气、音乐、新闻、VQA 等）。SDK 分为服务端（Java / Python / Go）、移动端与嵌入式（Android / iOS / HarmonyOS / Lite / Linux C++ / RTOS C）以及 AOQ 三大类，统一通过 WebSocket（部分平台支持 RTC）与 `wss://dashscope.aliyuncs.com/api-ws/v1/inference` 交互。整体入口与分类见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)。

## SDK 矩阵与选型

| 类别 | SDK | 版本 / 依赖 | 链路 | 交互能力 |
| --- | --- | --- | --- | --- |
| 服务端 | [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) | `dashscope-sdk-java >= 2.21.16` | WebSocket | 音频 + 文本 |
| 服务端 | [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) | Python ≥ 3.9，`dashscope` | WebSocket | 音频 + 文本 |
| 服务端 | [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) | Go ≥ 1.18，源码集成 | WebSocket | 音频 + 文本 |
| 移动端 | [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) | 1.0.6.10（aar） | WebSocket | AudioOnly / AudioAndVideo |
| 移动端 | [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) | 1.0.10（framework） | WebSocket / RTC | AudioOnly / AudioAndVideo |
| 移动端 | [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) | V1.4.13-V1.0.0（har） | WebSocket / RTC | AudioOnly / AudioAndVideo |
| 移动端精简 | [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) / [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) | 1.0.2 / 1.0.1 | WebSocket | 仅 AudioOnly，无 AEC |
| 嵌入式 | [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) | V1.4.13-02E（x86_64 / aarch64） | WebSocket | 音频，SDK 内置 opus 编解码 |
| 嵌入式 | [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) | v1.3.1，按芯片平台分包 | — | RTOS 设备，License 计费 |
| 其他 | [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) | 见 Realtime API 文档 | AOQ | 复用 multimodal-dialog 套件 |

选型建议：纯音频、包体敏感 → Lite；需要视频通话/图像序列 → 全功能移动端 SDK；眼镜等 IoT 设备 → HarmonyOS/Linux C++/C SDK；无 UI 的服务侧集成 → Java/Python/Go。

## 支持的功能与交互模式

### 交互模式

| 对比项 | Push2Talk | Tap2Talk | Duplex（全双工） |
| --- | --- | --- | --- |
| 收音方式 | 长按说话、抬起结束 | 点击开始，服务端判定结束 | 连接后任意时刻说话 |
| 音频上传 | 按需 | 持续 | 持续 |
| VAD 检测 | 客户端 | 服务端 | 服务端 |
| 打断 | `RequestToSpeak` 消息 | `RequestToSpeak` 消息 | 语音打断 |
| 超时约束 | — | Listening 状态超 20s 不上传音频报错 | 任何状态超 20s 不上传音频报错 |

超时约束来自 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) 的模式对比表，其他端行为一致。视频交互建议使用 Duplex。

### 音频格式

- 上行：pcm（16 kHz、16 bit、单通道）或 opus。Linux C++ SDK 只接受用户送入 pcm，opus 由 SDK 内部编码。
- 下行：pcm、mp3；Linux C++ SDK 额外支持 opus（SDK 内部解码后以 pcm 交付）。

### 图像与视频

- **VQA（图生文）**：音频模式下说“拍照识别 xxx”，服务端下发拍照意图，客户端上传图片公共链接（OSS）或 base64 数据。HarmonyOS Demo 明确限制单张图片 ≤ 180 KB。
- **音视频模式**：通过指令进入视频通话，客户端持续上传图像序列/视频帧，支持外部采集（便于眼镜等 IoT 设备接入）。

## 关键参数

所有 SDK 的前置条件一致：开通百炼实时多模交互应用，获取 **Workspace ID**、**APP ID**、**API Key**。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `url` | 是 | WebSocket 链路：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`；RTC 链路传 RTC 地址 |
| `api_key` | 是 | 百炼 API Key；移动端建议由服务端下发临时 API Key |
| `workspace_id` | 是 | 业务空间 ID（Go SDK 中标注为可选） |
| `app_id` | 是 | 控制台创建的应用 ID |
| `chain_mode` | 是 | `WebSocket` / `RTC`（平台支持情况见上表） |
| `dialog_mode` | 是 | `PUSH2TALK` / `TAP2TALK` / `DUPLEX` |
| `dialog_id` | 否 | 传入则承接上下文继续对话；新会话传空 |
| `model` | 否 | 指定模型 |

> **注意**：[Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) 的关键参数表把 `chain_mode` 固定写为 `WebSocket`，而 iOS / HarmonyOS 文档的 `ChainMode` 支持 `RTC`（LiveAI 视频通话）。Android 侧 RTC 支持情况以实际 SDK 版本为准。

> **注意**：HarmonyOS 文档明确 `apiKey` 通过 `start` / `startTwo` 传入，**不属于** `MultiModalRequestParam`；iOS 同样在 `start(apiKey:params:completion:)` 中传入。Java/Python/Go 则在构造或参数对象中传入，跨端移植时不要照搬参数位置。

## 使用方式

### 通用调用流程

1. 构造对话对象（传入 url / workspaceId / appId / mode / chainMode），注册回调。
2. `start()` 建连并启动会话，`onStarted` 回调返回 `dialog_id`（用于续聊与问题定位）。
3. `startSpeech()` → `sendAudioData()` → `stopSpeech()` 上传音频（调用时机依模式而定）。
4. 接收回调：状态变更、ASR/LLM 文本、TTS 二进制音频。
5. 播放 TTS 前后调用 `localRespondingStarted()` / `localRespondingEnded()`，供服务端做打断与状态管理。
6. 需要打断时调用 `interrupt()`（发送 `RequestToSpeak`）。
7. `stop()` 结束会话；`getDialogState()` 查询状态（IDLE / LISTENING / RESPONDING）。

### 服务端示例

Java（Maven）：

```xml
<dependency>
  <groupId>com.alibaba</groupId>
  <artifactId>dashscope-sdk-java</artifactId>
  <version>2.21.16</version>
</dependency>
```

Python：

```bash
pip install "dashscope>=2.0.1"
```

```python
dialog = MultiModalDialog(workspace_id, app_id, request_params,
                          multimodal_callback, api_key=api_key)
dialog.start(dialog_id=None)
```

> **注意**：[Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) 正文写“版本号 >= 1.24.2”，而同页代码块为 `dashscope>=2.0.1`，两处不一致。建议按代码块的 2.x 版本安装，多模态接口位于 `dashscope.multimodal` 命名空间下。

Go 为源码集成，下载 `multimodal-go-sdk` 压缩包后参考其中 `examples`；构造函数为 `NewMultiModalDialog(requestParams, callback, appID, workspaceID, url, apiKey, dialogID, model)`。

### 移动端要点

- **Android**：引入 `convsdk-release_*.aar`、`multimodal_dialog_sdk.aar`，License 模式另需 `multimodal_dialog_tongyimetathings.aar`；依赖 okhttp/okio/logging-interceptor。Demo 中 `TYAudioRecorder`（录音）与 `AudioPlayer`（播放）可替换为自有实现。
- **iOS**：`multimodal_dialog.framework` + License 用 `MultimodalDialogTongyiMetathings.framework`。`start` 的 `completion` 返回真实建联结果，**对话是否就绪以 `onConversationStarted` 为准**。
- **HarmonyOS**：以 har 接入 `@ali/convsdk`、`@ali/mmsdk`；调用 `createConversation` 前**必须**先 `setContext(UIAbilityContext)`。
- **Lite SDK**：仅 WebSocket + AudioOnly；Duplex 需自行集成 AEC，Lite 包不提供该模块，否则请改用全功能 SDK。

### License 计费模式

参见 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) 与 [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md)。前提：控制台已创建应用并购买 License。

- **全托管**（无自有云）：设备端 `initialize` → `deviceRegister` → `getToken` → 业务交互。
- **半托管**（有自有云）：`genRegisterReq` 生成签名 → 自有云端（集成 POP SDK）注册 → `writeDeviceInfo` 写回 → `genGetTokenReq` → 云端换 token → `getToken` 解签。
- `initialize` 入参：`appId`、`appSecret`、`deviceName`、`InitCallBack`。Android 要求 `minSdkVersion ≥ 24`（Android 7.0）。
- 设备标识：Android 统一用 `DeviceIdentityManager.getInstance().getDeviceIdentity(context).getId()`，降级顺序为 CUSTOM → MEDIA_DRM → ANDROID_ID → FALLBACK_UUID；`DeviceUUIDUtil.getAndroidId()` 已弃用。iOS 用 `DeviceInfoUtils.shared.getDeviceId()`（持久化到 keychain）。

> **注意**：iOS License 文档的参数表仍把 `deviceName` 描述为“设备 WIFI MAC 或唯一序列号”，与同文“SDK 已封装唯一标识生成逻辑（`DeviceInfoUtils.shared.getDeviceId()`）”的说明不一致。请优先使用 SDK 提供的获取接口，避免自行拼装 MAC 导致重复注册。

## 错误处理

Android 侧全部错误通过 `onErrorReceived(TYError)` 回调，解析 JSON 后按位置区分（详见 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)）：

| 错误位置 | 判定字段 | 含义 | 处理 |
| --- | --- | --- | --- |
| `header.name == "TaskFailed"` | `status` / `status_text` | 端侧错误（DNS 超时、401 等） | 重启对话 |
| `header.event == "task-failed"` | `error_code` / `error_message` | 服务端不可恢复错误（如 `InternalAsrError`、`TooManyInterrupt`） | 重启对话 |
| `payload.output.event == "Error"` | `error_code` / `error_name` | 服务端可恢复错误（如 `InternalLLMError`） | 自动回到 Listening，可继续 |

Linux C++ SDK 通过 `ConvEvent.GetStatusCode()` 判定（正常为 `0` 或 `20000000`），定位问题建议使用 `dialog_id` + `round_id` 而非 `task_id`。

## 限制和注意事项

- **密钥安全**：移动端严禁硬编码或持久化永久 API Key，应由服务端生成临时 API Key 下发；License 模式的 `appSecret` 同样禁止硬编码在客户端，防止 APK 反编译泄露。
- **状态机约束**：`startSpeech()` 必须在 LISTENING 状态调用；`stopSpeech()` 仅 Push2Talk 需要。
- **打断频率**：短时间内发送过多 `RequestToRespond` / `RequestToSpeak` 会触发 `TooManyInterrupt` 并导致任务失败。
- **持续上传**：Tap2Talk / Duplex 下 20 秒无音频上传即报错，静音期也需送静音帧。
- **设备标识稳定性**：Android `FALLBACK_UUID` 仅供测试，卸载重装后标识变化会导致重复注册与 Token 链路失效；生产环境应通过 `setCustomIdentity()` 注入稳定标识。
- **续聊**：`dialog_id` 由 `onStarted` 返回，传入构造函数或 `start()` 才能承接上下文。
- **平台差异**：Lite SDK 无 AEC、无视频；C SDK 按芯片平台分包（安凯、翱捷、博流、海思、恒玄、杰理、君正等），需先完成应用创建与配置并确认 License 计费。

> **注意**：Java SDK 文档写 `startSpeech` / `stopSpeech` “只需要在 Push2Talk 模式下调用”，而 iOS 文档写 `startSpeech` 需在 “push2talk/tap2talk 模式下调用”。Tap2Talk 下是否需要显式 `startSpeech` 各端描述不一致，接入时以对应平台 SDK 的实际状态机回调为准。

> **注意**：Android / iOS / Linux SDK 下载页标注的更新时间为 2026-12-09，Lite SDK 包仍为 2025 年版本，功能（如 RTC、视频模式、设备标识策略）在全功能版与 Lite 版之间存在代差，集成前请核对所下载包的实际版本与接口签名。

## 来源文档

- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-python)
- [移动端 SDK](../../raw/_short/multimodal-mobile-sdk-dd5c766b791f2b8e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-mobile-sdk)
- [Android SDK](../../raw/_short/multimodal-android-sdk-a8974783d55cf830.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-android-sdk)
- [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android)
- [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-android)
- [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md) · [官网](https://help.aliyun.com/zh/model-studio/android-error-code-and-error-handling)
- [iOS SDK](../../raw/_short/multimodal-ios-sdk-537b6db1e4b3b50a.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-ios-sdk)
- [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md) · [官网](https://help.aliyun.com/zh/model-studio/server-go-sdk)
- [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios)
- [使用 License 模式接入 iOS SDK](../../raw/_short/multimodal-license-ios-6b1142e2b7abe32e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-license-ios)
- [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-harmonyos)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)


