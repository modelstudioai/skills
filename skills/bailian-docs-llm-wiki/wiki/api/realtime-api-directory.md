# realtime api directory

Realtime API 是百炼平台面向实时音视频交互的接口集合，覆盖实时全模态交互、语音识别、语音合成、语音对话和音视频翻译等场景。本页汇总各能力对应的模型、可用接入协议（WebSocket / WebRTC / AOQ）与 SDK 语言支持，帮助开发者快速定位到具体的接入文档。模型清单与协议支持关系以 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 为准。

## 支持的模型与协议

| 能力类型 | 代表模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态（Omni-Realtime） | qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | 支持 | 支持 | 支持 |
| 实时语音合成（Qwen-Audio-TTS） | qwen-audio-3.1-tts-plus / flash、qwen-audio-3.0-tts-plus / flash | 支持 | 不支持 | 支持 |
| 实时语音合成（CosyVoice） | CosyVoice 系列 | 支持 | 不支持 | 支持 |
| 实时语音识别（ASR） | qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming、Fun-ASR-Realtime 系列 | 支持（按 Message / Streaming / Fun-ASR 分别接入） | 不支持 | 支持 |
| 实时语音对话（Qwen-Audio-Realtime） | qwen-audio-3.1-realtime-plus / flash、qwen-audio-3.0-realtime-plus / flash | 支持 | 支持 | 支持 |
| Qwen-Audio-Live | qwen-audio-3.1-live | 支持 | 支持 | 支持 |
| 实时语音翻译（LiveTranslate） | Qwen-Livetranslate-Realtime 系列 | 支持 | 支持 | 支持 |
| 多模态开发套件 | multimodal-dialog | 支持 | 支持 | 支持 |

要点：

- **语音合成与语音识别不支持 WebRTC**，需要浏览器直连低延迟音频链路时，应选择全模态、语音对话、Live 或翻译类模型。
- ASR 的三种形态（Message、Streaming、Fun-ASR-Realtime）各自有独立的接入文档与事件协议，不能混用。

完整的目录结构见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 接入方式选择

- **WebSocket**：所有能力均支持，服务端集成、可控性最强，配套 SDK 语言最全。
- **WebRTC**：仅部分对话/全模态/翻译类模型支持，适合浏览器或移动端直连、对端到端延迟敏感的场景。
- **AOQ**：全部能力均支持，作为统一的实时接入通道使用。

选型顺序建议：先按业务确定能力类型 → 在 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的协议表中确认该模型是否支持目标协议 → 进入对应的接入文档实现事件流。

## SDK 支持（WebSocket）

| 模型族 | 语言/平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python、Java、C# |
| Qwen-Audio-ASR-Streaming | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-ASR-Message | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Fun-ASR-Realtime | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-ASR-Realtime | Python、Java |
| Paraformer | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-TTS | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| CosyVoice | Python 等（原文此处内容截断，以概述页为准） |

移动端（Android / iOS / HarmonyOS / Flutter）目前主要覆盖 ASR 与 TTS；全模态实时交互的官方 SDK 仅覆盖 Python / Java / C#，其他语言需自行按 WebSocket 协议实现。

## 使用方式

1. **确定模型**：在 [阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/) 查询模型名称、上下文长度、价格与快照版本。
2. **确认协议**：按上文协议表选择 WebSocket / WebRTC / AOQ。
3. **完成鉴权**：按概述中的鉴权流程配置 API Key 后建立实时连接。
4. **实现事件流**：进入对应能力的接入文档（如 `omni-realtime-api-directory`、`realtime-asr-model-apis`、`realtime-tts-model-apis`、`audio-realtime-api-directory`、`qwen-audio-live-api-directory`、`livetranslate-realtime-api-directory`）实现会话建立、音频推送与结果接收。
5. **评估并发**：上线前对照百炼「限流」文档确认目标模型的并发配额。

> **注意**：本页不列举具体的请求参数与事件字段。各能力的参数集合差异较大（特别是 ASR 的 Message 与 Streaming 两种模式），必须以对应接入文档为准，不要跨能力复用参数。

## 限制与注意事项

- 模型名称、上下文、价格、快照版本会随版本迭代变化，硬编码模型名时建议使用快照版本并定期核对控制台。
- 并发与限流按模型维度生效，实时长连接场景需额外关注连接数配额。

> **注意**：目录页 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 使用「实时音视频翻译」命名，而 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 中同一能力称为「实时语音翻译」（LiveTranslate），二者指向同一目录 `livetranslate-realtime-api-directory`，检索时需注意名称差异。

> **注意**：概述的「模型与协议支持」表未列出 Qwen-ASR-Realtime 与 Paraformer，但 WebSocket SDK 表中存在这两个模型族；它们属于历史/其他 ASR 模型，协议支持情况需查阅 `realtime-asr-other-models` 下的对应文档确认。

> **注意**：目录页未收录「多模态开发套件（multimodal-dialog）」，但概述协议表中包含该条目，其文档位于应用侧的多模态产品目录而非本目录下。

## 来源文档

- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)
- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)


