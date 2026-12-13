# get started with models model list speech recognition

百炼平台的语音识别（ASR）模型分为 Qwen-Audio 3.x 系列、qwen3-asr-flash 系列、Fun-ASR 系列、Paraformer 系列以及热词辅助模型 speech-biasing，全部由阿里云百炼提供推理服务，输入模态为 Audio、输出模态为 Text。本页按调用形态（非实时短音频 / 实时流式 / 离线文件转写）梳理各模型的能力、计费口径、限流与接入方式，供选型和集成时快速查阅。模型清单以 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 与 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) 两篇目录页为准。

## 模型分类与选型

| 调用形态 | 模型 | 典型场景 |
| --- | --- | --- |
| 非实时短音频（HTTP） | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash`、`qwen3-asr-flash`、`fun-asr-flash-2026-06-15`、`fun-asr`、`paraformer-v2`、`paraformer-8k-v2` | 语音输入、短音频转写、文化/教育内容 |
| 实时流式（WebSocket / AOQ） | `qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.1-asr-flash-message`、`qwen-audio-3.0-asr-flash-streaming`、`qwen3-asr-flash-realtime`、`fun-asr-realtime`、`fun-asr-flash-8k-realtime`、`paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | 实时会议、直播字幕、语音助手、客服坐席 |
| 离线文件转写（HTTP） | `qwen-audio-3.1-asr-flash-filetrans`、`qwen-audio-3.0-asr-flash-filetrans`、`qwen3-asr-flash-filetrans` | 会议转写、短视频字幕、客服质检、金融双录 |
| 辅助能力 | `speech-biasing` | 预定义热词表，提升领域词识别/翻译优先级 |

选型要点：

- **需要说话人分离**：只能选 `qwen-audio-3.1-asr-flash`、`qwen-audio-3.1-asr-flash-filetrans`、`qwen-audio-3.0-asr-flash-filetrans`；所有 streaming / message / 3.0 非实时版本均不支持。
- **长音频**：走 `*-filetrans` 系列；非实时 flash 版本有 5 分钟音频上限（见下文限制）。
- **8 kHz 电话线路**：`fun-asr-flash-8k-realtime`、`paraformer-8k-v2`、`paraformer-realtime-8k-v2`。
- **语音消息 / 输入法**：`qwen-audio-3.1-asr-flash-message` 针对流式上屏、P0/P1 热词、业务上下文与原生润色开关做了专项优化，详见 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)。
- **成本敏感**：Paraformer 系列单价最低（非实时 0.00008 元/秒）。

## 关键能力与参数

| 能力项 | 说明 | 涉及模型 |
| --- | --- | --- |
| 即时热词 | 请求中直接传入热词，无需预先注册 | Qwen-Audio 3.x 全系 |
| 预编译热词 | 预先创建热词表后引用；`speech-biasing` 用于热词管理 | Qwen-Audio 3.x 全系、Paraformer v2、Fun-ASR |
| 上下文增强（Context） | 传入前文转写或业务上下文提升识别贴合度 | Qwen-Audio 3.x、Fun-ASR |
| 说话人分离 | 多说话人分角色输出 | 3.1-asr-flash、3.1-filetrans、3.0-filetrans |
| 标点预测 / ITN 文本规范化 | 数字、日期、金额自动转标准书面格式 | Qwen-Audio 3.x、Fun-ASR |
| 方言 ASR/AST 可控输出 | 输出方言原文或转普通话文本 | Qwen-Audio 3.1 系列 |
| `language_hints` | 指定语种以提升准确率 | Paraformer 系列 |
| 敏感词/语气词过滤 | 自动过滤 | Fun-ASR |

语种覆盖：Qwen-Audio 3.0 / Fun-ASR flash 支持 30 个语种，覆盖汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）及 20+ 地区口音官话；3.1-message 重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语、马来语；Paraformer v2 支持中文（含粤语等方言）、英文、日语、韩语。

> **注意**：`paraformer-8k-v2` 文档明确"仅支持中文热词"，而 `paraformer-realtime-8k-v2` 描述沿用多语种版本文案（中英日韩）。8k 系列的语种与热词支持范围以各自 API 参考为准，不要直接套用 v2 全采样率版本的结论。

## 计费与限流（华北2·北京，原价）

| 模型 | 计费 | RPM |
| --- | --- | --- |
| qwen-audio-3.1-asr-flash | 输入 0.8 / 输出 2.7 元每百万 Token | 600 |
| qwen-audio-3.1-asr-flash-filetrans | 输入 0.8 / 输出 2.7 元每百万 Token | 600 |
| qwen-audio-3.1-asr-flash-streaming | 输入 6 / 输出 4.5 元每百万 Token | 1200 |
| qwen-audio-3.1-asr-flash-message | 输入 6 / 输出 4.5 元每百万 Token | 1200 |
| qwen-audio-3.0-asr-flash | 0.00022 元/秒 | 600 |
| qwen-audio-3.0-asr-flash-filetrans | 0.00022 元/秒 | 600 |
| qwen-audio-3.0-asr-flash-streaming | 见「模型调用计费」页 | 见「限流」页 |
| qwen3-asr-flash | 0.00022 元/秒 | 100 |
| qwen3-asr-flash-filetrans | 0.00022 元/秒 | 100 |
| qwen3-asr-flash-realtime | 0.00033 元/秒 | 1200 |
| fun-asr-flash-2026-06-15 / fun-asr | 0.00022 元/秒 | 600 |
| fun-asr-realtime | 0.00033 元/秒 | 1200 |
| fun-asr-flash-8k-realtime | 0.00022 元/秒 | 1200 |
| paraformer-v2 / paraformer-8k-v2 | 0.00008 元/秒 | 1200 |
| paraformer-realtime-v2 / paraformer-realtime-8k-v2 | 0.00024 元/秒 | 1200 |
| speech-biasing | 暂无公开定价 | 600 |

国际地域（新加坡）价格普遍上浮：3.1 flash/filetrans 为 1.094 / 3.427 元每百万 Token，3.1 streaming/message 为 6.781 / 5.104；按秒计费模型多为 0.00026 元/秒，`qwen3-asr-flash-realtime` 为 0.00066 元/秒。`qwen3-asr-flash` 额外提供美国（弗吉尼亚）地域，价格 0.00026 元/秒、RPM 100。以上均为原价，活动优惠以百炼控制台模型市场为准。

> **注意**：Qwen-Audio **3.1 系列按 Token 计费**，而 3.0 系列及其余模型**按音频时长（秒）计费**，两种口径不可直接比较单价。做成本估算时需先确认目标模型的计费项。

> **注意**：`qwen3-asr-flash` 与 `qwen3-asr-flash-filetrans` 的 RPM 为 100，明显低于同代 `qwen3-asr-flash-realtime`（1200）与 Qwen-Audio 系列（600/1200）。高并发批量转写场景需提前评估或申请提额。

## 调用方式

- **非实时 / 文件转写：HTTP API**
  - `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` → Qwen-Audio ASR HTTP API
  - `*-filetrans` → Qwen-Audio ASR Filetrans HTTP API（提交任务 + 查询结果的异步模式）
- **实时流式：客户端事件 + WebSocket 接入 + AOQ 接入**
  - Qwen-Audio 3.1/3.0 streaming 共用 `qwen-audio-asr-streaming-*` 系列接口；3.1-message 使用独立的 `qwen-asr-message-*` 接口，参见 [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md)。
  - `qwen3-asr-flash-realtime` → `qwen-asr-realtime-*`（客户端事件 + 交互流程）
  - `fun-asr-realtime`、`fun-asr-flash-8k-realtime` → `fun-asr-*` 实时接口（`fun-asr-realtime` 额外支持 AOQ 接入）
  - Paraformer 实时系列 → `paraformer-client-events` / WebSocket for Paraformer real-time service

具体请求体、事件序列与音频分片要求见对应 API 参考文档；模型页仅给出入口链接。

## 限制与注意事项

1. **音频时长**：`qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 明确"可转写 5 分钟以内的音频"，超长音频请改用 `*-filetrans`。参见 [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md)。
2. **上下文长度未公开**：所有模型页的「最大输入长度 / 最大输出长度 / 上下文长度」均为 `—`，不要据此假设无限制，实际约束以 API 参考为准。
3. **地域可用性不一致**：多数模型仅覆盖北京与新加坡；`qwen-audio-3.0-asr-flash-streaming` 额外提供德国（法兰克福，部署范围欧盟）；`fun-asr-flash-8k-realtime`、`fun-asr-realtime`（价格）、Paraformer 全系与 `speech-biasing` 仅列出北京地域数据。跨境部署前需确认目标地域是否上架。
4. **快照版本**：`fun-asr-flash-8k-realtime` 等同 `fun-asr-flash-8k-realtime-2026-01-28`；`fun-asr-realtime` 提供 `fun-asr-realtime-2026-02-28` 快照（近场 VAD 优化）。生产环境建议锁定快照版本以避免滚动更新带来的行为变化。

> **注意**：`qwen-audio-3.0-asr-flash` 与 [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) 的模型描述、价格、限流完全一致，应为同一底座模型的不同命名入口；两者的能力表披露程度不同（前者列出热词/说话人分离，后者未列），集成时以实际 API 支持为准。

> **注意**：[fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) 正文称"2026 年 4 月更新"，却又说明"此版本等同于 2025 年 11 月 7 日的快照版本"，时间线自相矛盾；此外 [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) 主版本描述为"端到端大模型 + RAG 热词"，其快照 `2026-02-28` 却描述为"轻量级电话客服模型"。这两处描述可能为文档复用遗留，版本号与能力对应关系请向官方确认。

> **注意**：`qwen-audio-3.1-asr-flash-streaming` 与 `qwen-audio-3.1-asr-flash-message` 在北京地域能力表中标注"说话人分离：不支持"，新加坡地域表则未列该项。应理解为同样不支持，而非地域差异。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)


