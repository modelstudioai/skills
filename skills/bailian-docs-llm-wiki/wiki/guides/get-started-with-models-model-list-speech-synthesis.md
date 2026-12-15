# get started with models model list speech synthesis

百炼平台提供了丰富的语音合成（TTS）模型，涵盖 Qwen-Audio、CosyVoice 及第三方 MiniMax 等系列，支持从高质量离线合成到低延迟实时交互等多种场景。开发者可根据对音质、响应速度、多语言支持及声音复刻的需求选择合适的模型，并通过 WebSocket、HTTP API 或 AOQ 等方式进行集成调用。

## 支持的模型系列与功能

目前平台主要提供以下三大类语音合成能力：

### 1. Qwen-Audio 系列
该系列分为 Plus（侧重音质与表现力）和 Flash（侧重低延迟实时交互）两个版本，支持多种语言、方言及流式合成。
*   **qwen-audio-3.1-tts-plus / flash**：最新一代模型，增强了 free-style 指令遵循能力和细粒度标签控制（情绪、语气、角色等），在含噪声参考音频的声音复刻场景中鲁棒性更强 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md)。
*   **qwen-audio-3.0-tts-plus / flash**：相比前代支持更多小语种和中文方言，提升了发音正宗度，适用于有声书、影视配音等专业场景 [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md)。
*   **qwen3-tts-flash / realtime**：拥有 17 种高表现力拟人音色，支持同一音色多语言输出，适合通用型实时或非实时合成需求 [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md)。

### 2. CosyVoice 系列
通义实验室推出的高性能生成式语音合成大模型，以自然度和克隆相似度见长。
*   **cosyvoice-v3.5-plus / flash**：全面升级声音克隆与设计效果，大幅减少首包延迟，支持中、英、德、法、俄、日、韩等 11 种语言的超自然听感实时合成 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)。
*   **cosyvoice-v3-plus / flash**：仅需 5-20s 参考音频即可实现高相似度声音复刻，Plus 版本音质更优，Flash 版本优化了实时体验 [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md)。
*   **cosyvoice-v2**：基于大规模预训练语言模型的新一代生成式 TTS，支持文本至语音的实时流式合成。

### 3. 其他模型
*   **MiniMax 系列**：包括 `speech-2.8-hd/turbo` 和 `speech-02-hd/turbo`，能够根据上下文智能预测情绪语调，生成个性化语音，推理服务由 MiniMax 提供 [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md)。
*   **Sambert**：传统深度神经网络算法结合领域知识，兼具读音准确与韵律自然的特点，提供大量固定音色选择。

## 关键参数与计费

不同模型在价格、限流及输入限制上存在差异，开发者需根据业务量级进行选择。

| 模型名称 | 华北2(北京)价格 (元/万字符) | RPM (每分钟请求数) | 最大输入长度 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| qwen-audio-3.1-tts-plus | 1.4 | 180 | — | 新加坡区价格为 2.19 |
| qwen-audio-3.0-tts-plus | 1.4 | 180 | — | 新加坡区价格为 1.49884 |
| cosyvoice-v3.5-plus | 1.5 | 180 | — | 仅北京区公开定价 |
| cosyvoice-v3-plus | 2.0 | 180 | — | 新加坡区价格为 1.9082 |
| MiniMax/speech-2.8-hd | 3.5 | 20 | 10,000 | TPM 限制为 20,000 |
| Sambert | 1.0 | 1200 | — | 传统模型，高并发支持 |

> **注意**：部分文档显示 `qwen-audio-3.1-tts-flash` 和 `cosyvoice-v3.5-flash` 的具体价格未在原始列表中直接给出数值，而是指向计费页面或与其他模型共享费率结构，请以控制台实时数据为准。此外，MiniMax 系列的 RPM 限制显著低于阿里自研模型（20 vs 180+），在高并发场景下需注意扩容或切换模型。

## 使用方式

所有主流模型均支持以下接入方式，具体 API 参考链接可在各模型详情页找到：

1.  **实时交互**：通过 **WebSocket** 或 **AOQ (Audio over QUIC)** 接入，适用于语音助手、实时对话等低延迟场景。
2.  **非实时合成**：通过 **HTTP API** 提交文本任务，获取完整音频文件，适用于有声书制作、批量内容生成。
3.  **客户端事件**：部分模型提供特定的客户端事件接口，用于精细控制合成过程中的状态反馈。

对于需要自定义音色的场景，可使用 **voice-enrollment** 或 **qwen-voice-enrollment** 服务进行声音复刻。其中 `qwen-voice-enrollment` 仅需 5s 以上音频即可复刻高相似度声音，并配合 `qwen3-tts-vc-realtime` 模型输出 10 个语种的语音 [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md)。

## 限制与注意事项

*   **地域部署差异**：大部分模型支持“华北2（北京）”和“新加坡”区域，部分模型（如 `qwen-audio-3.1-tts-flash`）还支持“德国（法兰克福）”部署。不同区域的单价和限流策略可能不同，国际部署通常涉及跨境数据传输合规要求。
*   **上下文限制**：多数大模型（Qwen/CosyVoice）在文档中未明确标注最大输入长度（显示为 `—`），但 MiniMax 系列明确限制单次请求最大输入长度为 10,000 字符。建议在实际开发中对超长文本进行分段处理。
*   **声音复刻质量**：虽然新版模型增强了对噪声和混响的鲁棒性，但为了获得最佳复刻效果，仍建议使用清晰、无背景噪音的参考音频。
*   **价格波动**：文中列出的价格为原价，不包含限时优惠。实际计费请前往 [百炼控制台](https://bailian.console.aliyun.com/) 查看最新活动信息。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)


