# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型分为 Qwen-Audio-TTS、CosyVoice、声音复刻/设计（voice-enrollment）以及第三方与传统模型（MiniMax、Sambert 等）四类，输入文本、输出音频，多数支持流式合成。本页汇总各模型的能力差异、计费单价、限流、可用地域与调用入口，便于选型与接入。模型清单以 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 目录页为准。

## 模型选型概览

| 模型 | 定位 | 关键能力 |
| --- | --- | --- |
| `qwen-audio-3.1-tts-plus` | 精品音色、内容创作 | 高音质/高分辨率，free-style 指令、细粒度标签、语气标签、背景设定；复刻抗噪声/混响 |
| `qwen-audio-3.1-tts-flash` | 实时交互 | 低延迟，能力项与 Plus 一致，额外支持德国（法兰克福，部署范围欧盟） |
| `qwen-audio-3.0-tts-plus` | 高质量生成 | 更多小语种与中文方言，标签控制、语气标签、背景设定 |
| `qwen-audio-3.0-tts-flash` | 实时交互 | 3.0 代低延迟版本 |
| `cosyvoice-v3.5-plus` / `-flash` | 高表现力 / 高性能 | 声音克隆 + 声音设计，free-style 指令控制，首包延迟大幅降低；中、英、德、法、俄、日、韩、葡、泰、印尼、越南 |
| `cosyvoice-v3-plus` / `-flash` | 专业克隆 / 高性价比 | 5–20s 参考音频即可克隆；v3-flash 增加德、西、法、意、俄 |
| `cosyvoice-v2` | 上一代生成式 TTS | 实时流式合成 |
| `qwen3-tts-flash` / `-realtime` | 拟人音色 TTS | 17 种音色，多语言/方言，同一音色多语言输出，语气自适应 |
| `voice-enrollment` | 声音复刻 + 声音设计 | 免训练复刻；声音设计基于 FunAudioGen-VD，用文本 Prompt 描述音色/情绪 |
| `qwen-voice-enrollment` | 千问系声音复刻 | ≥5s 音频复刻，配合 `qwen3-tts-vc-realtime` 输出 10 个语种 |
| `MiniMax/speech-2.8-hd` / `-turbo`、`speech-02-hd` / `-turbo` | 第三方 TTS | 上下文情绪/语调预测，最大输入 10000 字符 |
| Sambert 系列（如 `sambert-zhichu-v1`） | 传统 TTS | SAMBERT+NSFGAN，40+ 预置音色，高并发 |

选型建议：
- 追求音质与表现力（有声书、影视配音、品牌音色）→ Plus 档（Qwen-Audio-3.1-Plus 或 CosyVoice-v3.5-Plus）。
- 语音助手、实时对话、智能客服 → Flash 档或 `qwen3-tts-flash-realtime`。
- 需要定制音色 → 先用复刻/设计模型注册音色，再用对应 TTS 模型合成。
- 大批量、成本敏感、固定音色播报 → Sambert（RPM 1200）。

## 计费与限流

### 华北2（北京）单价（原价，元）

| 模型 | 语音合成（每万字符） | 声音复刻/设计 | RPM |
| --- | --- | --- | --- |
| qwen-audio-3.1-tts-plus | 1.4 | — | 180 |
| qwen-audio-3.0-tts-plus | 1.4 | — | 180 |
| qwen-audio-3.0-tts-flash | 1 | — | 180 |
| cosyvoice-v3.5-plus | 1.5 | — | 180 |
| cosyvoice-v3.5-flash | 0.8 | — | 180 |
| cosyvoice-v3-plus | 2 | — | 180 |
| cosyvoice-v3-flash | 1 | — | 180 |
| cosyvoice-v2 | 2 | — | 180 |
| qwen3-tts-flash | 0.8 | — | 180 |
| qwen3-tts-flash-realtime | 1 | — | 180 |
| qwen-voice-enrollment | — | 0.01 元/次 | 180 |
| voice-enrollment | — | 暂无公开定价 | 600 |
| MiniMax/speech-2.8-hd、speech-02-hd | 3.5 | 9.9 元/次 | 20（TPM 20,000） |
| MiniMax/speech-2.8-turbo、speech-02-turbo | 2 | 9.9 元/次 | 20（TPM 20,000） |
| Sambert | 1 | — | 1200 |

### 新加坡单价（部署范围：国际）

| 模型 | 每万字符（元） |
| --- | --- |
| qwen-audio-3.1-tts-plus | 2.19 |
| qwen-audio-3.0-tts-plus | 1.49884 |
| qwen-audio-3.0-tts-flash | 1.12413 |
| cosyvoice-v3-plus | 1.9082 |
| cosyvoice-v3-flash | 0.9541 |
| qwen3-tts-flash | 0.733924 |
| qwen3-tts-flash-realtime | 0.954101 |
| qwen-voice-enrollment | 0.01 元/次 |

新加坡地域上述模型 RPM 均为 180（`voice-enrollment` 为 600）。以上均为原价，不含限时优惠，实际以百炼控制台模型市场为准。

> **注意**：[qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) 的价格与限流未在文档内列出，而是指向统一的「模型调用计费」与「限流」页面；其余同系列文档直接给出数值。接入前请以计费/限流总页或控制台为准，不要按 3.0-flash 的价格推算。

> **注意**：`qwen-audio-3.1-tts-plus` 新加坡单价（2.19）高于 `qwen-audio-3.0-tts-plus`（1.49884），且高于其北京价（1.4）；跨地域部署时需重新核算成本。

## 地域与能力支持

- **华北2（北京）**：全部模型可用。
- **新加坡（国际）**：Qwen-Audio-TTS 3.0/3.1、CosyVoice-v3 系列、qwen3-tts 系列、两个 enrollment 模型可用。
- **德国（法兰克福，欧盟）**：目前仅 `qwen-audio-3.1-tts-flash` 明确列出。
- CosyVoice-v3.5 系列、CosyVoice-v2、MiniMax 系列、Sambert 在原始文档中仅给出北京地域数据。

Qwen-Audio-TTS 3.0/3.1 四个模型的能力项一致：输入 **Text**、输出 **Audio**，支持**语气标签**与**背景设定**。

## 调用方式

不同模型族使用不同的 API 目录，不可混用：

| 模型族 | 接入方式 |
| --- | --- |
| Qwen-Audio-TTS 3.0/3.1 | 客户端事件、WebSocket 接入、AOQ 接入、非实时 HTTP API（`qwen-audio-tts-*`） |
| CosyVoice v3/v3.5 | 客户端事件、WebSocket 接入、AOQ 接入、非实时 HTTP API（`cosyvoice-*`） |
| cosyvoice-v2 | 实时 API、WebSocket、AOQ（无非实时 HTTP） |
| qwen3-tts-flash-realtime | Qwen-TTS-Realtime 客户端事件 + WebSocket 交互流程 |
| Sambert | Sambert 客户端事件 + WebSocket |
| voice-enrollment / qwen-voice-enrollment | 音色复刻 HTTP API（千问系指向 `qwen-omni-voice-cloning`） |

音色列表分别位于 Qwen-Audio-TTS 音色列表与 CosyVoice 音色列表页，各模型对应不同锚点（如 3.1-plus 与 3.1-flash 使用不同音色集合），选音色时需确认模型版本匹配。

> **注意**：[qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) 文档未提供「调用方式」章节，且被描述为“离线语音合成大模型”，与同名的 `-realtime` 版本定位不同；如需流式低延迟，请使用 `qwen3-tts-flash-realtime` 并参考其 WebSocket 文档。

## 声音复刻与声音设计

- `voice-enrollment`：免训练特征提取，极短音频即可复刻；声音设计使用 FunAudioGen-VD，通过文本 Prompt 描述音色、语气、语调、语速、情绪生成音色，不依赖参考音频质量。详见 [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md)。
- `qwen-voice-enrollment`：≥5s 音频，配合 `qwen3-tts-vc-realtime` 输出 10 语种，按次计费 0.01 元。
- CosyVoice-v3 系列：5–20s 参考音频；v3.5 系列对克隆与设计效果全面升级，并支持 free-style 指令控制。
- MiniMax 系列：声音复刻/设计按次计费 9.9 元，与合成费用分开计算。

> **注意**：`voice-enrollment` 标注“暂无公开定价信息”，而 `qwen-voice-enrollment` 明确为 0.01 元/次，两者不可互相套用；使用 `voice-enrollment` 前请在控制台确认计费方式。

## 限制与注意事项

1. **上下文长度未公开**：除 MiniMax 系列标注最大输入 10000 字符外，其余模型的最大输入/输出长度与上下文长度在文档中均为「—」，长文本需自行分段并做拼接。
2. **限流差异大**：百炼自研 TTS 普遍 180 RPM，Sambert 1200 RPM，`voice-enrollment` 600 RPM，而 MiniMax 仅 20 RPM / 20,000 TPM，高并发场景需提前评估或申请提额。
3. **第三方供应商**：MiniMax 系列的推理服务供应商为 MiniMax（非阿里云百炼），数据流向与合规评估需单独考虑；其余模型供应商均为阿里云百炼。
4. **音色 ID 命名**：Sambert 通过独立模型 ID 区分音色（如 `sambert-zhimiao-emo-v1` 为多情感音色）。

> **注意**：[Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) 正文中的供应商示例写作 `sambert-beth-v1`，但音色列表中为 `sambert-betty-v1`，疑为笔误；调用时请以音色列表中的 ID 为准。

5. **版本迁移**：3.1 相对 3.0 主要提升音质、分辨率与复刻鲁棒性；CosyVoice v3.5 相对 v3 降低首包延迟并扩展语种，但 v3.5 目前仅北京可用，国际业务需继续使用 v3 或 Qwen-Audio-TTS。

## 来源文档

- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)


