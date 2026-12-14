# agent development multimodal api references

百炼[多模态交互](../concepts/multimodal-interaction.md)开发套件提供基于 WebSocket、AOQ 和 HTTP 协议的实时音视频及文本交互能力，支持语音识别（ASR）、语音合成（TTS）及多种官方 Agent。开发者可通过 API Key 鉴权接入服务，实现低延迟的全双工通信或流式文本生成，并支持插件调用、热词管理及[长期记忆](../concepts/long-term-memory.md)等高级功能。

## 支持的协议与接入方式

根据业务场景对实时性、带宽及终端能力的不同需求，可选择以下三种主要接入协议：

### 1. WebSocket 协议（推荐）
WebSocket 是首选接入方案，具有延迟低、资源占用少的特点，支持全双工通信。
*   **服务地址**：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`
*   **鉴权方式**：在 HTTP Upgrade 握手请求头中携带 `Authorization: Bearer your_api_key`。
*   **关键流程**：客户端发送 `Start` 指令后，必须等待服务端返回 `DialogStateChanged` 事件且状态为 `Listening` 后，方可开始上传音频流 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)。
*   **TLS 配置**：对于 RTOS 或旧版 Linux 系统，需确保 TLS 版本 >= 1.2，开启 SNI，并配置 GlobalSign Root CA - R46 证书。

### 2. AOQ 协议
适用于需要高质量音视频传输的场景，通过 AOQ SDK 建立连接。
*   **接入流程**：由业务 AppServer 获取临时连接凭证（Token），下发给客户端。客户端初始化引擎并配置 Audio/Data/Video 轨道后建立连接。
*   **媒体传输**：音视频数据通过媒体轨传输，会话指令和事件通过 Data 轨收发。
*   **注意事项**：建连前需关闭媒体上行，收到 `Started` 后继续等待 `Listening` 状态再开启音频上行 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。

### 3. HTTP 协议
适用于纯文本或图片输入的 SSE（Server-Sent Events）流式响应场景。
*   **服务地址**：`https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
*   **限制**：**不支持**纯视觉应用，且**不支持**视频通话、极速视频/语音通话、语音翻译、新闻电台等特定 Agent [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。
*   **Header 要求**：请求头必须包含 `X-DashScope-SSE: enable`。

## 核心功能与模型支持

### 语音交互模型
[多模态交互](../concepts/multimodal-interaction.md)应用支持多种 ASR 和 TTS 模型，可在控制台配置或通过参数指定：
*   **ASR 模型**：Paraformer、FunASR、Qwen-Audio-3.0-ASR-Flash-Streaming、千问3-ASR-Flash-Realtime 等。
*   **TTS 模型**：CosyVoice-v2/v3/v3.5 系列、Qwen-Audio-3.0-TTS 系列、Sambert 等。
*   **音色管理**：使用复刻音色时，需确认其状态为 "OK" 后方可调用。

### 官方 Agent
套件内置多个场景化 Agent，部分仅支持 WebSocket/AOQ 链路：
*   **新闻电台**：支持科技、娱乐等频道，用户可打断播报参与讨论。
*   **语音翻译**：支持中英日韩等多语种实时同传。**注意**：仅在 `duplex` 模式下可用，且需持续上传音频 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。
*   **拍照问答**：自动识别意图并下发拍照指令，客户端需在 `Listening` 状态下上传图片。
*   **视频通话/极速视频通话**：支持实时分析画面。极速视频通话基于千问-Omni，响应更快但不支持指令和插件，且仅限 `duplex` 模式。

### 插件与扩展
*   **插件类型**：支持推荐插件（天气、股价等，默认启用）、插件广场插件及自定义插件。
*   **调用方式**：自定义插件需通过 `biz_params.user_defined_params` 透传参数，Key 为插件 Code，Value 为参数对象 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。
*   **三方语音集成**：若需替换内置 ASR/TTS，可使用三方语音识别结果通过 `RequestToRespond` (type=prompt) 发起对话，并将返回文本送入三方 TTS 合成 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

## 关键参数说明

### WebSocket Start 消息参数
*   `upstream.mode`: 决定音频上传策略。
    *   `tap2talk` / `duplex`: 客户端需持续上传音频（建议每 100ms 一次）。
    *   `push2talk`: 需显式发送 `SendSpeech` 和 `StopSpeech` 控制录音起止。
*   `parameters.upstream.sample_rate`: 采样率，影响 PCM 数据大小计算。
*   `parameters.upstream.vocabulary_id`: 指定热词表 ID，覆盖控制台配置 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### HTTP Request 参数
*   `model`: 固定为 `"multimodal-dialog"`。
*   `input.app_id`: 必填，[多模态交互](../concepts/multimodal-interaction.md)应用 ID。
*   `input.text`: 必填，待处理文本。部分 Agent 允许为空字符串，依赖 `images` 或 `biz_params`。
*   `parameters.client_info`: 必填，包含 `user_id`（最大 36 字符）、`device.uuid` 等信息。
*   `parameters.images`: 可选，支持 `base64` 或 `url` 格式的图片输入。

### 响应结构 (extra_info)
服务端通过 `RespondingContent` 事件返回结果，`payload.output.extra_info` 包含：
*   `commands`: JSON 字符串，包含 Agent 下发的具体指令（如 `visual_qa`, `open_videochat`）。
*   `tool_calls`: 插件或技能调用的函数名及参数。
*   `agent_info`: 智能体上下文信息，包括 `domain` 和 `intent` [多模态对话结果 extra\_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

## 限制与注意事项

> **注意**：
> 1. **API Key 安全**：严禁在客户端代码中硬编码 API Key。建议服务端生成临时 Token 下发给客户端使用。
> 2. **超时机制**：WebSocket 连接若超过 1 分钟无交互会触发 `RequestTimeOut` 错误。需定期发送心跳消息（HeartBeat）保持连接活跃 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。
> 3. **音频格式**：上传音频需满足 16bit、单声道、Little-endian PCM 编码。若使用 Opus 格式，需设置 `format` 为 `raw-opus`。
> 4. **视频截图频率**：视频通话类 Agent 建议每秒上传 2 张截图（约 500ms 间隔），图像大小不超过 180KB，分辨率建议 720p 或 480p。
> 5. **[长期记忆](../concepts/long-term-memory.md)**：需在应用配置中开启开关。通过 OpenAPI (`sfmmultimodalapp.cn-beijing.aliyuncs.com`) 可自定义用户画像（Profile）挖掘策略，配置后即时生效并覆盖默认策略 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)


