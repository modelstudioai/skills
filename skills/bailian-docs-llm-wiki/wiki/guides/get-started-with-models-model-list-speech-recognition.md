# get started with models model list speech recognition

百炼平台提供多个系列的语音识别（ASR）模型，覆盖短音频识别、实时流式转写和离线文件转写三大场景。当前主力模型包括 Qwen-Audio 3.1/3.0 系列、Qwen3-ASR 系列、Fun-ASR 系列以及 Paraformer 系列，支持多语种、中文方言、热词增强、说话人分离等能力。本文汇总各模型的定位、关键参数与调用方式，帮助开发者快速选型。

## 模型总览

根据 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 模型列表页，当前可用的语音识别模型分为以下几组：

### Qwen-Audio 3.1 系列（推荐）

| 模型 | 场景 | 说话人分离 | RPM |
|------|------|-----------|-----|
| `qwen-audio-3.1-asr-flash` | 短音频识别（≤5 min） | ✅ 支持 | 600 |
| `qwen-audio-3.1-asr-flash-streaming` | 实时流式转写 | ❌ 不支持 | 1200 |
| `qwen-audio-3.1-asr-flash-filetrans` | 离线长音频文件转写 | ✅ 支持 | 600 |
| `qwen-audio-3.1-asr-flash-message` | 语音消息 / 输入法 / 企业业务 | ❌ 不支持 | 1200 |

该系列支持多语种与多地区中文方言识别，具备上下文增强、标点预测、文本规范化能力，并支持多种方言 ASR/AST 可控输出。其中 `qwen-audio-3.1-asr-flash` 还针对中文古诗词韵律做了专项优化，并提供工业级多人对话分角色转写能力。详见 [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md)。

`message` 变体额外优化了印尼语、日语、泰语、菲律宾语、越南语、韩语和马来语的识别效果，支持流式上屏、P0/P1 热词分级、可开关的原生润色，以及中文方言原文输出或普通话转换。

### Qwen-Audio 3.0 系列

| 模型 | 场景 | 说话人分离 | RPM |
|------|------|-----------|-----|
| `qwen-audio-3.0-asr-flash` | 短音频识别（≤5 min） | ❌ 不支持 | 600 |
| `qwen-audio-3.0-asr-flash-streaming` | 实时流式转写 | ❌ 不支持 | 1200 |
| `qwen-audio-3.0-asr-flash-filetrans` | 离线文件转写 | ✅ 支持 | 600 |

3.0 系列全面支持汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）及 20+ 地区口音，语种扩展至 30 种语言。`streaming` 变体额外部署于德国（法兰克福）区域。

> **注意**：3.1 系列的 `qwen-audio-3.1-asr-flash` 支持说话人分离，而 3.0 系列的同名模型 `qwen-audio-3.0-asr-flash` 不支持。如需说话人分离功能，请使用 3.1 版本或 filetrans 变体。

### 其他模型

根据 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) 列表，还包括：

| 模型 | 定位 | RPM |
|------|------|-----|
| `qwen3-asr-flash` | 基于 LLM 的多语种高精度识别 | 100 |
| `qwen3-asr-flash-realtime` | qwen3 实时版 | 1200 |
| `qwen3-asr-flash-filetrans` | qwen3 大文件转录版 | 100 |
| `fun-asr-flash-2026-06-15` | 百聆大模型 ASR（30 语种 + 七大方言） | 600 |
| `fun-asr-flash-8k-realtime` | 8kHz 电话客服实时识别 | 1200 |
| `fun-asr` | 百聆大模型 ASR（2026年4月版） | 600 |
| `fun-asr-realtime` | Fun-ASR 端到端实时版（含 RAG 热词） | 1200 |
| `paraformer-v2` | 轻量多语种识别（中/英/日/韩） | 1200 |
| `paraformer-realtime-v2` | Paraformer 实时版 | 1200 |
| `paraformer-8k-v2` | 8kHz 电话中文识别 | 1200 |
| `paraformer-realtime-8k-v2` | 8kHz 电话实时识别 | 1200 |
| `speech-biasing` | 热词管理辅助模型 | 600 |

> **注意**：`qwen3-asr-flash` 和 `qwen3-asr-flash-filetrans` 的 RPM 仅为 100，远低于 Qwen-Audio 系列的 600。高并发场景建议优先选用 Qwen-Audio 3.1 系列。

## 计费对比

不同系列的计费方式存在差异：

**按 Token 计费（Qwen-Audio 3.1 系列）**

| 模型 | 输入（元/百万 Token） | 输出（元/百万 Token） |
|------|----------------------|----------------------|
| `qwen-audio-3.1-asr-flash` | 0.8 | 2.7 |
| `qwen-audio-3.1-asr-flash-filetrans` | 0.8 | 2.7 |
| `qwen-audio-3.1-asr-flash-streaming` | 6 | 4.5 |
| `qwen-audio-3.1-asr-flash-message` | 6 | 4.5 |

**按音频时长计费（其他系列，华北2-北京）**

| 模型 | 价格（元/秒） |
|------|--------------|
| `qwen-audio-3.0-asr-flash` / `filetrans` | 0.00022 |
| `qwen-audio-3.0-asr-flash-streaming` | 0.00033 |
| `fun-asr` / `fun-asr-flash-*` | 0.00022 |
| `fun-asr-realtime` | 0.00033 |
| `paraformer-v2` / `paraformer-8k-v2` | 0.00008 |
| `paraformer-realtime-v2` / `realtime-8k-v2` | 0.00024 |

新加坡区域价格通常高于北京区域。Paraformer 系列单价最低，适合对成本敏感的大批量场景。

## 核心能力与参数

### 热词增强

所有 Qwen-Audio 和 Fun-ASR 系列模型均支持**即时热词**和**预编译热词**。Paraformer 系列也支持热词，但 `paraformer-8k-v2` 仅支持中文热词。`speech-biasing` 是专门的热词管理辅助模型，用于预定义业务领域关键词以提升识别优先级。

### 说话人分离

仅以下模型支持说话人分离：
- `qwen-audio-3.1-asr-flash`
- `qwen-audio-3.1-asr-flash-filetrans`
- `qwen-audio-3.0-asr-flash-filetrans`

实时流式模型（streaming / realtime）和 message 变体均不支持此功能。

### 语种与方言

- **Qwen-Audio 3.1/3.0 & Fun-ASR**：30 种语言 + 汉语七大方言体系 + 20+ 地区口音
- **Qwen3-ASR**：自动判断语种，多语种识别
- **Paraformer**：中文（含粤语等方言）、英文、日语、韩语，可通过 `language_hints` 参数指定语种

### 上下文增强

Qwen-Audio 系列和 Fun-ASR 系列均支持 Context 上下文能力，可结合前文转写和业务上下文提升识别准确率。`qwen-audio-3.0-asr-flash` 明确标注可转写 5 分钟以内的音频。

## 调用方式

根据场景选择对应的接入协议：

| 场景 | 协议 | 适用模型 |
|------|------|---------|
| 短音频 / 离线文件 | HTTP API | `*-asr-flash`、`*-filetrans` |
| 实时流式 | WebSocket / AOQ | `*-streaming`、`*-realtime`、`*-message` |

- **HTTP API**：适用于一次性提交音频获取结果的场景，如 [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) 的离线转写接口。
- **WebSocket**：适用于需要"边说边出字"的实时交互场景，如直播字幕、会议同传、语音助手。
- **AOQ 接入**：部分实时模型支持的另一种接入方式。

## 部署区域

| 区域 | 可用模型 |
|------|---------|
| 华北2（北京） | 全部模型 |
| 新加坡（国际） | Qwen-Audio 3.1/3.0 全系列、Qwen3-ASR、Fun-ASR（部分） |
| 日本（东京） | `qwen-audio-3.1-asr-flash-message` |
| 德国（法兰克福） | `qwen-audio-3.0-asr-flash-streaming` |
| 美国（弗吉尼亚） | `qwen3-asr-flash` |

Paraformer 系列和 `fun-asr-flash-8k-realtime` 目前仅在华北2（北京）部署。

## 选型建议

- **通用短音频识别**：优先选 `qwen-audio-3.1-asr-flash`，支持说话人分离和古诗词优化
- **实时会议 / 直播字幕**：选 `qwen-audio-3.1-asr-flash-streaming`，低延迟高精度
- **长音频离线转写**：选 `qwen-audio-3.1-asr-flash-filetrans`，支持说话人分离和噪声鲁棒
- **语音消息 / 输入法**：选 `qwen-audio-3.1-asr-flash-message`，针对东南亚语种和流式上屏优化
- **8kHz 电话客服**：选 `fun-asr-flash-8k-realtime` 或 `paraformer-realtime-8k-v2`
- **低成本大批量**：选 `paraformer-v2`（0.00008 元/秒），但语种仅限中英日韩

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


