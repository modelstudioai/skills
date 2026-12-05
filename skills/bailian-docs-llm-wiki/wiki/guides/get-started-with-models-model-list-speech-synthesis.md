# get started with models model list speech synthesis

百炼平台提供多个系列的语音合成（TTS）模型，涵盖 Qwen-Audio-TTS、CosyVoice、MiniMax Speech 及 Sambert 等，支持从低延迟实时交互到高品质内容创作的多种场景。本文汇总各模型的核心能力、定价、限流及调用方式，帮助开发者快速选型和接入。完整模型目录见 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md)。

---

## 支持的模型总览

### Qwen-Audio-TTS 系列

面向高质量语音生成的大模型，支持 free-style 指令遵循和细粒度标签控制（情绪、语气、角色、语速、音量等），输入 Text → 输出 Audio。

| 模型 | 定位 | 北京价格 | 新加坡价格 | RPM |
|------|------|----------|-----------|-----|
| [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) | 精品音色 / 专业创作 | 1.4 元/万字符 | 2.19 元/万字符 | 180 |
| qwen-audio-3.1-tts-flash | 实时交互 / 低延迟 | 按 Token 计费¹ | 按 Token 计费¹ | 180 |
| qwen-audio-3.0-tts-plus | 高品质合成 | 1.4 元/万字符 | ≈1.50 元/万字符 | 180 |
| qwen-audio-3.0-tts-flash | 实时交互 | 1.0 元/万字符 | ≈1.12 元/万字符 | 180 |

> **注意**：[qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) 的计费单位为 **Token**（输入 1.5 元/百万 Token，输出 12 元/百万 Token），与同系列其他模型按"万字符"计费不同。选型时请注意成本换算差异。

**共同特性：**
- 支持语气标签和背景设定
- 声音复刻场景对含噪声/混响参考音频有较强鲁棒性
- 3.1 版本相比 3.0 在音质和表现力上进一步提升
- Plus 侧重音质与高分辨率；Flash 侧重首包延迟优化

### CosyVoice 系列

通义实验室出品，强调声音克隆相似度和多语种覆盖。

| 模型 | 定位 | 北京价格 | 新加坡价格 | RPM |
|------|------|----------|-----------|-----|
| cosyvoice-v3.5-plus | 超高表现力 + 声音克隆 | 1.5 元/万字符 | — | 180 |
| cosyvoice-v3.5-flash | 高性能实时合成 | 0.8 元/万字符 | — | 180 |
| cosyvoice-v3-plus | 专业级克隆 + 合成 | 2.0 元/万字符 | ≈1.91 元/万字符 | 180 |
| cosyvoice-v3-flash | 高性能克隆 + 合成 | 1.0 元/万字符 | ≈0.95 元/万字符 | 180 |
| cosyvoice-v2 | 上一代生成式合成 | 2.0 元/万字符 | — | 180 |

**关键能力：**
- v3.5 系列支持 11 个语种（中、英、德、法、俄、日、韩、葡、泰、印尼、越南），free-style 指令控制
- v3 系列声音克隆仅需 **5–20 秒**参考音频
- v3.5 相比 v3 大幅降低首包延迟，提升发音准确率

### Qwen3-TTS 系列（其他模型）

| 模型 | 模式 | 北京价格 | RPM |
|------|------|----------|-----|
| qwen3-tts-flash | 离线合成 | 0.8 元/万字符 | 180 |
| qwen3-tts-flash-realtime | 实时合成 | 1.0 元/万字符 | 180 |

拥有 17 种高表现力拟人音色，支持多语言/方言，同一音色可多语言输出。

### MiniMax Speech 系列

由 MiniMax 提供推理服务，能根据上下文智能预测情绪和语调。

| 模型 | 合成价格 | 复刻价格 | RPM | TPM |
|------|----------|----------|-----|-----|
| speech-2.8-hd | 3.5 元/万字符 | 9.9 元/次 | 20 | 20,000 |
| speech-2.8-turbo | 2.0 元/万字符 | 9.9 元/次 | 20 | 20,000 |
| speech-02-hd | 3.5 元/万字符 | 9.9 元/次 | 20 | 20,000 |
| speech-02-turbo | 2.0 元/万字符 | 9.9 元/次 | 20 | 20,000 |

最大输入长度 10,000 字符。仅部署于华北2（北京）。

### Sambert 语音合成

基于 SAMBERT+NSFGAN 深度神经网络的传统 TTS 方案，提供 40+ 预置音色（中文/英文/多语种），RPM 高达 **1200**，价格 1.0 元/万字符。适合对延迟要求不高但需要大量并发调用的场景。

### 声音复刻与设计服务

| 服务 | 说明 | 价格 | RPM |
|------|------|------|-----|
| voice-enrollment | CosyVoice 配套复刻 + FunAudioGen-VD 声音设计 | 暂无公开定价 | 600 |
| qwen-voice-enrollment | Qwen 系列复刻，≥5s 音频即可，配合 qwen3-tts-vc-realtime 使用 | 0.01 元/次 | 180 |

---

## 调用方式

各系列模型的 API 协议有所不同：

| 模型系列 | WebSocket 实时 | AOQ 接入 | 非实时 HTTP | 备注 |
|----------|:-:|:-:|:-:|------|
| Qwen-Audio-TTS (3.0/3.1) | ✅ | ✅ | ✅ | 统一客户端事件协议 |
| CosyVoice (v2/v3/v3.5) | ✅ | ✅ | ✅（v3+） | v2 无非实时 HTTP |
| qwen3-tts-flash-realtime | ✅ | — | — | 独立 Realtime API |
| Sambert | ✅ | — | — | 独立协议 |
| MiniMax | — | — | — | 参见百炼控制台文档 |

**典型接入流程（以 Qwen-Audio-TTS 为例）：**
1. 通过 WebSocket 建立连接
2. 发送客户端事件（指定模型、音色、文本等参数）
3. 接收流式音频帧
4. 如需非实时批量合成，可使用 HTTP API 一次性提交

---

## 限制与注意事项

1. **限流差异大**：阿里云百炼自有模型通常 RPM=180；MiniMax 系列仅 RPM=20 且受 TPM=20,000 约束；Sambert 可达 RPM=1200。高并发场景需提前评估。

2. **区域可用性**：cosyvoice-v3.5 系列目前仅部署于华北2（北京），无新加坡节点。MiniMax 同样仅限北京。如需海外部署，优先选择 Qwen-Audio-TTS 或 CosyVoice-v3 系列。

3. **计费单位不统一**：绝大多数模型按"万字符"计费，但 qwen-audio-3.1-tts-flash 按 Token 计费（输入/输出分别定价），实际成本需根据文本长度和音频时长换算。

4. **上下文长度未公开**：除 MiniMax（最大输入 10,000 字符）外，其余模型的最大输入/输出长度均未在文档中明确标注（显示为"—"），长文本合成建议分段处理。

5. **声音复刻前置条件**：CosyVoice 系列需 5–20 秒参考音频；qwen-voice-enrollment 需 ≥5 秒音频。复刻完成后获得定制音色 ID，再传入合成接口使用。

> **注意**：cosyvoice-v2 作为上一代模型，价格（2.0 元/万字符）高于新一代 cosyvoice-v3.5-flash（0.8 元/万字符），且不支持非实时 HTTP API。新项目建议直接使用 v3 或 v3.5 系列。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)


