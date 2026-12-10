# get started with models model list speech recognition

百炼平台的语音识别（ASR）模型分为 Qwen-Audio 3.1 / 3.0 系列、Qwen3-ASR、Fun-ASR（百聆）与 Paraformer 四类，覆盖短语音一次性识别、实时流式转写和长音频离线文件转写三种形态。所有模型输入模态均为 Audio、输出为 Text，推理服务供应商均为阿里云百炼，但计费口径（Token / 音频秒数）、限流、地域覆盖和说话人分离等能力差异较大。本页汇总选型所需的关键参数与接入方式，详细请求参数见各模型的 API 参考。

## 模型清单与选型

完整目录见 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 与 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

### Qwen-Audio 3.1 系列（按 Token 计费）

| 模型 | 定位 | 说话人分离 | 热词（即时/预编译） | 接入方式 |
| --- | --- | --- | --- | --- |
| [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) | 短语音高效识别，多语种/方言、古诗词优化，原生润色、多人对话分角色 | 支持 | 支持 / 支持 | HTTP API |
| [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) | 实时会议、直播字幕、智能交互，低延迟流式 | 不支持 | 支持 / 支持 | WebSocket / AOQ / 客户端事件 |
| [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) | 长音频离线转写、会议记录、通话分析 | 支持 | 支持 / 支持 | HTTP API |
| [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) | 语音消息、输入法、企业业务；流式上屏、P0/P1 热词、可开关润色 | 不支持 | 支持 / 支持 | WebSocket / AOQ / 客户端事件 |

共性能力：上下文增强（Context）、标点预测、文本规范化（ITN）、多语种与多地区中文方言、方言 ASR/AST 可控输出。`message` 版重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语、马来语，支持自动判语种或指定目标语种，中文方言可输出方言原文或转普通话文本。

### Qwen-Audio 3.0 系列（按音频时长计费）

| 模型 | 定位 | 说话人分离 | 接入方式 |
| --- | --- | --- | --- |
| [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) | 非流式识别，30 语种、七大方言体系，单次可转写 5 分钟以内音频 | 不支持 | HTTP API |
| [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) | 低延迟高并发实时交互，"边说边出字"，行业词汇强化 | 不支持 | WebSocket / AOQ / 客户端事件 |
| [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) | 整段音视频文件转写，短视频字幕、客服质检、金融双录 | 支持 | HTTP API |

### 其他模型

| 模型 | 定位 | 采样率/时长要点 |
| --- | --- | --- |
| qwen3-asr-flash | 大模型多语种识别，自动判语种 | — |
| qwen3-asr-flash-realtime | 上者实时版 | — |
| qwen3-asr-flash-filetrans | 上者大文件转录版 | — |
| [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) | 百聆大模型 ASR，七大方言 + 20+ 口音官话，30 语种，支持 context | 单次 ≤ 5 分钟 |
| fun-asr | 百聆大模型 ASR（同上能力集） | — |
| fun-asr-realtime | 端到端实时版，RAG 大规模热词、敏感/语气词过滤、ITN、标点预测 | 快照 `fun-asr-realtime-2026-02-28` 优化近场 VAD |
| [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) | 轻量实时，中文电话客服，低采样率低信噪比 | 8 kHz；等同快照 `fun-asr-flash-8k-realtime-2026-01-28` |
| paraformer-v2 | 中/英/日/韩（含粤语等方言），`language_hints` 指定语种，支持热词 | 任意采样率 |
| paraformer-realtime-v2 | 上者实时版，多语种自由切换 | 任意采样率 |
| paraformer-8k-v2 | 中文电话语音识别，仅支持中文热词 | 8 kHz |
| paraformer-realtime-8k-v2 | 8 kHz 实时（电话客服等） | 8 kHz |
| [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) | 热词表管理：预定义词汇/短语在识别、翻译中获得更高优先级 | 非识别模型 |

## 关键参数

### 计费（华北2·北京原价，不含活动优惠）

按 Token 计费（元 / 百万 Token）：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| qwen-audio-3.1-asr-flash / -filetrans | 0.8 | 2.7 |
| qwen-audio-3.1-asr-flash-streaming / -message | 6 | 4.5 |

按音频时长计费（元 / 秒）：

| 价格 | 模型 |
| --- | --- |
| 0.00008 | paraformer-v2、paraformer-8k-v2 |
| 0.00022 | qwen-audio-3.0-asr-flash、qwen-audio-3.0-asr-flash-filetrans、qwen3-asr-flash、qwen3-asr-flash-filetrans、fun-asr、fun-asr-flash-2026-06-15、fun-asr-flash-8k-realtime |
| 0.00024 | paraformer-realtime-v2、paraformer-realtime-8k-v2 |
| 0.00033 | qwen-audio-3.0-asr-flash-streaming、qwen3-asr-flash-realtime、fun-asr-realtime |

新加坡（部署范围：国际）价格更高：3.1 非流式为 1.094 / 3.427，流式与 message 为 6.781 / 5.104（元/百万 Token）；按秒计费模型多为 0.00026，实时类为 0.00066。`qwen3-asr-flash` 另在美国（弗吉尼亚，部署范围：美国）提供，0.00026 元/秒。`speech-biasing` 暂无公开定价。

### 限流（RPM，各地域一致）

| RPM | 模型 |
| --- | --- |
| 100 | qwen3-asr-flash、qwen3-asr-flash-filetrans |
| 600 | qwen-audio-3.1-asr-flash、-filetrans；qwen-audio-3.0-asr-flash、-filetrans；fun-asr、fun-asr-flash-2026-06-15；speech-biasing |
| 1200 | qwen-audio-3.1-asr-flash-streaming、-message；qwen-audio-3.0-asr-flash-streaming；qwen3-asr-flash-realtime；fun-asr-realtime、fun-asr-flash-8k-realtime；全部 Paraformer |

### 上下文限制

所有语音识别模型的「最大输入长度 / 最大输出长度 / 上下文长度」在原文中均为 `—`（未公布）。实际的音频时长与体积约束以 API 参考为准；`qwen-audio-3.0-asr-flash` 与 `fun-asr-flash-2026-06-15` 在描述中明确「可转写 5 分钟以内的音频」，长音频请改用 `*-filetrans` 版本。

## 使用方式

- **非流式 / 短音频**：HTTP API，对应 `qwen-audio-asr-http-api`（`qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash`）。
- **离线文件转写**：HTTP API，对应 `qwen-audio-asr-filetrans-http-api`（`*-filetrans` 系列）。
- **实时流式**：WebSocket 接入 + 客户端事件；Qwen-Audio 3.1/3.0 streaming、`qwen-audio-3.1-asr-flash-message`、`fun-asr-realtime` 另支持 AOQ 接入。
  - Qwen-Audio streaming：`qwen-audio-asr-streaming-*`
  - message：`qwen-asr-message-*`
  - qwen3-asr-flash-realtime：`qwen-asr-realtime-*`
  - Fun-ASR 实时：`fun-asr-client-events` / `fun-asr-realtime-websocket-api`
  - Paraformer 实时：`paraformer-client-events` / `websocket-for-paraformer-real-time-service`
- **热词**：即时热词随请求传入；预编译热词通过 `speech-biasing` 预先创建词表后引用。Paraformer 系列通过 `language_hints` 指定语种可提升准确率。

## 限制和注意事项

- **说话人分离仅在非流式版本可用**：3.1 的 `asr-flash` / `filetrans` 与 3.0 的 `filetrans` 支持；所有 streaming 版本及 `message`、`qwen-audio-3.0-asr-flash` 均不支持。需要分角色转写时不要选流式模型。
- **地域覆盖不齐**：`fun-asr-flash-8k-realtime`、全部 Paraformer、`speech-biasing` 仅在华北2（北京）列出；`qwen-audio-3.1-asr-flash-message` 额外覆盖日本（东京），`qwen-audio-3.0-asr-flash-streaming` 额外覆盖德国（法兰克福）。跨地域部署前先确认目标地域的能力表与价格表。
- **8 kHz 场景**：电话线路优先选 `paraformer-8k-v2` / `paraformer-realtime-8k-v2` / `fun-asr-flash-8k-realtime`；`paraformer-8k-v2` 仅支持中文热词。
- **成本估算口径不同**：3.1 系列按 Token 计费，其余按音频秒数计费，不能直接用同一公式横向比价；实时版单价普遍高于非实时版。
- 文档价格均为原价，实际结算请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)的活动优惠为准。

> **注意**：`qwen-audio-3.0-asr-flash` 的模型简介与 `fun-asr-flash-2026-06-15` 完全一致（均为"百聆 2026 年 6 月更新的大模型 ASR 版本"），疑为文案复用；两者能力表不同（前者标注不支持说话人分离），选型时以能力表和 API 参考为准，不要依据简介判断模型归属。

> **注意**：`fun-asr` 简介称"2026 年 4 月更新"，但同段又写"此版本等同于 2025 年 11 月 7 日的快照版本"，时间线自相矛盾；`fun-asr-realtime` 主版本描述为通用端到端大模型，而其快照 `fun-asr-realtime-2026-02-28` 的描述与 8k 电话客服版一致。使用快照版本前请向服务端确认实际能力。

> **注意**：部分地域的能力表存在缺项——`qwen-audio-3.1-asr-flash-streaming` 与 `-message` 的新加坡（及东京）表格未列出「说话人分离」，`qwen-audio-3.0-asr-flash-streaming` 的新加坡/法兰克福同样未列；`fun-asr-realtime` 新加坡只给出 RPM 未给出价格，`message` 的东京、`3.0-streaming` 的法兰克福也只有能力表而无价格/限流。缺项应理解为"文档未公布"，而非"支持"或"免费"。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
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
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)


