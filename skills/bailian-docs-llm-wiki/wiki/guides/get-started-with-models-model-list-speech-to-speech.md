# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）类目下提供两类模型：面向实时双工对话的 Qwen-Audio 系列，以及面向多语言音视频同传的 LiveTranslate 系列。所有模型的推理服务供应商均为阿里云百炼，部署地域覆盖华北2（北京）与新加坡（国际）。本页汇总各模型的能力差异、上下文限制、计费口径与限流规则，便于选型和接入。完整清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

## 支持的模型

### 实时语音对话（Qwen-Audio）

| 模型 ID | 定位 | 输入 / 输出模态 |
| --- | --- | --- |
| `qwen-audio-3.1-live` | 前台语音 + 后台任务编排（Client / Responses 双模式） | 音频、文本 |
| `qwen-audio-3.1-realtime-plus` | 3.1 标准版，重回复质量 | 文本、音频 / 文本、音频 |
| `qwen-audio-3.1-realtime-flash` | 3.1 极速版，重响应速度 | 文本、音频 / 文本、音频 |
| `qwen-audio-3.0-realtime-plus` | 3.0 标准版 | Audio、Text / Audio、Text |
| `qwen-audio-3.0-realtime-flash` | 3.0 极速版 | Audio、Text / Audio、Text |

`qwen-audio-3.1-live` 与其他 realtime 模型的关键区别在于任务编排：应用或后台模型处理任务期间，语音模型仍可与用户交谈并播报进度与结果。Client 模式由应用自行处理任务，Responses 模式由百炼调用指定的后台模型；两种模式均可通过函数调用接入业务工具。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

### 实时音视频翻译（LiveTranslate）

| 模型 ID | 源语言识别 | 语音输出 | 调用协议 |
| --- | --- | --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 60 种 | 29 种 | Realtime API（AOQ / WebRTC / WebSocket） |
| `qwen3.5-livetranslate-flash-realtime` | 60 种 | 29 种 | Realtime API |
| `qwen3-livetranslate-flash` | 19 种 | 10 种语言 + 8 种中文方言 | HTTP API |

三者输入模态均为 Audio + Image，输出为 Audio + Text。`qwen3-livetranslate-flash` 同时支持离线与实时两种翻译能力，且是唯一走 HTTP API 的型号，其余两个为纯实时流式接口。

快照版本：`qwen3.5-livetranslate-flash-realtime-2026-05-19`、`qwen3-livetranslate-flash-2025-12-01`，能力、价格与限流与主版本一致。

## 关键参数与能力差异

### 上下文限制（Token）

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 262,144 | 245,760 | 16,384 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 65,535 | 57,344（思考模式 16,384） | 8,192（思维链上限 1,024） |
| LiveTranslate 全系列 | 53,248 | 49,152 | 4,096 |
| `qwen-audio-3.1-live` | — | 系统指令 + 函数配置合计 ≤ 65,536 | — |

`qwen-audio-3.1-realtime-flash` 另有音频历史上下文约束：**最多 50 轮、累计音频时长 300 秒**，长会话需主动裁剪历史。

### 能力矩阵

| 能力项 | 3.1-realtime-plus | 3.1-realtime-flash | 3.0-realtime-plus / flash |
| --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 |
| 联网搜索（`enable_search`） | 支持 | 支持 | 支持 |
| 语音打断 | 支持 | **不支持** | 支持 |
| 说话人增强 | 支持 | 支持（仅 `smart_turn` / `smart_turn_v2`） | 支持 |
| 声音复刻 | 支持 | 支持 | 未列出 |
| 思考模式 | 未列出 | 不支持 `enable_thinking` | 支持（有独立长度上限） |

> **注意**：[qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 明确标注「语音打断：不支持」，而同代的 plus 版及上一代 3.0 系列均标注支持。若业务依赖 barge-in 打断，请勿默认沿用 3.0 的行为假设，应以对应模型页为准。

翻译模型的能力差异同样明显：

| 能力项 | qwen3.8-livetranslate-flash-realtime | qwen3.5-livetranslate-flash-realtime |
| --- | --- | --- |
| 源语种指定 | **不支持** | 支持 |
| 目标语种指定 | 支持 | 支持 |
| 翻译热词 | 支持 | 支持 |
| 翻译区分发言人 | 支持 | **不支持** |

> **注意**：3.8 与 3.5 在「源语种指定」和「区分发言人」上恰好互补，并非简单的版本升级替换关系。此外 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) 指出其参数与事件与 3.5 存在差异（如使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` / `response.audio_transcript.delta` 返回），迁移时需同步改造客户端事件处理逻辑。

### 交互与音色

- 默认音色：3.1 realtime 系列为 `longanqian_v3.1`。
- 交互模式（3.1-realtime-flash）：`server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk。
- 接入协议：WebSocket、WebRTC、AOQ。

## 使用方式

1. **实时对话类**（`qwen-audio-3.x-realtime-*`）：统一走 Realtime API，参考「实时语音对话指南」与「语音对话 API 参考 / 客户端事件」文档。
2. **`qwen-audio-3.1-live`**：独立的接入指南与 API 目录，不与 realtime 系列共用接口。
3. **实时翻译类**（`qwen3.8` / `qwen3.5`）：Realtime API，按 AOQ / WebRTC / WebSocket 选型，参考「实时音视频翻译 API 参考」。
4. **`qwen3-livetranslate-flash`**：HTTP API，参考 [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) 中的接入指南与 HTTP API 参考链接。

## 计费口径

三种计费方式并存，选型时务必区分：

- **按会话时长计费**：仅 `qwen-audio-3.1-live`。北京 0.003330 元/秒，新加坡 0.005177 元/秒。连接建立后单次会话**最少按 3 秒计费**，超过部分按实际时长计；发送文字消息、静音、空闲时间**同样计入**。Responses 模式下百炼调用后台模型的 Token 用量另行计费。
- **按 Token 计费（realtime 系列）**：仅输出文本时按文本输出单价计费；同时输出文本和音频时，**只对音频收取输出费用，伴随文本不另收费**。
- **按 Token 计费（翻译系列）**：音频输入、图片输入、文本输出、音频输出四项分别计价。

华北2（北京）原价，单位：元/百万 Token（`qwen-audio-3.1-live` 除外）：

| 模型 | 文本/图片输入 | 音频输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` | 5 | 40 | 40 | 150 |
| `qwen-audio-3.1-realtime-flash` | 1.5 | 6 | 4.5 | 12 |
| `qwen-audio-3.0-realtime-plus` | 5 | 40 | 40 | 150 |
| `qwen-audio-3.0-realtime-flash` | 1.5 | 6 | 4.5 | 12 |
| `qwen3.8-livetranslate-flash-realtime` | 3.3（图片） | 40 | 100 | 160 |
| `qwen3.5-livetranslate-flash-realtime` | 3.3（图片） | 40 | 100 | 160 |
| `qwen3-livetranslate-flash` | 4（图片） | 10 | 10 | 40 |

新加坡地域单价普遍高于北京，且同代不同版本涨幅不一致（例如 3.1-realtime-plus 音频输出 175.002 元，而 3.0-realtime-plus 为 179.861 元）。以上均为原价，不含限时优惠，实际以百炼控制台为准。

## 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | — | — | WebSocket 最多同时 5 条 |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 60 | 100,000 | 无单独限制 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 60 | 100,000 | 未列出 |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | 10 | 100,000 | 未列出 |
| `qwen3-livetranslate-flash` | 100 | 100,000 | 未列出 |

realtime 系列的 **RPM 按 WebSocket 连接请求次数统计，与模型响应次数无关**——一次长连接内的多轮对话不会重复消耗 RPM，但频繁重连会快速触顶。翻译类实时模型 RPM 仅 10，高并发场景需提前申请提额或做连接复用。

## 注意事项

- 长会话成本控制在 `qwen-audio-3.1-live` 上尤其重要：静音和空闲也计费，客户端应在无交互时主动断开连接。
- 3.1 realtime 系列上下文虽达 262K Token，但音频历史受 50 轮 / 300 秒硬约束，不能仅按 Token 数估算可保留的历史。
- 3.0 系列开启思考模式后最大输入骤降至 16,384 Token，长上下文场景需评估是否关闭该模式。
- 跨地域部署时价格与部分能力表存在差异（如 `qwen3.5-livetranslate-flash-realtime` 新加坡能力表未列出输入/输出模态行），上线前请核对目标地域的模型页。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


