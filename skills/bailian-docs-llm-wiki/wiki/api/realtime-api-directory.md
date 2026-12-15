# realtime api directory

Realtime API 目录提供了百炼平台实时[多模态交互能力](../concepts/multimodal-interaction.md)的统一入口，涵盖语音识别、合成、对话及音视频翻译等核心场景。开发者可通过该目录快速定位所需模型支持的接入协议（WebSocket、WebRTC、AOQ）及对应的 SDK 文档。本文档旨在帮助开发者根据具体业务需求选择合适的模型与集成方式 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。

## 支持的模型与功能矩阵

不同应用场景下的模型对通信协议的支持情况存在差异，请根据客户端环境选择兼容的接入方式。详细的能力映射关系可参考 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中的模型与协议支持表。

| 应用类型 | 代表模型 | WebSocket | WebRTC | AOQ |
| :--- | :--- | :---: | :---: | :---: |
| **实时全模态** | qwen3.8-omni-flash-realtime<br>qwen3.5-omni-plus-realtime | ✅ | ✅ | ✅ |
| **实时语音合成 (TTS)** | qwen-audio-3.1-tts-plus<br>CosyVoice 系列 | ✅ | ❌ | ✅ |
| **实时语音识别 (ASR)** | qwen-audio-3.1-asr-flash-streaming<br>Fun-ASR-Realtime | ✅ | ❌ | ✅ |
| **实时语音对话** | qwen-audio-3.1-realtime-plus<br>qwen-audio-3.0-realtime-flash | ✅ | ✅ | ✅ |
| **Qwen-Audio-Live** | qwen-audio-3.1-live | ✅ | ✅ | ✅ |
| **实时音视频翻译** | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| **多模态开发套件** | multimodal-dialog | ✅ | ✅ | ✅ |

> **注意**：部分 TTS 和 ASR 模型不支持 WebRTC 协议，若需低延迟浏览器端音频流处理，建议优先选择支持 WebRTC 的全模态或对话类模型，或使用 WebSocket/AOQ 方案。

## 接入方式与 SDK 支持

目前主要提供三种接入协议，开发者可根据网络环境和终端类型选择：

1.  **WebSocket**：通用性最强，适用于大多数后端服务及移动端 App。各主流模型均提供 Python、Java、Node.js、C# 等多语言 SDK。例如 Qwen-Omni-Realtime 和 Qwen-Audio-TTS 均有完整的 SDK 列表 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。
2.  **WebRTC**：专为浏览器端和低延迟音视频通话优化，支持 P2P 连接。主要适用于实时全模态、语音对话及 Live 类模型。
3.  **AOQ (Audio over QUIC)**：基于 QUIC 协议的音频传输方案，提供更稳定的弱网对抗能力，适用于对连接稳定性要求较高的场景。

### 关键参数说明
*   **鉴权流程**：所有接入方式均需通过阿里云 AccessKey 进行身份验证，具体 Token 生成机制请参考各子模块的“接入指南”。
*   **并发限流**：模型的调用频率受账户等级限制，具体阈值请在控制台查看 [限流](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 相关说明。

## 使用建议与注意事项

*   **模型选型**：若需同时处理视频输入和语音输出，请选择“实时全模态”或“多模态开发套件”；若仅需纯音频交互，可选择成本更低的“实时语音对话”或专用 TTS/ASR 模型。
*   **SDK 版本**：请确保使用最新版本的 SDK，旧版本可能不包含对新模型（如 qwen3.8 系列）的支持。
*   **文档导航**：具体的 API 参数定义、事件回调格式及错误码，请进入对应模型的子目录查阅。例如，实时语音合成的详细接口位于 `realtime-tts-model-apis` 目录下 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 来源文档

- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)
- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)


