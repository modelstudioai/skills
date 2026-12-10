# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）模型分为三类：实时双工语音对话（`qwen-audio-*-realtime-*`）、带后台任务编排的双工对话（`qwen-audio-3.1-live`）以及多语言实时音视频同传（`qwen*-livetranslate-*`）。这些模型均以音频为主要输入输出模态，通过 Realtime API（WebSocket / WebRTC / AOQ）或 HTTP 接入，可用于语音助手、语音客服和实时翻译等场景。本页汇总各模型的能力差异、上下文与限流约束、计费口径及选型建议，完整清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

## 模型总览

| 模型 ID | 定位 | 输入 → 输出 | 接入协议 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | 双工对话 + 后台任务编排（Client / Responses 模式） | 音频/文本 → 音频/文本 | WebSocket |
| `qwen-audio-3.1-realtime-plus` | 双工对话标准版，重回复质量 | Audio、Text → Audio、Text | Realtime API |
| `qwen-audio-3.1-realtime-flash` | 双工对话极速版，重响应速度 | Audio、Text → Audio、Text | WebSocket、WebRTC、AOQ |
| `qwen-audio-3.0-realtime-plus` | 上一代标准版 | Audio、Text → Audio、Text | Realtime API |
| `qwen-audio-3.0-realtime-flash` | 上一代极速版 | Audio、Text → Audio、Text | Realtime API |
| `qwen3.8-livetranslate-flash-realtime` | 实时同传，60 种源语言 / 29 种语音输出 | Audio、Image → Audio、Text | AOQ、WebRTC、WebSocket |
| `qwen3.5-livetranslate-flash-realtime` | 实时同传，60 种源语言 / 29 种语音输出 | Audio、Image → Audio、Text | Realtime API |
| `qwen3-livetranslate-flash` | 同传（离线 + 实时），19 种源语言 / 10 种语言 + 8 种中文方言 | Audio、Image → Audio、Text | HTTP API |

所有模型的推理服务供应商均为阿里云百炼。除 `qwen3-livetranslate-flash` 外，其余模型均在华北2（北京）与新加坡两个地域提供；新加坡单价普遍高于北京。

## 能力对比

### 实时双工对话系列

| 能力项 | 3.1-live | 3.1-realtime-plus | 3.1-realtime-flash | 3.0-realtime-plus / flash |
| --- | --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 | 支持 |
| 联网搜索（`enable_search`） | — | 支持 | 支持 | 支持 |
| 声音复刻 | — | 支持 | 支持 | — |
| 语音打断 | — | 支持 | **不支持** | 支持 |
| 说话人增强 | — | 支持 | 支持（仅 `smart_turn` / `smart_turn_v2`） | 支持 |
| 思考模式 | — | — | 不支持 `enable_thinking` | 有思考模式上下文限制 |

> **注意**：[qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 明确标注"语音打断：不支持"，而同代的 plus 版本与 3.0 系列均标注支持。若业务依赖用户随时插话打断，不要直接按"3.1 优于 3.0"的直觉选型，需以对应模型页为准。

> **注意**：3.0 系列的上下文表中给出了思考模式下的输入/输出与思维链长度限制，但 3.1-realtime-flash 明确不支持 `enable_thinking`。跨版本迁移时，涉及思考模式的参数需要移除或重新验证。

### 实时同传系列

| 能力项 | qwen3.8-livetranslate-flash-realtime | qwen3.5-livetranslate-flash-realtime |
| --- | --- | --- |
| 源语种指定 | **不支持** | 支持 |
| 目标语种指定 | 支持 | 支持 |
| 翻译热词 | 支持 | 支持 |
| 翻译区分发言人 | **支持** | 不支持 |

两者能力互补而非简单替代关系：需要锁定源语种时用 3.5，需要区分多发言人时用 3.8。详见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。

## 关键参数与上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 262,144 | 245,760 | 16,384 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 65,535 | 57,344（思考模式 16,384） | 8,192（思维链上限 1,024） |
| `qwen3.8` / `qwen3.5` / `qwen3-livetranslate-*` | 53,248 | 49,152 | 4,096 |

其他关键约束：

- **`qwen-audio-3.1-live`**：前台模型的系统指令与函数配置文本合计最多 **65,536 Token**。
- **`qwen-audio-3.1-realtime-flash` 音频历史**：最多 **50 轮**，累计音频时长 **300 秒**。长会话需自行裁剪历史，否则超限。
- **交互模式**（3.1-realtime-flash）：`server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk。说话人增强仅在 `smart_turn` 系列模式下生效。
- **默认音色**：3.1 realtime 系列为 `longanqian_v3.1`。
- **输出模态配置**：`qwen3.8-livetranslate-flash-realtime` 使用 `session.output_modalities`；流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 事件返回。

> **注意**：`qwen3.8` 与 `qwen3.5` 的 LiveTranslate 参数与事件定义存在差异，不能直接复用同一套客户端代码，升级前请对照各自的客户端/服务端事件文档核对字段。

## 计费口径

三种计费方式互不相同，接入前先确认所选模型属于哪一类：

1. **按会话时长计费**（仅 `qwen-audio-3.1-live`）：连接建立后单次会话至少按 3 秒计费，超过部分按实际时长计。**发送文字消息、静音、空闲时间同样计入会话时长**。Responses 模式下百炼调用后台模型的 Token 用量另行计费。北京 0.003330 元/秒，新加坡 0.005177 元/秒。
2. **按 Token 计费**（realtime 与 livetranslate 系列）：分文本输入、音频输入、文本输出、音频输出四档。
3. **输出合并计费规则**：realtime 系列仅输出文本时按文本输出单价计费；同时输出文本和音频时，**只对音频收取输出费用，伴随文本不另收费**。

华北2（北京）原价，单位：元/百万 Token（`qwen-audio-3.1-live` 除外）：

| 模型 | 文本输入 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.1-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen-audio-3.0-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.0-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen3.8-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3.5-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3-livetranslate-flash` | — | 10 | 4 | 10 | 40 |

以上为原价，不含限时优惠，实际活动价请在百炼控制台模型广场查看。

> **注意**：同为 Plus 档位，`qwen-audio-3.0-realtime-plus` 与 `qwen-audio-3.1-realtime-plus` 在北京价格一致，但新加坡价格不同（3.0 音频输入 47.963、音频输出 179.861；3.1 分别为 46.667、175.002）。跨地域部署做成本估算时不要沿用同一张价目表。

## 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | — | — | WebSocket 最多同时保持 **5 条**连接 |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 60 | 100,000 | 无单独限制 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 60 | 100,000 | 未单列 |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | 10 | 100,000 | 未单列 |
| `qwen3-livetranslate-flash` | 100 | 100,000 | 未单列 |

realtime 系列的 **RPM 按 WebSocket 连接请求次数统计，与模型响应次数无关**。这意味着一次长连接内的多轮对话不会持续消耗 RPM，但频繁重连会快速触顶——客户端应实现连接复用与退避重连，而非每轮对话新建连接。

## 使用方式

- **双工对话（realtime 系列）**：统一走实时语音对话指南与 Voice Conversation API，参见 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 中的接入指南与 API 参考链接。
- **`qwen-audio-3.1-live`**：独立的接入指南与 API 目录。Client 模式由应用自行处理后台任务，Responses 模式由百炼调用指定后台模型；两种模式均可通过函数调用接入业务工具，适合"边聊边办事并播报进度"的场景。
- **LiveTranslate realtime 版本**：通过 Realtime API 的 AOQ / WebRTC / WebSocket 调用，模型 ID 直接填入 `qwen3.8-livetranslate-flash-realtime` 或 `qwen3.5-livetranslate-flash-realtime`。
- **`qwen3-livetranslate-flash`**：走 HTTP API，与其他模型的 Realtime 协议不通用，适合离线或非长连接场景。

### 快照版本

生产环境建议锁定快照版本以避免主干更新带来的行为漂移：

- `qwen3.5-livetranslate-flash-realtime-2026-05-19`：能力、上下文、价格、限流与主干版本一致。
- `qwen3-livetranslate-flash-2025-12-01`：同上。

## 选型与注意事项

- **要低延迟**选 flash，**要回复质量**选 plus；但 flash 在 3.1 代不支持语音打断，交互式产品需权衡。
- **要长上下文**选 3.1 realtime（262K，是 3.0 的 4 倍），同时注意 flash 的音频历史 50 轮 / 300 秒硬限制。
- **要后台任务编排**（查询订单、调用业务系统并语音播报结果）选 `qwen-audio-3.1-live`，但要接受按时长计费与 5 条并发连接上限，空闲也计费，务必及时关闭连接。
- **同传场景**先按语言能力筛选：60 语种输入用 3.5 / 3.8，只需 19 语种且要中文方言输出、或希望更低成本与更高 RPM（100）时用 `qwen3-livetranslate-flash`。
- 各地域能力表基本一致，但价格与部署范围不同；上线前确认目标地域已开通对应模型。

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


