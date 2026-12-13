# realtime api directory

Realtime API 是百炼平台面向低延迟音视频交互场景的接口集合，覆盖实时多模态对话、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过流式协议（WebSocket / WebRTC / AOQ）接入，不同模型支持的协议与 SDK 语言不完全一致。本页汇总模型与协议的对应关系、接入入口和选型要点，具体请求参数与事件定义请进入对应的接入文档。

## 功能分类与文档入口

根据 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录结构，Realtime API 分为以下几类：

| 能力 | 说明 | 目录入口 |
| --- | --- | --- |
| 概述 | 模型/协议支持矩阵、接入方式、鉴权、Demo | realtime-api-overview |
| 实时多模态（Omni） | 音频、视频、文本的实时全模态交互 | omni-realtime-api-directory |
| 实时语音识别（ASR） | 流式语音转文字 | realtime-asr-model-apis |
| 实时语音合成（TTS） | 流式文本转语音 | realtime-tts-model-apis |
| Qwen-Audio-Realtime | 实时语音对话 | audio-realtime-api-directory |
| Qwen-Audio-Live | 实时音视频直播式交互 | qwen-audio-live-api-directory |
| 实时音视频翻译 | 语音/音视频同传翻译 | livetranslate-realtime-api-directory |

## 支持的模型与协议

下表整理自 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的「模型与协议支持」矩阵：

| 能力类型 | 代表模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | 支持 | 支持 | 支持 |
| 实时语音合成（Qwen-Audio-TTS） | qwen-audio-3.1-tts-plus / -flash、qwen-audio-3.0-tts-plus / -flash | 支持 | 不支持 | 支持 |
| 实时语音合成（CosyVoice） | CosyVoice 系列 | 支持 | 不支持 | 支持 |
| 实时语音识别 | qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming、Fun-ASR-Realtime 系列 | 支持（Message / Streaming / Fun-ASR 分别有独立文档） | 不支持 | 支持（同上三类） |
| 实时语音对话 | qwen-audio-3.1-realtime-plus / -flash、qwen-audio-3.0-realtime-plus / -flash | 支持 | 支持 | 支持 |
| Qwen-Audio-Live | qwen-audio-3.1-live | 支持 | 支持 | 支持 |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | 支持 | 支持 | 支持 |
| 多模态开发套件 | multimodal-dialog（应用类，非基础模型） | 支持 | 支持 | 支持 |

要点：

- **TTS 与 ASR 不支持 WebRTC**，需要浏览器直连低延迟音频链路时，应选择 Omni、Audio-Realtime、Audio-Live 或 Livetranslate。
- ASR 分为 **Message**（按句/消息返回）与 **Streaming**（增量流式返回）两套接口，模型名后缀 `-message` / `-streaming` 决定使用哪一套，二者协议事件不通用。

## 接入方式与 SDK

### 协议选择

- **WebSocket**：覆盖最全，所有能力均支持；适合服务端接入与自有客户端，配套 SDK 最丰富。
- **WebRTC**：适合浏览器/移动端实时音视频采集与播放，仅对话类、翻译类模型支持。
- **AOQ**：平台提供的另一类媒体接入通道，除 WebRTC 限制外均可用，接入方式见各能力目录下的 `*-aoq-access` 文档。

### WebSocket SDK 语言覆盖

| 模型 | Python | Java | Node.js | C# | Android | iOS | HarmonyOS | Flutter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen-Omni-Realtime | ✓ | ✓ | | ✓ | | | | |
| Qwen-Audio-ASR-Streaming | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Qwen-Audio-ASR-Message | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Fun-ASR-Realtime | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |
| Qwen-ASR-Realtime | ✓ | ✓ | | | | | | |
| Paraformer | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |
| Qwen-Audio-TTS | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| CosyVoice | ✓ | … | | | | | | |

> **注意**：原始文档中 CosyVoice 的 SDK 列表在抓取时被截断，仅能确认存在 Python SDK，其余语言请以 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的最新版本为准。

## 关键参数与使用流程

Realtime API 为流式会话接口，参数以「连接 + 事件」的形式组织，而非单次 HTTP 请求体。通用使用流程：

1. **确定模型名**：在 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/) 查询可用模型名称、上下文长度、价格与快照版本；模型名（如 `qwen-audio-3.1-asr-flash-streaming`）是会话建立时的必填项。
2. **选择协议**：按上表确认该模型是否支持目标协议，再进入对应的 `*-websocket-access` / `*-webrtc-access` / `*-aoq-access` 文档。
3. **完成鉴权**：使用百炼 API Key 建立连接，鉴权细节见各接入文档的鉴权章节。
4. **配置会话**：在会话初始化事件中设置输入/输出模态、音频格式与采样率、音色（TTS）、语种（ASR/翻译）等；**具体字段名与取值范围各能力不同，必须以对应接入文档为准**，本页不做统一约定。
5. **推送与消费流**：客户端持续发送音频/视频分片，服务端以增量事件返回文本、音频或识别结果，会话结束时显式关闭连接。

## 限制与注意事项

- **并发与限流**：Realtime 会话为长连接，受并发限流约束，参见百炼「限流」文档；上线前需评估并发会话数而非 QPS。
- **模型信息以控制台为准**：模型名称、上下文、价格、快照版本会随版本迭代变化，文档中的列表可能滞后。
- **协议能力不对等**：同一能力的 WebSocket、WebRTC、AOQ 文档在事件与参数上可能存在差异，切换协议时需重新核对。

> **注意**：目录页 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 使用「Qwen-Audio-Realtime」「实时音视频翻译」等命名，而概述页矩阵中对应条目为「实时语音对话」「实时语音翻译」，两者指向同一组文档（`audio-realtime-api-directory`、`livetranslate-realtime-api-directory`），检索时请同时尝试两种叫法。

> **注意**：概述页的协议支持矩阵未列出 **Paraformer** 与 **Qwen-ASR-Realtime**，但同页的 WebSocket SDK 表中存在这两个模型的 SDK 入口。它们属于「其他 ASR 模型」分支，接入前应确认其是否仍在维护及是否支持 AOQ/WebRTC。

> **注意**：`multimodal-dialog`（多模态开发套件）出现在概述页矩阵中，但未被目录页收录。它是应用层产品而非基础模型，接口协议与模型级 Realtime API 不同，不要混用两者的参数定义。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


