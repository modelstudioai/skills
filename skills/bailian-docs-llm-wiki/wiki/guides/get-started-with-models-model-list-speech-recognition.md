# get started with models model list speech recognition

百炼平台提供多个系列的语音识别（ASR）模型，覆盖短音频识别、实时流式转写和离线文件转写三大场景。当前主力模型包括 Qwen-Audio 3.1/3.0 系列、Qwen3-ASR 系列、Fun-ASR 系列以及 Paraformer 系列，支持多语种、中文方言、热词增强、说话人分离等能力。本文汇总各模型的定位、关键参数与调用方式，帮助开发者快速选型。

## 模型总览与选型指南

根据使用场景，可将模型分为三类：

| 场景 | 推荐模型系列 | 典型用途 |
|------|-------------|---------|
| **短音频识别**（≤5 分钟） | qwen-audio-3.1-asr-flash、qwen-audio-3.0-asr-flash、qwen3-asr-flash、fun-asr | 语音消息、语音搜索、短片段转写 |
| **实时流式转写** | *-streaming / *-realtime 后缀模型 | 直播字幕、会议同传、智能客服、语音助手 |
| **离线文件转写** | *-filetrans 后缀模型 | 长音频会议记录、视频字幕生成、通话质检 |

此外还有专用模型：
- **qwen-audio-3.1-asr-flash-message**：面向语音消息与输入法场景优化，重点强化东南亚语种（印尼语、泰语、越南语等），支持流式上屏与原生润色。详见 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)。
- **fun-asr-flash-8k-realtime**：专为 8kHz 电话客服场景设计的轻量级实时模型。
- **paraformer-8k-v2 / paraformer-realtime-8k-v2**：8kHz 采样率电话场景的传统 ASR 模型，成本最低。
- **speech-biasing**：热词管理辅助模型，用于预定义业务领域关键词以提升识别精度。

## Qwen-Audio 3.1 系列（最新一代）

Qwen-Audio 3.1 系列是当前功能最全面的 ASR 模型族，支持多语种与多地区中文方言识别、中英文自由切换、热词及上下文增强、标点预测与文本规范化，并具备多种方言 ASR/AST 可控输出能力。

### 模型对比

| 模型 | 场景 | 说话人分离 | RPM | 计费方式（北京） |
|------|------|-----------|-----|----------------|
| [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) | 短音频 | ✅ 支持 | 600 | 输入 0.8 / 输出 2.7 元/百万Token |
| [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) | 实时流式 | ❌ 不支持 | 1200 | 输入 6 / 输出 4.5 元/百万Token |
| [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) | 离线文件 | ✅ 支持 | 600 | 输入 0.8 / 输出 2.7 元/百万Token |
| qwen-audio-3.1-asr-flash-message | 语音消息/输入法 | ❌ 不支持 | 1200 | 输入 6 / 输出 4.5 元/百万Token |

> **注意**：3.1 系列采用 **Token 计费**，而 3.0 系列及其他模型采用**音频时长计费**（元/秒），两者不可直接比较单价。选型时需根据实际音频时长对应的 Token 消耗量进行成本估算。

### 关键能力

- **即时热词 & 预编译热词**：所有 3.1 模型均支持，可在请求中动态传入或通过预编译热词表提升专业术语识别率。
- **说话人分离**：仅 `qwen-audio-3.1-asr-flash` 和 `qwen-audio-3.1-asr-flash-filetrans` 支持，适用于多人会议转写。
- **原生转写润色**：`qwen-audio-3.1-asr-flash` 具备工业级多人对话分角色转写与润色能力。
- **方言可控输出**：支持方言原文输出或转换为普通话文本。

### 部署区域

- 华北2（北京）、新加坡：全部 3.1 模型可用
- 日本（东京）：仅 `qwen-audio-3.1-asr-flash-message` 可用

### 调用方式

| 模型 | 协议 |
|------|------|
| qwen-audio-3.1-asr-flash | HTTP API |
| qwen-audio-3.1-asr-flash-filetrans | HTTP API |
| qwen-audio-3.1-asr-flash-streaming | WebSocket / AOQ / 客户端事件 |
| qwen-audio-3.1-asr-flash-message | WebSocket / AOQ / 客户端事件 |

## Qwen-Audio 3.0 系列

3.0 系列是上一代大模型 ASR，全面支持汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）及 20+ 地区口音，覆盖 30 个语种，针对中文古诗词做了专项优化。短音频模型可转写 5 分钟以内的音频。

| 模型 | 场景 | 说话人分离 | RPM | 价格（北京，元/秒） |
|------|------|-----------|-----|-------------------|
| qwen-audio-3.0-asr-flash | 短音频 | ❌ | 600 | 0.00022 |
| qwen-audio-3.0-asr-flash-streaming | 实时流式 | ❌ | 1200 | 0.00033 |
| qwen-audio-3.0-asr-flash-filetrans | 离线文件 | ✅ | 600 | 0.00022 |

部署区域：华北2（北京）、新加坡；streaming 版本额外支持德国（法兰克福）。

> **注意**：[qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) 的描述中提到"百聆2026年6月更新"，与 [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) 的描述高度一致（相同的方言体系、语种列表、5分钟限制），两者可能共享底层模型权重，但计费和限流参数相同。如需确认差异请参考各自 API 文档。

## 其他模型

完整列表见 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

### Qwen3-ASR 系列

基于大语言模型的多语种 ASR，自动判断语种，复杂音频环境下保持高精度。

| 模型 | 场景 | RPM | 价格（北京，元/秒） |
|------|------|-----|-------------------|
| qwen3-asr-flash | 短音频 | 100 | 0.00022 |
| qwen3-asr-flash-realtime | 实时流式 | 1200 | 0.00033 |
| qwen3-asr-flash-filetrans | 离线文件 | 100 | 0.00022 |

> **注意**：qwen3-asr-flash 和 qwen3-asr-flash-filetrans 的 RPM 仅为 **100**，远低于其他系列的 600/1200。高并发场景请优先选择 Qwen-Audio 3.1 或 Fun-ASR 系列。

部署区域：华北2（北京）、新加坡；qwen3-asr-flash 额外支持美国（弗吉尼亚）。

### Fun-ASR 系列

通义百聆自研端到端语音识别模型，集成 RAG 技术，支持大规模热词自定义、敏感词过滤、ITN 规范化。

| 模型 | 场景 | RPM | 价格（北京，元/秒） | 备注 |
|------|------|-----|-------------------|------|
| fun-asr-flash-2026-06-15 | 短音频 | 600 | 0.00022 | 30语种，七大方言，≤5分钟 |
| fun-asr | 短音频 | 600 | 0.00022 | 等同于 2025-11-07 快照 |
| fun-asr-realtime | 实时流式 | 1200 | 0.00033 | 含 2026-02-28 快照（近场VAD优化） |
| fun-asr-flash-8k-realtime | 8kHz实时 | 1200 | 0.00022 | 电话客服专用，仅北京 |

### Paraformer 系列

传统 ASR 模型，成本最低，适合对延迟和精度要求适中、预算敏感的场景。

| 模型 | 场景 | 采样率 | 语种 | 价格（北京，元/秒） |
|------|------|--------|------|-------------------|
| paraformer-v2 | 离线 | 任意 | 中/英/日/韩 | 0.00008 |
| paraformer-realtime-v2 | 实时 | 任意 | 中/英/日/韩 | 0.00024 |
| paraformer-8k-v2 | 离线 | 8kHz | 仅中文 | 0.00008 |
| paraformer-realtime-8k-v2 | 实时 | 8kHz | 中/英/日/韩 | 0.00024 |

所有 Paraformer 模型 RPM 均为 1200，仅部署于华北2（北京）。可通过 `language_hints` 参数指定语种以提升准确率。

## 通用参数与限制

### 上下文长度

所有语音识别模型的最大输入长度、最大输出长度和上下文长度在文档中均标注为 "—"（未公开具体数值）。已知约束：
- `qwen-audio-3.0-asr-flash` 和 `fun-asr-flash-2026-06-15`：明确支持 **5 分钟以内**音频
- 离线文件转写模型（*-filetrans）：面向长音频设计，无明确时长上限文档

### 热词机制

大部分模型支持两种热词模式：
- **即时热词**：在每次请求中动态传入
- **预编译热词**：预先创建热词表，通过 ID 引用

`speech-biasing` 模型专门用于热词管理，暂无公开定价。

### 国际区域定价差异

新加坡区域的定价普遍高于北京区域（约 1.1x–2x），具体倍率因模型而异。美国（弗吉尼亚）和德国（法兰克福）仅部分模型可用。

## 快速选型建议

1. **需要说话人分离** → `qwen-audio-3.1-asr-flash`（短音频）或 `qwen-audio-3.1-asr-flash-filetrans`（长音频）
2. **实时流式 + 多方言** → `qwen-audio-3.1-asr-flash-streaming`
3. **语音消息/输入法 + 东南亚语种** → `qwen-audio-3.1-asr-flash-message`
4. **8kHz 电话客服** → `fun-asr-flash-8k-realtime`（大模型）或 `paraformer-realtime-8k-v2`（低成本）
5. **极致低成本** → `paraformer-v2`（0.00008 元/秒）
6. **高并发短音频**（RPM > 100）→ 避免 qwen3-asr-flash，选择 3.1/3.0/Fun-ASR 系列

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


