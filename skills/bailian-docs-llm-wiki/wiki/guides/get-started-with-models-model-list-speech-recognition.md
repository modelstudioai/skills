# get started with models model list speech recognition

百炼平台提供丰富的语音识别（ASR）模型，涵盖实时流式、离线文件转写及短语音识别等多种场景。开发者可根据对延迟、精度、方言支持及说话人分离等具体需求，选择 Qwen-Audio 系列或 Paraformer/Fun-ASR 系列模型进行集成。本文汇总了主要 ASR 模型的能力差异、计费模式及调用限制，帮助开发者快速选型。

## 核心模型系列与能力对比

目前主要的语音识别模型分为 **Qwen-Audio 3.x 系列**（新一代大模型 ASR）和 **Paraformer/Fun-ASR 系列**（传统/轻量级 ASR）。

### 1. Qwen-Audio 3.x 系列
该系列基于大语言模型架构，具备更强的上下文理解、多语种切换及方言识别能力。根据应用场景不同，细分为以下子模型：

| 模型名称 | 适用场景 | 关键特性 | 说话人分离 | 参考文档 |
| :--- | :--- | :--- | :--- | :--- |
| `qwen-audio-3.1-asr-flash` | 短语音高效识别 | 支持古诗词优化、工业级多人对话分角色转写、原生润色 | **支持** | [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) |
| `qwen-audio-3.1-asr-flash-streaming` | 实时会议、直播字幕 | 低延迟、高精度流式转写、噪声鲁棒性强 | **不支持** | [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) |
| `qwen-audio-3.1-asr-flash-filetrans` | 长音频离线转写 | 高精度、适合会议记录、内容生产 | **支持** | [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) |
| `qwen-audio-3.1-asr-flash-message` | 语音消息、输入法 | 重点优化东南亚语种、支持流式上屏、P0/P1热词 | **不支持** | [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) |

> **注意**：在 Qwen-Audio 3.1 系列中，仅 `flash`（短语音）和 `filetrans`（文件转写）版本支持说话人分离功能，`streaming`（实时流式）和 `message`（消息版）暂不支持。

### 2. Fun-ASR / Paraformer 系列
该系列包含百聆（Fun-ASR）和通义实验室（Paraformer）的模型，部分模型已更新为快照版本或特定场景优化版。

*   **Fun-ASR 系列**：
    *   `fun-asr-flash-2026-06-15`：全面支持汉语七大方言及 30+ 语种，针对中文古诗词优化，支持 Context 上下文能力，可转写 5 分钟以内音频。详见 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。
    *   `fun-asr-realtime`：端到端实时识别，集成 RAG 技术，支持大规模热词自定义及敏感词过滤。
    *   `fun-asr-flash-8k-realtime`：专为电话客服场景设计，适配 8kHz 低采样率，覆盖多地区方言口音。

*   **Paraformer 系列**：
    *   `paraformer-v2` / `paraformer-realtime-v2`：经典模型，支持中英日韩等多语种，可通过 `language_hints` 参数指定语种以提升准确率。
    *   `paraformer-8k-v2`：专用于 8kHz 电话语音识别，仅支持中文热词。

## 关键参数与功能配置

### 1. 热词与上下文增强
大多数现代 ASR 模型均支持**即时热词**和**预编译热词**。
*   **即时热词**：在请求时动态传入关键词列表，适用于临时性业务词汇。
*   **预编译热词**：预先在控制台创建热词表，通过 ID 引用，性能更优且稳定。
*   **Context 上下文**：Qwen-Audio 3.x 和 Fun-ASR 新版本支持传入前文文本作为上下文，显著提升专有名词和连续语义的识别准确率。

### 2. 输入模态与格式
*   **输入模态**：所有列出的模型均接受 **Audio** 输入。
*   **输出模态**：统一输出 **Text**。
*   **采样率**：Paraformer 系列通常支持任意采样率；Fun-ASR 8k 版本专门针对 8kHz 优化；Qwen-Audio 系列建议遵循 API 文档中的推荐采样率（通常为 16kHz 或更高以获取最佳效果）。

### 3. 方言与多语种支持
*   **中文方言**：Qwen-Audio 3.x 和 Fun-ASR 系列全面支持官话、吴语、粤语等七大方言体系。
*   **多语种**：支持中英文自由切换，以及英、日、韩、法、德、西等 30+ 种语言。部分模型（如 `qwen-audio-3.1-asr-flash-message`）对印尼语、泰语等东南亚语种有专项优化。

## 使用方式与接入协议

不同模型类型对应不同的接入协议，开发者需根据实时性要求选择：

1.  **HTTP API (同步/异步)**：
    *   适用于短语音识别 (`qwen-audio-3.1-asr-flash`) 和离线文件转写 (`qwen-audio-3.1-asr-flash-filetrans`, `qwen-audio-3.0-asr-flash-filetrans`)。
    *   参考文档：[qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 中的“调用方式”章节。

2.  **WebSocket / Real-time API**：
    *   适用于实时流式识别 (`qwen-audio-3.1-asr-flash-streaming`, `fun-asr-realtime`, `paraformer-realtime-v2`)。
    *   支持客户端事件发送音频流，服务端返回中间结果和最终结果。
    *   参考文档：[qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md)。

3.  **AOQ 接入**：
    *   部分实时模型支持阿里云音视频通信（AOQ）直接接入，简化前端开发复杂度。

## 限制与注意事项

### 1. 限流 (Rate Limiting)
各模型的 RPM（每分钟请求数）限制不同，高并发场景需注意配额：
*   **Qwen-Audio 3.1 Flash/Filetrans**: 600 RPM
*   **Qwen-Audio 3.1 Streaming/Message**: 1200 RPM
*   **Paraformer v2 / Fun-ASR Realtime**: 1200 RPM
*   **Qwen3-ASR-Flash (旧版/其他)**: 100 RPM (注意此版本限流较低，建议迁移至新版)

### 2. 计费模式差异
*   **Token 计费**：Qwen-Audio 3.1 系列主要按输入/输出 Token 数量计费。例如 `qwen-audio-3.1-asr-flash` 北京地域输入 0.8 元/百万 Token，输出 2.7 元/百万 Token。
*   **时长计费**：Qwen-Audio 3.0 系列、Fun-ASR 及 Paraformer 系列通常按音频时长（秒）计费。例如 `qwen-audio-3.0-asr-flash` 北京地域约 0.00022 元/秒。
*   > **注意**：同一系列不同版本（如 3.0 vs 3.1）计费单位可能不同，请在选型时仔细核对 [模型价格](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) 章节。

### 3. 上下文长度限制
虽然多数模型未明确标注最大输入长度（显示为 `-`），但实际使用中受限于 HTTP 包大小或 WebSocket 会话超时。对于超长音频，建议使用 `filetrans` 类模型进行分段上传或异步处理。

### 4. 模型迭代与兼容性
*   `qwen-audio-3.0` 系列正在逐步被 `qwen-audio-3.1` 替代，新业务建议优先使用 3.1 版本以获得更好的方言支持和润色能力。
*   `speech-biasing` 是一个独立的功能模块，用于管理热词库，而非独立的识别模型，需配合具体的 ASR 模型使用。

## 来源文档

- [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-recognition)
- [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash)
- [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming)
- [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-filetrans)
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
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


