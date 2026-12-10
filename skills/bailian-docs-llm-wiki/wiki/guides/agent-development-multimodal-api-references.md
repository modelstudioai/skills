# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP-SSE 三种接入协议，用于与已配置的多模态应用进行实时音视频或文本/图片交互。本文汇总各协议的接入方式、核心参数、官方 Agent 与插件调用、热词与长期记忆管理接口，以及常见错误码，供开发者集成时查阅。完整入口见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 协议选型与支持能力

| 协议 | 适用场景 | 输入形式 | 说明 |
| --- | --- | --- | --- |
| WebSocket | 实时语音/视频对话（首选） | PCM/Opus 音频 + JSON 指令 | 全双工、低延迟，详见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) |
| AOQ | 移动端/嵌入式实时音视频 | 媒体轨（Audio/Video）+ Data 轨事件 | 通过 SDK 建连，复用 WebSocket 的 Start/Stop 指令语义 |
| HTTP-SSE | 纯文本或图片问答 | JSON 请求体 | 无实时音频链路，功能受限 |

### 语音识别（ASR）可选模型

Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、千问3-ASR-Flash-Realtime（`qwen3-asr-flash-realtime`）、多模态交互轻量版 ASR（`AppSpecificASR-Realtime`）。

### 语音合成（TTS）可选模型

CosyVoice v2 / v3-flash / v3-plus / v3.5-flash / v3.5-plus、Qwen-Audio-3.0-TTS-Plus / Flash、千问3-TTS（`qwen3-tts`、`qwen3-tts-instruct`、`qwen3-tts-vd` 声音设计、`qwen3-tts-vc` 声音复刻）、Sambert、轻量版 `AppSpecificTTS`。音色列表在控制台选择模型后于体验区右上角查看；使用复刻音色前需确认其状态为 `OK`。

> **注意**：HTTP 协议不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。需要这些能力时必须走 WebSocket 或 AOQ 链路。

## 鉴权与服务地址

所有链路均使用百炼 API Key，建议配置到环境变量而非硬编码。客户端直连场景应由业务服务端签发临时 Token 下发给客户端，避免 API Key 泄露。

- WebSocket：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`，握手时在 HTTP Header 携带 `Authorization: Bearer your_api_key`。TLS 需 1.2 及以上、开启 SNI，RTOS/旧版 Linux 需配置 GlobalSign Root CA - R46 证书。
- HTTP：`https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`，Header 必须包含 `X-DashScope-SSE: enable` 和 `Authorization`。
- AOQ：由 AppServer 向 `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog` 发起 POST，附带 `x-dashscope-rtc-transport: moq`，将返回的 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash` 映射为 SDK 的 `AoqConnectConfig` 字段。可传 `clientIp` 帮助网关选择 Relay 节点；仅当请求指定 `tokenExpiresInSecs` 时响应才返回 `sidExpiresInSecs`（建连 Token 有效期，非会话时长）。接入细节见 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。

> **注意**：错误码文档指出多模态交互目前只支持从**默认业务空间**调用，使用其他业务空间的 API Key 会返回 `Model.AccessDenied`；而 AOQ 文档要求传入工作空间 ID 并按业务空间接入域名请求凭证。集成前请以实际账号开通情况验证，必要时联系平台确认业务空间限制是否已放开。

## WebSocket 关键流程与参数

1. 建连后发送 `Start` 指令，收到 `Started` 表示会话创建成功。
2. **禁止在 `Started` 后立即发音频**，必须等到 `DialogStateChanged` 且 `state` 为 `Listening` 才开始上行。
3. 结束时发送 `Stop`，收到 `Stopped` 后释放资源。

文本消息统一由 `header` + `payload` 组成，`header.task_id` 为客户端生成的连接唯一标识（建议 36 位 UUID）。二进制消息仅承载音频。

### 上行音频要求

- 格式：16bit、单声道、有符号、little-endian PCM；采样率由 `parameters.upstream.sample_rate` 决定。可编码为 Opus 并设置上传格式 `raw-opus` 以节省带宽。
- `upstream.mode`：
  - `tap2talk` / `duplex`：持续上传，服务端做 VAD。建议每 100ms 一包，字节数 = `采样率 × 位深/8 × 间隔ms / 1000`（16kHz/16bit/100ms → 3200 字节）。
  - `push2talk`：用 `SendSpeech` / `StopSpeech` 标记录音起止，发送 `SendSpeech` 后须立即上传音频。

### 下行音频

16bit 单声道，采样率与编码由 `Start` 定义；下发前后分别有 `RespondingStarted` / `RespondingEnded` 事件，客户端播放完成后需上报 `LocalRespondingEnded`。

### 保活

网关要求持续通信，超过 1 分钟无交互会触发 `ResponseTimeout`。空闲时定期发送 `HeartBeat`，服务端会回应心跳。

## HTTP 请求参数

请求体固定 `model: "multimodal-dialog"`，`input.directive: "Request"`。

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `input.app_id` | 是 | 控制台"我的应用"中的应用 ID |
| `input.text` | 是 | 待处理文本；部分 Agent 允许为空串，改由 `images` / `biz_params` 驱动 |
| `input.dialog_id` | 否 | 不传即新会话，服务端生成并下发；续聊时回传该值（36 字符） |
| `parameters.client_info.user_id` | 是 | 终端用户 ID，≤36 字符 |
| `parameters.client_info.device.uuid` | 否 | 设备唯一 ID，≤40 字符 |
| `parameters.client_info.network.ip` / `location.*` | 否 | 公网 IP、经纬度、城市名 |
| `parameters.history[]` | 否 | `role`（仅 `user`/`assistant`，不支持 `system`）+ `content`，会覆盖服务端维护的历史 |
| `parameters.images[]` | 否 | `type` 为 `base64` 或 `url`，`value` 为对应内容 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传给 Agent/插件）、`user_prompt_params`、`user_query_params` |

响应为 SSE 流式的 `RespondingContent` 事件，字段含义见下文。完整参数表见 [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

## 官方 Agent 调用要点

各 Agent 的启动/退出多通过语音意图触发，服务端在 `RespondingContent.output.extra_info.commands` 中下发指令，客户端据此执行。详细配置见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。

- **新闻电台**：`biz_params.user_defined_params.news_radio.podcast_channel` 取 `technology` / `entertainment` / `social`；节目名与两位主播音色在控制台配置。
- **语音翻译**：仅 `duplex` 模式，全程持续上传音频。参数 `modelName`（当前仅 `gummy`）、`sourceLanguage`、`translationLanguages`（列表但目前只支持一个目标语种）。中/英结果用指定音色播报，日/韩用系统默认音色。
- **拍照问答**：服务端下发 `visual_qa` 指令，客户端等状态回到 `Listening` 后用 `RequestToRespond`（`type: "prompt"`）携带 `parameters.images` 上传照片。
- **视频通话**：进入/退出通过 `biz_params.videos[].action` 为 `connect` / `exit`（`type: "voicechat_video_channel"`）。进入后每 500ms 用 `UpdateInfo` 上传一张截图，建议 720p/480p JPEG、≤180KB，base64 直填，每条指令仅一张图。意图指令为 `open_videochat` / `quit_videochat`。
- **极速视频通话**：基于千问-Omni，仅多模态应用的 `duplex` 模式，响应更快但只支持闲聊，不支持指令与插件。指令为 `send_video_stream` / `stop_video_stream`。

> **注意**：视频截图频率在文档中同时表述为"建议每秒 2 张"和"每隔 500ms 上传一张"，两者一致；但请严格按每条指令一张图的限制实现，不要批量塞入多张图片。

## 三方语音模型替换

若内置 ASR/TTS 的语种或音色不满足需求，可用三方服务替换：三方 ASR 得到完整识别文本后，在 `Listening` 状态下调用 `requestToRespond("prompt", text, params)` 送入对话链路；若当前非 `Listening`，先调用 `Interrupt` 打断播报。输出侧可配置为仅返回文本，再交给三方 TTS 合成。推荐两侧都走流式（多模态文本片段流式送 TTS、TTS 流式返回音频）以降低端到端延迟。引入三方模型可能增加整体延迟，需实测。参见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

## 插件调用

支持推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等，默认启用且 SDK 已集成）、插件广场插件和自定义插件。自定义插件必须完成"创建插件"和"创建工具"两步并发布，否则在多模态控制台无法选中。

调用参数结构：

```json
{
  "biz_params": {
    "user_defined_params": {
      "${your_plugin_code}": { "article_index": 2 }
    }
  }
}
```

`your_plugin_code` 为工具 ID。Java/Android、Python、Swift 的构造示例见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

## 解析 extra_info

`RespondingContent` 主要字段：`dialog_id`、`round_id`、`llm_request_id`、`text`（对外输出文本，流式全量）、`spoken`（用于 TTS 的文本，流式全量）、`finished`、`extra_info`。

`extra_info` 包含三类内容：

- `commands`：**JSON 字符串，需二次解析**。元素含 `name`、`params[]`（`name`/`value`/`normValue`）、可选 `command_request_id`、`intent_infos[]`（`domain`/`intent`）。
- `agent_info`：`device.device_id`、`round`（进入 Agent 后的轮次）、`intent_infos[]`（`domain` 即 Agent ID）。
- `tool_calls`：插件/语音应用技能结果，`type` 固定 `FUNCTION`，`function.name` 为工具函数名，`function.arguments` 为参数。

技能回复方式在控制台可选"根据执行情况回复"或"自动回复"。选择前者时下发结果带 `command_request_id`，端侧执行后通过 `biz_params.command_results[]` 回传：

```json
[{
  "command_request_id": "xxxx",
  "invoke_result": {
    "content": { "type": "text", "text": "成功打开" },
    "structuredContent": { "success": true }
  }
}]
```

字段全表见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

## 热词管理 OpenAPI

产品 `MultimodalDialog`，版本 `2025-09-03`，Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`。使用 AccessKey 鉴权，RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建多模态应用的账号属于同一阿里云主账号。

支持 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，词条结构为 `{"text": "张三", "lang": "zh", "type": "contact_name"}`。创建成功返回 `vocabularyId`。

在对话中生效的方式：`Start` 指令的 `parameters.upstream.vocabulary_id` 指定热词 ID，**该参数会覆盖控制台的热词配置**。详见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

## 长期记忆开放接口

先在应用配置中开启长期记忆开关；默认启用通用记忆策略（个人信息、兴趣爱好、近期行为），按 `userId` 维度存储并自动召回。通过 API 自定义后即时生效并覆盖默认策略。

- Endpoint：`sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region `cn-beijing`
- SDK：Java `com.aliyun:sfmmultimodalapp20250909`、Python `alibabacloud-sfmmultimodalapp20250909`
- 权限：RAM 账号需 `AliyunSFMMultiModalAppFullAcces`，且在百炼拥有对应工作空间权限
- 公共入参：`workspaceId`、`appId`、`userDefinedId`（用户级配置时使用）
- 画像接口：`CreateProfile` / `UpdateProfile` / `DeleteProfile` / `QueryProfile` / `QueryUserProfile`，另有 `QueryMemoryConfig` 查询策略

`attributes[].name` 应在语义上唯一，避免同时定义"姓名/名称/名字"这类近义属性，否则影响抽取效果；`immutable=true` 时 `defaultValue` 必填。`UpdateProfile` 通过 `attributesOperations[].op`（`add`/`update`/`delete`）增删改属性，`update`/`delete` 必须传 `attributeId`。完整接口见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python 安装命令使用了内网 PyPI 源（`yum.tbsite.net`），外部环境不可达，请改用公共 PyPI 源安装同名包。另外 RAM 策略名在原文写作 `AliyunSFMMultiModalAppFullAcces`（疑似缺尾字母 s），授权时以 RAM 控制台实际策略名为准。

## 常见错误码速查

错误分两类：`header.error_code`（建连失败）与 `header.status_code` / `payload.output.error_code`（会话中错误）。除 425 外，多数会话错误会导致连接断开。

| 码 | 含义 | 处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | 未开通百炼服务 | 前往模型广场开通 |
| `Model.AccessDenied` | 非默认业务空间 | 改用默认业务空间 API Key |
| `ResponseTimeout` | 超 1 分钟无交互 | 定期发送 `HeartBeat` |
| 421 `InvalidParameter` | 参数取值错误（如 `RequestToRespond.type` 非 `transcript`/`prompt`） | 按 `status_message` 修正 |
| 422 `DirectiveNotSupported` | 指令名不支持 | 核对协议中的指令列表 |
| 432 `AppConfigError` | 应用配置获取异常 | 按提示修改配置 |
| 433 `BillingAuthError` | 未开通多模态交互服务 | 开通或换账号 |
| 444 `ClientAudioTimeout` | 长时间收不到上行音频 | duplex 持续上传；tap2talk 在 `Listening` 后立即上传；push2talk 在 `SendSpeech` 后立即上传至 `StopSpeech` |
| 449 `TooManyInterrupt` | 短时间过多 `RequestToRespond`/`RequestToSpeak` | 排查客户端打断逻辑 |
| 424 `AudioFormatError` | 音频格式不合规 | 检查 PCM/Opus 编码与采样率 |
| 425 `NoInputAudioError` | 无有效音频（**连接不断开**，错误码在 payload） | 补发正确音频 |
| 426 `InvalidTtsVoice` | 音色取值非法 | 核对所选 TTS 模型的音色列表 |

完整列表见 [多模态交互套件-错误码](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/mult

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)


