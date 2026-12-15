# get started with models model list speech to speech

百炼平台提供多种语音转语音（Speech-to-Speech）模型，涵盖实时双工对话、多语言同传及特定场景的音频交互。开发者可根据对延迟、音质、功能复杂度（如工具调用、联网搜索）的需求，选择 Qwen-Audio 系列或 LiveTranslate 系列模型进行接入。

## 支持的模型分类

根据应用场景不同，语音转语音模型主要分为以下两类：

### 1. 实时双工语音对话 (Real-time Conversational AI)
适用于智能客服、虚拟助手等需要低延迟、自然交互的场景。支持文本/音频输入输出，具备 Function Calling、联网搜索及声音复刻能力。

*   **Qwen-Audio-3.1-Live**: 支持应用与后台模型并行处理任务，可在播报任务进度的同时保持对话流畅。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。
*   **Qwen-Audio-3.1-Realtime-Plus/Flash**: 兼顾智商与响应速度，支持 `smart_turn_v2` 等高级交互模式。
*   **Qwen-Audio-3.0-Realtime-Plus/Flash**: 上一代旗舰模型，在 Artificial Analysis 评测中表现优异，适合对成本敏感或特定兼容性要求的场景。

### 2. 多语言实时音视频同传 (Live Translation)
适用于会议翻译、直播字幕等跨语言沟通场景。支持音频和图像输入，输出文本和音频译文。

*   **Qwen3.8-LiveTranslate-Flash-Realtime**: 最新一代同传模型，支持识别 60 种源语言，输出 29 种语言的语音，具备区分发言人能力。详见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。
*   **Qwen3.5-LiveTranslate-Flash-Realtime**: 基于 Qwen3.5-Omni 基座，高精度高鲁棒性，支持离线和实时两种模式。
*   **Qwen3-LiveTranslate-Flash**: 早期版本，支持 19 种源语言和 10 种目标语言（含中文方言），通过 HTTP API 调用。

## 关键参数与能力对比

| 特性 | Qwen-Audio-3.1-Live | Qwen-Audio-3.1-Realtime | Qwen3.8-LiveTranslate |
| :--- | :--- | :--- | :--- |
| **主要用途** | 任务型对话、进度播报 | 通用实时对话、搜索增强 | 多语言同传、视觉辅助翻译 |
| **输入模态** | Audio, Text | Audio, Text | Audio, Image |
| **输出模态** | Audio, Text | Audio, Text | Audio, Text |
| **Function Calling** | 支持 (Client/Responses 模式) | 支持 | 不支持 |
| **联网搜索** | 支持 | 支持 (`enable_search`) | 不适用 |
| **上下文长度** | 系统指令+函数配置 ≤ 65k Token | 262,144 Token | 53,248 Token |
| **计费方式** | 按会话时长 (秒) | 按 Token (百万) | 按 Token (百万) |

> **注意**：不同模型的计费逻辑存在显著差异。[qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) 采用按时长计费（最低 3 秒起计），而 Realtime 和 LiveTranslate 系列均采用按 Token 计费。此外，当模型同时输出文本和音频时，部分 Realtime 模型仅对音频收取输出费用，伴随文本不另收费，具体需参照各模型文档。

## 使用方式与接入协议

### 1. 实时对话模型 (Qwen-Audio Series)
*   **协议**：主要支持 WebSocket，部分模型（如 3.1-Flash）支持 WebRTC 和 AOQ。
*   **交互模式**：支持 `server_vad`、`push-to-talk` 以及推荐的 `smart_turn_v2`（支持说话人增强）。
*   **API 参考**：请查阅 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 中的接入指南链接。

### 2. 同传模型 (LiveTranslate Series)
*   **Qwen3.8/3.5 Realtime**：通过 Realtime API 调用，支持 AOQ、WebRTC 或 WebSocket。需配置 `session.output_modalities` 指定输出模态。
*   **Qwen3 Flash**：主要通过 HTTP API 调用，适合非流式或简单流式场景。

## 限制与注意事项

1.  **并发连接限制**：
    *   `qwen-audio-3.1-live` 明确限制 WebSocket 最多同时保持 5 条连接。
    *   其他 Realtime 模型通常无单独的并发连接数硬限制，但受 RPM（每分钟请求数）约束，通常为 60 RPM。
2.  **音频历史限制**：
    *   `qwen-audio-3.1-realtime-flash` 等模型对音频历史有额外限制：最大轮次 50，累计音频时长 300 秒。超出后可能影响上下文理解或导致截断。
3.  **思考模式支持**：
    *   部分 Qwen-Audio 3.0 模型支持思考模式（Thinking Mode），但会改变输入/输出长度上限（例如最大输入降至 16,384 Token）。
    *   `qwen-audio-3.1-realtime-flash` **不支持** `enable_thinking` 参数。
4.  **地域差异**：
    *   华北2（北京）和新加坡区域的模型价格、限流策略及部分能力（如新加坡区某些模型不支持源语种指定）可能存在差异，部署前请务必确认目标区域的具体规格。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


