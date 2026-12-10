# realtime api directory

Realtime API 是百炼平台面向实时音视频场景的接口集合，覆盖实时多模态交互、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过流式协议接入，开发者需先确认目标模型支持的协议，再进入对应接入文档。本页汇总模型清单、协议支持矩阵与 SDK 入口，作为选型和接入的索引，详细参数以各子文档为准。

## 功能分类与目录

按 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录划分，Realtime API 包含以下子模块：

| 子模块 | 用途 |
| --- | --- |
| 概述 | 模型/协议支持矩阵、SDK 索引、鉴权与 Demo 入口 |
| 实时多模态（Omni-Realtime） | 音频、视频、文本混合输入输出的全模态实时交互 |
| 实时语音识别（ASR） | 流式转写，含 Message / Streaming 两种模式 |
| 实时语音合成（TTS） | 流式文本转语音 |
| Qwen-Audio-Realtime | 端到端实时语音对话 |
| Qwen-Audio-Live | 直播/长时音频场景的实时理解 |
| 实时音视频翻译（LiveTranslate） | 实时语音翻译 |

## 支持的模型与协议

下表整理自 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中的「模型与协议支持」章节。✅ 表示支持，— 表示不支持。

| 类型 | 模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ |
| 实时语音合成 | `qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-flash`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | ✅ | — | ✅ |
| 实时语音合成 | CosyVoice 系列 | ✅ | — | ✅ |
| 实时语音识别 | `qwen-audio-3.1-asr-flash-message`、`qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.0-asr-flash-streaming`、Fun-ASR-Realtime 系列 | ✅ | — | ✅ |
| 实时语音对话 | `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash` | ✅ | ✅ | ✅ |
| Qwen-Audio-Live | `qwen-audio-3.1-live` | ✅ | ✅ | ✅ |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| 多模态开发套件 | `multimodal-dialog` | ✅ | ✅ | ✅ |

要点：

- **WebRTC 仅适用于交互类能力**（全模态、语音对话、Live、翻译、多模态套件）。纯 ASR / TTS 不提供 WebRTC 接入。
- **AOQ 为全部类型通用**，可作为跨端统一接入方案。
- ASR 的三种子协议（Qwen-Audio-ASR-Message、Qwen-Audio-ASR-Streaming、Fun-ASR-Realtime）各自有独立的 WebSocket / AOQ 接入文档，不可混用。

> **注意**：[音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 目录中该项名为「实时音视频翻译」，而概述页表格中写作「实时语音翻译」，指向的是同一组 Qwen-Livetranslate-Realtime 模型；同理目录中的「实时多模态」在概述表中为「实时全模态」。检索文档时两种叫法都可能出现。

## 关键参数与选型维度

Realtime API 的具体请求字段分散在各接入文档中，选型阶段需优先确认以下几项：

- **model**：必须使用带 `-realtime` / `-streaming` / `-message` 后缀的实时版本模型名，普通非实时模型不能用于 Realtime 通道。
- **接入协议**：WebSocket（服务端/后端集成最通用）、WebRTC（浏览器与移动端低延迟音视频）、AOQ（统一接入层）。
- **ASR 模式**：`-message` 面向按句/按消息返回结果，`-streaming` 面向持续增量输出，二者事件结构不同。
- **并发与限流**：模型的上下文长度、价格、快照版本以控制台为准；并发限制参见平台「限流」文档，不要按离线批量接口的配额估算。

> **注意**：模型名称、版本与价格会随迭代变化，本页列出的模型清单来自 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的快照，实际可用模型请以阿里云百炼控制台的模型列表为准。

## 使用方式

推荐接入顺序：

1. 在上方矩阵中确定「模型 + 协议」组合。
2. 进入该组合对应的接入文档（WebSocket / WebRTC / AOQ），完成鉴权与会话建立。
3. 若使用 WebSocket，优先选用官方 SDK 而非手写协议帧。

### WebSocket SDK 覆盖情况

| 模型族 | 语言 / 平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python、Java、C# |
| Qwen-Audio-ASR-Streaming | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-ASR-Message | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Fun-ASR-Realtime | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-ASR-Realtime | Python、Java |
| Paraformer | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-TTS | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| CosyVoice | Python 等（详见 TTS 子目录） |

移动端（Android / iOS / HarmonyOS / Flutter）目前主要在 ASR、TTS 与 Paraformer 上提供；全模态 Omni-Realtime 的官方 SDK 仅覆盖 Python / Java / C#，客户端场景建议走 WebRTC 或 AOQ。

## 限制与注意事项

- **协议不可跨用**：不支持 WebRTC 的模型（ASR、TTS）无法通过 WebRTC 端点调用，需改用 WebSocket 或 AOQ。
- **SDK 覆盖不均**：并非所有模型都有全平台 SDK，缺少 SDK 的语言需按接入文档自行实现协议交互。
- **模型代际差异**：`3.1` 与 `3.0` 系列在事件字段、音色/语种支持上可能不同，升级前请对照对应版本的接入文档，不要直接替换 model 名。
- **旧版 ASR 仍在列**：Paraformer、Qwen-ASR-Realtime 属于早期实时识别模型，新项目建议优先评估 Qwen-Audio-ASR 系列。
- **多模态开发套件独立**：`multimodal-dialog` 属于应用层产品，其协议文档位于应用开发指南目录下，与模型级 Realtime API 的事件定义不完全一致。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


