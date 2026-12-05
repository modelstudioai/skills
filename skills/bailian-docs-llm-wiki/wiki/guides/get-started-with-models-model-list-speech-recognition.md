# get started with models model list speech recognition

百炼平台的语音识别（ASR）模型分为 Qwen-Audio 3.x 系列、Qwen3-ASR 系列、Fun-ASR（通义百聆）系列和 Paraformer 系列，覆盖短音频识别、实时流式转写、离线文件转写和语音消息四类场景。所有模型的推理服务均由阿里云百炼提供，输入模态为 Audio、输出模态为 Text。本文汇总各模型的能力差异、计费方式、限流与接入协议，便于按场景选型。完整清单见 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 与 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

## 一、按场景选择模型

| 场景 | 推荐模型 | 接入协议 |
| --- | --- | --- |
| 短音频一次性识别（≤5 分钟） | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash`、`qwen3-asr-flash`、`fun-asr-flash-2026-06-15`、`fun-asr`、`paraformer-v2` | HTTP API |
| 实时流式（会议同传、直播字幕、语音助手） | `qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.0-asr-flash-streaming`、`qwen3-asr-flash-realtime`、`fun-asr-realtime`、`paraformer-realtime-v2` | WebSocket / AOQ |
| 离线长音频/音视频文件转写 | `qwen-audio-3.1-asr-flash-filetrans`、`qwen-audio-3.0-asr-flash-filetrans`、`qwen3-asr-flash-filetrans` | HTTP API |
| 语音消息、输入法、企业业务对话 | `qwen-audio-3.1-asr-flash-message` | WebSocket / AOQ |
| 8 kHz 电话客服 | `fun-asr-flash-8k-realtime`、`paraformer-realtime-8k-v2`、`paraformer-8k-v2` | WebSocket（实时版）/ HTTP |
| 热词表管理（辅助能力，非 ASR） | `speech-biasing` | — |

### Qwen-Audio 3.1 系列（当前主力版本）

- **[qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md)**：短语音高效识别，多语种 + 多地区中文方言，针对中文古诗词韵律与文言表达优化；具备上下文增强、标点预测、文本规范化、原生转写润色和多人对话分角色转写；支持方言 ASR/AST 可控输出。
- **[qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md)**：端到端实时流式，低延迟，中英文自由切换，噪声鲁棒性强，支持方言 ASR/AST 可控输出。**不支持说话人分离**。
- **[qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md)**：离线长音频转写，面向会议转写、内容生产、通话分析；支持热词、上下文增强、**说话人分离**、标点预测与文本规范化。
- **[qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)**：面向语音消息/输入法场景，重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语、马来语；支持流式上屏、P0/P1 热词、结合前文与业务上下文识别、可开关的原生润色；中文方言可输出方言原文或转为普通话文本。**不支持说话人分离**。

### Qwen-Audio 3.0 系列

`qwen-audio-3.0-asr-flash` / `-streaming` / `-filetrans` 三个变体，能力定位与 3.1 对应版本一致（短音频 / 实时 / 离线）。3.0 短音频版明确支持汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）、20+ 地区口音官话，语种共 30 个，单次可转写 **5 分钟以内**音频。3.0-streaming 额外在**德国（法兰克福）**地域可用。

> **注意**：`qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 的模型描述文本完全相同（均标注"百聆 2026 年 6 月更新"），但前者列出了热词/说话人分离能力表且 RPM 为 600，后者未列能力表。两者是否为同一底座的不同别名，文档未说明，选型时建议以实际调用效果为准。另 `fun-asr` 描述称"2026 年 4 月更新"却"等同于 2025 年 11 月 7 日的快照版本"，时间线存在矛盾。

### Qwen3-ASR 系列

`qwen3-asr-flash`、`qwen3-asr-flash-realtime`、`qwen3-asr-flash-filetrans`，基于大语言模型的多语种识别，自动判断语种，复杂音频环境下保持精确转录。三者 RPM 差异明显：非实时版仅 **100 RPM**，realtime 版为 **1200 RPM**。`qwen3-asr-flash` 是唯一在**美国（弗吉尼亚）**地域可用的语音识别模型。

### Fun-ASR（通义百聆）系列

- `fun-asr-flash-2026-06-15`：30 语种 + 七大方言，支持 context，≤5 分钟音频。
- `fun-asr`：非实时版，30 语种 + 七大方言。
- `fun-asr-realtime`：端到端实时版，集成 RAG 技术，支持大规模热词自定义、敏感词/语气词自动过滤、ITN 规范化、标点预测；快照版 `fun-asr-realtime-2026-02-28` 优化了近场 VAD。
- `fun-asr-flash-8k-realtime`：轻量级 8 kHz 实时模型，专为中文电话客服设计，低采样率、低信噪比下低延迟高准确率；等同快照 `fun-asr-flash-8k-realtime-2026-01-28`。

### Paraformer 系列（成本最低）

支持中文（含粤语等方言）、英文、日语、韩语，可通过 `language_hints` 指定语种提升准确率，支持任意采样率（8k 变体固定 8 kHz）。

| 模型 | 采样率 | 热词 | 单价（北京） |
| --- | --- | --- | --- |
| `paraformer-v2` | 任意 | 支持 | 0.00008 元/秒 |
| `paraformer-8k-v2` | 8 kHz | **仅中文热词** | 0.00008 元/秒 |
| `paraformer-realtime-v2` | 任意 | 支持 | 0.00024 元/秒 |
| `paraformer-realtime-8k-v2` | 8 kHz | 文档未提及 | 0.00024 元/秒 |

> **注意**：`paraformer-realtime-8k-v2` 的描述中未声明热词支持，而 `paraformer-realtime-v2` 明确"可支持热词"，`paraformer-8k-v2` 则限定"仅支持中文热词"。8k 实时场景的热词能力请以 API 参考为准。

## 二、关键能力矩阵

| 模型 | 即时热词 | 预编译热词 | 说话人分离 |
| --- | --- | --- | --- |
| qwen-audio-3.1-asr-flash | ✅ | ✅ | ✅ |
| qwen-audio-3.1-asr-flash-streaming | ✅ | ✅ | ❌ |
| qwen-audio-3.1-asr-flash-filetrans | ✅ | ✅ | ✅ |
| qwen-audio-3.1-asr-flash-message | ✅ | ✅ | ❌ |
| qwen-audio-3.0-asr-flash | ✅ | ✅ | ❌ |
| qwen-audio-3.0-asr-flash-streaming | ✅ | ✅ | ❌ |
| qwen-audio-3.0-asr-flash-filetrans | ✅ | ✅ | ✅ |

规律：**只有非实时的 flash / filetrans 版本支持说话人分离**，所有 streaming 与 message 版本均不支持。需要分角色转写请走离线文件转写链路。

其他通用能力：上下文增强（Context）、标点预测、文本规范化（ITN，数字/日期/金额自动转标准格式）、方言 ASR/AST 可控输出（3.1 系列）。

热词机制说明见 [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md)：预先定义一组词汇或短语，在识别/翻译过程中赋予更高优先级，用于改善业务专有名词的识别效果。该模型本身无公开定价，RPM 600。

## 三、计费与限流

### 两种计费口径

> **注意**：Qwen-Audio **3.1** 系列按 **Token** 计费（输入/输出分别定价），而 **3.0** 系列及 Qwen3-ASR、Fun-ASR、Paraformer 系列按 **音频时长（元/秒）** 计费。跨版本做成本对比时不能直接比较数字，需先按实际音频的 Token 消耗折算。

**按 Token 计费（元/百万 Token，华北2·北京）**

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| qwen-audio-3.1-asr-flash | 0.8 | 2.7 |
| qwen-audio-3.1-asr-flash-filetrans | 0.8 | 2.7 |
| qwen-audio-3.1-asr-flash-streaming | 6 | 4.5 |
| qwen-audio-3.1-asr-flash-message | 6 | 4.5 |

新加坡地域约为北京价格的 1.2–1.4 倍（如 flash：输入 1.094 / 输出 3.427；streaming：输入 6.781 / 输出 5.104）。

**按音频时长计费（元/秒，华北2·北京）**

| 模型 | 北京 | 新加坡 |
| --- | --- | --- |
| qwen-audio-3.0-asr-flash / -filetrans | 0.00022 | 0.00026 |
| qwen-audio-3.0-asr-flash-streaming | 0.00033 | 0.00066 |
| qwen3-asr-flash / -filetrans | 0.00022 | 0.00026（美国同价） |
| qwen3-asr-flash-realtime | 0.00033 | 0.00066 |
| fun-asr-flash-2026-06-15 / fun-asr | 0.00022 | 0.00026 |
| fun-asr-realtime | 0.00033 | 未列出 |
| fun-asr-flash-8k-realtime | 0.00022 | 仅北京 |
| paraformer-v2 / paraformer-8k-v2 | 0.00008 | 仅北京 |
| paraformer-realtime-v2 / -8k-v2 | 0.00024 | 仅北京 |

以上均为原价，不含限时优惠，实际活动价请在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

### RPM 限流（各文档所列地域数值一致）

| RPM | 模型 |
| --- | --- |
| 1200 | 全部 streaming / realtime 变体、`qwen-audio-3.1-asr-flash-message`、全部 Paraformer |
| 600 | `qwen-audio-3.1-asr-flash`、`-filetrans`、`qwen-audio-3.0-asr-flash`、`-filetrans`、`fun-asr`、`fun-asr-flash-2026-06-15`、`speech-biasing` |
| 100 | `qwen3-asr-flash`、`qwen3-asr-flash-filetrans` |

> **注意**：`qwen3-asr-flash` 与 `qwen3-asr-flash-filetrans` 的 100 RPM 显著低于同类模型（600），批量转写任务需自行做请求排队与退避重试，或改用 `qwen-audio-3.1-asr-flash-filetrans`。

## 四、使用方式

### HTTP API（非实时）

适用于短音频识别与离线文件转写，两条独立的 API 路径：

- 短音频：`qwen-audio-asr-api/qwen-audio-asr-http-api`，对应 `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash`。
- 文件转写：`qwen-audio-asr-filetrans-api/qwen-audio-asr-filetrans-http-api`，对应 `*-filetrans` 模型。

### WebSocket / AOQ（实时）

实时模型统一提供三类接入文档：**客户端事件**（事件协议定义）、**WebSocket 接入**（连接与交互流程）、**AOQ 接入**。不同模型族对应不同的 API 目录：

| 模型族 | API 目录 |
| --- | --- |
| qwen-audio-3.1/3.0-asr-flash-streaming | `qwen-audio-asr-streaming-api` |
| qwen-audio-3.1-asr-flash-message | `qwen-asr-message-api` |
| qwen3-asr-flash-realtime | `qwen-asr-realtime-api`（仅客户端事件 + WebSocket，无 AOQ） |
| fun-asr-realtime | `fun-asr-real-time-speech-recognition-api-reference`（含 AOQ） |
| fun-asr-flash-8k-realtime | 同上（仅客户端事件 + WebSocket） |
| paraformer-realtime-v2 / -8k-v2 | `paraformer-real-time-speech-recognition-api-reference`（仅 WebSocket） |

> **注意**：`qwen-audio-3.1-asr-flash-streaming` 与 `qwen-audio-3.0-asr-flash-streaming` 指向**同一套** `qwen-audio-asr-streaming-api` 文档，切换版本通常只需改 `model` 参数；但计费口径不同（Token vs 音频秒数），迁移时需重新评估成本。

### 常用地域

- **华北2（北京）**：全部模型均可用，功能表最完整。
- **新加坡**（部署范围：国际）：Qwen-Audio 3.x、Qwen3-ASR、fun-asr / fun-asr-flash / fun-asr-realtime 可用；Paraformer 与 8k 系列不可用。
- **日本（东京）**：仅 `qwen-audio-3.1-asr-flash-message`。
- **德国（法兰克福）**：仅 `qwen-audio-3.0-asr-flash-streaming`。
- **美国（弗吉尼亚）**（部署范围：美国）：仅 `qwen3-asr-flash`。

## 五、限制与注意事项

1. **上下文长度未公开**：所有语音识别模型的"最大输入长度/最大输出长度/上下文长度"在文档中均为 `—`。已知的硬性约束仅有 `qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 的"5 分钟以内音频"，长音频请走 filetrans 链路。
2. **说话人分离只在非实时链路可用**，实时字幕场景无法直接分角色，需事后离线重转。
3. **地域能力不对齐**：`qwen-audio-3.1-asr-flash-message` 的新加坡与东京能力表未列出"说话人分离"行，北京明确标注"不支持"；`qwen-audio-3.1-asr-flash-streaming` 新加坡表同样缺失该行。跨地域部署时不要假设能力一致。
4. **快照版本锁定**：`fun-asr-flash-2026-06-15`、`fun-asr-flash-8k-realtime-2026-01-28`、`fun-asr-realtime-2026-02-28` 为固定快照，价格与限流与主版本一致；对识别结果稳定性有要求的生产环境建议显式指定快照版本号，避免主版本滚动更新导致输出漂移。
5. **热词有两种形态**：即时热词（随请求传入）与预编译热词（通过 `speech-biasing` 预先构建词表）。Paraformer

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


