# get started with models model list speech recognition

百炼平台的语音识别（ASR）模型分为 Qwen-Audio-3.x 系列、Qwen3-ASR 系列、Fun-ASR（通义百聆）系列和 Paraformer 系列，覆盖短音频识别、实时流式转写、离线文件转写和语音消息四类场景。所有模型的输入模态为 Audio、输出模态为 Text，推理服务均由阿里云百炼提供。本页汇总各模型的能力差异、计费方式、限流与接入协议，便于选型。完整目录见 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md)。

## 按场景选择模型

| 场景 | 推荐模型 | 接入协议 |
| --- | --- | --- |
| 短音频一次性识别（≤5 分钟） | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash`、`qwen3-asr-flash`、`fun-asr-flash-2026-06-15`、`fun-asr` | HTTP API |
| 实时流式（会议同传、直播字幕、语音助手） | `qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.0-asr-flash-streaming`、`qwen3-asr-flash-realtime`、`fun-asr-realtime` | WebSocket / AOQ |
| 离线长音频文件转写（会议记录、质检、双录） | `qwen-audio-3.1-asr-flash-filetrans`、`qwen-audio-3.0-asr-flash-filetrans`、`qwen3-asr-flash-filetrans` | HTTP API |
| 语音消息 / 输入法 / 企业业务 | `qwen-audio-3.1-asr-flash-message` | WebSocket / AOQ |
| 8kHz 电话客服 | `fun-asr-flash-8k-realtime`、`paraformer-realtime-8k-v2`、`paraformer-8k-v2` | WebSocket（实时版） |
| 成本敏感的多语种通用识别 | `paraformer-v2`、`paraformer-realtime-v2` | HTTP / WebSocket |

## 核心能力对比

### Qwen-Audio-3.1 系列

[qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 是该系列的基础短音频版本，支持多语种与多地区中文方言、古诗词韵律优化、上下文增强、标点预测与文本规范化，并具备原生转写润色和多人对话分角色转写能力。

| 模型 | 即时热词 | 预编译热词 | 说话人分离 | 特色 |
| --- | --- | --- | --- | --- |
| `qwen-audio-3.1-asr-flash` | 支持 | 支持 | **支持** | 方言 ASR/AST 可控输出、转写润色 |
| `qwen-audio-3.1-asr-flash-streaming` | 支持 | 支持 | 不支持 | 低延迟流式、中英自由切换 |
| `qwen-audio-3.1-asr-flash-filetrans` | 支持 | 支持 | **支持** | 长音频、复杂噪声环境稳定 |
| `qwen-audio-3.1-asr-flash-message` | 支持 | 支持 | 不支持 | 流式上屏、P0/P1 热词、可开关润色 |

`qwen-audio-3.1-asr-flash-message` 重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语、马来语，支持自动识别或指定目标语种；中文方言可输出方言原文或转换为普通话文本，并增强了多人声、背景对话、远场及环境噪声下的稳定性。详见 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)。

> **注意**：`qwen-audio-3.1-asr-flash-message` 在华北2（北京）明确标注"说话人分离：不支持"，但新加坡和日本（东京）地域的能力表中未列出该项。跨地域部署时不要假设该能力可用，请以对应地域的能力表为准。

### Qwen-Audio-3.0 系列

[qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) 支持汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）及 20+ 地区口音官话，语种共 30 个，支持 context 上下文能力，**可转写 5 分钟以内的音频**。

- `qwen-audio-3.0-asr-flash-streaming`：面向低延迟高并发实时交互，深度集成 Context 能力，针对垂直行业专业词汇强化训练。额外支持德国（法兰克福）地域。
- `qwen-audio-3.0-asr-flash-filetrans`：整段音视频文件转写，支持说话人分离，适合短视频字幕、客服质检、金融双录。

### 其他模型

完整列表见 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

- **Qwen3-ASR 系列**（`qwen3-asr-flash` / `-realtime` / `-filetrans`）：基于大语言模型，自动判断语种，千万小时音频数据训练。`qwen3-asr-flash` 额外支持美国（弗吉尼亚）地域。
- **Fun-ASR 系列**：`fun-asr-flash-2026-06-15` 能力描述与 `qwen-audio-3.0-asr-flash` 一致（30 语种、七大方言、5 分钟内音频）。[fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) 集成 RAG 技术，支持大规模热词自定义、敏感/语气词自动过滤、ITN 规范化。`fun-asr-flash-8k-realtime` 专为低采样率、低信噪比的中文电话客服场景设计。
- **Paraformer 系列**：支持中文（含粤语等方言）、英文、日语、韩语，任意采样率（8k 版本固定 8kHz），可通过 `language_hints` 指定语种提升准确率。`paraformer-8k-v2` **仅支持中文热词**。
- **speech-biasing**：热词辅助模型，用于预定义业务领域词汇以提升识别优先级，非独立 ASR 模型。

> **注意**：`fun-asr` 文档正文称"百聆2026年4月更新的大模型ASR版本"，但结尾又说明"此版本等同于2025年11月7日的快照版本"，两处时间信息矛盾。若需锁定确定行为，建议直接使用带日期的快照模型名（如 `fun-asr-flash-2026-06-15`、`fun-asr-realtime-2026-02-28`、`fun-asr-flash-8k-realtime-2026-01-28`）。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名称，区分基础版 / `-streaming` / `-filetrans` / `-message` |
| 即时热词 | 请求中直接传入的热词列表，无需预先注册 |
| 预编译热词 | 预先构建的热词资源，配合 `speech-biasing` 使用 |
| 说话人分离 | 仅 `qwen-audio-3.1-asr-flash`、两个 `-filetrans` 版本支持 |
| Context / 上下文增强 | 传入前文转写或业务上下文提升识别贴合度 |
| `language_hints` | Paraformer 系列指定语种；Qwen 系列支持自动判语种或指定目标语种 |
| 方言 ASR/AST 输出 | Qwen-Audio-3.1 系列可控输出方言原文或普通话文本 |
| 原生润色 | Qwen-Audio-3.1 基础版与 message 版支持，message 版可开关 |

> **注意**：所有语音识别模型的"最大输入长度""最大输出长度""上下文长度"在原始文档中均为空值（`—`），平台未公布 Token 级上下文限制。已知的硬性约束仅有 `qwen-audio-3.0-asr-flash` 和 `fun-asr-flash-2026-06-15` 的"5 分钟以内音频"。长音频请使用 `-filetrans` 版本。

## 计费与限流

### 两种计费口径

> **注意**：Qwen-Audio-3.1 系列按 **Token** 计费（输入/输出分别定价），而 Qwen-Audio-3.0、Qwen3-ASR、Fun-ASR、Paraformer 系列按 **音频时长（秒）** 计费。两者不可直接换算比较，做成本估算时需先确认所选模型的计费口径。

**按 Token 计费（元/百万 Token，华北2 北京）**

| 模型 | 输入 | 输出 | RPM |
| --- | --- | --- | --- |
| `qwen-audio-3.1-asr-flash` | 0.8 | 2.7 | 600 |
| `qwen-audio-3.1-asr-flash-filetrans` | 0.8 | 2.7 | 600 |
| `qwen-audio-3.1-asr-flash-streaming` | 6 | 4.5 | 1200 |
| `qwen-audio-3.1-asr-flash-message` | 6 | 4.5 | 1200 |

新加坡地域对应价格分别为 1.094 / 3.427 与 6.781 / 5.104。

**按音频时长计费（元/秒，华北2 北京）**

| 模型 | 单价 | RPM |
| --- | --- | --- |
| `qwen-audio-3.0-asr-flash` / `-filetrans` | 0.00022 | 600 |
| `qwen-audio-3.0-asr-flash-streaming` | 0.00033 | 1200 |
| `qwen3-asr-flash` / `-filetrans` | 0.00022 | 100 |
| `qwen3-asr-flash-realtime` | 0.00033 | 1200 |
| `fun-asr-flash-2026-06-15` / `fun-asr` | 0.00022 | 600 |
| `fun-asr-realtime` | 0.00033 | 1200 |
| `fun-asr-flash-8k-realtime` | 0.00022 | 1200 |
| `paraformer-v2` / `paraformer-8k-v2` | 0.00008 | 1200 |
| `paraformer-realtime-v2` / `-realtime-8k-v2` | 0.00024 | 1200 |

国际地域（新加坡）单价普遍高于北京，例如 0.00022 → 0.00026、0.00033 → 0.00066。以上均为原价，不含限时优惠，实际活动价请查看百炼控制台模型市场。

### 限流要点

- `qwen3-asr-flash` 与 `qwen3-asr-flash-filetrans` 的 RPM 仅为 **100**，明显低于同价位的其他模型（600），高并发批量任务需提前评估或申请提额。
- 实时类模型（`-streaming` / `-realtime` / `-message`）RPM 普遍为 1200。
- `speech-biasing` RPM 为 600，无公开定价信息。

## 使用方式

**HTTP API（非流式）**：适用于短音频识别和离线文件转写。

- 短音频：Qwen-Audio ASR HTTP API
- 文件转写：Qwen-Audio ASR Filetrans HTTP API

**WebSocket / AOQ（流式）**：适用于实时转写和语音消息，通过客户端事件驱动交互。

- Qwen-Audio ASR Streaming：客户端事件 / WebSocket 接入 / AOQ 接入
- Qwen ASR Message：客户端事件 / WebSocket 接入 / AOQ 接入
- Fun-ASR Realtime：API 参考 / WebSocket 接入 / AOQ 接入
- Paraformer Realtime：API 参考 / WebSocket 接入

具体请求结构、事件序列和音频编码要求请参考对应的 API 参考文档。

## 地域可用性

| 地域 | 可用模型（部分） |
| --- | --- |
| 华北2（北京） | 全部模型 |
| 新加坡（国际） | Qwen-Audio-3.x 全系、Qwen3-ASR 全系、Fun-ASR Flash、`fun-asr-realtime` |
| 日本（东京） | `qwen-audio-3.1-asr-flash-message` |
| 德国（法兰克福） | `qwen-audio-3.0-asr-flash-streaming` |
| 美国（弗吉尼亚） | `qwen3-asr-flash` |

> **注意**：Paraformer 全系、`fun-asr-flash-8k-realtime`、`speech-biasing` 在原始文档中仅列出华北2（北京）地域，海外业务需改用其他模型或走北京地域接入。此外 `fun-asr-realtime` 的新加坡地域只给出了 RPM，未给出价格，跨境调用前请向控制台确认计费。

## 注意事项

1. **优先使用快照版本**：不带日期的模型名会随平台更新指向新版本，生产环境建议锁定快照（如 `fun-asr-realtime-2026-02-28` 在近场 VAD 上做了优化）。
2. **说话人分离不是通用能力**：只有 `qwen-audio-3.1-asr-flash` 和两个 `-filetrans` 版本支持，streaming 与 message 版本均不支持。
3. **热词有两套机制**：即时热词随请求传入，预编译热词需提前构建；`paraformer-8k-v2` 只支持中文热词。
4. **8kHz 场景专用模型**：电话客服音频请使用 `-8k-` 系列，避免用通用模型处理低采样率音频导致准确率下降。
5. **上下文长度未公开**：不要依赖 Token 数做音频切分决策，按时长（短音频 ≤5 分钟）或改用 filetrans 版本。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


