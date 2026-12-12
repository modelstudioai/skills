# get started with models model list speech to speech

百炼平台的「语音转语音」类目收录两类模型：面向实时双工语音对话的 Qwen-Audio 系列（含 Live 与 Realtime 分支），以及面向多语言实时音视频同传的 Qwen-LiveTranslate 系列。前者用于语音助手、语音客服等交互场景，支持 Function Calling、联网搜索、语音打断等能力；后者用于会议同传、直播翻译等场景，支持音频/图像输入与文本/音频输出。本页汇总各模型的能力差异、上下文与关键参数、计费与限流、接入协议，便于选型与集成。

## 模型清单

完整列表见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。所有模型的推理服务供应商均为阿里云百炼。

| 模型 ID | 类型 | 定位 |
| --- | --- | --- |
| `qwen-audio-3.1-live` | 实时双工对话（前后台协同） | 应用/后台模型处理任务时仍可对话并播报进度 |
| `qwen-audio-3.1-realtime-plus` | 实时双工对话 | 3.1 标准版，质量优先 |
| `qwen-audio-3.1-realtime-flash` | 实时双工对话 | 3.1 极速版，时延与成本优先 |
| `qwen-audio-3.0-realtime-plus` | 实时双工对话 | 3.0 标准版，支持思考模式 |
| `qwen-audio-3.0-realtime-flash` | 实时双工对话 | 3.0 极速版，支持思考模式 |
| `qwen3.8-livetranslate-flash-realtime` | 实时音视频同传 | 听 60 语种 / 说 29 语种，支持区分发言人 |
| `qwen3.5-livetranslate-flash-realtime` | 实时音视频同传 | 听 60 语种 / 说 29 语种，支持指定源语种 |
| `qwen3-livetranslate-flash` | 音视频翻译（离线 + 实时） | 听 19 语种 / 说 10 语种 + 8 种中文方言，HTTP 调用 |

## 能力对比

### 语音对话（Qwen-Audio）

| 能力 | 3.1-live | 3.1-realtime-plus / flash | 3.0-realtime-plus / flash |
| --- | --- | --- | --- |
| 输入 / 输出模态 | 音频、文本 | Audio + Text / Audio + Text | Audio + Text / Audio + Text |
| Function Calling | 支持（Client / Responses 两种模式） | 支持 | 支持 |
| 联网搜索（`enable_search`） | — | 支持，可与 Function Calling 同时启用 | 支持 |
| 语音打断 | — | 支持 | 支持 |
| 说话人增强 | — | 支持（flash 需 `smart_turn` / `smart_turn_v2`） | 支持 |
| 声音复刻 | — | 支持 | — |
| 思考模式 | — | flash 不支持 `enable_thinking` | 支持（有独立上下文上限） |

`qwen-audio-3.1-live` 的两种运行模式：
- **Client 模式**：由应用侧执行任务，模型负责对话与播报。
- **Responses 模式**：由百炼调用指定的后台模型，后台模型 Token 用量另行计费。

两种模式均可通过函数调用接入业务工具。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

### 实时同传（LiveTranslate）

| 能力 | qwen3.8-…-realtime | qwen3.5-…-realtime | qwen3-livetranslate-flash |
| --- | --- | --- | --- |
| 输入模态 | Audio + Image | Audio + Image | Audio + Image |
| 输出模态 | Audio + Text | Audio + Text | Audio + Text |
| 翻译热词 | 支持 | 支持 | — |
| 目标语种指定 | 支持 | 支持 | — |
| 源语种指定 | **不支持** | 支持 | — |
| 翻译区分发言人 | 支持 | **不支持** | — |

> **注意**：`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5-livetranslate-flash-realtime` 在「源语种指定」和「区分发言人」上能力相反，且两者的参数与事件定义存在差异（3.8 使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 返回）。从 3.5 迁移到 3.8 时不能直接复用客户端事件处理逻辑，参见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md)。

> **注意**：[qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) 的新加坡能力表未列出「翻译区分发言人」，北京表明确为不支持；按不支持处理。该文档的原始页面路径为 `qwen3-6`，与模型名不一致，检索时请以模型 ID 为准。

## 上下文与输入限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 262,144 | 245,760 | 16,384 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 65,535 | 57,344（思考模式 16,384） | 8,192（思考模式 8,192，思维链 ≤ 1,024） |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | 53,248 | 49,152 | 4,096 |
| `qwen3-livetranslate-flash` | 53,248 | 49,152 | 4,096 |
| `qwen-audio-3.1-live` | 前台系统指令 + 函数配置文本合计 ≤ 65,536 Token | — | — |

`qwen-audio-3.1-realtime-flash` 额外限制音频历史上下文：**最多 50 轮、累计音频时长 300 秒**。长会话需自行裁剪历史音频，否则超限。

> **注意**：3.0 系列文档给出思考模式下的独立上下文上限，而 [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 明确不支持 `enable_thinking`。升级到 3.1 时应移除思考模式相关配置。

## 关键参数

- `enable_search`：开启联网搜索，可与 Function Calling 同时启用（3.1 realtime 系列）。
- 交互模式（3.1-realtime-flash）：`server_vad`、`smart_turn`、`smart_turn_v2`（**推荐**）、push-to-talk。说话人增强仅在 `smart_turn` / `smart_turn_v2` 下生效。
- 默认音色：3.1 realtime 系列为 `longanqian_v3.1`；支持声音复刻，可用音色列表见实时语音对话指南。
- `session.output_modalities`：LiveTranslate 3.8 用于配置输出模态（文本 / 音频）。
- `enable_thinking`：仅 3.0 realtime 系列适用。

## 计费

### 按 Token 计费（Realtime 与 LiveTranslate）

单价单位：元 / 百万 Token，华北2（北京）原价：

| 模型 | 文本输入 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.1-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen-audio-3.0-realtime-plus` | 5 | 40 | — | 40 | 150 |
| `qwen-audio-3.0-realtime-flash` | 1.5 | 6 | — | 4.5 | 12 |
| `qwen3.8-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3.5-livetranslate-flash-realtime` | — | 40 | 3.3 | 100 | 160 |
| `qwen3-livetranslate-flash` | — | 10 | 4 | 10 | 40 |

计费规则：仅输出文本时按文本输出单价计费；同时输出文本与音频时，**只对音频收取输出费用，伴随文本不另计费**。新加坡地域单价更高（约为北京的 1.1～1.4 倍），以各模型文档为准。

> **注意**：`qwen3-livetranslate-flash` 文档仅给出北京地域价格，新加坡地域只列出限流未列价格；跨境部署前请在百炼控制台确认。文档价格均为原价，不含限时优惠。

### 按会话时长计费（`qwen-audio-3.1-live`）

- 北京 0.003330 元/秒，新加坡 0.005177 元/秒。
- 连接建立后单次会话**最少按 3 秒计费**，超过 3 秒按实际时长计费。
- 发送文字消息、静音、空闲时间**均计入**会话时长。
- Responses 模式下后台模型按其实际 Token 用量另行计费。

## 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | — | — | WebSocket 最多同时 5 条连接 |
| `qwen-audio-3.1-realtime-plus` / `-flash` | 60 | 100,000 | 无单独限制 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | 60 | 100,000 | — |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | 10 | 100,000 | — |
| `qwen3-livetranslate-flash` | 100 | 100,000 | — |

Realtime 系列的 WebSocket **RPM 按连接请求次数统计，与模型响应次数无关**，因此频繁重连会快速耗尽 RPM；应复用长连接而非每轮对话新建连接。

> **注意**：`qwen-audio-3.1-live` 有明确的 5 条并发连接上限，而 3.1 realtime 系列声明「无单独并发连接数限制」。两者不可套用同一套连接池策略。

## 使用方式

| 模型 | 协议 | 接入文档 |
| --- | --- | --- |
| `qwen-audio-3.1-live` | WebSocket | Qwen-Audio-Live 接入指南 + 专用 Realtime API 目录 |
| `qwen-audio-3.1-realtime-plus` / `-flash` | WebSocket、WebRTC、AOQ（flash 明确列出） | 实时语音对话指南 + 语音对话 API 参考 / 客户端事件 |
| `qwen-audio-3.0-realtime-plus` / `-flash` | Realtime API | 实时语音对话指南 + 语音对话 API 参考 |
| `qwen3.8` / `qwen3.5-livetranslate-flash-realtime` | AOQ、WebRTC、WebSocket | 实时音视频翻译 API 参考 + 实时翻译使用指南 |
| `qwen3-livetranslate-flash` | HTTP | Qwen3-LiveTranslate-Flash HTTP API 参考 |

选型建议：
- 需要「边执行任务边对话」（如 Agent 播报进度）→ `qwen-audio-3.1-live`，注意按秒计费与 5 连接上限。
- 常规语音助手，成本敏感 → `qwen-audio-3.1-realtime-flash`；质量优先 → `-plus`。
- 需要指定源语种的同传 → `qwen3.5-livetranslate-flash-realtime`；需要区分发言人 → `qwen3.8-livetranslate-flash-realtime`。
- 非流式 / 批处理式音视频翻译，或需要中文方言输出 → `qwen3-livetranslate-flash`（HTTP，RPM 100）。

## 快照版本

- `qwen3.5-livetranslate-flash-realtime-2026-05-19`：能力、上下文、价格、限流与主版本一致。
- `qwen3-livetranslate-flash-2025-12-01`：2025-12-01 快照，参数与主版本一致。

生产环境建议锁定快照版本，避免主版本滚动更新导致行为变化。

## 其他注意事项

- 地域差异：北京与新加坡在价格、部分能力项标注上存在差异；新加坡 LiveTranslate 服务部署范围为「国际」。上线前按目标地域核对能力表。
- 长会话管理：3.1 realtime 的音频历史限制（50 轮 / 300 秒）与 Token 上下文限制需同时满足。
- 空闲成本：`qwen-audio-3.1-live` 空闲也计费，会话结束应及时关闭 WebSocket。
- 模型列表页中 `qwen3.5-livetranslate-flash-realtime` 的链接指向 `qwen3-6` 页面，属历史命名遗留，不影响模型 ID 调用。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)


