# get started with models model list speech recognition

百炼平台提供丰富的语音识别（ASR）模型矩阵，涵盖从短语音高效转写、实时流式识别到长音频离线文件转录等多种场景。开发者可根据对延迟、精度、方言支持及说话人分离等具体需求，选择 Qwen-Audio 系列或 Paraformer/Fun-ASR 系列模型进行集成。本文档汇总了各模型的核心能力、计费标准及调用方式，旨在帮助开发者快速选型并接入服务。

## 支持的模型与核心功能

百炼平台的语音识别模型主要分为 **Qwen-Audio 大模型系列** 和 **传统/轻量级 ASR 系列**。不同模型在输入模态、热词支持及高级功能上存在差异。

### 1. Qwen-Audio 系列 (推荐)
该系列基于大语言模型架构，具备更强的上下文理解、多语种及方言识别能力。

*   **qwen-audio-3.1-asr-flash**: 面向高质量短语音识别，支持多语种及中文方言，具备原生转写润色及工业级多人对话分角色转写能力。详见 [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md)。
*   **qwen-audio-3.1-asr-flash-streaming**: 端到端实时语音识别，低延迟高精度，适用于直播字幕、智能交互。注意：该版本**不支持**说话人分离。
*   **qwen-audio-3.1-asr-flash-filetrans**: 专为长音频离线转写设计，支持说话人分离，适合会议记录、通话分析。
*   **qwen-audio-3.1-asr-flash-message**: 针对语音消息、输入法优化，重点增强东南亚语种（印尼语、泰语等）及噪声鲁棒性，支持流式上屏。

### 2. Fun-ASR / Paraformer 系列
该系列包含轻量级模型及上一代旗舰模型，部分模型针对特定场景（如电话客服、8kHz 采样率）进行了优化。

*   **fun-asr / fun-asr-realtime**: 全面支持汉语七大方言体系及 30+ 语种，优化古诗词韵律识别。`fun-asr-realtime` 为实时版，集成 RAG 技术提升准确率。
*   **paraformer-v2 / paraformer-realtime-v2**: 经典高性能模型，支持任意采样率，可通过 `language_hints` 参数指定语种以提升效果。
*   **fun-asr-flash-8k-realtime**: 专为中文电话客服场景设计，适应低采样率（8kHz）和低信噪比环境。

> **注意**：关于“说话人分离”功能的支持情况在不同文档中存在细微差异。例如，[qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 明确支持说话人分离，而 [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) 和 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) 则标注为不支持。请在选型时根据业务是否需要区分发言人仔细核对具体模型的能力表。

## 关键参数与能力对比

| 模型名称 | 主要场景 | 输入模态 | 输出模态 | 说话人分离 | 热词支持 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| qwen-audio-3.1-asr-flash | 短语音/高质量转写 | Audio | Text | **支持** | 即时/预编译 | 支持方言 ASR/AST 可控输出 |
| qwen-audio-3.1-asr-flash-streaming | 实时会议/直播 | Audio | Text | **不支持** | 即时/预编译 | 低延迟，中英文自由切换 |
| qwen-audio-3.1-asr-flash-filetrans | 长音频离线转写 | Audio | Text | **支持** | 即时/预编译 | 复杂噪声环境下表现稳定 |
| qwen-audio-3.1-asr-flash-message | 语音消息/输入法 | Audio | Text | **不支持** | P0/P1 热词 | 优化东南亚语种及远场噪声 |
| fun-asr-realtime | 通用实时识别 | Audio | Text | - | 大规模自定义 | 集成 RAG，支持敏感词过滤 |
| paraformer-v2 | 通用非实时识别 | Audio | Text | - | 支持 | 支持 language_hints 参数 |

*注：表中“-”表示原文档未明确列出该特定字段或默认行为需参考 API 文档。*

## 使用方式与调用接口

不同系列的模型采用不同的接入协议，开发者需根据模型类型选择对应的 SDK 或 API 接口。

### HTTP API 调用
适用于非实时、一次性提交音频文件的场景。
*   **适用模型**: `qwen-audio-3.1-asr-flash`, `qwen-audio-3.1-asr-flash-filetrans`, `qwen-audio-3.0-asr-flash`, `qwen-audio-3.0-asr-flash-filetrans`。
*   **参考文档**: 请查阅 [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 中的“调用方式”章节获取 HTTP API 链接。

### WebSocket / 客户端事件调用
适用于实时流式传输音频数据的场景，要求低延迟响应。
*   **适用模型**: `qwen-audio-3.1-asr-flash-streaming`, `qwen-audio-3.1-asr-flash-message`, `fun-asr-realtime`, `paraformer-realtime-v2` 等。
*   **接入方式**: 通常支持 WebSocket 直连或通过 AOQ (Audio Over QUIC) 接入。具体事件定义请参考各模型文档中的“客户端事件”或“WebSocket 接入”链接。

## 限制与注意事项

### 1. 限流策略 (Rate Limiting)
所有模型均设有每分钟请求数 (RPM) 限制，超出将导致请求失败。常见限制如下：
*   **高并发模型**: `qwen-audio-3.1-asr-flash-streaming`, `qwen-audio-3.1-asr-flash-message`, `fun-asr-realtime`, `paraformer-*` 系列通常拥有较高的 RPM（如 1200）。
*   **标准模型**: `qwen-audio-3.1-asr-flash`, `qwen-audio-3.1-asr-flash-filetrans`, `fun-asr` 等通常为 600 RPM。
*   **特殊模型**: `qwen3-asr-flash` (其他模型分类下) 的 RPM 较低，仅为 100，需注意批量处理时的队列管理。

### 2. 计费模式差异
*   **Token 计费**: Qwen-Audio 3.1 系列 (`flash`, `streaming`, `filetrans`, `message`) 主要按输入/输出 Token 数量计费。例如 `qwen-audio-3.1-asr-flash` 输入价格为 0.8 元/百万 Token。
*   **时长计费**: Qwen-Audio 3.0 系列、Fun-ASR 系列及 Paraformer 系列通常按音频时长（秒）计费。例如 `fun-asr` 约为 0.00022 元/秒。
*   **地域差异**: 新加坡（国际部署）的价格通常高于华北2（北京），且部分模型仅在特定地域可用。

### 3. 上下文与长度限制
虽然多数模型未在列表中明确标出最大输入长度（显示为 `-`），但实际使用中需注意：
*   `qwen-audio-3.0-asr-flash` 明确说明可转写 **5分钟以内** 的音频。
*   对于超长音频，建议使用 `filetrans` 类型的模型，它们专门针对长文本稳定性进行了优化。

### 4. 热词配置
*   **即时热词**: 大多数 Qwen-Audio 3.1 模型支持在请求中动态传入热词列表。
*   **预编译热词**: 部分模型支持预先上传热词库以获得更稳定的效果。
*   **speech-biasing**: 这是一个独立的功能模块，用于定义特定词汇优先级，详见 [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md)。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [qwen-audio-3.0-asr-flash](../../raw/_short/qwen-audio-3-0-asr-flash-32a9aab6809dcf20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash)
- [qwen-audio-3.0-asr-flash-streaming](../../raw/_short/qwen-audio-3-0-asr-flash-streaming-1da6b392f49ada0d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming)
- [qwen-audio-3.0-asr-flash-filetrans](../../raw/_short/qwen-audio-3-0-asr-flash-filetrans-0b1156be123f3dbb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-filetrans)
- [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition-other-models)
- [qwen3-asr-flash](../../raw/_short/qwen3-asr-flash-cfc07bdba152ea29.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash)
- [qwen3-asr-flash-realtime](../../raw/_short/qwen3-asr-flash-realtime-50cddbff9a58f453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-realtime)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)


