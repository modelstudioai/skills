# realtime api directory

Realtime API 目录汇总了百炼平台支持的所有实时音视频交互能力，涵盖实时多模态、语音识别（ASR）、语音合成（TTS）、语音对话及翻译等场景。开发者可根据业务需求选择对应的模型系列，并查阅其支持的接入协议（WebSocket、WebRTC、AOQ）及 SDK 文档。本文档旨在提供清晰的导航路径，帮助快速定位具体的技术实现细节。

## 核心功能与模型分类

根据 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的定义，Realtime API 主要划分为以下几类应用场景，每类对应特定的模型系列：

*   **实时全模态 (Omni)**：支持文本、音频、视频等多模态输入输出。
    *   代表模型：`qwen3.8-omni-flash-realtime`, `qwen3.5-omni-plus-realtime` 等。
    *   特点：同时支持 WebSocket、WebRTC 和 AOQ 三种接入方式。
*   **实时语音合成 (TTS)**：将文本转换为自然流畅的语音。
    *   代表模型：`qwen-audio-3.1-tts-plus`, `CosyVoice` 系列。
    *   注意：部分 TTS 模型不支持 WebRTC，仅支持 WebSocket 和 AOQ。
*   **实时语音识别 (ASR)**：将音频流实时转换为文本。
    *   代表模型：`qwen-audio-3.1-asr-flash-streaming`, `Fun-ASR-Realtime`, `Paraformer`。
    *   细分：包括 Message 模式（整句返回）和 Streaming 模式（逐字返回）。
*   **实时语音对话 (Audio Realtime)**：专注于低延迟的语音端到端对话。
    *   代表模型：`qwen-audio-3.1-realtime-plus`, `qwen-audio-live`。
*   **实时音视频翻译**：支持跨语言的实时语音或视频内容翻译。
    *   代表模型：`Qwen-Livetranslate-Realtime` 系列。

> **注意**：在 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 目录中列出的“实时多模态”与 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中的“实时全模态”指代同一类功能，建议以概述文档中的具体模型列表为准进行选型。

## 接入协议与支持情况

不同模型对通信协议的支持存在差异，开发者需根据客户端环境选择合适的接入方式。以下是基于 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 整理的协议支持矩阵：

| 应用类型 | WebSocket | WebRTC | AOQ (阿里云对象存储队列/专用通道) |
| :--- | :---: | :---: | :---: |
| **实时全模态** | ✅ 支持 | ✅ 支持 | ✅ 支持 |
| **实时语音合成** | ✅ 支持 | ❌ 不支持 | ✅ 支持 |
| **实时语音识别** | ✅ 支持 | ❌ 不支持 | ✅ 支持 |
| **实时语音对话** | ✅ 支持 | ✅ 支持 | ✅ 支持 |
| **Qwen-Audio-Live** | ✅ 支持 | ✅ 支持 | ✅ 支持 |
| **实时语音翻译** | ✅ 支持 | ✅ 支持 | ✅ 支持 |

*   **WebSocket**：通用性强，适用于大多数后端服务集成及浏览器端开发。
*   **WebRTC**：专为超低延迟、高并发音视频通话设计，适合移动端 App 和网页实时互动场景。
*   **AOQ**：通常用于大规模异步处理或特定架构下的消息队列集成。

## SDK 与开发资源

为了简化接入流程，百炼为主流模型提供了多语言 SDK。开发者可参考以下常见模型的 SDK 支持情况：

*   **Qwen-Omni-Realtime**：提供 Python, Java, C# SDK。
*   **Qwen-Audio-ASR / TTS**：覆盖范围最广，支持 Python, Java, Node.js, C#, Android, iOS, HarmonyOS, Flutter 等全平台 SDK。
*   **Fun-ASR / Paraformer**：同样提供丰富的移动端（Android/iOS/HarmonyOS）及桌面端 SDK 支持。

具体 SDK 下载链接及示例代码，请进入各子模块的详细文档页面查看。例如，若使用 Qwen-Audio-ASR-Streaming，可直接查阅其对应的 WebSocket SDK 文档。

## 限制与注意事项

1.  **模型参数查询**：具体的模型名称、上下文窗口大小、计费价格及快照版本信息，请以 [阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/) 实时显示为准。
2.  **并发限流**：所有 Realtime API 均受限于账户级别的并发配额。在高流量场景下，请务必提前阅读 [限流说明](../../raw/model-user-guide/get-started-with-models/rate-limit.md) 并申请提升配额，以避免请求被拒绝。
3.  **协议兼容性**：并非所有模型都支持所有协议。例如，传统的 ASR 和 TTS 模型通常不支持 WebRTC，强行调用会导致连接失败。请在编码前确认目标模型是否支持所选协议。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


