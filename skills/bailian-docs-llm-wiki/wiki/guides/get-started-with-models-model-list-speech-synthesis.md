# get started with models model list speech synthesis

百炼平台提供丰富的语音合成（TTS）模型，涵盖 Qwen-Audio、CosyVoice 及第三方 MiniMax 等系列，支持从高质量离线合成到低延迟实时交互等多种场景。开发者可根据对音质、响应速度、多语言支持及声音复刻的需求选择合适的模型，并通过 WebSocket、HTTP API 或 AOQ 等方式进行集成调用。

## 支持的模型系列与功能

### Qwen-Audio TTS 系列
该系列分为 Plus（侧重音质与表现力）和 Flash（侧重低延迟实时交互）两个版本，支持多种语言、方言及流式合成。
*   **qwen-audio-3.1-tts-plus / flash**：最新一代模型，增强了 free-style 指令遵循能力，可精细控制情绪、语气、角色等。在声音复刻场景中对含噪声、混响的参考音频具有更强鲁棒性 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md)。
*   **qwen-audio-3.0-tts-plus / flash**：相比前代支持更多小语种和中文方言，提升了方言发音正宗度，适用于有声书、影视配音等专业场景 [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md)。

### CosyVoice 系列
通义实验室推出的高性能语音合成大模型，以自然度和克隆相似度见长。
*   **cosyvoice-v3.5-plus / flash**：全面升级声音克隆与设计效果，支持中、英、德、法、俄、日、韩等 11 种语种的超自然听感实时合成，大幅减少首包延迟 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)。
*   **cosyvoice-v3-plus / flash**：仅需 5-20s 参考音频即可生成高相似度定制声音，v3-flash 版本额外增加了德、西、法、意、俄等小语种支持。

### 其他模型
*   **MiniMax 系列**：包括 `speech-2.8-hd/turbo` 和 `speech-02-hd/turbo`，由 MiniMax 供应商提供推理服务，擅长根据上下文智能预测情绪和语调 [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md)。
*   **Sambert**：传统深度神经网络算法结合领域知识，提供稳定的文字转语音服务，拥有大量预置音色 [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md)。
*   **声音复刻/设计**：通过 `voice-enrollment` 或 `qwen-voice-enrollment` 模型，无需训练即可基于极短音频复刻声音，或通过文本 Prompt 创造新音色。

## 关键参数与计费

不同模型的输入模态均为 **Text**，输出模态为 **Audio**。主要差异体现在价格、限流及特定能力支持上。

| 模型名称 | 供应商 | 华北2(北京)价格 (元/万字符) | RPM (每分钟请求数) | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| qwen-audio-3.1-tts-plus | 阿里云百炼 | 1.4 | 180 | 支持语气标签、背景设定 |
| qwen-audio-3.1-tts-flash | 阿里云百炼 | - | 180 | 重点优化实时体验 |
| cosyvoice-v3.5-plus | 阿里云百炼 | 1.5 | 180 | 跨多语种实时合成 |
| cosyvoice-v3.5-flash | 阿里云百炼 | 0.8 | 180 | 高性价比实时合成 |
| MiniMax/speech-2.8-hd | MiniMax | 3.5 | 20 | 另需支付声音复刻费 9.9元/次 |
| Sambert | 阿里云百炼 | 1.0 | 1200 | 传统TTS，高并发支持 |

> **注意**：部分模型（如 qwen-audio-3.1-tts-flash）的具体价格和限流信息在原始文档中指向外部链接或未直接列出数值，请以百炼控制台实时数据为准。MiniMax 系列模型除合成费用外，声音复刻通常单独计费。

## 使用方式

所有主流模型均支持以下接入方式，具体 API 参考请查阅对应模型的文档页面：

1.  **WebSocket 接入**：适用于实时流式合成场景，支持边输入文本边接收音频流。
2.  **非实时 HTTP API**：适用于离线批量处理或对延迟不敏感的场景。
3.  **AOQ 接入**：针对特定硬件或边缘计算场景的优化接口。
4.  **客户端事件**：用于管理会话状态、发送指令和接收回调。

对于需要自定义音色的场景，建议先调用 `voice-enrollment` 相关接口完成声音注册，获取 `voice_id` 后再在合成请求中引用。

## 限制与注意事项

*   **上下文长度**：大多数 Qwen-Audio 和 CosyVoice 模型在文档中未明确标注最大输入/输出长度限制（显示为 "—"），实际使用中需注意单次请求的文本长度上限，超长文本建议分段合成。MiniMax 模型明确限制最大输入长度为 10,000 字符。
*   **地域部署**：部分模型（如 qwen-audio-3.1-tts-flash）支持德国（法兰克福）部署，而多数模型目前主要在华北2（北京）和新加坡提供服务。国际用户需注意选择正确的 Endpoint。
*   **音色列表**：各模型提供的预置音色不同，使用前请务必查阅对应的“音色列表”文档，确认所需音色 ID 是否可用。例如 Qwen-Audio-TTS 和 CosyVoice 拥有独立的音色库。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)


