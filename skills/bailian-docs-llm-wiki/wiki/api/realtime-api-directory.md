# realtime api directory

Realtime API 是百炼平台面向实时音视频场景的接口集合，覆盖全模态交互、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过流式协议接入，支持 WebSocket、WebRTC 和 AOQ 三种传输方式（不同模型的协议支持范围不同）。本页汇总模型与协议的对应关系、SDK 覆盖情况和接入路径，便于快速定位所需的接入文档。

## 功能分类与入口

按 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录划分，Realtime API 包含以下子模块：

| 子模块 | 用途 |
| --- | --- |
| 实时多模态（Omni-Realtime） | 音频 + 视频 + 文本的全模态实时交互 |
| 实时语音识别（ASR） | 流式转写，含 Message / Streaming 两种模式 |
| 实时语音合成（TTS） | 流式文本转语音 |
| Qwen-Audio-Realtime | 实时语音对话（端到端语音输入输出） |
| Qwen-Audio-Live | 长时在线音频会话 |
| 实时音视频翻译（LiveTranslate） | 实时语音翻译 |

建议先确认目标模型支持的协议，再进入对应接入文档，流程见 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。

## 模型与协议支持

下表整理自 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中的「模型与协议支持」章节。

| 类型 | 模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime` | ✅ | ✅ | ✅ |
| 实时语音合成 | `qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-flash`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | ✅ | ❌ | ✅ |
| 实时语音合成 | CosyVoice 系列 | ✅ | ❌ | ✅ |
| 实时语音识别 | `qwen-audio-3.1-asr-flash-message`、`qwen-audio-3.1-asr-flash-streaming`、`qwen-audio-3.0-asr-flash-streaming`、Fun-ASR-Realtime 系列 | ✅ | ❌ | ✅ |
| 实时语音对话 | `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash` | ✅ | ✅ | ✅ |
| Qwen-Audio-Live | `qwen-audio-3.1-live` | ✅ | ✅ | ✅ |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| 多模态开发套件 | `multimodal-dialog` | ✅ | ✅ | ✅ |

要点：

- **TTS 与 ASR 不支持 WebRTC**，浏览器端如需低延迟媒体传输需走 WebSocket 或 AOQ。
- ASR 的 WebSocket/AOQ 接入文档按模型族拆分为三套：Qwen-Audio-ASR-Message、Qwen-Audio-ASR-Streaming、Fun-ASR-Realtime，参数与事件不通用。
- `multimodal-dialog` 属于应用层的多模态开发套件，不是裸模型接口，接入文档位于应用开发指南下。

> **注意**：[音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录项将 LiveTranslate 标注为「实时音视频翻译」，而概述页表格中同一模块名为「实时语音翻译」。以模型实际能力为准，涉及视频输入的翻译需求请先在控制台确认模型规格。

## 关键参数与选型维度

各子模块的具体请求参数分散在各自的接入文档中，选型时优先确认以下几项：

1. **模型 ID**：必须使用带 `-realtime` / `-streaming` / `-message` 后缀的实时版本，非实时版本不能用于 Realtime 通道。
2. **传输协议**：WebSocket（服务端/客户端通用）、WebRTC（浏览器与移动端低延迟）、AOQ（平台自有接入通道）。
3. **ASR 模式**：`message` 为整句消息返回，`streaming` 为增量中间结果返回，二者事件结构不同。
4. **鉴权**：使用百炼 API Key，具体握手与鉴权流程见各接入文档及 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。
5. **上下文长度、价格、快照版本**：不在 API 文档中固化，统一以[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/)展示为准。

## 使用方式

### 接入步骤

1. 在控制台开通模型并获取 API Key。
2. 按上表确定模型支持的协议。
3. 进入对应子模块目录（如 `omni-realtime-api-directory`、`realtime-asr-model-apis`、`realtime-tts-model-apis`），选择该协议的接入文档。
4. 优先使用官方 SDK；无 SDK 覆盖的语言/平台再按 WebSocket 协议自行实现。

### WebSocket SDK 覆盖

| 模型族 | Python | Java | Node.js | C# | Android | iOS | HarmonyOS | Flutter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen-Omni-Realtime | ✅ | ✅ | — | ✅ | — | — | — | — |
| Qwen-Audio-ASR-Streaming | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-Audio-ASR-Message | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fun-ASR-Realtime | ✅ | ✅ | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-ASR-Realtime | ✅ | ✅ | — | — | — | — | — | — |
| Paraformer | ✅ | ✅ | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Qwen-Audio-TTS | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| CosyVoice | ✅ | 详见原文 | 详见原文 | 详见原文 | 详见原文 | 详见原文 | 详见原文 | 详见原文 |

> **注意**：原始概述文档中 CosyVoice 的 SDK 列表被截断，其余语言/平台的支持情况请回查 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的「按模型查找 WebSocket SDK」表格，不要以本表的空缺推断为「不支持」。

## 限制与注意事项

- **并发限流**：Realtime 会话按并发路数计费与限流，条件参见平台的「限流」说明，超限会直接拒绝建连。
- **协议不可混用**：同一会话内不能中途切换 WebSocket / WebRTC / AOQ；重连需重新完成鉴权握手。
- **模型名易混淆**：`qwen-audio-*-realtime-*`（语音对话）、`qwen-audio-*-asr-*`（识别）、`qwen-audio-*-tts-*`（合成）分属不同接口，参数不兼容。
- **旧版 ASR 模型**：Paraformer、Qwen-ASR-Realtime 仍有 SDK 维护，但概述页的协议支持表未列出，新项目建议优先选用 `qwen-audio-3.x-asr-*` 或 Fun-ASR-Realtime。
- **文档时效性**：模型列表更新频繁，本页表格为快照，上线前请以控制台与原始接入文档为准。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


