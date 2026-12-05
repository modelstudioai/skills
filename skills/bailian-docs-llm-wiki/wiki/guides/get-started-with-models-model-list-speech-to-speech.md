# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）模型分为两类：面向实时双工对话的 Qwen-Audio 系列，以及面向多语言音视频同传的 LiveTranslate 系列。所有模型的推理服务供应商均为阿里云百炼，部署地域覆盖华北2（北京）与新加坡（国际）。本页汇总各模型的能力差异、上下文限制、计费方式与限流规则，便于选型和接入。完整清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

## 模型总览

| 模型 ID | 类型 | 输入模态 | 输出模态 | 定位 |
| --- | --- | --- | --- | --- |
| `qwen-audio-3.1-live` | 实时对话 | 文本、音频 | 文本、音频 | 前后台协同（Client / Responses 模式），按会话时长计费 |
| `qwen-audio-3.1-realtime-plus` | 实时对话 | 文本、音频 | 文本、音频 | 标准版，重回复质量 |
| `qwen-audio-3.1-realtime-flash` | 实时对话 | 文本、音频 | 文本、音频 | 极速版，重响应速度 |
| `qwen-audio-3.0-realtime-plus` | 实时对话 | 文本、音频 | 文本、音频 | 上一代标准版，支持思考模式 |
| `qwen-audio-3.0-realtime-flash` | 实时对话 | 文本、音频 | 文本、音频 | 上一代极速版，支持思考模式 |
| `qwen3.8-livetranslate-flash-realtime` | 实时同传 | 音频、图像 | 文本、音频 | 60 种源语言识别 / 29 种语言输出，支持区分发言人 |
| `qwen3.5-livetranslate-flash-realtime` | 实时同传 | 音频、图像 | 文本、音频 | 60 种源语言识别 / 29 种语言输出，支持指定源语种 |
| `qwen3-livetranslate-flash` | 离线/实时翻译 | 音频、图像 | 文本、音频 | 19 种语言识别 / 10 种语言 + 8 种中文方言输出，HTTP API |

## 能力对比

### 实时对话模型

| 能力项 | 3.1-live | 3.1-realtime-plus | 3.1-realtime-flash | 3.0-realtime-plus / flash |
| --- | --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 | 支持 |
| 联网搜索（`enable_search`） | — | 支持 | 支持 | 支持 |
| 声音复刻 | — | 支持 | 支持 | — |
| 语音打断 | — | 支持 | **不支持** | 支持 |
| 说话人增强 | — | 支持 | 支持（仅 `smart_turn` / `smart_turn_v2`） | 支持 |
| 思考模式（`enable_thinking`） | — | — | **不支持** | 支持 |

- 默认音色：3.1 realtime 系列为 `longanqian_v3.1`。
- 交互模式（3.1-realtime-flash）：`server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk。
- 接入协议：WebSocket、WebRTC、AOQ。
- 联网搜索可与 Function Calling 同时启用。

> **注意**：[qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 明确标注不支持语音打断，而 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 与 3.0 系列均标注支持。若业务依赖用户随时插话打断，不要直接选用 3.1-flash，应改用 `smart_turn_v2` 轮次检测或选择 plus 版本。

### qwen-audio-3.1-live 的两种工作模式

[qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) 与其他 realtime 模型的核心区别在于前后台分离：应用或后台模型执行任务期间，语音模型仍可持续与用户交谈并播报进度与结果。

- **Client 模式**：由应用侧处理任务，模型只负责对话与工具调用编排。
- **Responses 模式**：由百炼调用指定的后台模型，后台模型的 Token 用量单独计费。
- 两种模式均可通过函数调用接入业务工具。

### 实时同传模型

| 能力项 | qwen3.8-livetranslate-flash-realtime | qwen3.5-livetranslate-flash-realtime |
| --- | --- | --- |
| 源语种指定 | **不支持** | 支持 |
| 目标语种指定 | 支持 | 支持 |
| 翻译热词 | 支持 | 支持 |
| 翻译区分发言人 | **支持** | 不支持 |

> **注意**：3.8 与 3.5 在源语种指定和发言人区分上能力互斥，且参数与事件定义存在差异（3.8 使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 返回）。从 3.5 迁移到 3.8 时需同步修改客户端事件处理逻辑，参见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。

## 上下文与输入限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 262,144 | 245,760 | 16,384 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 65,535 | 57,344（思考模式 16,384） | 8,192（思维链上限 1,024） |
| `qwen-audio-3.1-live` | 前台系统指令 + 函数配置合计 ≤ 65,536 | — | — |
| LiveTranslate 全系列 | 53,248 | 49,152 | 4,096 |

音频历史上下文（3.1-realtime-flash）：最多 50 轮，累计音频时长不超过 300 秒。长会话需主动裁剪历史，否则超限部分会被丢弃。

## 计费

### 按 Token 计费（realtime 与 livetranslate 系列）

华北2（北京），单位：元/百万 Token。

| 模型 | 文本输入 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.1-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen-audio-3.0-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.0-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen3.8-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3.5-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3-livetranslate-flash` | — | 10 | 4 | 10 | 40 |

计费规则：仅输出文本时按文本输出单价计费；同时输出文本和音频时，**只对音频收取输出费用，伴随文本不另计费**。新加坡地域单价高于北京（例如 3.1-realtime-plus 音频输出为 175.002 元/百万 Token），跨境部署前请核算成本。以上均为原价，不含限时优惠，实际活动价以百炼控制台为准。

### 按时长计费（qwen-audio-3.1-live）

| 地域 | 单价（元/秒） |
| --- | --- |
| 华北2（北京） | 0.003330 |
| 新加坡 | 0.005177 |

- 连接建立后单次会话**最少按 3 秒计费**，超过部分按实际时长计。
- 发送文字消息、静音、空闲时间**均计入**会话时长——客户端应在空闲时主动断开连接以控制成本。
- Responses 模式下后台模型的 Token 用量另行计费。

## 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | — | — | WebSocket 最多同时 5 条连接 |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 60 | 100,000 | 无单独限制 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 60 | 100,000 | — |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | 10 | 100,000 | — |
| `qwen3-livetranslate-flash` | 100 | 100,000 | — |

realtime 系列的 WebSocket RPM 按**连接请求次数**统计，与单条连接内的模型响应次数无关。因此频繁重连会快速耗尽 RPM 配额，应复用长连接并做好断线退避重试。

## 使用方式

- **实时对话（Qwen-Audio realtime 系列）**：通过 Realtime API 接入，支持 WebSocket / WebRTC / AOQ，参考实时语音对话指南与语音对话 API 参考。
- **qwen-audio-3.1-live**：使用独立的 Live API 目录，接入流程与 realtime 系列不同，需按其专属接入指南实现 Client 或 Responses 模式。
- **实时同传（3.8 / 3.5）**：通过 Realtime API 的 AOQ、WebRTC 或 WebSocket 调用，模型 ID 直接填入对应名称，参考实时音视频翻译 API 参考及客户端/服务端事件文档。
- **qwen3-livetranslate-flash**：走 HTTP API，非 Realtime 协议，适合离线或非流式翻译场景，详见 [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md)。

## 快照版本

生产环境建议锁定快照版本以避免主线更新导致行为漂移：

- `qwen3.5-livetranslate-flash-realtime-2026-05-19`：能力、上下文、价格、限流与主线一致。
- `qwen3-livetranslate-flash-2025-12-01`：能力、上下文、价格、限流与主线一致。

## 选型建议与注意事项

1. **需要边执行任务边对话**（如语音助手调用后端耗时接口）→ `qwen-audio-3.1-live`，注意其 5 条并发连接硬限制与按时长计费模型。
2. **通用实时语音对话** → 质量优先选 `qwen-audio-3.1-realtime-plus`，成本/延迟优先选 `-flash`；两者上下文均为 262K，远大于 3.0 系列的 65K。
3. **需要思考模式** → 只能选 3.0 系列，3.1-realtime-flash 明确不支持 `enable_thinking`。
4. **多语言同传** → 需要区分发言人选 3.8，需要显式指定源语种选 3.5；两者 RPM 仅 10，高并发场景需提前申请提额。
5. 所有价格与限流数值可能随平台调整，上线前请以百炼控制台模型市场的实时数据为准。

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


