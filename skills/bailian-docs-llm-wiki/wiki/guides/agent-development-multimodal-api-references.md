# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ、HTTP 三种接入协议，用于与多模态应用进行实时音视频对话或以文本/图片方式提交请求。本页汇总各协议的适用场景、支持的语音模型与官方 Agent、关键请求参数、扩展接口（插件、热词、长期记忆）以及常见限制与错误码，便于开发者快速选型与联调。完整入口见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 一、接入协议选型

| 协议 | 服务地址 / 入口 | 适用场景 | 说明 |
| --- | --- | --- | --- |
| WebSocket | `wss://dashscope.aliyuncs.com/api-ws/v1/inference` | 实时语音/音视频交互，首选方案 | 全双工、低延迟，二进制帧传音频，文本帧传 JSON 指令与事件 |
| AOQ | `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog` 获取凭证 | 移动端/嵌入式实时音视频 | 音视频走媒体轨，指令与事件走 Data 轨 |
| HTTP (SSE) | `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | 纯文本或图片问答 | 必须携带 `X-DashScope-SSE: enable`，功能受限 |

三种协议均使用 `Authorization: Bearer your_api_key` 鉴权。API Key 应配置到环境变量，不要硬编码；客户端场景建议由服务端换取临时 Token 后下发。协议细节见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)、[AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) 与 [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

> **注意**：[多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) 中 `Model.AccessDenied` 说明"目前多模态交互只支持从默认业务空间调用"，而 AOQ 文档要求使用"应用所在业务空间的接入域名"。若使用非默认业务空间出现建连失败，请优先按默认业务空间的 API Key 验证。

## 二、支持的模型与功能

### 语音识别（ASR）
Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、qwen3-asr-flash-realtime、AppSpecificASR-Realtime（轻量版）。

### 语音合成（TTS）
- CosyVoice 系列：`cosyvoice-v2`、`cosyvoice-v3-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3.5-plus`
- Qwen-Audio 系列：`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-tts-flash`
- 千问 3 系列：`qwen3-tts`、`qwen3-tts-instruct`、`qwen3-tts-vd`（声音设计）、`qwen3-tts-vc`（声音复刻）
- `sambert`、`AppSpecificTTS`（轻量版）

音色列表在控制台选择模型后于语音交互体验区查看；Sambert 音色需去掉前缀 `sambert-` 与后缀 `-v1` 后作为 `voice` 取值。使用复刻音色前须确认其状态为 `OK`。

### 官方 Agent
详见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。

| Agent | 触发方式 | 关键约束 |
| --- | --- | --- |
| 新闻电台 | 语音说"进入新闻电台" | 仅多模态交互应用；`podcast_channel` 取 technology/entertainment/social |
| 语音翻译 | "打开语音翻译" | 仅 `duplex` 模式，须持续上传音频；模型仅支持 `gummy` |
| 拍照问答 | 识别到理解画面意图后服务端下发 `visual_qa` | 客户端等状态回到 `Listening` 后再上传图片 |
| 视频通话 | `RequestToRespond` + `biz_params.videos.action=connect` | 每 500ms 通过 `UpdateInfo` 上传一张截图 |
| 极速视频通话 | 自定义启动指令，下发 `send_video_stream` | 基于千问-Omni，仅 duplex；只支持闲聊，不支持指令与插件 |
| 儿童故事 | 语音点播 | 支持中途打断、问答与续改写 |

## 三、关键参数

### HTTP 请求体（`model` 固定为 `multimodal-dialog`）

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `input.directive` | 是 | 固定 `Request` |
| `input.app_id` | 是 | 控制台"我的应用"中的应用 ID |
| `input.dialog_id` | 否 | 不传即新会话；续聊时回传服务端下发的 36 位 ID |
| `input.text` | 是 | 待处理文本；部分 Agent 场景可为空串，靠 `images`/`biz_params` 驱动 |
| `parameters.client_info` | 是 | `user_id`（必填，≤36 字符）、`device.uuid`（≤40 字符）、`network.ip`、`location.{latitude,longitude,city_name}` |
| `parameters.images` | 否 | 每项含 `type`（`base64`/`url`）与 `value`，仅多模态应用支持 |
| `parameters.history` | 否 | 仅 `role=user/assistant`，不支持 `system`；会覆盖服务端默认历史 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传 Agent/插件）、`user_prompt_params`、`user_query_params` |

### WebSocket 关键约定
- `header.task_id`：客户端生成，建议 36 位 UUID，用于全链路追踪。
- 上行音频：16bit、单声道、有符号、little-endian PCM；采样率由 `Start.parameters.upstream.sample_rate` 指定；可编码为 Opus 并设置格式 `raw-opus` 降低带宽。
- 上传节奏：`tap2talk`/`duplex` 建议每 100ms 一包，字节数 = 采样率 × 位深/8 × 间隔(ms)/1000（16kHz/16bit/100ms → 3200 字节）；`push2talk` 需用 `SendSpeech`/`StopSpeech` 界定边界。
- 热词：`Start.parameters.upstream.vocabulary_id` 会覆盖管控台热词配置。
- 视频截图：720p 或 480p JPEG，单张 ≤180KB，base64 直接放入 `parameters.images`，每条指令仅一张。

## 四、典型调用流程

1. **建连**：WebSocket 握手携带 API Key；AOQ 由 AppServer 请求临时凭证（`x-dashscope-rtc-transport: moq`），把 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`workspaceIdHash` 映射为 SDK 的 `AoqConnectConfig`。
2. **启动会话**：发送 `Start`，收到 `Started` **不代表可以发音频**。
3. **等待就绪**：必须等到 `DialogStateChanged` 且 `state=Listening` 后才开始上行音频。
4. **交互**：按 Input Message 发指令（`RequestToRespond`、`UpdateInfo`、`Interrupt` 等），按 Output Message 解析事件；下行音频前后有 `RespondingStarted`/`RespondingEnded`，播放完成需上报 `LocalRespondingEnded`。
5. **结束**：发送 `Stop`，收到 `Stopped` 后停止采集播放并断连。

`RequestToRespond.type` 仅支持 `transcript`（直接转语音）与 `prompt`（送大模型），取值错误会触发 421 并断连。

### 结果解析：extra_info
`RespondingContent` 中 `text` 为对外文本、`spoken` 为合成用文本，均为流式全量输出。扩展字段见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)：

- `commands`：**JSON 字符串，需二次解析**，含 `name`、`params[]`、`command_request_id`、`intent_infos[]`。
- `agent_info`：`device.device_id`、`round`（进入 Agent 后的轮次）、`intent_infos`。
- `tool_calls`：插件/语音应用技能调用结果，`type` 固定 `FUNCTION`。

端侧执行完指令后，通过 `biz_params.command_results[]` 回传 `command_request_id` 与 `invoke_result.structuredContent.success`，服务端据此生成回复（管控台可选"根据执行情况回复"或"自动回复"）。

## 五、扩展接口

### 插件
支持推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等，默认启用）、插件广场插件与自定义插件。推荐插件 SDK 已集成无需调用；其余通过 `biz_params.user_defined_params.${your_plugin_code}` 传参。自定义插件必须完成【创建插件】和【创建工具】并发布，否则控制台无法选中。参见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

### 三方语音模型
可用三方 ASR 结果以 `type=prompt` 的 `RequestToRespond` 请求对话（非 Listening 状态需先 `Interrupt`），并将输出设为纯文本后交由三方 TTS 合成。建议三方 TTS 支持流式合成以降低端到端延迟。参见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

### 热词管理 OpenAPI
Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`，通过 `action` 区分 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，词项含 `text`、`lang`、`type`。RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建应用的账号同属一个主账号。参见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆
Endpoint `sfmmultimodalapp.cn-beijing.aliyuncs.com`（Region `cn-beijing`），SDK `sfmmultimodalapp20250909`。需先在应用配置中开启长期记忆开关，默认按 `user_id` 维度存储并自动召回；接口配置即时生效并覆盖默认策略。提供 `CreateProfile`/`UpdateProfile`/`DeleteProfile`/`QueryProfile`/`QueryUserProfile`/`QueryMemoryConfig` 等，公共入参为 `workspaceId`、`appId`、`userDefinedId`。属性 `name` 应语义唯一（避免"姓名/名称/名字"并存），`immutable=true` 时 `defaultValue` 必填。参见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python 安装命令使用了内网源 `yum.tbsite.net`，公网环境不可用，请改用公共 PyPI 安装 `alibabacloud-sfmmultimodalapp20250909`；文中权限策略名写作 `AliyunSFMMultiModalAppFullAcces`，疑为 `AliyunSFMMultiModalAppFullAccess` 的笔误，以 RAM 控制台实际策略名为准。

## 六、限制与注意事项

- **HTTP 协议能力受限**：不支持纯视觉应用；不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。需要这些能力必须走 WebSocket 或 AOQ。
- **模式约束**：语音翻译与极速视频通话仅支持 `duplex`，且无论用户是否说话都必须持续上传音频。
- **状态机约束**：收到 `Started` 后禁止立即发音频；拍照问答、视频通话进入/退出等指令均需等到 `Listening` 后再执行。
- **保活**：网关要求持续通信，超过 1 分钟无交互会超时；空闲时定期发送 `HeartBeat`。
- **TLS 环境**：RTOS/旧版 Linux 需 TLS 1.2+、开启 SNI、配置 GlobalSign Root CA - R46 证书。
- **AOQ Token 有效期**：仅当请求指定 `tokenExpiresInSecs` 时响应才返回 `sidExpiresInSecs`，它表示建连 Token 有效期，**不是会话时长**。

> **注意**：语音翻译参数在文档中同时出现 `sourceLanguage`（表格与示例）与 `source_language`（正文描述），实际以示例中的驼峰写法为准；`translationLanguages` 虽为列表，但目前仅支持传入一个目标语种。

## 七、常见错误码速查

| 错误码 | 位置 | 原因与处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | header | 未开通百炼服务，前往模型广场开通 |
| `Model.AccessDenied` | header | 业务空间非默认，改用默认业务空间 API Key |
| `ResponseTimeout` | header | 超过 1 分钟无交互，发送 HeartBeat 保活 |
| 421 `InvalidParameter` | header | 参数取值错误（如 `type` 非 transcript/[prompt](prompt.md)），断连 |
| 422 `DirectiveNotSupported` | header | 指令名不支持，断连 |
| 423 / 432 `AppConfigError` | header | 应用配置获取异常，按 `status_message` 修正 |
| 433 `BillingAuthError` | header | 账号未开通多模态交互服务 |
| 444 `ClientAudioTimeout` | header | 长时间无上行音频，按模式要求持续送音频 |
| 449 `TooManyInterrupt` | header | 短时间过多 `RequestToRespond`/`RequestToSpeak`，排查调用逻辑 |
| 424 `AudioFormatError` | header | 音频格式不合规，ASR 无法解码 |
| 425 `NoInputAudioError` | payload | 无有效音频输入，**连接不断开** |

> **注意**：错误码文档中"RequestTimeOut"小节标题与实际返回的 `error_code: ResponseTimeout` 不一致，请以报文中的 `ResponseTimeout` 为准做判断；425 场景下 `header.status_code` 为 200，真实错误码在 `payload.output.error_code`，客户端需分别解析 header 与 payload 两处错误字段。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)


