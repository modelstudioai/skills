# realtime api directory

本页是百炼平台「音视频（实时）」类 API 的导航索引，对应原始目录页 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。该目录汇总了实时多模态交互、实时语音识别（ASR）、实时语音合成（TTS）、音频实时对话与实时音视频翻译等能力的 API 文档入口。目录页本身只包含子文档链接，具体的模型列表、请求参数、事件协议与计费/限流说明均需进入对应子文档查阅。

## 支持的模型与功能

下表按 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 中列出的顺序整理，路径为相对于该目录页的子文档路径。

| 子目录 | 能力定位 | 子文档路径 |
| --- | --- | --- |
| 概述 | 实时类 API 的通用说明与入门入口 | `realtime-api-directory/realtime-api-overview.md` |
| 实时多模态 | 多模态（音频/视频/文本）实时交互 | `realtime-api-directory/omni-realtime-api-directory.md` |
| 实时语音识别 | 流式 ASR，语音转文本 | `realtime-api-directory/realtime-asr-model-apis.md` |
| 实时语音合成 | 流式 TTS，文本转语音 | `realtime-api-directory/realtime-tts-model-apis.md` |
| Qwen-Audio-Realtime | Qwen 音频实时系列 API | `realtime-api-directory/audio-realtime-api-directory.md` |
| Qwen-Audio-Live | Qwen-Audio-Live 系列 API | `realtime-api-directory/qwen-audio-live-api-directory.md` |
| 实时音视频翻译 | 实时语音/音视频翻译 | `realtime-api-directory/livetranslate-realtime-api-directory.md` |

选型建议：

- 只需要「语音 → 文本」：走实时语音识别。
- 只需要「文本 → 语音」：走实时语音合成。
- 需要端到端语音/多模态对话（含模型直接输出音频）：走实时多模态或 Qwen-Audio 系列。
- 需要跨语言实时转写/翻译：走实时音视频翻译。

## 关键参数

> **注意**：[音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 为纯目录页，未定义任何请求参数、事件名或音频格式约束。请勿以本页作为参数依据，所有字段以各子文档为准。

进入子文档后，建议优先确认以下几类信息（各能力的字段名可能不同）：

- **模型标识**：`model` 取值及是否支持快照版本。
- **连接与鉴权**：接入地址（WebSocket / HTTP 流式）、API Key 传递方式、地域/Endpoint 差异。
- **音频输入**：编码格式、采样率、声道数、分片大小与发送节奏。
- **音频输出**：音色（voice）、输出格式与采样率（TTS / 语音对话类）。
- **会话与事件**：session 配置、增量/全量返回模式、中间结果与最终结果的区分、打断（barge-in）与 VAD 相关配置。
- **文本/翻译控制**：源语言与目标语言、是否返回时间戳、标点与逆文本规整（ASR / 翻译类）。

## 使用方式

1. 从 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的「概述」子文档开始，确认实时类 API 的通用接入模式与前置条件（开通服务、获取 API Key、选择地域）。
2. 按上表选择目标能力，打开对应子文档，核对模型名、接入协议与参数表。
3. 建立流式连接（实时类能力通常为长连接 + 事件/分片推送），按子文档定义的顺序发送配置指令与音频/文本数据。
4. 消费流式返回：区分中间结果与最终结果，处理会话结束、错误与超时事件。
5. 在客户端实现断线重连、发送速率控制与音频缓冲，避免长连接场景下的丢帧与积压。

## 限制和注意事项

- **本页仅为索引**：不包含模型清单、上下文/时长上限、并发与 QPS 限制、计费单位等信息，这些内容分散在各子文档中，需逐一核对。
- **命名相近的系列需区分**：目录中同时存在 `Qwen-Audio-Realtime` 与 `Qwen-Audio-Live` 两个入口。

> **注意**：二者命名相近且并列出现，可能存在版本迭代或能力分层关系，目录页未作说明。集成前请在各自子文档中确认推荐使用的系列、是否有下线/停止维护提示，避免选用过时接口。

- **能力边界不要混用**：实时多模态、Qwen-Audio 系列与实时音视频翻译在输入模态、输出形式上并不等价，不能假设参数可跨能力复用。
- **链接为相对路径**：目录中的子文档链接均相对于 `realtime-api-directory/` 层级，文档迁移或本地引用时需同步修正路径。
- **实时能力对网络敏感**：长连接、音频分片时序与打断逻辑会直接影响体验，建议在联调阶段就覆盖弱网、静音、超长会话等场景。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)


