# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP 三种接入协议，支持实时音视频对话、文本/图片问答及 Agent 调用。开发者可通过 API Key 鉴权，结合官方 Agent、插件及长期记忆接口，构建具备语音识别、合成及视觉理解能力的智能应用。

## 支持的接入协议与模型能力

根据业务场景对实时性、带宽及功能的需求，可选择不同的通信协议：

*   **WebSocket 协议**：首选方案，延迟低且资源占用少，支持全双工实时音视频交互。需遵循严格的时序控制，即收到 `DialogStateChanged` 且状态为 `Listening` 后方可发送音频 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)。
*   **AOQ 协议**：基于 SDK 建立连接，通过媒体轨传输音视频，Data 轨收发会话事件。适用于需要精细控制媒体轨道及连接凭证管理的场景 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。
*   **HTTP 协议**：仅支持纯文本或图片的 SSE（Server-Sent Events）流式返回。**注意**：HTTP 协议不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译等特定 Agent [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

在语音交互方面，系统集成了多种 ASR（如 Paraformer, Qwen-Audio-3.0-ASR）和 TTS（如 CosyVoice-v2/v3, Sambert）模型，并支持热词管理以提升识别准确率 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 关键参数配置

### 通用鉴权与服务地址
所有协议均需在 Header 中携带 `Authorization: Bearer your_api_key`。建议通过环境变量配置 API Key，客户端场景推荐使用服务端下发的临时 Token 以保障安全。

### WebSocket/AOQ 核心参数
*   **task_id**：客户端生成的唯一标识（建议 UUID），用于链路追踪。
*   **upstream.mode**：决定音频上传策略。
    *   `tap2talk` / `duplex`：需持续上传音频，服务端自动检测 VAD。建议每 100ms 上传一次 PCM 数据。
    *   `push2talk`：需显式发送 `SendSpeech` 和 `StopSpeech` 指令控制录音起止。
*   **音频格式**：上行通常为 16bit、单声道、Little-endian PCM；下行同为 16bit 单声道，采样率由 Start 消息定义。

### HTTP 请求参数
*   **model**：固定为 `"multimodal-dialog"`。
*   **input.app_id**：必填，多模态交互应用 ID。
*   **parameters.client_info**：必填，包含 `user_id`（终端用户唯一标识）、`device.uuid` 等信息。
*   **parameters.images**：可选，支持 `base64` 或 `url` 类型的图片输入，用于视觉问答。

## 使用方式与扩展功能

### 调用官方 Agent
套件内置新闻电台、语音翻译、拍照问答、视频通话等 Agent。部分 Agent（如语音翻译、极速视频通话）仅在 WebSocket/AOQ 的 `duplex` 模式下可用，且要求持续上传音频 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。
*   **配置方式**：通过 `Start` 消息中的 `payload.biz_params.user_defined_params` 传递特定参数（如翻译语种、电台频道）。
*   **触发方式**：通常通过自然语言指令（如“进入新闻电台”）触发，或在代码中直接构造 `RequestToRespond` 指令。

### 插件集成
支持推荐插件（天气、股价等）、插件广场插件及自定义插件。自定义插件需确保在控制台完成“创建工具”并“发布”。调用时通过 `biz_params.user_defined_params` 透传插件所需变量 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

### 三方语音模型替换
若内置 ASR/TTS 不满足需求，可接入第三方语音服务。流程为：使用三方 ASR 结果通过 `requestToRespond` (type="prompt") 发起对话；获取服务端返回的文本后，调用三方 TTS 进行合成。建议三方 TTS 支持流式合成以降低延迟 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

### 长期记忆管理
开启长期记忆后，系统默认按 `userid` 维度存储用户画像。可通过 OpenAPI (`sfmmultimodalapp.cn-beijing.aliyuncs.com`) 自定义 Profile Schema，实现用户信息的增删改查及策略覆盖 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

## 限制与注意事项

1.  **业务空间限制**：目前多模态交互仅支持从**默认业务空间**调用，非默认空间会导致 `Model.AccessDenied` 错误 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。
2.  **心跳机制**：WebSocket 连接若超过 1 分钟无交互会超时断开。在无交互期间，客户端应定期发送 HeartBeat 消息保持连接活跃。
3.  **TLS 配置**：RTOS 或旧版 Linux 系统建立 WSS 连接时，必须启用 TLS 1.2+、SNI，并配置 GlobalSign Root CA - R46 证书。
4.  **视频通话频率**：视频通话 Agent 建议每秒上传 2 张截图（720p/480p JPEG，<180KB），每条指令仅允许传输一张图片。
5.  **错误处理**：遇到 `421-InvalidParameter` 等错误时连接通常会断开，需检查 `RequestToRespond` 的 `type` 字段（仅限 `transcript` 或 `prompt`）及其他参数合法性。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)


