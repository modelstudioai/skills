# get started with models model list speech to speech

百炼平台提供多种语音转语音（Speech-to-Speech）模型，涵盖实时双工对话、多语言同传及特定场景的音频交互能力。开发者可根据对延迟、音质、功能复杂度（如工具调用、联网搜索）的需求，选择 Qwen-Audio 系列或 LiveTranslate 系列模型进行接入。本文汇总了各模型的输入输出限制、计费标准、限流策略及关键参数配置。

## 支持的模型与核心功能

目前主要支持两类语音转语音模型：**Qwen-Audio 实时对话系列**和 **LiveTranslate 同传系列**。

### 1. Qwen-Audio 实时对话系列
该系列专注于自然流畅的双工语音交互，支持文本/音频混合输入输出，具备 Function Calling、联网搜索及声音复刻能力。

*   **qwen-audio-3.1-live**: 支持应用后台任务处理时的实时播报，分为 Client 模式（应用处理任务）和 Responses 模式（百炼调用后台模型）。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。
*   **qwen-audio-3.1-realtime-plus / flash**: 新一代实时双工模型，默认音色为 `longanqian_v3.1`。Plus 版本侧重高质量回复，Flash 版本侧重极致响应速度。两者均支持 WebSocket、WebRTC 等协议接入。
*   **qwen-audio-3.0-realtime-plus / flash**: 上一代旗舰模型，在全球权威评测中表现优异，兼顾智商与对话节奏。

### 2. LiveTranslate 同传系列
该系列专为多语言音视频翻译设计，支持源语种指定、目标语种指定及翻译热词功能。

*   **qwen3.8-livetranslate-flash-realtime**: 最新一代同传模型，支持识别 60 种源语言，输出 29 种语言的语音。相比前代，新增了对“翻译区分发言人”的支持，但不再支持“源语种指定”。详见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。
*   **qwen3.5-livetranslate-flash-realtime**: 基于 Qwen3.5-Omni 基座，支持离线和实时两种音视频翻译能力，能听懂 60 种语言，会说 29 种语言。
*   **qwen3-livetranslate-flash**: 早期版本，支持 19 种源语言和 10 种目标语言（含中文方言），主要通过 HTTP API 调用。

## 关键参数与上下文限制

不同系列的模型在上下文长度、输入模态及交互模式上存在显著差异，开发时需根据业务场景选择合适的模型 ID。

| 模型系列 | 典型模型 ID | 最大上下文 (Token) | 最大输入 (Token) | 最大输出 (Token) | 特殊限制/说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Audio Live** | `qwen-audio-3.1-live` | N/A (按会话时长) | N/A | N/A | 系统指令+函数配置合计最多 65,536 Token |
| **Audio Realtime** | `qwen-audio-3.1-realtime-*` | 262,144 | 245,760 | 16,384 | Flash 版音频历史最大轮次 50，累计时长 300 秒 |
| **Audio Realtime (Old)** | `qwen-audio-3.0-realtime-*` | 65,535 | 57,344 | 8,192 | 思考模式下输入上限降至 16,384 |
| **LiveTranslate** | `qwen3.8/3.5-livetranslate-*` | 53,248 | 49,152 | 4,096 | 输入模态包含 Audio 和 Image |
| **LiveTranslate (Old)** | `qwen3-livetranslate-flash` | 53,248 | 49,152 | 4,096 | 仅华北2（北京）区域提供详细文档 |

> **注意**：`qwen-audio-3.1-realtime-flash` 不支持 `enable_thinking` 参数，而 `qwen-audio-3.0` 系列在开启思考模式时会有不同的上下文限制。此外，`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5` 版本在“源语种指定”和“翻译区分发言人”的能力支持上存在矛盾或迭代变化，请以最新模型文档为准。

## 使用方式与接入协议

所有语音转语音模型均通过阿里云百炼平台提供服务，推理供应商均为阿里云百炼。

1.  **实时对话类 (Qwen-Audio)**:
    *   **协议**: 主要支持 WebSocket，部分模型（如 3.1-flash）支持 WebRTC 和 AOQ。
    *   **交互模式**: 支持 `server_vad`、`smart_turn`、`push-to-talk` 等多种 VAD 模式。推荐 `smart_turn_v2` 以获得更好的说话人增强效果。
    *   **参考文档**: 具体接入指南参见 [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 中的链接指引。

2.  **同传翻译类 (LiveTranslate)**:
    *   **协议**: `qwen3.8` 和 `qwen3.5` 实时版支持 AOQ、WebRTC 或 WebSocket；`qwen3` 旧版主要支持 HTTP API。
    *   **事件流**: 新版模型使用 `session.output_modalities` 配置输出，译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 事件返回。

## 计费与限流注意事项

### 计费模式
*   **Qwen-Audio-Live**: 按**会话时长（秒）**计费。连接建立后至少按 3 秒计费，空闲时间也计入。若百炼调用后台模型，后台模型 Token 费用另计。
*   **Qwen-Audio-Realtime & LiveTranslate**: 按 **Token** 计费。
    *   当同时输出文本和音频时，通常仅对音频收取输出费用，伴随文本不另收输出费（具体视模型而定，见原文档）。
    *   价格因区域（华北2 vs 新加坡）而异，新加坡区域单价普遍高于国内。

### 限流策略 (Rate Limiting)
*   **WebSocket 连接**: `qwen-audio-3.1-live` 最多同时保持 5 条连接。其他 Realtime 模型 RPM 按连接请求次数统计，无单独并发连接数限制。
*   **RPM/TPM**:
    *   **Qwen-Audio Realtime (3.0/3.1)**: RPM 60, TPM 100,000。
    *   **LiveTranslate (3.5/3.8)**: RPM 10, TPM 100,000。
    *   **LiveTranslate (3.0)**: RPM 100, TPM 100,000。

> **注意**：`qwen3-livetranslate-flash` 的 RPM 限制（100）远高于后续版本（10），这可能是因为旧版架构不同或处于测试阶段。在生产环境中使用新版同传模型时，请务必预留足够的重试机制以应对较低的 RPM 限制。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


