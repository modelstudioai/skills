# realtime api directory

Realtime API 是百炼平台面向实时音视频场景的接口集合，覆盖实时多模态交互、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过流式协议接入，开发者需先确认目标模型支持的协议，再进入对应的接入文档。本页汇总模型与协议支持矩阵、SDK 分布及选型要点，详细参数以各子文档为准。

## 功能分类与入口

按 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录划分，Realtime API 包含以下子模块：

| 子模块 | 用途 |
| --- | --- |
| 概述 | 模型/协议矩阵、鉴权流程、教程与 Demo 索引 |
| 实时多模态（Omni-Realtime） | 音频、视频、文本混合输入输出的全模态实时交互 |
| 实时语音识别（ASR） | 流式转写与整句消息两种模式 |
| 实时语音合成（TTS） | 流式文本转语音 |
| Qwen-Audio-Realtime | 端到端实时语音对话 |
| Qwen-Audio-Live | 长连接实时音频会话 |
| 实时音视频翻译（LiveTranslate） | 实时语音/音视频翻译 |

## 支持的模型与协议

依据 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)，共有三种接入协议：**WebSocket**、**WebRTC**、**AOQ**。支持情况如下：

| 能力 | 模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ |
| 实时语音合成 | `qwen-audio-3.1-tts-plus` / `-flash`、`qwen-audio-3.0-tts-plus` / `-flash` | ✅ | ❌ | ✅ |
| 实时语音合成 | CosyVoice 系列 | ✅ | ❌ | ✅ |
| 实时语音识别 | `qwen-audio-3.1-asr-flash-message`、`qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.0-asr-flash-streaming`、Fun-ASR-Realtime 系列 | ✅ | ❌ | ✅ |
| 实时语音对话 | `qwen-audio-3.1-realtime-plus` / `-flash`、`qwen-audio-3.0-realtime-plus` / `-flash` | ✅ | ✅ | ✅ |
| Qwen-Audio-Live | `qwen-audio-3.1-live` | ✅ | ✅ | ✅ |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| 多模态开发套件 | `multimodal-dialog`（应用级，非裸模型） | ✅ | ✅ | ✅ |

> **注意**：ASR 与 TTS 类模型**不支持 WebRTC**。若业务链路已基于 WebRTC（如浏览器端直连），需改用 Omni-Realtime、Audio-Realtime 或 LiveTranslate，或在服务端做协议转换。

### ASR 的两种调用形态

- **Message 模式**（`*-asr-flash-message`）：以完整语句为单位返回结果，适合字幕、会议纪要等对整句完整性要求高的场景。
- **Streaming 模式**（`*-asr-flash-streaming`、Fun-ASR-Realtime）：边说边出中间结果，适合实时上屏、语音助手打断检测。

两者协议事件与 SDK 入口不同，不可混用。

## 使用方式

推荐按以下顺序接入：

1. **选模型**：在[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/)确认模型名称、上下文长度、价格与快照版本。
2. **选协议**：对照上表确定 WebSocket / WebRTC / AOQ。浏览器与服务端长连接优先 WebSocket；需要低延迟媒体传输、NAT 穿透的场景选 WebRTC。
3. **完成鉴权**：按 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中的鉴权流程获取凭证后建连。
4. **选 SDK 或裸协议**：有官方 SDK 的语言优先用 SDK，否则直接实现协议事件。

### WebSocket SDK 语言覆盖

| 模型族 | Python | Java | Node.js | C# | Android | iOS | HarmonyOS | Flutter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen-Omni-Realtime | ✅ | ✅ | — | ✅ | — | — | — | — |
| Qwen-Audio-ASR-Streaming | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-Audio-ASR-Message | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fun-ASR-Realtime | ✅ | ✅ | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-ASR-Realtime | ✅ | ✅ | — | — | — | — | — | — |
| Paraformer | ✅ | ✅ | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-Audio-TTS | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| CosyVoice | ✅ | … | | | | | | |

> **注意**：CosyVoice 的 SDK 清单在原始文档中被截断，仅能确认 Python 入口存在，其余语言请以子文档实际内容为准。另外，Qwen-Omni-Realtime 目前**没有移动端与 Node.js SDK**，客户端集成需自行实现 WebSocket 协议或走 WebRTC 接入。

## 关键参数与配置项

本页为目录页，不重复各接口的字段定义。接入时需重点关注以下几类参数（具体取值见对应子文档）：

- **模型标识**：`model` 必须使用控制台列出的完整名称（含 `-realtime` / `-streaming` / `-message` 后缀），后缀决定协议行为。
- **音频格式**：采样率、声道数、编码格式（PCM / Opus 等）需与所选协议和模型的要求一致。
- **会话配置**：多模态与语音对话类接口需在会话初始化时声明输入/输出模态、音色、语言等。
- **并发与限流**：参见百炼「限流」文档，超限会直接拒绝建连或中断会话。

## 限制与注意事项

- **协议不可跨用**：同一模型的 WebSocket、WebRTC、AOQ 接入文档相互独立，事件名与握手流程不通用。
- **命名易混淆**：目录页 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 将 LiveTranslate 称为「实时音视频翻译」，而概述页表格中写作「实时语音翻译」。二者指向同一子模块，以模型实际支持的输入模态为准。
- **旧模型仍在列**：SDK 表中的 `Qwen-ASR-Realtime`、`Paraformer` 未出现在概述页的模型协议矩阵中，属于历史模型入口。新项目建议优先选用 `qwen-audio-3.x` 系列。
- **应用 ≠ 模型**：`multimodal-dialog` 属于多模态开发套件的应用级接口，计费与配置方式与裸模型 API 不同，不要按模型 API 的方式直接调用。
- **信息时效性**：模型列表、价格、上下文长度变动频繁，务必以控制台实时数据为准，不要硬编码文档中的版本号。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


