# agent development multimodal sdk

百炼平台提供覆盖服务端、移动端及嵌入式设备的实时[多模态交互](../concepts/multimodal-interaction.md) SDK，支持语音、视频及图像的多模态对话能力。开发者可通过 Java、Python、Go、Android、iOS、HarmonyOS 等多种语言接入，实现 Push2Talk、Tap2Talk 和 Duplex（全双工）三种交互模式。本文档汇总各端 SDK 的核心功能、关键参数配置及安全最佳实践。

## 支持的模型与功能

[多模态交互](../concepts/multimodal-interaction.md) SDK 基于阿里云千问大模型及后端 Agent 服务，主要支持以下核心能力：

*   **多模态输入**：支持音频（PCM/Opus）、视频帧序列及静态图像（Base64/OSS链接）作为输入。
*   **多模态输出**：支持 TTS 音频流（PCM/MP3）及文本回复。
*   **Agent 集成**：通过对接后端多种 Agent，支持天气查询、音乐播放、新闻获取等垂直领域能力 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)。
*   **VQA（图生文）**：在音频交互模式下，支持通过语音指令触发拍照或上传图片，进行视觉问答。

## 关键参数与交互模式

### 通用鉴权参数
所有 SDK 接入均需从百炼控制台获取以下三个必要参数：
1.  **Workspace ID**：业务空间 ID。
2.  **APP ID**：在管控台创建的应用 ID。
3.  **API Key**：用于服务端鉴权的密钥。

> **注意**：移动端严禁在客户端代码中硬编码永久 API Key。建议优先使用[服务端代理接入](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md)方案，或由服务端生成临时 API Key 下发给客户端，以降低密钥泄漏风险。

### 交互模式说明
SDK 统一支持以下三种交互模式，不同模式对音频上传策略和 VAD（语音活动检测）机制有不同要求：

| 模式 | 描述 | 音频上传方式 | VAD 检测方 | 打断方式 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Push2Talk** | 按键说话 | 按需（开始/结束需手动调用接口） | 客户端 | RequestToSpeak 消息 | 对讲机式交互，用户控制严格 |
| **Tap2Talk** | 点击说话 | 持续上传 | 服务端 | RequestToSpeak 消息 | 自动判断说话结束，但不支持语音打断模型输出 |
| **Duplex** | 全双工 | 持续上传 | 服务端 | 语音打断 | 自然对话，支持随时插话，视频交互推荐此模式 |

*注：Duplex 模式在 Lite SDK 中需自行集成回声消除算法（AEC），全功能移动端 SDK 已内置该模块 [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md)。*

### 音频格式规范
服务端及移动端 SDK 均通过 WebSocket 协议传输数据，音频格式限制如下：
*   **上行（用户输入）**：支持 PCM（16k 采样率, 16bit, 单通道）和 Opus 格式。
*   **下行（模型输出）**：支持 PCM 和 MP3 格式。部分 C++ SDK 内部会自动解码 Opus 为 PCM [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md)。

## 使用方式

### 1. 服务端 SDK (Java/Python/Go)
适用于后端服务集成，直接通过 WebSocket 连接百炼推理服务。

*   **Java SDK**：依赖 `dashscope-sdk-java` (>= 2.21.16)。核心类为 `MultiModalDialog`，需实现 `MultiModalDialogCallback` 处理事件回调 [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md)。
*   **Python SDK**：依赖 `dashscope` (>= 2.0.1)。入口类为 `dashscope.multimodal.MultiModalDialog`，初始化时需传入 `workspace_id`, `app_id`, `api_key` 及回调对象 [Python SDK](../../raw/_short/multimodal-sdk-python-efed5989ddbcf2bc.md)。
*   **Go SDK**：需下载源码包集成。主函数为 `NewMultiModalDialog`，支持自定义 URL 和回调处理 [Go SDK](../../raw/_short/server-go-sdk-552b17c9767a6b6f.md)。

**典型调用流程：**
1.  初始化 Dialog 对象，设置参数和回调。
2.  调用 `start()` 建立连接，等待 `onStarted` 回调获取 `dialogId`。
3.  根据模式调用 `startSpeech()` -> `sendAudioData()` -> `stopSpeech()`。
4.  接收服务端返回的 TTS 音频和文本结果。
5.  如需打断，调用 `interrupt()`。
6.  会话结束调用 `stop()`。

### 2. 移动端 SDK (Android/iOS/HarmonyOS)
适用于 App 端集成，提供更丰富的 UI 组件支持和设备管理功能。

*   **Android SDK**：最低支持 Android 7.0 (API 24)。通过 AAR 包引入，支持 License 计费模式下的设备注册与 Token 获取 [Android SDK 集成指南](../../raw/_short/multimodal-sdk-android-5c6fac2dfb609de2.md)。
*   **iOS SDK**：通过 Framework 引入，支持 Swift/Objective-C。初始化时指定 `ChainMode` (WebSocket/RTC) 和 `DialogMode` [iOS SDK 集成指南](../../raw/_short/multimodal-sdk-ios-bd0f44b428b2bbe2.md)。
*   **HarmonyOS SDK**：通过 HAR 包引入，需先调用 `setContext` 设置应用上下文，再创建对话实例 [HarmonyOS SDK 实时多模交互接口](../../raw/_short/multimodal-sdk-harmonyos-92fa78282ea66064.md)。

### 3. 嵌入式与轻量级 SDK
*   **C SDK (RTOS)**：针对安凯、海思、博通等特定硬件芯片适配，支持全托管和半托管 License 模式，适合 IoT 设备 [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md)。
*   **Lite SDK**：Android/iOS 提供的精简版 SDK，仅支持 WebSocket 链路和 AudioOnly 模式，不包含 RTC 视频通话及部分高级音频处理模块。

## 限制和注意事项

1.  **传输协议限制**：服务端接入目前仅支持 WebSocket 协议。移动端全功能 SDK 支持 WebSocket 和 RTC 两种链路，其中 RTC 主要用于低延迟音视频通话场景。
2.  **错误处理机制**：
    *   **端侧错误**：如网络超时、DNS 解析失败，通常表现为 `TaskFailed` 状态码，需重新建立连接。
    *   **云端错误**：分为不可恢复错误（Header 中携带 `task-failed`，需重连）和可恢复错误（Payload 中携带错误信息，对话可能自动切回 Listening 状态）。具体错误码参考 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)。
3.  **License 模式设备标识**：在使用 License 计费模式时，必须保证 `deviceName` 的唯一性。Android SDK 推荐使用 `DeviceIdentityManager` 生成的多级降级标识，避免使用易变的 UUID 导致重复注册 [使用 License 模式接入Android SDK](../../raw/_short/multimodal-license-android-9643b6fc983c3081.md)。
4.  **并发与资源限制**：服务端代理方案中，每条手机连接对应一条独立的百炼服务连接。需注意服务器出口带宽及百炼服务的并发连接数上限（429 错误表示达到上限）。

## 来源文档

- [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk)
- [服务端 SDK](../../raw/_short/multimodal-server-sdk-e89dd94d11580bc8.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-server-sdk)
- [Java SDK](../../raw/_short/multimodal-sdk-java-717ff851b1334deb.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-java)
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
- [使用服务端代理访问方式接入移动端SDK](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-server-proxy)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)


