# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型目录汇总了 Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert 以及第三方 MiniMax 系列模型，覆盖实时流式合成、非实时批量合成、声音复刻与声音设计等能力。本页按模型系列梳理各模型的能力定位、计费单价、限流与调用入口，便于开发者在选型阶段快速对比。所有价格均为调用原价，不含控制台限时优惠。

## 模型总览

完整清单见 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 与 [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md)。

### Qwen-Audio-TTS 系列（Text → Audio）

| 模型 | 定位 | 语气标签 / 背景设定 | 可用地域 |
| --- | --- | --- | --- |
| qwen-audio-3.1-tts-plus | 精品音色、内容创作，高音质高分辨率 | 支持 / 支持 | 北京、新加坡 |
| qwen-audio-3.1-tts-flash | 实时交互、低延迟 | 支持 / 支持 | 北京、新加坡、法兰克福（欧盟） |
| qwen-audio-3.0-tts-plus | 高质量生成，强化方言与标签控制 | 支持 / 支持 | 北京、新加坡 |
| qwen-audio-3.0-tts-flash | 实时交互，多小语种与中文方言 | 支持 / 支持 | 北京、新加坡 |

四个模型均支持 free-style 指令遵循与细粒度标签控制（情绪、语气、角色、语速、音量），并对含噪声、混响的参考音频具备更强鲁棒性。Plus 侧重音质与表现力（有声书、影视配音、品牌音色），Flash 侧重首包延迟（语音助手、实时对话、智能客服）。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) 与 [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md)。

### CosyVoice 系列

| 模型 | 关键特性 |
| --- | --- |
| cosyvoice-v3.5-plus | 超高表现力；克隆 + 声音设计升级，free-style 指令控制；首包延迟大幅降低 |
| cosyvoice-v3.5-flash | 高性能实时版本，能力同 v3.5-plus，价格更低 |
| cosyvoice-v3-plus | 高音质、高复刻相似度，5–20s 参考音频即可克隆；支持实时流式合成 |
| cosyvoice-v3-flash | 自然度/韵律/情感提升；克隆新增德、西、法、意、俄小语种 |
| cosyvoice-v2 | 上一代生成式 TTS，支持文本到语音实时流式合成 |

v3.5 系列支持中、英、德、法、俄、日、韩、葡、泰、印尼、越南共 11 个语种的跨语种合成，参见 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)。

### Qwen3-TTS 与 Sambert

- **qwen3-tts-flash**：17 种拟人音色，多语言/方言，同一音色多语言输出，按文本自适应调节语气。
- **qwen3-tts-flash-realtime**：同音色体系的实时流式版本。
- **Sambert**：SAMBERT + NSFGAN 方案，读音准确、韵律自然，提供 40+ 个 `sambert-*-v1` 音色 ID（如 `sambert-zhimiao-emo-v1` 多情感音色），适合固定音色的稳定播报场景，见 [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md)。

### 声音复刻 / 声音设计

| 模型 | 输入要求 | 说明 |
| --- | --- | --- |
| voice-enrollment | 极短音频 | 免训练特征提取复刻；声音设计基于 FunAudioGen-VD，通过文本 Prompt 描述音色、语气、语调、语速、情绪生成声音 |
| qwen-voice-enrollment | ≥5s 音频 | 配合 `qwen3-tts-vc-realtime` 使用，可输出 10 个语种语音 |

详见 [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) 与 [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md)。

### 第三方：MiniMax

`MiniMax/speech-2.8-hd`、`MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-hd`、`MiniMax/speech-02-turbo` 由 MiniMax 提供推理服务，可根据上下文预测情绪与语调。hd 为高保真档，turbo 为低价高速档。

## 关键参数

### 价格（华北2·北京，原价）

| 模型 | 语音合成（元/万字符） | 声音复刻及设计 |
| --- | --- | --- |
| qwen-audio-3.1-tts-plus | 1.4 | — |
| qwen-audio-3.0-tts-plus | 1.4 | — |
| qwen-audio-3.0-tts-flash | 1 | — |
| cosyvoice-v3.5-plus | 1.5 | — |
| cosyvoice-v3.5-flash | 0.8 | — |
| cosyvoice-v3-plus | 2 | — |
| cosyvoice-v3-flash | 1 | — |
| cosyvoice-v2 | 2 | — |
| qwen3-tts-flash | 0.8 | — |
| qwen3-tts-flash-realtime | 1 | — |
| Sambert | 1 | — |
| MiniMax/speech-2.8-hd、speech-02-hd | 3.5 | 9.9 元/次 |
| MiniMax/speech-2.8-turbo、speech-02-turbo | 2 | 9.9 元/次 |
| qwen-voice-enrollment | — | 0.01 元/次 |

新加坡地域价格与北京不同，例如 qwen-audio-3.1-tts-plus 为 2.19、qwen-audio-3.0-tts-plus 为 1.49884、cosyvoice-v3-plus 为 1.9082、qwen3-tts-flash 为 0.733924（元/万字符）。

> **注意**：[qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) 未在页面内直接给出单价与 RPM，而是指向统一的「模型调用计费」与「限流」文档；其余同系列模型均在页面内列出具体数值。集成前请以计费/限流总表或控制台为准，不要按 3.0-flash 的价格推算。

> **注意**：[voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) 标注「暂无公开定价信息」，而 qwen-voice-enrollment 明确为 0.01 元/次。两者是不同模型，不能互相套用价格。

### 上下文与输入长度

- Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert 系列的最大输入/输出长度与上下文长度在文档中均为「—」（未公开），长文本需自行分段。
- MiniMax 四个模型的最大输入长度为 **10000**。

### 限流

| 模型 | RPM | TPM |
| --- | --- | --- |
| Qwen-Audio-TTS / CosyVoice / Qwen3-TTS 各模型 | 180 | — |
| qwen-voice-enrollment | 180 | — |
| voice-enrollment | 600 | — |
| Sambert | 1200 | — |
| MiniMax 系列 | 20 | 20,000 |

MiniMax 的 RPM 仅 20 且受 TPM 约束，批量任务需做队列与退避重试；高并发播报类场景优先考虑 Sambert（1200 RPM）。

## 使用方式

各系列使用不同的 API 目录，**不可混用**：

| 系列 | 实时接入 | 非实时 |
| --- | --- | --- |
| Qwen-Audio-TTS（3.0 / 3.1） | 客户端事件、WebSocket、AOQ（`qwen-audio-tts-api`） | Qwen-Audio-TTS HTTP API |
| CosyVoice（v3 / v3.5） | 客户端事件、WebSocket、AOQ（`cosyvoice-large-model-for-speech-synthesis`） | CosyVoice TTS HTTP API |
| cosyvoice-v2 | 实时 API、WebSocket、AOQ | 文档未列出非实时入口 |
| qwen3-tts-flash-realtime | Qwen-TTS-Realtime 客户端事件 + WebSocket 交互流程 | — |
| Sambert | Sambert 客户端事件 + WebSocket | — |
| voice-enrollment | — | 音色复刻 HTTP API |
| qwen-voice-enrollment | — | 千问音色复刻 HTTP API（`qwen-omni-voice-cloning`） |

音色选择需查阅对应音色列表：Qwen-Audio-TTS 音色列表按模型版本分节（3.1-plus、3.1、3.0-plus、3.0-flash 各自锚点不同），CosyVoice 音色列表同样按 v3-plus / v3-flash 分节。**音色与模型版本强绑定**，跨版本复用音色 ID 可能失败。

典型选型路径：

1. 实时对话/客服 → `qwen-audio-3.1-tts-flash` 或 `cosyvoice-v3.5-flash`（WebSocket 流式）。
2. 有声书/配音等离线高质量 → `qwen-audio-3.1-tts-plus`、`cosyvoice-v3.5-plus`（非实时 HTTP）。
3. 定制音色 → 先调用 `voice-enrollment` / `qwen-voice-enrollment` 注册音色，再用对应合成模型调用。
4. 固定音色大规模播报 → Sambert。

## 限制与注意事项

- **地域覆盖不一致**：仅 `qwen-audio-3.1-tts-flash` 提供德国（法兰克福，部署范围欧盟）；CosyVoice v3.5 系列、cosyvoice-v2、Sambert、MiniMax 系列文档中仅有华北2（北京）。跨境部署前需确认目标地域是否上架。
- **推理服务供应商**：除 MiniMax 系列由 MiniMax 提供推理外，其余均为阿里云百炼。涉及数据合规评估时需区分。
- **复刻音频长度**：CosyVoice v3 系列要求 5–20s 参考音频，qwen-voice-enrollment 要求 ≥5s；过短或质量过差会影响相似度（3.0/3.1 与 v3.5 系列对噪声、混响鲁棒性更好）。
- **价格口径**：所有单价为原价，实际结算以百炼控制台模型市场的活动优惠为准；新加坡与北京价格不同，需按调用地域核算。

> **注意**：[Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) 的「推理服务供应商」写作 `sambert-beth-v1`，但音色列表中为 `sambert-betty-v1`，前者疑为笔误；调用时请使用音色列表中的 ID。

> **注意**：[qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) 被描述为「离线语音合成大模型」但强调低延迟，且页面未给出调用方式；如需流式实时合成，应使用 `qwen3-tts-flash-realtime`。此外 qwen-voice-enrollment 文档提到的配套模型 `qwen3-tts-vc-realtime` 未出现在本目录清单中，属较新或未收录条目，使用前请在控制台确认可用性。

## 来源文档

- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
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
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)


