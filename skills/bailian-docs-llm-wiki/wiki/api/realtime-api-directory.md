# realtime api directory

Realtime API 是百炼平台面向低延迟音视频交互场景的接口集合，覆盖实时全模态对话、语音识别（ASR）、语音合成（TTS）、语音对话和实时音视频翻译。所有能力均通过流式协议（WebSocket / WebRTC / AOQ）接入，本页汇总模型与协议的对应关系、SDK 覆盖情况和选型路径，具体请求参数与事件定义请进入各子目录的接入文档。目录结构见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 支持的能力与模型

| 能力类型 | 代表模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态（Omni） | qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | 支持 | 支持 | 支持 |
| 实时语音对话（Qwen-Audio-Realtime） | qwen-audio-3.1-realtime-plus / flash、qwen-audio-3.0-realtime-plus / flash | 支持 | 支持 | 支持 |
| Qwen-Audio-Live | qwen-audio-3.1-live | 支持 | 支持 | 支持 |
| 实时语音识别 | qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming、Fun-ASR-Realtime 系列 | 支持 | 不支持 | 支持 |
| 实时语音合成 | qwen-audio-3.1-tts-plus / flash、qwen-audio-3.0-tts-plus / flash、CosyVoice 系列 | 支持 | 不支持 | 支持 |
| 实时翻译 | Qwen-Livetranslate-Realtime 系列 | 支持 | 支持 | 支持 |
| 多模态开发套件 | multimodal-dialog（应用，非模型） | 支持 | 支持 | 支持 |

完整的协议—文档对应表见 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。

## 接入协议与关键要素

- **WebSocket**：服务端/后端集成的默认选择，SDK 覆盖最全，ASR 与 TTS 仅支持 WebSocket 与 AOQ。
- **WebRTC**：面向浏览器、移动端等需要直接采集麦克风/摄像头的客户端场景；ASR、TTS 不支持。
- **AOQ**：百炼提供的另一条媒体接入通道，全部能力类型均支持，可作为 WebSocket/WebRTC 的替代方案。
- **鉴权**：使用百炼 API Key，具体鉴权流程与握手方式随协议不同，需按对应接入文档实现。
- **模型元信息**：模型名称、上下文长度、价格、快照版本以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/) 为准；并发与 QPS 限制参见平台「限流」文档。

> **注意**：目录页与概述页对同一能力的命名不一致——目录中的「实时多模态」在概述中为「实时全模态」，「Qwen-Audio-Realtime」对应「实时语音对话」，「实时音视频翻译」对应「实时语音翻译」。检索文档时建议以模型名（如 `qwen3.5-omni-flash-realtime`）而非能力名称为准。参见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 使用方式

1. 按场景确定能力类型（对话 / 识别 / 合成 / 翻译）。
2. 在上表中确认目标模型支持的协议；客户端直连优先 WebRTC，服务端集成优先 WebSocket。
3. 进入该能力子目录下的协议接入文档，按文档实现鉴权、会话建立与事件收发。
4. 若使用 WebSocket，优先选用官方 SDK。

### WebSocket SDK 语言覆盖

| 模型系列 | 语言/平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python、Java、C# |
| Qwen-Audio-ASR-Streaming / ASR-Message | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Fun-ASR-Realtime | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-TTS | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-ASR-Realtime | Python、Java |
| Paraformer | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| CosyVoice | Python 等（原文此处截断，需查阅原始文档确认完整列表） |

## 限制与注意事项

- ASR 与 TTS **不支持 WebRTC**，浏览器端需通过自建服务端中转或改用 AOQ。
- 各模型的 SDK 覆盖差异较大：Omni-Realtime 仅提供 Python/Java/C#，移动端与前端场景需自行实现 WebSocket 协议或改走 WebRTC。
- `multimodal-dialog` 属于应用层的多模态开发套件，其协议与模型级 Realtime API 不同，不要混用参数与事件定义。
- 模型列表会随版本迭代变化，上线前请以控制台可见的模型 ID 为准，避免硬编码已下线的快照版本。

> **注意**：概述页的 SDK 表中出现了 `Qwen-ASR-Realtime`、`Paraformer` 等未列入「模型与协议支持」表的模型，两处清单不完全同步；此外原文 SDK 表在 CosyVoice 处被截断。以模型是否可调用为准时，请交叉核对控制台与 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的最新版本。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


