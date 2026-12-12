# get started with models model list speech recognition

百炼平台的语音识别（ASR）模型分为 Qwen-Audio ASR 系列（3.1 / 3.0）、qwen3-asr-flash 系列、Fun-ASR（百聆）系列、Paraformer 系列，以及用于热词管理的 speech-biasing。各系列按调用形态进一步拆分为「短音频/一句话识别」「streaming / realtime 实时流式」「filetrans 录音文件转写」「message 语音消息」等版本。本页汇总各模型的能力、计费、限流与接入方式，便于选型；完整清单见 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 与 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

## 模型清单与选型

### Qwen-Audio ASR 系列

| 模型 | 形态 | 典型场景 | 说话人分离 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-asr-flash` | 短语音同步识别（HTTP） | 多语种、中文方言、古诗词、多人对话分角色转写 | 支持 |
| `qwen-audio-3.1-asr-flash-streaming` | 实时流式（WebSocket/AOQ） | 实时会议、直播字幕、智能交互 | 不支持 |
| `qwen-audio-3.1-asr-flash-filetrans` | 离线长音频文件转写（HTTP） | 会议转写、内容生产、通话分析 | 支持 |
| `qwen-audio-3.1-asr-flash-message` | 语音消息流式上屏 | 语音消息、输入法、企业业务 | 不支持 |
| `qwen-audio-3.0-asr-flash` | 短语音同步识别（HTTP） | 七大方言体系 + 20+ 地区口音官话，30 语种 | 不支持 |
| `qwen-audio-3.0-asr-flash-streaming` | 实时流式 | 实时同传、客服坐席辅助、语音助手 | 不支持 |
| `qwen-audio-3.0-asr-flash-filetrans` | 整段音视频文件转写 | 短视频字幕、客服质检、金融双录 | 支持 |

3.1 系列共性能力：多语种与多地区中文方言识别、上下文增强（context）、热词、标点预测、文本规范化（ITN），并支持方言 ASR/AST 可控输出（输出方言原文或转普通话）。3.1 的 flash 与 filetrans 额外具备原生转写润色能力；message 版本重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语、马来语，支持 P0/P1 热词与可开关润色。详见 [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 与 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)。

### 其他模型

| 模型 | 形态 | 说明 |
| --- | --- | --- |
| `qwen3-asr-flash` | 非实时识别 | 基于 LLM 的多语种识别，自动判语种 |
| `qwen3-asr-flash-realtime` | 实时流式 | 上者的实时版 |
| `qwen3-asr-flash-filetrans` | 大文件转写 | 上者的录音文件版 |
| `fun-asr-flash-2026-06-15` | 非实时识别 | 百聆 2026-06 版本，30 语种、七大方言，≤5 分钟音频 |
| `fun-asr` | 非实时识别 | 百聆 2026-04 版本，30 语种、七大方言 |
| `fun-asr-realtime` | 实时流式 | 端到端 + RAG 热词，敏感/语气词过滤、ITN、标点预测 |
| `fun-asr-flash-8k-realtime` | 8 kHz 实时流式 | 中文电话客服，低采样率/低信噪比优化 |
| `paraformer-v2` | 非实时识别 | 中/英/日/韩，任意采样率，支持热词 |
| `paraformer-realtime-v2` | 实时流式 | 同上，直播/会议场景 |
| `paraformer-8k-v2` | 8 kHz 非实时 | 中文电话语音，仅支持中文热词 |
| `paraformer-realtime-8k-v2` | 8 kHz 实时流式 | 电话客服实时识别 |
| `speech-biasing` | 热词表管理 | 预定义热词，提升专名/术语识别与翻译优先级 |

## 关键参数与能力

- **热词**：Qwen-Audio 3.1/3.0 全系与 Paraformer-v2 系列支持「即时热词」（请求内传入）与「预编译热词」（预先注册热词表，参见 [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md)）。`paraformer-8k-v2` 仅支持中文热词。
- **上下文增强（context）**：3.1/3.0 系列与 Fun-ASR 系列支持传入上下文/前文转写结果与业务背景，用于纠正专名与语境歧义。
- **说话人分离**：仅 `qwen-audio-3.1-asr-flash`、`qwen-audio-3.1-asr-flash-filetrans`、`qwen-audio-3.0-asr-flash-filetrans` 支持；streaming / message / 3.0-flash 均不支持。
- **语种指定**：Paraformer 系列通过 `language_hints` 指定语种以提升准确率；Qwen 系列支持自动判语种或指定目标语种，中文方言可选输出方言原文或普通话文本。
- **音频时长**：`qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 明确限制单次 ≤5 分钟；长音频请使用对应 `-filetrans` 版本。
- **上下文长度**：所有 ASR 模型文档中的「最大输入/输出长度、上下文长度」均为 `—`（未公开），不要按 LLM 的 token 窗口假设做设计。

## 计费与限流

以下为原价（不含活动优惠），实际以百炼控制台为准。

| 模型 | 计费方式（华北2·北京） | 新加坡 | RPM（北京） |
| --- | --- | --- | --- |
| `qwen-audio-3.1-asr-flash` | 输入 0.8 / 输出 2.7 元每百万 Token | 1.094 / 3.427 | 600 |
| `qwen-audio-3.1-asr-flash-filetrans` | 输入 0.8 / 输出 2.7 元每百万 Token | 1.094 / 3.427 | 600 |
| `qwen-audio-3.1-asr-flash-streaming` | 输入 6 / 输出 4.5 元每百万 Token | 6.781 / 5.104 | 1200 |
| `qwen-audio-3.1-asr-flash-message` | 输入 6 / 输出 4.5 元每百万 Token | 6.781 / 5.104 | 1200 |
| `qwen-audio-3.0-asr-flash` | 0.00022 元/秒 | 0.00026 元/秒 | 600 |
| `qwen-audio-3.0-asr-flash-filetrans` | 0.00022 元/秒 | 0.00026 元/秒 | 600 |
| `qwen-audio-3.0-asr-flash-streaming` | 见计费页 | 见计费页 | 见限流页 |
| `qwen3-asr-flash` | 0.00022 元/秒 | 0.00026 元/秒 | 100 |
| `qwen3-asr-flash-filetrans` | 0.00022 元/秒 | 0.00026 元/秒 | 100 |
| `qwen3-asr-flash-realtime` | 0.00033 元/秒 | 0.00066 元/秒 | 1200 |
| `fun-asr-flash-2026-06-15` | 0.00022 元/秒 | 0.00026 元/秒 | 600 |
| `fun-asr` | 0.00022 元/秒 | 0.00026 元/秒 | 600 |
| `fun-asr-realtime` | 0.00033 元/秒 | — | 1200 |
| `fun-asr-flash-8k-realtime` | 0.00022 元/秒 | 未部署 | 1200 |
| `paraformer-v2` / `paraformer-8k-v2` | 0.00008 元/秒 | 未部署 | 1200 |
| `paraformer-realtime-v2` / `paraformer-realtime-8k-v2` | 0.00024 元/秒 | 未部署 | 1200 |
| `speech-biasing` | 暂无公开定价 | — | 600 |

> **注意**：同为 3.1 系列，`flash`/`filetrans` 与 `streaming`/`message` 的 Token 单价相差 7.5 倍（0.8/2.7 vs 6/4.5），且 3.0 系列按音频秒数计费。跨版本迁移时必须重新估算成本，不能沿用旧单价。

地域覆盖差异：`qwen-audio-3.0-asr-flash-streaming` 额外提供德国（法兰克福，欧盟部署范围）；`qwen3-asr-flash` 额外提供美国（弗吉尼亚，美国部署范围）；Paraformer 全系与 `fun-asr-flash-8k-realtime` 仅在华北2（北京）提供。

## 调用方式

按模型形态选择接入协议：

- **HTTP API（短音频）**：`qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` → Qwen-Audio ASR HTTP API。
- **HTTP API（文件转写）**：`*-filetrans` → Qwen-Audio ASR Filetrans HTTP API（提交任务 + 查询结果的异步模式）。
- **WebSocket / AOQ（实时）**：`*-streaming`、`*-message`、`*-realtime` → 对应 Realtime ASR API 的「客户端事件 + WebSocket 接入 + AOQ 接入」三件套。Qwen-Audio 3.1/3.0 streaming 共用 `qwen-audio-asr-streaming-api`；message 使用独立的 `qwen-asr-message-api`；Fun-ASR 与 Paraformer 实时版各自使用 `fun-asr-real-time-...` 与 `paraformer-real-time-...` API。

具体请求体、事件序列与音频分片要求见各模型文档的「调用方式」章节，例如 [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) 与 [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md)。

## 限制与注意事项

- **RPM 差异大**：`qwen3-asr-flash` 与 `qwen3-asr-flash-filetrans` 仅 100 RPM，而实时版为 1200 RPM。批量离线转写若走非实时 qwen3 接口，需在客户端做队列与退避重试。
- **8 kHz 场景**：电话线路音频优先选 `fun-asr-flash-8k-realtime` 或 `paraformer-*-8k-v2`，不要直接把 8 kHz 音频送入面向任意采样率的通用模型后再抱怨准确率。
- **快照版本**：`fun-asr-flash-8k-realtime` 等同 `fun-asr-flash-8k-realtime-2026-01-28`；`fun-asr-realtime` 提供 `fun-asr-realtime-2026-02-28`（近场 VAD 优化）。生产环境建议锁定快照版本以获得行为稳定性。

> **注意**：`qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 的模型简介完全一致（均描述为「百聆 2026 年 6 月更新版本」、30 语种、≤5 分钟），但前者归入 Qwen-Audio 系列且标注支持热词与说话人分离能力表，后者未列能力表。二者是否为同一底座的不同别名，文档未说明，选型前建议实测对比。

> **注意**：`fun-asr` 文档称其为「2026 年 4 月更新版本」，却又说明「此版本等同于 2025 年 11 月 7 日的快照版本」，时间线自相矛盾；`fun-asr-realtime` 主条目描述为端到端大模型（RAG 热词、中英切换），其快照 `fun-asr-realtime-2026-02-28` 却沿用了 8k 电话客服版的描述。以实际 API 行为为准。

> **注意**：`qwen-audio-3.1-asr-flash-message` 的北京能力表标注「说话人分离：不支持」，新加坡能力表则缺失该项；`qwen-audio-3.0-asr-flash` 等模型的新加坡表同样缺失说话人分离行。缺失应理解为「不支持」而非「支持」。

> **注意**：`paraformer-realtime-8k-v2` 简介沿用了通用实时版的多语种描述（中/英/日/韩），但同系列 `paraformer-8k-v2` 明确为「中文语音识别模型，仅支持中文热词」。8k 实时版的多语种与热词支持范围存在文档不一致，需实测确认。

> **注意**：`qwen-audio-3.0-asr-flash-streaming` 未直接给出价格与 RPM，而是跳转至计费与限流页；本页表格中该行留空，请勿按同系列其他模型的数值推算。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


