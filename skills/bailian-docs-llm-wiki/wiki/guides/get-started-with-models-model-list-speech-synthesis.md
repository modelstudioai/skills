# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型分为 Qwen-Audio-TTS、CosyVoice、声音复刻/设计服务，以及第三方与传统模型四大类，输入模态均为 Text、输出为 Audio。各系列均提供 Plus（侧重音质与表现力）和 Flash（侧重低延迟实时交互）两档，按合成字符数计费，并支持流式与非流式两种调用路径。本页汇总可用模型、价格、限流与接入方式，便于选型和集成。

## 支持的模型

完整清单见 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 与 [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md)。

### Qwen-Audio-TTS 系列（阿里云百炼）

| 模型 | 定位 | 语气标签 / 背景设定 | 可用地域 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-tts-plus` | 精品音色、有声内容、影视配音 | 支持 / 支持 | 北京、新加坡 |
| `qwen-audio-3.1-tts-flash` | 语音助手、实时对话、智能客服 | 支持 / 支持 | 北京、新加坡、法兰克福（欧盟） |
| `qwen-audio-3.0-tts-plus` | 高音质专业场景，更多小语种与中文方言 | 支持 / 支持 | 北京、新加坡 |
| `qwen-audio-3.0-tts-flash` | 低延迟交互，方言发音增强 | 支持 / 支持 | 北京、新加坡 |

共同能力：free-style 指令遵循 + 细粒度标签控制（情绪、语气、角色、语速、音量、合成风格）；声音复刻场景对含噪声、混响的参考音频鲁棒性更强。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md)。

### CosyVoice 系列（通义实验室 / 阿里云百炼）

| 模型 | 关键特性 | 多语种 |
| --- | --- | --- |
| `cosyvoice-v3.5-plus` | 超高表现力，声音克隆 + 声音设计升级，首包延迟大幅降低 | 中、英、德、法、俄、日、韩、葡、泰、印尼、越南 |
| `cosyvoice-v3.5-flash` | 同上能力的高性能版本，实时合成 | 同上 |
| `cosyvoice-v3-plus` | 高音质、高复刻相似度，5–20s 参考音频即可克隆 | — |
| `cosyvoice-v3-flash` | 自然度/韵律/情感提升，克隆新增德、西、法、意、俄 | 德、西、法、意、俄等 |
| `cosyvoice-v2` | 上一代生成式 TTS，支持实时流式合成 | — |

v3.5 系列支持 free-style 指令控制，说话人相似度高。参考 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md)、[cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md)。

### 声音复刻与声音设计

| 模型 | 说明 | 计费 | RPM |
| --- | --- | --- | --- |
| `qwen-voice-enrollment` | ≥5s 音频复刻，配合 `qwen3-tts-vc-realtime` 输出 10 个语种 | 0.01 元/次 | 180 |
| `voice-enrollment` | 免训练特征提取复刻；声音设计基于 FunAudioGen-VD，用文本 Prompt 描述音色/语气/语速/情绪 | 暂无公开定价 | 600 |

两者的 API 入口不同：`qwen-voice-enrollment` 走千问音色复刻 HTTP API，`voice-enrollment` 走通用音色复刻/设计 HTTP API，不可混用。

### 第三方与传统模型

| 模型 | 供应商 | 最大输入 | 备注 |
| --- | --- | --- | --- |
| `MiniMax/speech-2.8-hd`、`MiniMax/speech-02-hd` | MiniMax | 10000 | HD 音质档 |
| `MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-turbo` | MiniMax | 10000 | Turbo 低延迟档 |
| `qwen3-tts-flash` | 阿里云百炼 | — | 离线合成，17 种拟人音色 |
| `qwen3-tts-flash-realtime` | 阿里云百炼 | — | 实时合成，17 种拟人音色，同一音色多语言输出 |
| `sambert-*-v1` | 阿里云百炼 | — | SAMBERT+NSFGAN，40+ 预置音色（如 `sambert-zhimiao-emo-v1` 多情感） |

MiniMax 模型能根据上下文预测情绪与语调，适用于播客、有声书、数字人等场景，参见 [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md)。Sambert 音色 ID 列表见 [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md)。

## 关键参数与价格

以下为华北2（北京）原价，单位「元/万字符」，不含限时优惠；活动价请在百炼控制台模型广场查看。

| 模型 | 北京 | 新加坡（国际） | RPM |
| --- | --- | --- | --- |
| qwen-audio-3.1-tts-plus | 1.4 | 2.19 | 180 |
| qwen-audio-3.0-tts-plus | 1.4 | 1.49884 | 180 |
| qwen-audio-3.0-tts-flash | 1 | 1.12413 | 180 |
| cosyvoice-v3.5-plus | 1.5 | 未列出 | 180 |
| cosyvoice-v3.5-flash | 0.8 | 未列出 | 180 |
| cosyvoice-v3-plus | 2 | 1.9082 | 180 |
| cosyvoice-v3-flash | 1 | 0.9541 | 180 |
| cosyvoice-v2 | 2 | 未列出 | 180 |
| qwen3-tts-flash | 0.8 | 0.733924 | 180 |
| qwen3-tts-flash-realtime | 1 | 0.954101 | 180 |
| MiniMax speech-*-hd | 3.5（+ 复刻 9.9 元/次） | 未列出 | 20（TPM 20,000） |
| MiniMax speech-*-turbo | 2（+ 复刻 9.9 元/次） | 未列出 | 20（TPM 20,000） |
| sambert-*-v1 | 1 | 未列出 | 1200 |

要点：

- **限流维度**：百炼自研模型仅约束 RPM；MiniMax 同时约束 RPM 与 TPM（20,000 tokens/分钟），长文本批量合成需自行做节流与切分。
- **上下文限制**：除 MiniMax 明确最大输入 10000 外，其余模型的输入/输出长度在原文中均未给出具体值，长文本建议分段提交并以实际接口报错为准。
- **地域差异**：新加坡与北京价格不一致，且部分模型仅在单一地域提供；跨境部署前先确认目标地域是否上架。

> **注意**：`qwen-audio-3.1-tts-flash` 的文档未内联价格与限流表，而是指向「模型调用计费」和「限流」汇总页；其部署地域多出德国（法兰克福，欧盟范围）。不要按 3.0-flash 的 1 元/万字符推算 3.1-flash 成本。

> **注意**：`qwen-audio-3.1-tts-plus` 新加坡价格为 2.19 元/万字符，明显高于同档 `qwen-audio-3.0-tts-plus` 的 1.49884，两者并非同一价格体系，跨版本迁移时需重新核算。

> **注意**：`voice-enrollment` 标注「暂无公开定价信息」，而 `qwen-voice-enrollment` 为 0.01 元/次。二者是不同服务，不能互相套用价格；`voice-enrollment` 的实际计费请向控制台或商务确认。

## 使用方式

### 接入协议

| 模型族 | 实时（流式） | 非实时 |
| --- | --- | --- |
| Qwen-Audio-TTS（3.0 / 3.1） | 客户端事件、WebSocket、AOQ | 非实时 HTTP API（Qwen-Audio-TTS 专用） |
| CosyVoice v3 / v3.5 | 客户端事件、WebSocket、AOQ | 非实时 HTTP API（CosyVoice 专用） |
| cosyvoice-v2 | 客户端事件、WebSocket、AOQ | 原文未列出 HTTP 入口 |
| qwen3-tts-flash-realtime | 客户端事件、WebSocket | — |
| Sambert | 客户端事件、WebSocket | — |
| voice-enrollment / qwen-voice-enrollment | — | 各自的音色复刻 HTTP API |

选型建议：

1. **实时对话/语音助手** → Flash 档（`qwen-audio-3.1-tts-flash`、`cosyvoice-v3.5-flash`、`qwen3-tts-flash-realtime`），走 WebSocket 或 AOQ，关注首包延迟。
2. **有声书/配音/品牌音色** → Plus 档（`qwen-audio-3.1-tts-plus`、`cosyvoice-v3.5-plus`），可用非实时 HTTP 批量生成。
3. **定制音色** → 先调用 enrollment 类接口注册音色，再用对应合成模型引用该音色；CosyVoice v3/v3.5 与 Qwen-Audio-TTS 均支持复刻链路，但注册接口不通用。
4. **固定播报、成本敏感** → `sambert-*-v1`（1 元/万字符，RPM 1200）或 `qwen3-tts-flash`（0.8 元/万字符）。

### 表达力控制

Qwen-Audio-TTS 与 CosyVoice v3.5 支持两类控制手段：

- **free-style 指令**：用自然语言描述期望的情绪、角色、语速、音量与风格。
- **细粒度标签**：语气标签 + 背景设定（Qwen-Audio-TTS 在北京、新加坡、法兰克福均标注支持）。

具体标签语法与音色 ID 需查阅各模型对应的「音色列表」与 API 参考页，不同版本的音色集合不互通（例如 3.1-plus 与 3.0-plus 指向不同的音色列表锚点）。

## 限制和注意事项

- **音色与版本绑定**：升级模型版本时须同步更换音色 ID，旧音色不保证在新版本可用。
- **克隆参考音频**：CosyVoice v3 系列要求 5–20s；`qwen-voice-enrollment` 要求 ≥5s。过短音频会影响相似度。
- **RPM 不等于并发**：流式 WebSocket 长连接场景下，请求数统计口径与短 HTTP 请求不同，压测时以实际限流响应为准。
- **第三方模型 SLA**：MiniMax 系列推理服务由 MiniMax 提供，故障排查与配额调整路径与百炼自研模型不同。
- **文档完整性**：多数模型的「上下文限制」为空值（—），`cosyvoice-v3.5-*`、`cosyvoice-v2`、MiniMax、Sambert 未列出新加坡地域信息，不代表一定不支持，需在控制台确认。

## 来源文档

- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)


