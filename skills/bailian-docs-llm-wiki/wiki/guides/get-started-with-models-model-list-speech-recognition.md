# get started with models model list speech recognition

百炼平台提供多个系列的语音识别（ASR）模型，覆盖短音频转写、实时流式识别和离线文件转写三大场景。当前主力推荐 Qwen-Audio-3.1 系列，同时保留 Qwen-Audio-3.0、Qwen3-ASR、Fun-ASR 及 Paraformer 等系列供不同业务需求选用。所有模型的推理服务均由阿里云百炼提供，支持华北2（北京）、新加坡等多个地域部署。

## 模型总览与选型指南

根据使用场景，可将模型分为三类：

| 场景 | 推荐模型（3.1 系列） | 备选模型 |
|------|----------------------|----------|
| **短音频识别**（≤5 min） | `qwen-audio-3.1-asr-flash` | `qwen-audio-3.0-asr-flash`、`qwen3-asr-flash`、`fun-asr`、`paraformer-v2` |
| **实时流式识别** | `qwen-audio-3.1-asr-flash-streaming` | `qwen-audio-3.0-asr-flash-streaming`、`qwen3-asr-flash-realtime`、`fun-asr-realtime`、`paraformer-realtime-v2` |
| **离线文件转写** | `qwen-audio-3.1-asr-flash-filetrans` | `qwen-audio-3.0-asr-flash-filetrans`、`qwen3-asr-flash-filetrans` |
| **语音消息/输入法** | `qwen-audio-3.1-asr-flash-message` | — |
| **8kHz 电话客服** | — | `fun-asr-flash-8k-realtime`、`paraformer-8k-v2`、`paraformer-realtime-8k-v2` |

完整模型列表参见 [语音识别](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-recognition.md) 和 [其他模型](../../raw/_short/model-list-speech-recognition-other-models-c89f0684a786de54.md)。

## Qwen-Audio-3.1 系列（推荐）

### qwen-audio-3.1-asr-flash

面向短语音高效识别，支持多语种与多地区中文方言，针对古诗词韵律进行优化。具备上下文增强、标点预测、文本规范化、原生转写润色及多人对话分角色转写能力。支持多种方言 ASR/AST 可控输出。详见 [qwen-audio-3.1-asr-flash](../../raw/_short/qwen-audio-3-1-asr-flash-cde487cebab33b94.md)。

- **输入/输出**：Audio → Text
- **热词**：即时热词 ✅ / 预编译热词 ✅
- **说话人分离**：✅
- **调用方式**：HTTP API
- **RPM**：600

### qwen-audio-3.1-asr-flash-streaming

端到端实时语音识别，面向实时会议、直播字幕与智能交互场景。低延迟流式转写，支持中英文自由切换，噪声鲁棒性强。详见 [qwen-audio-3.1-asr-flash-streaming](../../raw/_short/qwen-audio-3-1-asr-flash-streaming-5a2483d4eed63d1c.md)。

- **输入/输出**：Audio → Text
- **热词**：即时热词 ✅ / 预编译热词 ✅
- **说话人分离**：❌
- **调用方式**：WebSocket / AOQ 接入 / 客户端事件
- **RPM**：1200

### qwen-audio-3.1-asr-flash-filetrans

端到端离线语音识别，面向会议转写、内容生产与通话分析等长音频场景。支持说话人分离，复杂噪声环境下表现稳定。详见 [qwen-audio-3.1-asr-flash-filetrans](../../raw/_short/qwen-audio-3-1-asr-flash-filetrans-8d086248c0689c30.md)。

- **输入/输出**：Audio → Text
- **热词**：即时热词 ✅ / 预编译热词 ✅
- **说话人分离**：✅
- **调用方式**：HTTP API
- **RPM**：600

### qwen-audio-3.1-asr-flash-message

面向语音消息、输入法和企业业务场景优化。重点优化印尼语、日语、泰语、菲律宾语、越南语、韩语和马来语。支持流式上屏、P0/P1 热词、可开关的原生润色，以及中文方言原文或普通话转换输出。详见 [qwen-audio-3.1-asr-flash-message](../../raw/_short/qwen-audio-3-1-asr-flash-message-43636fd6377af26e.md)。

- **输入/输出**：Audio → Text
- **热词**：即时热词 ✅ / 预编译热词 ✅
- **说话人分离**：❌
- **调用方式**：WebSocket / AOQ 接入 / 客户端事件
- **RPM**：1200
- **额外地域**：日本（东京）

## Qwen-Audio-3.0 系列

3.0 系列全面支持汉语七大方言体系（官话/吴/湘/赣/客/闽/粤）及 20+ 地区口音，语种扩展至 30 个。短音频版本可转写 5 分钟以内的音频。

| 模型 | 场景 | 说话人分离 | RPM |
|------|------|-----------|-----|
| `qwen-audio-3.0-asr-flash` | 短音频 | ❌ | 600 |
| `qwen-audio-3.0-asr-flash-streaming` | 实时流式 | ❌ | 1200 |
| `qwen-audio-3.0-asr-flash-filetrans` | 离线文件 | ✅ | 600 |

> **注意**：`qwen-audio-3.0-asr-flash` 的文档描述中提到"百聆2026年6月更新"，与 `fun-asr-flash-2026-06-15` 的描述完全一致，两者可能共享底层模型权重但计费方式不同（3.0 按音频时长计费，3.1 按 Token 计费）。选型时请以实际模型名称和计费模式为准。

`qwen-audio-3.0-asr-flash-streaming` 额外支持德国（法兰克福）地域部署。

## 其他模型系列

### Qwen3-ASR 系列

基于大语言模型的多语种语音识别，自动判断语种，千万小时音频数据训练。

| 模型 | 场景 | RPM |
|------|------|-----|
| `qwen3-asr-flash` | 短音频 | 100 |
| `qwen3-asr-flash-realtime` | 实时流式 | 1200 |
| `qwen3-asr-flash-filetrans` | 离线文件 | 100 |

`qwen3-asr-flash` 额外支持美国（弗吉尼亚）地域。注意该系列非实时/文件转写版本 RPM 仅 100，远低于 3.1 系列的 600。

### Fun-ASR 系列

| 模型 | 场景 | 特点 | RPM |
|------|------|------|-----|
| `fun-asr` | 短音频 | 30 语种，七大方言 | 600 |
| `fun-asr-flash-2026-06-15` | 短音频 | 同 fun-asr 六月快照 | 600 |
| `fun-asr-realtime` | 实时流式 | RAG 热词、敏感词过滤、ITN | 1200 |
| `fun-asr-flash-8k-realtime` | 8kHz 电话实时 | 低采样率优化 | 1200 |

`fun-asr-realtime` 支持 AOQ 接入，有快照版本 `fun-asr-realtime-2026-02-28`（优化近场 VAD）。`fun-asr-flash-8k-realtime` 仅限华北2（北京）地域。

### Paraformer 系列

传统语音识别模型，价格最低，适合对成本敏感的场景。

| 模型 | 场景 | 采样率 | 语种 | RPM |
|------|------|--------|------|-----|
| `paraformer-v2` | 短音频 | 任意 | 中/英/日/韩 | 1200 |
| `paraformer-realtime-v2` | 实时流式 | 任意 | 中/英/日/韩 | 1200 |
| `paraformer-8k-v2` | 8kHz 短音频 | 8kHz | 仅中文 | 1200 |
| `paraformer-realtime-8k-v2` | 8kHz 实时 | 8kHz | 中/英/日/韩 | 1200 |

通过 `language_hints` 参数指定语种可提升识别准确率。Paraformer 系列均支持热词，仅限华北2（北京）地域。

### speech-biasing（热词服务）

辅助模型，用于预定义业务领域关键词/短语以提升识别优先级。RPM 600，暂无公开定价。详见 [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md)。

## 计费对比

> **注意**：3.1 系列采用 **Token 计费**，而 3.0 及其他系列采用**音频时长计费**，两种计费模式不可直接对比单价。以下列出华北2（北京）地域原价供参考。

### Token 计费模型（3.1 系列）

| 模型 | 输入（元/百万 Token） | 输出（元/百万 Token） |
|------|----------------------|----------------------|
| `qwen-audio-3.1-asr-flash` | 0.8 | 2.7 |
| `qwen-audio-3.1-asr-flash-filetrans` | 0.8 | 2.7 |
| `qwen-audio-3.1-asr-flash-streaming` | 6 | 4.5 |
| `qwen-audio-3.1-asr-flash-message` | 6 | 4.5 |

### 音频时长计费模型

| 模型 | 价格（元/秒） |
|------|--------------|
| `paraformer-v2` / `paraformer-8k-v2` | 0.00008 |
| `qwen-audio-3.0-asr-flash` / `filetrans` / `fun-asr` / `qwen3-asr-flash` / `filetrans` | 0.00022 |
| `paraformer-realtime-v2` / `realtime-8k-v2` | 0.00024 |
| `qwen-audio-3.0-asr-flash-streaming` / `fun-asr-realtime` / `qwen3-asr-flash-realtime` | 0.00033 |

新加坡地域价格普遍高于北京地域，具体请查阅各模型文档或前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

## 调用方式汇总

| 调用方式 | 适用模型类型 |
|----------|-------------|
| **HTTP API** | 短音频识别（asr-flash）、离线文件转写（filetrans） |
| **WebSocket** | 实时流式（streaming）、语音消息（message）、fun-asr-realtime、paraformer-realtime 系列 |
| **AOQ 接入** | 3.1 streaming/message、3.0 streaming、fun-asr-realtime |

实时类模型统一通过 WebSocket 协议接入，支持客户端事件驱动交互。离线文件转写和短音频识别通过 HTTP API 同步/异步调用。

## 关键能力与参数

- **热词增强**：所有 3.x 系列均支持即时热词和预编译热词；Paraformer 系列也支持热词（8k-v2 仅中文热词）
- **说话人分离**：仅 `asr-flash`（短音频）和 `filetrans`（文件转写）版本支持，streaming 和 message 版本不支持
- **上下文增强（Context）**：3.x 系列均支持，可结合前文转写和业务上下文提升识别精度
- **标点预测与文本规范化（ITN）**：数字、日期、金额等自动转换为标准书面格式
- **方言支持**：3.0/3.1 系列覆盖七大方言体系及 20+ 地区口音；3.1 额外支持方言 ASR/AST 可控输出
- **语种覆盖**：3.0 系列支持 30 个语种；3.1 系列支持多语种（message 版本重点优化东南亚语种）；Paraformer 支持中/英/日/韩

## 限制与注意事项

1. **音频时长限制**：短音频模型（如 `qwen-audio-3.0-asr-flash`、`fun-asr`）可转写 5 分钟以内的音频；长音频请使用 filetrans 版本
2. **RPM 差异显著**：`qwen3-asr-flash` 和 `qwen3-asr-flash-filetrans` 的 RPM 仅为 100，高并发场景建议选择 3.1 系列（600）或 streaming 系列（1200）
3. **地域可用性**：并非所有模型在所有地域可用。Paraformer 系列和 `fun-asr-flash-8k-realtime` 仅限华北2（北京）；`qwen-audio-3.1-asr-flash-message` 额外支持日本（东京）；`qwen3-asr-flash` 额外支持美国（弗吉尼亚）
4. **上下文长度未公开**：所有模型的上下文限制参数（最大输入/输出长度）均未在文档中明确标注，开发时请注意实际测试
5. **快照版本**：部分模型提供日期快照版本（如 `fun-asr-flash-2026-06-15`、`fun-asr-realtime-2026-02-28`），功能等同于对应时间点的稳定版本，适合需要版本锁定的生产环境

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
- [fun-asr-flash-2026-06-15](../../raw/_short/fun-asr-flash-260d0286f39bb8d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash)
- [qwen3-asr-flash-filetrans](../../raw/_short/qwen3-asr-flash-filetrans-3b6a33d0a587c380.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-asr-flash-filetrans)
- [fun-asr](../../raw/_short/fun-asr-b3c65aa04aa6189d.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr)
- [fun-asr-flash-8k-realtime](../../raw/_short/fun-asr-flash-8k-realtime-e7e725522b0acc00.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-8k-realtime)
- [fun-asr-realtime](../../raw/_short/fun-asr-realtime-06303d230e312d17.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime)
- [paraformer-v2](../../raw/_short/paraformer-v2-3770f6194f1e3533.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-v2)
- [paraformer-realtime-v2](../../raw/_short/paraformer-realtime-v2-17491999f0d71742.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-v2)
- [paraformer-8k-v2](../../raw/_short/paraformer-8k-v2-5648e8bb443e1a41.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-8k-v2)
- [paraformer-realtime-8k-v2](../../raw/_short/paraformer-realtime-8k-v2-55bdcce9a97702fc.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2)
- [speech-biasing](../../raw/_short/speech-biasing-c4cda124067458ce.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-biasing)


