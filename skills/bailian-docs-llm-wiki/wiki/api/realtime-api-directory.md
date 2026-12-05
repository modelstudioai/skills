# realtime api directory

Realtime API 是百炼平台面向实时音视频场景的接口集合，覆盖实时多模态交互、语音识别（ASR）、语音合成（TTS）、语音对话和音视频翻译。所有能力均通过长连接协议接入，开发者需先确认目标模型支持的协议，再进入对应接入文档。本页汇总模型与协议支持矩阵、SDK 覆盖情况和选型要点，详细参数以各子目录文档为准。

## 功能分类与入口

按 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 的目录划分，Realtime API 分为以下几类：

| 能力 | 说明 |
| --- | --- |
| 实时多模态（Omni-Realtime） | 音频 + 视频 + 文本的端到端实时交互 |
| 实时语音识别（ASR） | 流式转写与整句消息两种模式 |
| 实时语音合成（TTS） | 流式文本输入、流式音频输出 |
| Qwen-Audio-Realtime | 实时语音对话（音频进、音频出） |
| Qwen-Audio-Live | 直播/长时音频场景 |
| 实时音视频翻译（LiveTranslate） | 实时语音翻译 |

## 支持的模型与协议

下表整理自 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md)。三种接入协议为 WebSocket、WebRTC、AOQ。

| 能力 | 模型 | WebSocket | WebRTC | AOQ |
| --- | --- | --- | --- | --- |
| 实时全模态 | qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | ✅ | ✅ | ✅ |
| 实时语音合成 | qwen-audio-3.1-tts-plus / -flash、qwen-audio-3.0-tts-plus / -flash | ✅ | ❌ | ✅ |
| 实时语音合成 | CosyVoice 系列 | ✅ | ❌ | ✅ |
| 实时语音识别 | qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming、Fun-ASR-Realtime 系列 | ✅ | ❌ | ✅ |
| 实时语音对话 | qwen-audio-3.1-realtime-plus / -flash、qwen-audio-3.0-realtime-plus / -flash | ✅ | ✅ | ✅ |
| Qwen-Audio-Live | qwen-audio-3.1-live | ✅ | ✅ | ✅ |
| 实时语音翻译 | Qwen-Livetranslate-Realtime 系列 | ✅ | ✅ | ✅ |
| 多模态开发套件 | multimodal-dialog | ✅ | ✅ | ✅ |

要点：

- **ASR 与 TTS 不支持 WebRTC**，浏览器端如需直连需走 WebSocket 或自建服务端中转。
- ASR 的 WebSocket/AOQ 接入文档按模式拆分为三套：`Qwen-Audio-ASR-Message`（整句消息）、`Qwen-Audio-ASR-Streaming`（流式）、`Fun-ASR-Realtime`，不要混用协议字段。
- `multimodal-dialog` 属于应用层的多模态开发套件，不是裸模型接口，文档位于应用开发目录下。

> **注意**：[音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 中将 LiveTranslate 条目称为「实时音视频翻译」，而 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的支持矩阵中写作「实时语音翻译」。二者指向同一目录 `livetranslate-realtime-api-directory`，实际是否处理视频轨请以该子目录文档为准。

> **注意**：概述页的 SDK 表中出现了 `Qwen-ASR-Realtime`、`Paraformer` 等模型，但协议支持矩阵未列出它们。这类模型可能仅有 WebSocket 接入或处于旧版维护状态，选型前请核对控制台在售模型列表。

## 关键参数与选型维度

原始目录页不含具体请求参数，以下为选型时必须先确定的几个维度，取值范围见各接入文档：

- **model**：模型 ID，决定协议可用性与计费档位（`plus` / `flash`）。
- **接入协议**：WebSocket（通用、服务端友好）、WebRTC（浏览器/移动端低延迟）、AOQ（平台自有接入方式）。
- **ASR 模式**：`message`（按句返回结果）vs `streaming`（增量中间结果），直接影响事件类型与回调处理逻辑。
- **音频格式**：采样率、编码、声道数需在会话初始化时声明，各模型支持范围不同。
- **鉴权**：使用百炼 API Key，具体传递方式随协议不同，参见对应接入文档的鉴权章节。

模型的上下文长度、价格、快照版本等信息不在文档中固化，请查询[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/)；并发与 QPS 限制参见限流文档。

## 使用方式

推荐流程：

1. 在上方矩阵中确定能力类别与模型。
2. 根据运行环境选择协议：服务端集成优先 WebSocket；浏览器/客户端低延迟场景选 WebRTC（仅 Omni、Audio-Realtime、Live、LiveTranslate、多模态套件支持）。
3. 进入对应接入文档，按会话建立 → 参数配置 → 音视频推流 → 事件接收的顺序实现。
4. 若使用 WebSocket，优先选用官方 SDK 而非手写协议帧。

### WebSocket SDK 覆盖

依据 [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) 的 SDK 索引：

| 模型 | 语言 / 平台 |
| --- | --- |
| Qwen-Omni-Realtime | Python、Java、C# |
| Qwen-Audio-ASR-Streaming | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-ASR-Message | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| Fun-ASR-Realtime | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-ASR-Realtime | Python、Java |
| Paraformer | Python、Java、C#、Android、iOS、HarmonyOS、Flutter |
| Qwen-Audio-TTS | Python、Java、Node.js、C#、Android、iOS、HarmonyOS、Flutter |
| CosyVoice | Python 等（原文此处截断，完整列表见概述页） |

> **注意**：原始概述文档在 CosyVoice 的 SDK 行处内容被截断，上表最后一行不完整。CosyVoice 及 Qwen-Audio-Realtime、Qwen-Audio-Live、LiveTranslate 的 SDK 支持情况请直接查阅原文对应表格。

## 限制与注意事项

- **协议不可跨用**：同一能力的 WebSocket 与 AOQ 接入文档参数结构不同，切换协议需重写会话层代码。
- **WebRTC 覆盖有限**：纯 ASR / TTS 场景无法使用 WebRTC，架构设计阶段就要确认。
- **模型版本迭代快**：`3.0` 与 `3.1` 系列并存，`flash` 与 `plus` 在延迟和能力上有差异；生产环境建议锁定带日期后缀的快照版本，避免默认别名变更导致行为漂移。
- **限流独立计算**：Realtime 类接口的并发连接数限制与普通文本模型不同，压测前先确认配额。
- **文档层级较深**：接入文档路径形如 `realtime-asr-model-apis/<api>/<sdk>/...`，从目录页逐层跳转比直接搜索更可靠。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-directory)
- [Realtime API 概述](../../raw/model-api-reference/realtime-api-directory/realtime-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-api-overview)


