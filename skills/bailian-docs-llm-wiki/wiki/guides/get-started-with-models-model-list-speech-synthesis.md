# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型分为 Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert 以及第三方 MiniMax 五大系列，覆盖从低延迟实时交互到高保真内容创作的全场景需求。所有模型均支持文本输入、音频输出，部分模型提供声音复刻和 free-style 指令控制能力。本文汇总各模型的定位、价格、限流及调用方式，帮助开发者快速选型接入。

## 模型总览与选型

根据 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 模型列表页，当前可用的语音合成模型如下：

### Qwen-Audio-TTS 系列

| 模型 | 定位 | 核心特性 |
|------|------|----------|
| qwen-audio-3.1-tts-plus | 精品音色 / 内容创作 | 高音质高分辨率，free-style 指令 + 细粒度标签控制，噪声/混响鲁棒性强 |
| qwen-audio-3.1-tts-flash | 实时交互 | 低延迟流式合成，同样支持指令控制和标签控制 |
| qwen-audio-3.0-tts-plus | 高质量专业场景 | 更多小语种和中文方言，增强方言正宗度 |
| qwen-audio-3.0-tts-flash | 实时交互 | 3.0 版低延迟方案，支持多语种多方言 |

**Plus vs Flash**：Plus 侧重音质与表现力（有声书、影视配音、品牌音色），Flash 侧重首包延迟与实时性（语音助手、智能客服）。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) 和 [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md)。

### CosyVoice 系列

| 模型 | 定位 | 核心特性 |
|------|------|----------|
| cosyvoice-v3.5-plus | 超高表现力 | 声音克隆 + 声音设计全面升级，free-style 指令，11 语种 |
| cosyvoice-v3.5-flash | 高性能实时 | 大幅降低首包延迟，发音准确率提升，11 语种 |
| cosyvoice-v3-plus | 专业克隆 + 合成 | 5-20s 参考音频即可复刻，更高音质 |
| cosyvoice-v3-flash | 高性能克隆 + 合成 | 增加德/西/法/意/俄小语种支持 |
| cosyvoice-v2 | 基础流式合成 | 深度融合文本理解的生成式 TTS |

CosyVoice v3.5 支持的语种：中、英、德、法、俄、日、韩、葡、泰、印尼、越南。参见 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)。

### 其他模型

| 模型 | 供应商 | 说明 |
|------|--------|------|
| qwen3-tts-flash | 阿里云百炼 | 离线合成，17 种拟人音色，多语言多方言 |
| qwen3-tts-flash-realtime | 阿里云百炼 | 实时版本，同等音色能力 |
| MiniMax/speech-2.8-hd | MiniMax | 高保真，上下文情绪预测 |
| MiniMax/speech-2.8-turbo | MiniMax | 低延迟版本 |
| MiniMax/speech-02-hd | MiniMax | 上一代高保真 |
| MiniMax/speech-02-turbo | MiniMax | 上一代低延迟 |
| Sambert 系列 | 阿里云百炼 | 传统 DNN 方案，40+ 预置音色，RPM 高达 1200 |

### 声音复刻服务

| 模型 | 用途 | 最低音频要求 |
|------|------|-------------|
| voice-enrollment | CosyVoice 系列声音复刻 + FunAudioGen-VD 声音设计 | 极短音频 |
| qwen-voice-enrollment | Qwen 系列声音复刻，配合 qwen3-tts-vc-realtime 使用 | ≥5s |

详见 [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) 和 [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md)。

## 价格对比（华北2-北京，原价）

| 模型 | 计费单位 | 单价（元） |
|------|----------|-----------|
| qwen-audio-3.1-tts-plus | 每万字符 | 1.4 |
| qwen-audio-3.0-tts-plus | 每万字符 | 1.4 |
| qwen-audio-3.0-tts-flash | 每万字符 | 1.0 |
| cosyvoice-v3.5-plus | 每万字符 | 1.5 |
| cosyvoice-v3.5-flash | 每万字符 | 0.8 |
| cosyvoice-v3-plus | 每万字符 | 2.0 |
| cosyvoice-v3-flash | 每万字符 | 1.0 |
| cosyvoice-v2 | 每万字符 | 2.0 |
| qwen3-tts-flash | 每万字符 | 0.8 |
| qwen3-tts-flash-realtime | 每万字符 | 1.0 |
| MiniMax/speech-2.8-hd | 每万字符 | 3.5 |
| MiniMax/speech-2.8-turbo | 每万字符 | 2.0 |
| Sambert | 每万字符 | 1.0 |
| qwen-voice-enrollment | 每次复刻 | 0.01 |
| MiniMax 声音复刻 | 每次复刻 | 9.9 |

> **注意**：`qwen-audio-3.1-tts-flash` 的计费方式为 **按 Token 计费**（输入 1.5 元/百万 Token，输出 12 元/百万 Token），与其他 Qwen-Audio-TTS 模型按字符计费不同。开发者在成本估算时需注意区分，不可直接按字符数换算对比。

新加坡区域价格普遍略高于北京区域，具体以各模型文档为准。活动优惠请前往[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)查看。

## 限流（RPM）

| 模型类别 | RPM |
|----------|-----|
| Qwen-Audio-TTS / CosyVoice / Qwen3-TTS 全系列 | 180 |
| voice-enrollment | 600 |
| qwen-voice-enrollment | 180 |
| MiniMax 全系列 | 20（另有 TPM 限制 20,000） |
| Sambert | 1200 |

MiniMax 系列同时受 TPM（每分钟 Token 数）约束，最大输入长度为 10,000 字符。其余模型的上下文长度限制未在文档中明确标注。

## 调用方式

各系列模型提供不同的 API 接入协议：

### Qwen-Audio-TTS 系列（3.0 / 3.1）

- **WebSocket 实时流式接入** — 适用于实时对话场景
- **AOQ 接入** — 异步队列模式
- **非实时 HTTP API** — 适用于离线批量合成
- **客户端事件协议** — WebSocket 上层事件定义

### CosyVoice 系列（v2 / v3 / v3.5）

- **WebSocket 实时流式接入**
- **AOQ 接入**
- **非实时 HTTP API**
- **客户端事件协议**

> **注意**：`cosyvoice-v2` 仅支持实时 API（WebSocket / AOQ），不提供非实时 HTTP API。如需离线合成请选择 v3 及以上版本。

### Qwen3-TTS-Flash-Realtime

- **WebSocket 接入**（独立协议，与 Qwen-Audio-TTS 不通用）

### Sambert

- **WebSocket 接入**（独立协议）

### 声音复刻

- `voice-enrollment` → 音色复刻 HTTP API
- `qwen-voice-enrollment` → 千问音色复刻 HTTP API（独立接口）

## 关键能力对比

| 能力 | Qwen-Audio 3.x | CosyVoice v3.5 | CosyVoice v3 | Qwen3-TTS | MiniMax | Sambert |
|------|:-:|:-:|:-:|:-:|:-:|:-:|
| 语气标签控制 | ✅ | — | — | — | — | — |
| 背景设定 | ✅ | — | — | — | — | — |
| free-style 指令 | ✅ | ✅ | — | — | — | — |
| 声音复刻 | ✅（含噪声音频鲁棒） | ✅ | ✅（5-20s） | 需配合 enrollment | ✅ | ❌ |
| 流式合成 | ✅ | ✅ | ✅ | realtime 版支持 | — | ✅ |
| 多语种 | 多语种+方言 | 11 语种 | 中英+德西法意俄 | 多语种+方言 | 上下文情绪预测 | 中英+部分小语种 |

## 部署区域

- **华北2（北京）**：所有模型均可用
- **新加坡（国际）**：Qwen-Audio-TTS 全系列、CosyVoice v3 系列、Qwen3-TTS 系列、voice-enrollment、qwen-voice-enrollment 可用；CosyVoice v3.5 和 v2、MiniMax、Sambert 仅限北京区域

## 注意事项

1. **版本选择**：优先使用最新版本（3.1 > 3.0，v3.5 > v3 > v2），新版本在音质、延迟、语种覆盖上均有提升。
2. **声音复刻流程**：先调用 enrollment 接口注册音色获取 voice_id，再在合成请求中指定该 voice_id。Qwen 系列和 CosyVoice 系列的 enrollment 接口互不通用。
3. **成本控制**：对延迟不敏感的批量场景，优先选择 `cosyvoice-v3.5-flash` 或 `qwen3-tts-flash`（0.8 元/万字符），性价比最高。
4. **MiniMax 限流较低**（RPM=20），高并发场景建议使用阿里云自有模型或提前申请配额提升。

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


