# get started with models model list speech synthesis

百炼平台提供多种语音合成（TTS）模型，涵盖 Qwen-Audio-TTS、CosyVoice、MiniMax Speech 及传统 Sambert 等系列，支持从低延迟实时交互到高品质内容创作的全场景需求。开发者可通过 WebSocket 流式接入或非实时 HTTP API 调用这些模型，将文本转换为自然流畅的语音输出。本文汇总各模型的定位、能力差异、计费方式与调用限制，帮助快速选型。

## 模型总览

根据 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 模型列表，当前可用的语音合成模型分为以下几类：

### Qwen-Audio-TTS 系列（推荐）

最新一代语音合成大模型，支持 free-style 指令遵循和细粒度标签控制（情绪、语气、角色、语速、音量），对含噪声/混响参考音频具有更强鲁棒性。

| 模型 | 定位 | 适用场景 |
|------|------|----------|
| `qwen-audio-3.1-tts-plus` | 精品音质，高分辨率 | 有声书、影视配音、品牌声音设计 |
| `qwen-audio-3.1-tts-flash` | 低延迟实时合成 | 语音助手、实时对话、智能客服 |
| `qwen-audio-3.0-tts-plus` | 高质量生成（上一代） | 内容创作、专业语音服务 |
| `qwen-audio-3.0-tts-flash` | 实时交互（上一代） | 低延迟交互场景 |

所有 Qwen-Audio-TTS 模型均支持**语气标签**和**背景设定**能力，输入模态为 Text，输出模态为 Audio。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) 和 [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md)。

### CosyVoice 系列

通义实验室出品，主打声音克隆与多语种合成，仅需 5–20 秒参考音频即可复刻高相似度声音。

| 模型 | 特点 | 多语种支持 |
|------|------|-----------|
| `cosyvoice-v3.5-plus` | 超高表现力，free-style 指令控制 | 中、英、德、法、俄、日、韩、葡、泰、印尼、越南 |
| `cosyvoice-v3.5-flash` | 高性能，低首包延迟 | 同上 |
| `cosyvoice-v3-plus` | 高音质克隆 + 合成 | — |
| `cosyvoice-v3-flash` | 高性能克隆 + 合成 | 增加德、西、法、意、俄小语种 |
| `cosyvoice-v2` | 上一代生成式合成 | — |

详见 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)。

### 声音复刻服务

| 模型 | 说明 |
|------|------|
| `voice-enrollment` | 基于 FunAudioGen-VD，支持音频复刻和文本 Prompt 声音设计 |
| `qwen-voice-enrollment` | 千问系列声音复刻，5 秒以上音频即可复刻，配合 qwen3-tts-vc-realtime 使用，支持 10 个语种输出 |

### 其他模型

根据 [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) 列表，还包括：

- **MiniMax Speech 系列**：`speech-2.8-hd`、`speech-2.8-turbo`、`speech-02-hd`、`speech-02-turbo`，由 MiniMax 提供推理服务，可根据上下文智能预测情绪语调。
- **qwen3-tts-flash / qwen3-tts-flash-realtime**：17 种拟人音色，支持多语言方言，自适应语气调节。
- **Sambert 语音合成**：传统 SAMBERT+NSFGAN 方案，40+ 预置音色，RPM 上限高达 1200。

## 计费对比

> **注意**：Qwen-Audio-3.1 系列采用 **Token 计费**（输入/输出分别计价），而其余模型均采用**字符计费**。两种计费口径不同，不可直接按单价比较成本。

以下为华北2（北京）区域原价：

| 模型 | 计费方式 | 价格 |
|------|----------|------|
| `qwen-audio-3.1-tts-plus` | Token | 输入 1.5 元/百万 Token，输出 12 元/百万 Token |
| `qwen-audio-3.1-tts-flash` | Token | 输入 1.5 元/百万 Token，输出 12 元/百万 Token |
| `qwen-audio-3.0-tts-plus` | 字符 | 1.4 元/万字符 |
| `qwen-audio-3.0-tts-flash` | 字符 | 1.0 元/万字符 |
| `cosyvoice-v3.5-plus` | 字符 | 1.5 元/万字符 |
| `cosyvoice-v3.5-flash` | 字符 | 0.8 元/万字符 |
| `cosyvoice-v3-plus` | 字符 | 2.0 元/万字符 |
| `cosyvoice-v3-flash` | 字符 | 1.0 元/万字符 |
| `cosyvoice-v2` | 字符 | 2.0 元/万字符 |
| `qwen3-tts-flash` | 字符 | 0.8 元/万字符 |
| `qwen3-tts-flash-realtime` | 字符 | 1.0 元/万字符 |
| MiniMax `speech-*-hd` | 字符 | 3.5 元/万字符 + 复刻 9.9 元/次 |
| MiniMax `speech-*-turbo` | 字符 | 2.0 元/万字符 + 复刻 9.9 元/次 |
| Sambert | 字符 | 1.0 元/万字符 |
| `qwen-voice-enrollment` | 按次 | 0.01 元/次 |

新加坡区域价格略有上浮，具体以控制台为准。

## 调用方式

各系列模型的接入协议有所不同：

**Qwen-Audio-TTS 系列**（3.0 / 3.1）：
- WebSocket 流式接入（实时场景）
- AOQ 接入
- 非实时 HTTP API
- 客户端事件协议

**CosyVoice 系列**（v2 / v3 / v3.5）：
- WebSocket 流式接入
- AOQ 接入
- 非实时 HTTP API（v3 及以上）
- 客户端事件协议

**qwen3-tts-flash-realtime**：
- WebSocket 接入
- 客户端事件 API

**Sambert**：
- WebSocket 接入
- 客户端事件 API

**声音复刻**（voice-enrollment / qwen-voice-enrollment）：
- HTTP API（音色注册后供 TTS 模型使用）

## 限流与部署区域

| 模型类别 | RPM | TPM | 可用区域 |
|----------|-----|-----|----------|
| Qwen-Audio-TTS 全系列 | 180 | — | 华北2（北京）、新加坡 |
| CosyVoice v3.5 系列 | 180 | — | 仅华北2（北京） |
| CosyVoice v3 系列 | 180 | — | 华北2（北京）、新加坡 |
| cosyvoice-v2 | 180 | — | 仅华北2（北京） |
| qwen3-tts-flash / realtime | 180 | — | 华北2（北京）、新加坡 |
| voice-enrollment | 600 | — | 华北2（北京）、新加坡 |
| qwen-voice-enrollment | 180 | — | 华北2（北京）、新加坡 |
| MiniMax Speech 系列 | 20 | 20,000 | 仅华北2（北京） |
| Sambert | 1200 | — | 仅华北2（北京） |

> **注意**：CosyVoice v3.5 系列目前仅在华北2（北京）区域部署，不支持新加坡区域。如需国际部署，请选择 CosyVoice v3 或 Qwen-Audio-TTS 系列。

## 关键限制与注意事项

1. **上下文长度**：大部分模型未公开最大输入/输出长度限制。MiniMax 系列明确标注最大输入长度为 10,000 字符。
2. **Plus vs Flash 选型**：Plus 版本侧重音质与表现力，适合离线内容生产；Flash 版本优化首包延迟，适合实时交互。两者功能一致，差异在质量-速度权衡。
3. **声音复刻前置步骤**：使用 CosyVoice 或 Qwen-Audio-TTS 的克隆能力前，需先通过 `voice-enrollment` 或 `qwen-voice-enrollment` 注册音色，获取音色 ID 后在合成请求中引用。
4. **MiniMax 限流较低**：RPM 仅 20 且受 TPM 20,000 约束，高并发场景建议优先选用阿里云百炼自有模型。
5. **版本迭代**：3.1 系列相比 3.0 在噪声鲁棒性和音质上有进一步提升；CosyVoice v3.5 相比 v3 在多语种覆盖和首包延迟上有显著改进。新项目建议直接使用最新版本。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)


