# agent development multimodal sdk

百炼平台提供覆盖服务端、移动端及嵌入式设备的实时多模态交互 SDK，支持语音、视频及图像的多模态对话能力。开发者可通过 Java、Python、Go、Android、iOS、HarmonyOS 等多种语言接入，实现 Push2Talk、Tap2Talk 和 Duplex（全双工）三种交互模式。本文档汇总各端 SDK 的核心功能、关键参数配置及安全最佳实践。

## 支持的模型与功能

多模态交互 SDK 基于阿里云千问大模型及后端 Agent 服务，主要支持以下核心能力：
*   **多模态输入**：支持音频（PCM/Opus）、视频帧序列及静态图片（Base64/OSS链接）的实时上传与识别。
*   **多模态输出**：支持 TTS 语音流（PCM/MP3）及文本回复。
*   **Agent 集成**：通过 APP ID 绑定特定应用逻辑，支持天气查询、音乐播放、新闻检索等垂直场景 Agent 调用。
*   **VQA 能力**：在音频或视频交互中，支持“拍照识别”等视觉问答指令触发。

## 关键参数与配置

无论使用何种语言的 SDK，接入前均需获取以下三个核心凭证，并在初始化时传入：

| 参数名称 | 说明 | 获取方式 |
| :--- | :--- | :--- |
| **Workspace ID** | 业务空间 ID | 百炼控制台 > 业务空间管理 |
| **APP ID** | 应用 ID | 百炼控制台 > 应用中心 > 创建多模态应用后生成 |
| **API Key** | 鉴权密钥 | 百炼控制台 > API-KEY 管理 |

> **注意**：不同 SDK 对 `chain_mode`（链路模式）的支持略有差异。服务端 SDK 仅支持 WebSocket；移动端全功能 SDK 支持 WebSocket 和 RTC（用于 LiveAI 视频通话）；Lite 版本 SDK 通常仅支持 WebSocket 且仅限 AudioOnly 模式。

## 使用方式

### 1. 服务端 SDK (Java / Python / Go)

服务端 SDK 适用于构建后端代理或服务器端直接发起多模态会话的场景。所有服务端 SDK 均通过 WebSocket 协议连接 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。

*   **Java SDK**：需引入 `dashscope-sdk-java` (>= 2.21.16)。核心类为 `MultiModalDialog`，通过 `start()` 建立连接，`sendAudioData()` 发送音频，`stopSpeech()` 结束收音。详见 [SDK集成](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md) 中的子文档指引。
*   **Python SDK**：需安装 `dashscope` (>= 2.0.1)。使用 `dashscope.multimodal.MultiModalDialog` 类，支持异步回调处理 `on_started`、`on_result_generated` 等事件。
*   **Go SDK**：需下载源码包集成。使用 `NewMultiModalDialog` 初始化，支持 `StartSpeech`、`SendAudioData` 等方法。

**音频格式要求**：
*   **上行**：PCM (16k采样率, 16bit, 单通道) 或 Opus。
*   **下行**：PCM 或 MP3。

### 2. 移动端 SDK (Android / iOS / HarmonyOS)

移动端 SDK 分为“全功能版”和“Lite 版”。

*   **全功能版**：支持 AudioOnly 和 AudioAndVideo 模式。
    *   **Android/iOS**：支持 License 计费模式下的设备注册与 Token 获取。若使用 Duplex 模式，需确保客户端具备回声消除（AEC）能力。
    *   **HarmonyOS**：通过 HAR 包集成，支持 WebSocket 和 RTC 双链路。RTC 链路主要用于低延迟视频通话场景。
*   **Lite 版**：仅支持 WebSocket 链路和 AudioOnly 模式，体积更小，适合轻量级语音助手场景。注意 Lite 版不提供内置 AEC，若需全双工打断功能，需自行集成 AEC 算法或使用全功能版 SDK。

**安全警告**：
移动端严禁硬编码永久 API Key。推荐采用以下两种方案之一：
1.  **服务端代理**：由自建服务器持有真实 API Key，转发 WebSocket 流量。参见 [使用服务端代理访问方式接入移动端SDK](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md)。
2.  **临时 API Key**：服务端生成短时效 Token 下发给客户端。

### 3. 嵌入式与特殊平台 SDK

*   **C SDK (RTOS)**：适用于资源受限的 IoT 设备（如安凯 V500、博通 BK7252 等）。支持半托管（客户自有云服务鉴权）和全托管（阿里云鉴权）模式。需严格遵循设备唯一标识（deviceName）生成策略，避免重复注册导致 Token 失效。详见 [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md)。
*   **Linux C++ SDK**：适用于 Linux x86_64 和 aarch64 架构。提供 `CreateConversation` 接口，内部自动处理 Opus 编解码。
*   **AOQ SDK**：针对 Realtime API 的专用 SDK，具体接口参考需查阅 Realtime API 文档。

## 限制和注意事项

1.  **交互模式选择**：
    *   **Push2Talk**：按键说话，松开停止。适合对讲机式交互。
    *   **Tap2Talk**：点击开始，服务端 VAD 自动判断结束。不支持用户语音打断模型输出。
    *   **Duplex**：全双工，任意时刻可说话并打断模型。**视频交互强烈建议使用此模式**。
2.  **超时限制**：
    *   Tap2Talk/Duplex 模式下，Listening 状态超过 20 秒未上传音频将报错。
    *   Duplex 模式下，任何状态超过 20 秒未上传音频均会报错。
3.  **错误处理**：
    *   **端侧错误**（如网络超时、DNS解析失败）：通常需重启对话。
    *   **云端错误**：
        *   Header 中包含 `task-failed`：不可恢复，需重连。
        *   Payload 中包含错误信息：部分为可恢复错误（如 LLM 内部超时），对话可能自动切回 Listening 状态。
    *   详细错误码请参考 [Android错误码说明和错误处理](../../raw/_short/android-error-code-and-error-handling-8964db18c50b2b20.md)。
4.  **License 模式特殊性**：
    *   使用 License 计费时，必须集成 License SDK 并完成设备注册。
    *   Android 新版 SDK 采用多级降级策略生成 deviceName（CUSTOM > MEDIA_DRM > ANDROID_ID > FALLBACK_UUID）。生产环境严禁依赖 `FALLBACK_UUID`，因其卸载重装后会变化，建议注入稳定自定义标识。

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
- [iOS Lite SDK](../../raw/_short/multimodal-sdk-ios-lite-a0de1387c491f35d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-ios-lite)
- [Android Lite SDK](../../raw/_short/multimodal-sdk-android-lite-1bbba5851c5ac89d.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-android-lite)
- [C SDK](../../raw/_short/mmi-rtos-sdk-dbfd414713bc31c9.md) · [官网](https://help.aliyun.com/zh/model-studio/mmi-rtos-sdk)
- [Linux C++ SDK](../../raw/_short/multimodal-sdk-linux-01023efc79c79f6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-linux)
- [使用服务端代理访问方式接入移动端SDK](../../raw/_short/multimodal-sdk-server-proxy-7ad09992ba103abf.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-sdk-server-proxy)
- [AOQ SDK](../../raw/_short/multimodal-aoq-sdk-4fdc3d8a793243dd.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-sdk)


