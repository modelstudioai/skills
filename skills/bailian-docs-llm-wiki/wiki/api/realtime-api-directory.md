# realtime api directory

Realtime API 是百炼平台面向实时音视频场景的接口集合，覆盖实时多模态交互、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过流式协议接入，开发者需先确认目标模型支持的协议，再进入对应接入文档。本页汇总模型与协议支持矩阵、SDK 覆盖情况和选型注意事项，详细目录见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 功能分类与入口

| 能力 | 说明 |
| --- | --- |
| 实时多模态（Omni） | 音频 + 视频 + 文本的全模态实时交互 |
| 实时语音识别 | 流式转写与整句消息两种模式 |
| 实时语音合成 | 文本流式输入、音频流式输出 |
| 实时语音对话 | Qwen-Audio-Realtime 系列端到端语音对话 |
| Qwen-Audio-Live | 直播/长时音频场景 |
| 实时音视频翻译 | Qwen-Livetranslate-Realtime 系列 |
| 多模态开发套件 | `multimodal-dialog`，应用层封装而非裸模型接口 |

各子目录的完整链接列表参见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 模型与协议支持

三种接入协议：**WebSocket**（服务端/客户端通用）、**WebRTC**（浏览器与移动端低延迟）、**AOQ**。

| 类型 | 模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | ✅ | ✅ | ✅ |
| 实时语音合成 | qwen-audio-3.1-tts-plus / -flash、qwen-audio-3.0-tts-plus / -flash | ✅ | ❌ | ✅ |
| 实时语音合成 | CosyVoice 系列 | ✅ | ❌ | ✅ |
| 实时语音识别 | qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming、Fun-ASR-Realtime 系列 | ✅ | ❌ | ✅ |
| 实时语音对话 | qwen-audio-3.1-realtime-plus / -flash、qwen-audio-3.0-realtime-plus / -flash | ✅ | ✅ | ✅ |
| Qwen-Audio-Live | qwen-audio-3.1-live | ✅ | ✅ | ✅ |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| 多模态开发套件 | multimodal-dialog | ✅ | ✅ | ✅ |

完整的协议对照与逐条接入文档链接见 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。

> **注意**：ASR 与 TTS 均不支持 WebRTC。若前端必须走 WebRTC，只能选择 Omni、Audio-Realtime、Audio-Live、Livetranslate 或 multimodal-dialog；纯识别/合成场景需自建 WebSocket 通道或由服务端中转。

> **注意**：目录页将 Livetranslate 标注为「实时音视频翻译」，而概述页表格标注为「实时语音翻译」，两处命名不一致。以模型实际支持的输入模态为准，接入前请核对对应子文档。

## 关键参数与选型维度

- **模型名（model）**：区分能力与档位。`-plus` 偏效果、`-flash` 偏延迟与成本；`3.1` / `3.0` / `3.5` / `3.8` 为版本代次。
- **ASR 模式**：`-streaming` 为流式增量返回（适合字幕、实时上屏），`-message` 为整句消息返回（适合对话轮次切分）。二者接入文档与 SDK 独立，不可混用。
- **协议**：决定鉴权方式、媒体传输格式与事件模型，切换协议通常需要改写会话建立与音频收发逻辑。
- **上下文长度、价格、快照版本、并发限流**：不在 API 文档中固化，需查阿里云百炼控制台与「限流」文档。

## 使用方式

1. 按业务场景确定能力类型（识别 / 合成 / 对话 / 翻译 / 全模态）。
2. 在上方矩阵中确认模型是否支持所需协议。
3. 进入对应协议的接入文档，完成鉴权与会话建立。
4. 优先使用官方 WebSocket SDK，避免手写事件协议。

### WebSocket SDK 语言覆盖

| 模型族 | 覆盖语言/平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python、Java、C# |
| Qwen-Audio-ASR-Streaming | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-ASR-Message | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Fun-ASR-Realtime | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-ASR-Realtime | Python、Java |
| Paraformer | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-TTS | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| CosyVoice | Python 等（原始文档此处截断，需查阅原文确认完整列表） |

> **注意**：Qwen-Omni-Realtime 的 WebSocket SDK 仅提供 Python / Java / C#，无 Node.js 与移动端 SDK。移动端或 Web 端集成 Omni 建议改用 WebRTC 或 AOQ 接入。

## 限制与注意事项

- **协议不可跨用**：同一模型的 WebSocket、WebRTC、AOQ 接入文档相互独立，事件名与媒体封装不通用。
- **SDK 覆盖不均**：新模型（如 Qwen-ASR-Realtime）语言覆盖较少，落地前先确认目标平台是否有官方 SDK。
- **旧模型仍在列**：Paraformer、Qwen-ASR-Realtime 出现在 SDK 表中，但未列入概述页的协议支持矩阵，属于早期模型，新项目建议优先选用 qwen-audio-3.x 系列。
- **配额与计费**：并发限流按模型维度生效，压测前先核对控制台配额，避免线上触发限流。
- **应用层 vs 模型层**：`multimodal-dialog` 属多模态开发套件，接口形态与裸模型 Realtime API 不同，迁移时需重写会话管理。

更多接入细节与 Demo 入口，参见 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


