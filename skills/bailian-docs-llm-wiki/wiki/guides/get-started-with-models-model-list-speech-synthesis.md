# get started with models model list speech synthesis

百炼平台的语音合成（TTS）模型列表涵盖 Qwen-Audio-TTS、CosyVoice、Qwen3-TTS、Sambert 四个自研系列，以及第三方 MiniMax 语音大模型，另有 `voice-enrollment` / `qwen-voice-enrollment` 两个声音复刻与声音设计服务。所有模型输入为文本、输出为音频，按合成字符数计费（复刻类按次计费），支持流式与非实时两种调用形态。本页汇总各模型的定位、价格、限流与接入方式，便于选型和快速接入。

## 模型总览

完整目录见 [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) 与 [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md)。

### Qwen-Audio-TTS 系列（推荐新项目使用）

| 模型 ID | 定位 | 北京价格（元/万字符） | 新加坡价格 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-tts-plus` | 精品音色、高分辨率音质，内容创作/影视配音 | 1.4 | 2.19 |
| `qwen-audio-3.1-tts-flash` | 低延迟实时交互 | 见计费文档 | 见计费文档 |
| `qwen-audio-3.0-tts-plus` | 上一代高质量版本 | 1.4 | 1.49884 |
| `qwen-audio-3.0-tts-flash` | 上一代实时版本 | 1 | 1.12413 |

共同能力：多语言与中文方言、流式合成、free-style 指令遵循、细粒度标签控制（情绪、语气、角色、语速、音量）、语气标签与背景设定。3.1 版本在声音复刻场景对含噪声/混响参考音频的鲁棒性更强。详见 [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md)。

### CosyVoice 系列

| 模型 ID | 定位 | 北京价格 | 新加坡价格 |
| --- | --- | --- | --- |
| `cosyvoice-v3.5-plus` | 超高表现力，声音克隆 + 声音设计升级 | 1.5 | — |
| `cosyvoice-v3.5-flash` | v3.5 高性能版，首包延迟大幅降低 | 0.8 | — |
| `cosyvoice-v3-plus` | 高音质、高复刻相似度 | 2 | 1.9082 |
| `cosyvoice-v3-flash` | 自然度/韵律提升，增加德西法意俄小语种 | 1 | 0.9541 |
| `cosyvoice-v2` | 早期生成式流式合成模型 | 2 | — |

v3.5 支持中、英、德、法、俄、日、韩、葡、泰、印尼、越南共 11 个语种的跨语种实时合成；v3 系列克隆仅需 **5–20 秒**参考音频。参见 [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) 与 [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md)。

### Qwen3-TTS 与 Sambert（存量模型）

| 模型 ID | 说明 | 北京价格 | RPM |
| --- | --- | --- | --- |
| `qwen3-tts-flash` | 离线合成，17 种拟人音色，同一音色多语言输出 | 0.8 | 180 |
| `qwen3-tts-flash-realtime` | 实时合成，17 种拟人音色 | 1 | 180 |
| `sambert-*-v1` | SAMBERT+NSFGAN 传统方案，42 个固定音色 | 1 | 1200 |

Sambert 通过独立模型 ID 选择音色（如 `sambert-zhimiao-emo-v1` 支持多情感、`sambert-zhiying-v1` 等），完整清单见 [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md)。

### MiniMax 第三方模型

| 模型 ID | 语音合成（元/万字符） | 声音复刻及设计（元/次） |
| --- | --- | --- |
| `MiniMax/speech-2.8-hd` | 3.5 | 9.9 |
| `MiniMax/speech-2.8-turbo` | 2 | 9.9 |
| `MiniMax/speech-02-hd` | 3.5 | 9.9 |
| `MiniMax/speech-02-turbo` | 2 | 9.9 |

推理服务供应商为 **MiniMax**（非阿里云百炼），仅在华北2（北京）提供，最大输入长度 10000，RPM 20、TPM 20,000。hd 侧重音质，turbo 侧重速度与成本。

### 声音复刻 / 声音设计

| 模型 ID | 说明 | 计费 | RPM |
| --- | --- | --- | --- |
| `voice-enrollment` | 免训练特征提取复刻；声音设计基于 FunAudioGen-VD，用文本 Prompt 描述音色/语气/情绪生成声音 | 暂无公开定价 | 600 |
| `qwen-voice-enrollment` | ≥5 秒音频即可复刻，配合 `qwen3-tts-vc-realtime` 输出 10 个语种 | 0.01 元/次 | 180 |

> **注意**：[voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) 标注"暂无公开定价信息"，而 [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) 明确为 0.01 元/次，两者是不同服务，不要混用。另外 `qwen-voice-enrollment` 文档提到需搭配 `qwen3-tts-vc-realtime` 使用，但该模型未出现在当前语音合成模型列表中，接入前请在控制台确认可用性。

## 关键参数与限制

- **模态**：全部为 Text → Audio。Qwen-Audio-TTS 系列额外声明支持「语气标签」和「背景设定」。
- **上下文限制**：除 MiniMax 系列标注最大输入 10000 外，其余模型的最大输入/输出长度与上下文长度在原文中均为空（—），实际单次文本上限请以对应 API 参考为准。
- **限流**：自研 TTS 模型统一 RPM 180；`voice-enrollment` 为 600；Sambert 为 1200；MiniMax 为 RPM 20 + TPM 20,000。高并发场景需提前评估或申请提额。
- **地域**：北京为全量地域；新加坡覆盖 Qwen-Audio-TTS 3.0/3.1、CosyVoice v3 系列、Qwen3-TTS、`qwen-voice-enrollment`；德国（法兰克福，部署范围欧盟）目前仅 `qwen-audio-3.1-tts-flash` 列出。CosyVoice v3.5 与 MiniMax、Sambert 仅北京可用。
- **计费口径**：合成按「每万字符」计费，复刻/设计按「次」计费；页面价格为原价，不含限时优惠，实际以百炼控制台模型市场为准。

> **注意**：`qwen-audio-3.1-tts-flash` 的价格与限流未在模型页直接给出，而是外链至「模型调用计费」和「限流」文档；同系列其他型号则内嵌价格表。做成本估算时不要按 3.0-flash 的 1 元/万字符直接套用。

> **注意**：`qwen-audio-3.1-tts-plus` 新加坡价格为 2.19 元/万字符，明显高于 3.0-plus 的 1.49884，跨境部署时需重新核算成本。

## 使用方式

### 1. 选择接入协议

自研主力模型（Qwen-Audio-TTS、CosyVoice v3/v3.5）均提供四种入口：

| 方式 | 适用场景 |
| --- | --- |
| WebSocket 接入 | 实时流式合成，边生成边播放 |
| 客户端事件（Realtime API） | 基于事件协议的实时会话式集成 |
| AOQ 接入 | 移动端/端侧 SDK 接入 |
| 非实时 HTTP API | 一次性长文本合成，返回完整音频 |

注意两套 API 家族互不通用：Qwen-Audio-TTS 走 `qwen-audio-tts-*` 接口，CosyVoice 走 `cosyvoice-*` 接口，请求体与事件定义不同，切换模型系列需同步改造客户端。

### 2. 特殊模型的入口差异

- `cosyvoice-v2`：仅提供实时 API / WebSocket / AOQ，**无非实时 HTTP API**。
- `qwen3-tts-flash-realtime`、`sambert-*-v1`：仅提供 API 参考 + WebSocket 接入。
- `qwen3-tts-flash`：模型页未列出调用方式链接，请参考离线语音合成 API 文档。
- MiniMax 系列：模型页未给出调用方式章节，需查阅第三方模型接入文档。
- 复刻类模型：走独立的「音色复刻 HTTP API」，先注册音色获得 voice ID，再在合成请求中引用。

### 3. 典型流程

1. 在百炼控制台开通模型服务并获取 API Key。
2. 选定模型 ID 与地域（北京 / 新加坡 / 法兰克福 endpoint 不同）。
3. 如需定制音色：调用 `voice-enrollment` 或 `qwen-voice-enrollment` 上传参考音频（CosyVoice 建议 5–20s，Qwen 复刻 ≥5s），或使用声音设计以文本 Prompt 生成音色。
4. 调用合成接口，传入文本、voice、输出音频格式；实时场景使用 WebSocket 分片发送文本并接收音频帧。
5. 需要情绪/语速控制时，使用 free-style 自然语言指令或细粒度标签（Qwen-Audio-TTS 系列支持）。

## 选型建议与注意事项

- **实时对话/语音助手**：优先 `qwen-audio-3.1-tts-flash` 或 `cosyvoice-v3.5-flash`（0.8 元/万字符，首包延迟优化）。
- **有声书/影视配音/品牌音色**：`qwen-audio-3.1-tts-plus` 或 `cosyvoice-v3.5-plus`。
- **成本敏感的大批量离线合成**：`cosyvoice-v3.5-flash`、`qwen3-tts-flash`（0.8）优于 plus 档。
- **固定音色、超高并发**：Sambert RPM 1200，但表现力和语种覆盖弱于大模型系列。
- **迁移提示**：`cosyvoice-v2`（2 元）已被 v3-flash（1 元）在价格与效果上双重超越；`qwen3-tts-flash` 系列已归入「其他模型」目录，新项目建议直接使用 Qwen-Audio-TTS 3.1 系列。
- 表中"—"表示该地域未列出该模型，不代表一定不可用，上线前请在控制台模型市场核对地域与配额。

## 来源文档

- [qwen-audio-3.1-tts-plus](../../raw/_short/qwen-audio-3-1-tts-plus-897ef4dc179edd29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus)
- [语音合成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis)
- [qwen-audio-3.0-tts-plus](../../raw/_short/qwen-audio-3-0-tts-plus-ce1da4289a9ab28a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-plus)
- [qwen-audio-3.0-tts-flash](../../raw/_short/qwen-audio-3-0-tts-flash-37b3ff398c656d19.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-tts-flash)
- [qwen-audio-3.1-tts-flash](../../raw/_short/qwen-audio-3-1-tts-flash-e5865533dd0cb436.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-flash)
- [cosyvoice-v3.5-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-plus)
- [cosyvoice-v3-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-plus)
- [cosyvoice-v3.5-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-5-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-5-flash)
- [voice-enrollment](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/voice-enrollment.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-enrollment)
- [qwen-voice-enrollment](../../raw/_short/qwen-voice-enrollment-ac3f90180eac88e9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-voice-enrollment)
- [MiniMax/speech-2.8-hd](../../raw/_short/speech-2-8-hd-53f31ae07031b109.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-hd)
- [MiniMax/speech-2.8-turbo](../../raw/_short/speech-2-8-turbo-7cb738b10dafa66a.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-2-8-turbo)
- [MiniMax/speech-02-hd](../../raw/_short/speech-02-hd-5c1294e66f89cf9e.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-hd)
- [其他模型](../../raw/_short/model-list-speech-synthesis-other-models-04c4a185ed0b3048.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-synthesis-other-models)
- [cosyvoice-v3-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-synthesis/cosyvoice-v3-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v3-flash)
- [qwen3-tts-flash](../../raw/_short/qwen3-tts-flash-02587e7fa5807e73.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash)
- [qwen3-tts-flash-realtime](../../raw/_short/qwen3-tts-flash-realtime-5a223f471c3da1fc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-tts-flash-realtime)
- [Sambert语音合成](../../raw/_short/sambert-2b5b127e643ef6a2.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert)
- [cosyvoice-v2](../../raw/_short/cosyvoice-v2-4fa879ab6fd764d0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-v2)
- [MiniMax/speech-02-turbo](../../raw/_short/speech-02-turbo-7ef34fa148e67c31.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-02-turbo)


