# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型分为 Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert 以及第三方 MiniMax 系列，另有独立的声音复刻/声音设计模型。多数模型输入为文本、输出为音频，支持流式（实时）合成，按「每万字符」计费。本页汇总各模型的能力差异、价格、限流与调用入口，便于选型和接入。

## 模型总览

完整清单见 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 与 [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md)。

### 主力模型（Qwen-Audio-TTS / CosyVoice）

| 模型 | 定位 | 关键特性 |
| --- | --- | --- |
| `qwen-audio-3.1-tts-plus` | 精品音色、内容创作 | free-style 指令遵循 + 细粒度标签控制；对含噪声/混响参考音频鲁棒 |
| `qwen-audio-3.1-tts-flash` | 实时交互 | 低延迟；语气标签、背景设定；多语言与方言 |
| `qwen-audio-3.0-tts-plus` | 高质量生成 | 更多小语种与中文方言，方言发音更正宗 |
| `qwen-audio-3.0-tts-flash` | 实时交互 | 同上，侧重实时体验 |
| `cosyvoice-v3.5-plus` | 超高表现力 | 声音克隆 + 声音设计升级，首包延迟大幅降低 |
| `cosyvoice-v3.5-flash` | 高性能实时 | 同 v3.5 能力，成本更低 |
| `cosyvoice-v3-plus` | 专业克隆/合成 | 5–20s 参考音频即可复刻 |
| `cosyvoice-v3-flash` | 高性能克隆/合成 | 新增德、西、法、意、俄小语种 |

- Qwen-Audio-TTS 系列在文档中明确标注：输入模态 **Text**、输出模态 **Audio**，支持「语气标签」与「背景设定」，可用于控制情绪、语气、角色、语速、音量。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md)。
- CosyVoice v3.5 系列支持中、英、德、法、俄、日、韩、葡、泰、印尼、越南共 11 个语种的实时合成，见 [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md)。

### 其他模型

| 模型 | 说明 |
| --- | --- |
| `qwen3-tts-flash` | 离线合成，17 种拟人音色，同一音色多语言输出 |
| `qwen3-tts-flash-realtime` | 实时版本，能力同上，低延迟 |
| `cosyvoice-v2` | 上一代生成式 TTS，支持实时流式合成 |
| Sambert（`sambert-*-v1`） | SAMBERT+NSFGAN 传统方案，40+ 固定音色，RPM 高 |
| `MiniMax/speech-2.8-hd` / `-turbo`、`MiniMax/speech-02-hd` / `-turbo` | 第三方模型，推理服务供应商为 MiniMax |

### 声音复刻 / 声音设计

| 模型 | 说明 |
| --- | --- |
| `voice-enrollment` | 大模型声音复刻（无需训练）；声音设计基于 FunAudioGen-VD，用文本 Prompt 描述音色/语气/语速/情绪生成声音 |
| `qwen-voice-enrollment` | 千问系列复刻，≥5s 音频即可；配合 `qwen3-tts-vc-realtime` 输出 10 个语种语音 |

> **注意**：[qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) 中提到的配套合成模型 `qwen3-tts-vc-realtime` 未出现在当前语音合成模型列表中，接入前请在控制台确认该模型是否可用。

## 价格与限流

### 华北2（北京），语音合成单价（元/万字符）

| 模型 | 单价 | RPM |
| --- | --- | --- |
| `qwen-audio-3.1-tts-plus` | 1.4 | 180 |
| `qwen-audio-3.0-tts-plus` | 1.4 | 180 |
| `qwen-audio-3.0-tts-flash` | 1 | 180 |
| `cosyvoice-v3.5-plus` | 1.5 | 180 |
| `cosyvoice-v3.5-flash` | 0.8 | 180 |
| `cosyvoice-v3-plus` | 2 | 180 |
| `cosyvoice-v3-flash` | 1 | 180 |
| `cosyvoice-v2` | 2 | 180 |
| `qwen3-tts-flash` | 0.8 | 180 |
| `qwen3-tts-flash-realtime` | 1 | 180 |
| Sambert | 1 | 1200 |
| `MiniMax/speech-2.8-turbo`、`speech-02-turbo` | 2 | 20（TPM 20,000） |
| `MiniMax/speech-2.8-hd`、`speech-02-hd` | 3.5 | 20（TPM 20,000） |

声音复刻/设计计费：`qwen-voice-enrollment` 0.01 元/次；MiniMax 系列 9.9 元/次；`voice-enrollment` 暂无公开定价。

### 新加坡（部署范围：国际）

| 模型 | 单价（元/万字符） |
| --- | --- |
| `qwen-audio-3.1-tts-plus` | 2.19 |
| `qwen-audio-3.0-tts-plus` | 1.49884 |
| `qwen-audio-3.0-tts-flash` | 1.12413 |
| `cosyvoice-v3-plus` | 1.9082 |
| `cosyvoice-v3-flash` | 0.9541 |
| `qwen3-tts-flash` | 0.733924 |
| `qwen3-tts-flash-realtime` | 0.954101 |

新加坡地域 RPM 与北京一致（180；`voice-enrollment` 为 600）。

> **注意**：`cosyvoice-v3.5-plus` / `cosyvoice-v3.5-flash` 与全部 MiniMax 模型、Sambert 仅有华北2（北京）的价格与限流数据，未列出新加坡地域，跨地域部署时不要假设可用。

> **注意**：`qwen-audio-3.1-tts-flash` 文档未给出具体价格与 RPM，仅指向「模型调用计费」和「限流」页面；而同代 Plus 版本已列出 1.4 元/万字符。以控制台实际计费为准。

> **注意**：`qwen-audio-3.1-tts-plus` 新加坡单价（2.19）明显高于 `qwen-audio-3.0-tts-plus`（1.49884），而北京地域两代同为 1.4。国际地域选型时需重新核算成本。

## 上下文与输入限制

- Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert、复刻类模型的「最大输入长度/最大输出长度/上下文长度」在文档中均为 `—`（未公布），长文本需自行分段并做拼接。
- MiniMax 系列明确最大输入长度为 **10000**，且额外受 TPM 20,000 约束。
- 声音复刻参考音频时长：CosyVoice v3 系列 5–20s；`qwen-voice-enrollment` ≥5s。

## 调用方式

各系列使用不同的 API 目录，不能混用：

**Qwen-Audio-TTS 系列**（3.0 / 3.1 的 plus 与 flash）
- 客户端事件、WebSocket 接入、AOQ 接入（Realtime API）
- 非实时 HTTP API：`qwen-audio-tts-http-api`
- 音色列表：Qwen-Audio-TTS 音色列表（3.1-plus、3.1-flash、3.0 各有独立锚点）

**CosyVoice 系列**（v3.5 / v3 / v2）
- 客户端事件、WebSocket 接入、AOQ 接入
- 非实时 HTTP API：`cosyvoice-tts-http-api`（`cosyvoice-v2` 文档仅列出实时三种接入方式）
- 音色列表：CosyVoice 音色列表

**Qwen3-TTS-Flash-Realtime**：Realtime 客户端事件 + WebSocket 交互流程。

**Sambert**：仅客户端事件 + WebSocket 接入，音色通过模型 ID 指定（如 `sambert-zhimiao-emo-v1` 多情感、`sambert-zhichu-v1` 等，完整列表见 [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md)）。

**声音复刻**：`voice-enrollment` 使用音色复刻 HTTP API（`voice-clone-design-http-api`）；`qwen-voice-enrollment` 指向 `qwen-omni-voice-cloning` 文档。

> **注意**：Sambert 文档的「推理服务供应商」章节写作 `sambert-beth-v1`，但音色列表中并无该 ID，只有 `sambert-betty-v1`，疑为笔误，请以音色列表为准。

## 选型建议与注意事项

1. **实时对话/客服**：优先 `qwen-audio-3.1-tts-flash` 或 `cosyvoice-v3.5-flash`（0.8 元/万字符，首包延迟优化）。
2. **有声书/配音/品牌音色**：`qwen-audio-3.1-tts-plus` 或 `cosyvoice-v3.5-plus`。
3. **需要指令化控制情绪/语速/角色**：选 Qwen-Audio-TTS 3.x（语气标签 + 背景设定）或 CosyVoice v3.5（free-style 指令）。
4. **高并发固定音色播报**：Sambert RPM 1200，远高于大模型系列的 180。
5. **MiniMax 系列 RPM 仅 20 且受 TPM 限制**，不适合高并发场景；其推理服务由 MiniMax 提供，数据合规与地域策略需单独评估。
6. 所有价格均为**原价**，不含限时优惠；上线前请在百炼控制台模型市场核对当期价格与配额。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)


