# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）类目包含两类模型：面向实时双工对话的 Qwen-Audio 系列，以及面向多语言音视频同传的 LiveTranslate 系列。所有模型的推理服务供应商均为阿里云百炼，部署区域覆盖华北2（北京）与新加坡，但计费方式、接入协议和上下文限制差异较大。本页汇总各模型的能力矩阵、关键参数与调用入口，便于选型和快速接入。完整清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

## 模型总览

| 模型 ID | 定位 | 输入模态 | 输出模态 | 主要接入协议 |
| --- | --- | --- | --- | --- |
| `qwen-audio-3.1-live` | 前台语音 + 后台任务编排 | 文本、音频 | 文本、音频 | WebSocket |
| `qwen-audio-3.1-realtime-plus` | 高质量实时对话 | 文本、音频 | 文本、音频 | Realtime API |
| `qwen-audio-3.1-realtime-flash` | 低时延实时对话 | 文本、音频 | 文本、音频 | WebSocket / WebRTC / AOQ |
| `qwen-audio-3.0-realtime-plus` | 上一代标准版对话 | 文本、音频 | 文本、音频 | Realtime API |
| `qwen-audio-3.0-realtime-flash` | 上一代极速版对话 | 文本、音频 | 文本、音频 | Realtime API |
| `qwen3.8-livetranslate-flash-realtime` | 实时同传（最新） | 音频、图像 | 文本、音频 | AOQ / WebRTC / WebSocket |
| `qwen3.5-livetranslate-flash-realtime` | 实时同传 | 音频、图像 | 文本、音频 | Realtime API |
| `qwen3-livetranslate-flash` | 离线/实时翻译 | 音频、图像 | 文本、音频 | HTTP API |

快照版本：`qwen3.5-livetranslate-flash-realtime-2026-05-19`、`qwen3-livetranslate-flash-2025-12-01`，能力与价格与主版本一致，用于锁定行为。

## 实时语音对话模型

### qwen-audio-3.1-live

与其他 realtime 模型不同，该模型把「对话」与「任务执行」拆开：应用或后台模型处理任务期间，语音模型仍可持续与用户交谈并播报进度。

- **Client 模式**：由应用侧处理任务。
- **Responses 模式**：由百炼调用指定的后台模型，后台模型按其实际 Token 用量另行计费。
- 两种模式均可通过函数调用接入业务工具。
- 输入限制：前台模型的系统指令与函数配置文本合计最多 **65,536 Token**。
- 限流：WebSocket 最多同时保持 **5 条连接**。
- 计费：按会话时长（秒）计费，单次会话最低 3 秒；发送文字消息、静音、空闲时间均计入时长。北京 0.003330 元/秒，新加坡 0.005177 元/秒。

详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

### qwen-audio-3.1-realtime-plus / flash

两者均支持文本与音频双向输入输出、Function Calling、联网搜索、声音复刻，默认音色为 `longanqian_v3.1`。联网搜索通过 `enable_search` 开启，可与 Function Calling 同时启用。

能力差异：

| 能力项 | 3.1-realtime-plus | 3.1-realtime-flash |
| --- | --- | --- |
| 语音打断 | 支持 | 不支持 |
| 说话人增强 | 支持 | 支持（仅 `smart_turn` / `smart_turn_v2`） |
| 思考模式 | 文档未说明 | 不支持 `enable_thinking` |
| 交互模式 | 文档未列出 | `server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk |

上下文限制（两者相同）：上下文长度 262,144 Token，最大输入 245,760，最大输出 16,384。flash 额外限制音频历史上下文：最多 **50 轮**、累计音频时长 **300 秒**。

> **注意**：[qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 标注「语音打断：不支持」，而 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 及 3.0 系列均标注支持。若业务依赖打断能力，请以对应模型页与接入指南为准，不要跨版本套用。

### qwen-audio-3.0-realtime-plus / flash

上一代模型，plus 侧重回复质量，flash 侧重响应速度。两者能力表一致：Function Calling、联网搜索、语音打断、说话人增强均支持。

上下文限制（两者相同）：

| 参数 | Token |
| --- | --- |
| 上下文长度 | 65,535 |
| 最大输入长度 | 57,344 |
| 最大输出长度 | 8,192 |
| 最大输入长度（思考模式） | 16,384 |
| 最大输出长度（思考模式） | 8,192 |
| 最大思维链长度 | 1,024 |

> **注意**：3.0 系列上下文长度为 65,535 Token，仅为 3.1 系列（262,144）的四分之一，且思考模式下最大输入进一步收缩到 16,384。长会话或多轮音频场景迁移到 3.1 时需重新评估截断策略。参见 [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md)。

## 实时翻译模型

| 项目 | qwen3.8-…-realtime | qwen3.5-…-realtime | qwen3-livetranslate-flash |
| --- | --- | --- | --- |
| 可识别源语言 | 60 种 | 60 种 | 19 种 |
| 语音输出语言 | 29 种 | 29 种 | 10 种 + 8 种中文方言 |
| 源语种指定 | 不支持 | 支持 | — |
| 目标语种指定 | 支持 | 支持 | — |
| 翻译热词 | 支持 | 支持 | — |
| 翻译区分发言人 | 支持 | 不支持 | — |
| 上下文 / 输入 / 输出 | 53,248 / 49,152 / 4,096 | 同左 | 同左 |
| RPM | 10 | 10 | 100 |

`qwen3.8-livetranslate-flash-realtime` 使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 事件返回。

> **注意**：3.8 与 3.5 的参数和事件存在差异（例如 3.8 不支持源语种指定、改为支持区分发言人），不能直接复用 3.5 的客户端代码。升级前请对照 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) 中的客户端/服务端事件说明。

## 关键参数速查

- `enable_search`：开启联网搜索，可与 Function Calling 并存（Qwen-Audio realtime 系列）。
- `enable_thinking`：思考模式开关；`qwen-audio-3.1-realtime-flash` 明确不支持。
- 交互模式：`server_vad` / `smart_turn` / `smart_turn_v2`（推荐）/ push-to-talk。
- `voice`：音色，3.1 realtime 系列默认 `longanqian_v3.1`，支持声音复刻。
- `session.output_modalities`：LiveTranslate 3.8 的输出模态配置。

## 价格与限流

### 按 Token 计费（元/百万 Token，华北2 北京）

| 模型 | 文本输入 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus | 5 | 40 | — | 40 | 150 |
| qwen-audio-3.1-realtime-flash | 1.5 | 6 | — | 4.5 | 12 |
| qwen-audio-3.0-realtime-plus | 5 | 40 | — | 40 | 150 |
| qwen-audio-3.0-realtime-flash | 1.5 | 6 | — | 4.5 | 12 |
| qwen3.8-livetranslate-flash-realtime | — | 40 | 3.3 | 100 | 160 |
| qwen3.5-livetranslate-flash-realtime | — | 40 | 3.3 | 100 | 160 |
| qwen3-livetranslate-flash | — | 10 | 4 | 10 | 40 |

计费规则：仅输出文本时按文本输出单价计费；同时输出文本和音频时，**只对音频收取输出费用**，伴随文本不另收费。新加坡区域单价普遍高于北京（约 1.1–1.4 倍），以各模型页为准。

### 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| qwen-audio-3.1-live | — | — | WebSocket 最多 5 条 |
| qwen-audio-3.1 / 3.0 realtime 系列 | 60 | 100,000 | 无单独限制 |
| livetranslate realtime（3.8 / 3.5） | 10 | 100,000 | — |
| qwen3-livetranslate-flash | 100 | 100,000 | — |

Realtime 模型的 **RPM 按 WebSocket 连接请求次数统计**，与模型响应次数无关；因此长连接内的多轮对话不会消耗 RPM，但频繁重连会触发限流。

## 使用方式

1. **确认区域与模型 ID**：北京与新加坡的价格、部分能力表不同，先确定部署区域。
2. **选择协议**：对话类走 Realtime API（WebSocket / WebRTC / AOQ）；`qwen3-livetranslate-flash` 走 HTTP API。
3. **建立会话**：配置系统指令、音色、交互模式、输出模态与工具列表。
4. **流式收发**：推送音频分片，订阅文本/音频增量事件；翻译场景关注 `response.text.delta` 与 `response.audio_transcript.delta`。
5. **接入业务工具**：通过 Function Calling 注册函数；`qwen-audio-3.1-live` 可选 Client 或 Responses 模式委派后台任务。

各模型的接入指南与 API 参考入口分别列在对应模型页的「调用方式」章节，例如 [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) 指向实时语音对话指南与语音对话 API 参考。

## 限制与注意事项

- **上下文预算**：音频 Token 消耗远高于文本，3.1-flash 的 50 轮 / 300 秒音频历史上限往往先于 Token 上限触发，需主动裁剪历史。
- **系统指令长度**：`qwen-audio-3.1-live` 的系统指令 + 函数配置合计不得超过 65,536 Token，工具较多时注意精简 schema。
- **计费口径不统一**：`qwen-audio-3.1-live` 按秒计费且空闲计时，其余按 Token 计费；混合架构需分别核算，Responses 模式的后台模型费用独立结算。
- **翻译并发低**：livetranslate realtime 系列 RPM 仅 10，高并发同传场景应做连接复用或改用 `qwen3-livetranslate-flash`（RPM 100）。
- **价格时效性**：文档列出的是原价，不含限时优惠，实际以百炼控制台模型市场为准。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


