# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）类目包含两大系列模型：**Qwen-Audio 实时对话系列**和 **Qwen-LiveTranslate 实时翻译系列**。前者面向双工语音交互场景，支持 Function Calling、联网搜索等能力；后者面向多语言音视频同传场景，支持音频与图像输入。本文汇总各模型的核心参数、计费方式、限流规则及接入方式，帮助开发者快速选型和集成。

---

## 支持的模型一览

根据 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) 目录页，当前可用模型如下：

| 模型 ID | 类型 | 定位 |
| --- | --- | --- |
| `qwen-audio-3.1-live` | 实时对话 | 支持 Client / Responses 双模式，可调度后台模型 |
| `qwen-audio-3.1-realtime-plus` | 实时对话 | 标准版，注重高质量回复 |
| `qwen-audio-3.1-realtime-flash` | 实时对话 | 极速版，注重低延迟响应 |
| `qwen-audio-3.0-realtime-plus` | 实时对话 | 上一代标准版 |
| `qwen-audio-3.0-realtime-flash` | 实时对话 | 上一代极速版 |
| `qwen3.8-livetranslate-flash-realtime` | 实时翻译 | 最新一代，60 种源语言 → 29 种目标语言 |
| `qwen3.5-livetranslate-flash-realtime` | 实时翻译 | 上一代实时翻译，60 种源语言 → 29 种目标语言 |
| `qwen3-livetranslate-flash` | 离线/实时翻译 | 基础版，19 种源语言 → 10 种语言 + 8 种中文方言 |

所有模型的推理服务供应商均为阿里云百炼，部署区域覆盖华北2（北京）和新加坡。

---

## Qwen-Audio 实时对话系列

### qwen-audio-3.1-live

该模型采用独特的架构设计：前台语音模型持续与用户交谈，同时可在后台调度其他模型处理任务并播报进度。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

**两种工作模式：**
- **Client 模式**：由应用端处理后台任务
- **Responses 模式**：由百炼平台调用指定的后台模型

两种模式均支持[函数调用（Function Calling）](../concepts/function-calling.md)接入业务工具。

**关键限制：**
- 系统指令 + 函数配置文本合计上限：65,536 Token
- WebSocket 最多同时保持 **5 条连接**

**计费方式：** 按会话时长（秒）计费，非按 Token。连接建立后单次会话最低按 3 秒计费，静音和空闲时间也计入时长。后台模型按实际 Token 用量另行计费。

| 区域 | 单价（元/秒） |
| --- | --- |
| 华北2（北京） | 0.003330 |
| 新加坡 | 0.005177 |

### qwen-audio-3.1-realtime-plus / flash

这两个模型共享相同的能力框架，区别在于质量与速度的取舍。详细参数见 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 和 [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md)。

**共同能力：**
- 输入/输出模态：文本 + 音频
- Function Calling：支持
- 联网搜索：通过 `enable_search` 开启，可与 Function Calling 同时启用
- 声音复刻：支持
- 默认音色：`longanqian_v3.1`
- 接入协议：WebSocket、WebRTC、AOQ

**上下文限制（两者相同）：**

| 参数 | 上限 |
| --- | --- |
| 上下文长度 | 262,144 Token |
| 最大输入长度 | 245,760 Token |
| 最大输出长度 | 16,384 Token |

flash 版本额外标注了音频历史上下文限制：最大 50 轮次，累计音频时长 300 秒。

**差异对比：**

| 能力项 | realtime-plus | realtime-flash |
| --- | --- | --- |
| 语音打断 | ✅ 支持 | ❌ 不支持 |
| 说话人增强 | ✅ 支持 | ✅ 支持（仅 `smart_turn` / `smart_turn_v2` 模式） |
| 思考模式 | 未明确说明 | 不支持 `enable_thinking` |
| 交互模式 | 未单独列出 | `server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk |

> **注意**：realtime-flash 明确标注不支持语音打断，而 realtime-plus 支持。如果业务场景需要用户随时打断模型回复，应选择 plus 版本或 3.0 系列。

**价格（华北2-北京，元/百万 Token）：**

| 模型 | 文本输入 | 音频输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| realtime-plus | 5 | 40 | 40 | 150 |
| realtime-flash | 1.5 | 6 | 4.5 | 12 |

**计费规则：** 仅输出文本时按文本输出单价计费；输出文本+音频时，仅对音频收取输出费用，伴随文本不另收费。

**限流（两者相同）：** RPM 60，TPM 100,000。WebSocket 的 RPM 按连接请求次数统计，无单独并发连接数限制。

### qwen-audio-3.0-realtime-plus / flash

上一代模型，能力和定价结构与 3.1 系列类似，但上下文窗口显著更小。详见 [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md)。

**上下文限制（两者相同）：**

| 参数 | 值 |
| --- | --- |
| 上下文长度 | 65,535 Token |
| 最大输入长度 | 57,344 Token |
| 最大输出长度 | 8,192 Token |
| 最大输入长度（思考模式） | 16,384 Token |
| 最大思维链长度 | 1,024 Token |

**能力：** 两个版本均支持 Function Calling、联网搜索、语音打断、说话人增强。

**价格（华北2-北京，元/百万 Token）：**

| 模型 | 文本输入 | 音频输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| 3.0-realtime-plus | 5 | 40 | 40 | 150 |
| 3.0-realtime-flash | 1.5 | 6 | 4.5 | 12 |

**限流：** RPM 60，TPM 100,000。

> **注意**：3.0 系列与 3.1 系列在华北2（北京）区域的 Token 单价完全一致，但 3.1 系列上下文窗口从 65K 扩展到 262K，且新增了声音复刻能力。如无特殊兼容性需求，建议优先使用 3.1 系列。

---

## Qwen-LiveTranslate 实时翻译系列

### qwen3.8-livetranslate-flash-realtime

最新一代实时同传模型，支持 60 种源语言识别和 29 种语言的语音输出。详见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。

**核心能力：**
- 输入模态：Audio + Image
- 输出模态：Audio + Text
- 翻译热词：支持
- 目标语种指定：支持
- 翻译区分发言人：支持
- 源语种指定：**不支持**（自动识别）

**上下文限制：** 上下文长度 53,248 Token，最大输入 49,152 Token，最大输出 4,096 Token。

**接入协议：** AOQ、WebRTC、WebSocket。使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 事件返回。

> **注意**：qwen3.8 与 qwen3.5 的参数和事件存在差异，不可直接混用。迁移时需参考各自的客户端事件和服务端事件文档。

### qwen3.5-livetranslate-flash-realtime

上一代实时翻译模型，同样支持 60 种源语言和 29 种目标语言。提供快照版本 `qwen3.5-livetranslate-flash-realtime-2026-05-19`。

**与 qwen3.8 的关键差异：**

| 能力项 | qwen3.8 | qwen3.5 |
| --- | --- | --- |
| 源语种指定 | ❌ 不支持 | ✅ 支持 |
| 翻译区分发言人 | ✅ 支持 | ❌ 不支持 |

### qwen3-livetranslate-flash

基础版翻译模型，支持离线和实时两种模式，语言覆盖范围较小（19 种源语言，10 种目标语言 + 8 种中文方言）。通过 HTTP API 调用，而非 Realtime API。提供快照版本 `qwen3-livetranslate-flash-2025-12-01`。

### 翻译系列价格对比（华北2-北京，元/百万 Token）

| 模型 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| qwen3.8-livetranslate-flash-realtime | 40 | 3.3 | 100 | 160 |
| qwen3.5-livetranslate-flash-realtime | 40 | 3.3 | 100 | 160 |
| qwen3-livetranslate-flash | 10 | 4 | 10 | 40 |

### 翻译系列限流

| 模型 | RPM | TPM |
| --- | --- | --- |
| qwen3.8-livetranslate-flash-realtime | 10 | 100,000 |
| qwen3.5-livetranslate-flash-realtime | 10 | 100,000 |
| qwen3-livetranslate-flash | 100 | 100,000 |

---

## 接入方式汇总

| 模型系列 | 协议 | 入口文档 |
| --- | --- | --- |
| qwen-audio-3.1-live | WebSocket | Realtime API（独立目录） |
| qwen-audio-3.1/3.0-realtime-* | WebSocket / WebRTC / AOQ | 实时语音对话指南 + Audio Realtime API |
| qwen3.8/3.5-livetranslate-*-realtime | WebSocket / WebRTC / AOQ | LiveTranslate Realtime API |
| qwen3-livetranslate-flash | HTTP | Audio API（非 Realtime） |

---

## 选型建议与注意事项

1. **对话 vs 翻译**：如果需要双工语音交互（聊天、客服、语音助手），选 Qwen-Audio 系列；如果需要多语言同声传译，选 LiveTranslate 系列。
2. **plus vs flash**：plus 注重回复质量，flash 注重响应速度。flash 价格约为 plus 的 1/3～1/4。
3. **3.1-live 的独特价值**：适合需要在对话过程中调度后台任务（如查询数据库、调用外部 API）并实时播报结果的场景，但计费方式完全不同（按秒而非按 Token）。
4. **并发连接**：`qwen-audio-3.1-live` 硬限 5 条 WebSocket 连接；其余 realtime 模型无单独并发连接数限制，但受 RPM 约束。
5. **区域价差**：新加坡区域价格普遍高于北京区域约 15%～20%，部署时需注意成本差异。

## 来源文档

- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)


