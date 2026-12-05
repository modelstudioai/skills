# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP-SSE 三种接入协议，支持实时音视频对话、文本/图片问答、官方 Agent 调用、插件扩展与长期记忆管理。本页汇总各协议的接入方式、关键参数、能力边界与常见错误处理，供开发者快速定位所需接口。完整接口清单见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 一、协议选型

| 协议 | 服务地址 | 适用场景 |
| --- | --- | --- |
| WebSocket | `wss://dashscope.aliyuncs.com/api-ws/v1/inference` | 实时语音/视频交互，延迟低、资源占用少，首选方案 |
| AOQ | `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog` | 通过 SDK 建立媒体轨 + Data 轨，适合移动端/嵌入式音视频链路 |
| HTTP-SSE | `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | 纯文本或图片单次请求，服务端流式返回 |

- WebSocket 全双工通信，音频走二进制帧、指令走 JSON 文本帧，详见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)。
- AOQ 需先由 AppServer 换取临时连接凭证（`aoqTokenForClient`、`sid`、`certFingerprint`、`relayEndpoints`、`workspaceIdHash`），再由客户端 SDK 建连；会话指令仍复用 WebSocket 的 Start/Stop 协议，见 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。
- HTTP 请求头必须带 `X-DashScope-SSE: enable`，否则不会以 SSE 返回。

> **注意**：HTTP 协议不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。需要这些能力时必须走 WebSocket 或 AOQ。

## 二、鉴权与安全

- 所有协议均使用 `Authorization: Bearer <API_KEY>`，WebSocket 在握手（HTTP Upgrade）阶段携带。
- API Key 应配置到环境变量，禁止硬编码。
- 客户端直连场景建议由服务端签发临时 Token 下发给端侧，避免 Key 泄露。
- AOQ 的 API Key 只保留在 AppServer，客户端仅拿到有时效的连接凭证；`tokenExpiresInSecs` 表示建连 Token 有效期，不是会话时长。

> **注意**：多模态交互目前只支持从**默认业务空间**调用，使用非默认空间的 API Key 会返回 `Model.AccessDenied`。而 AOQ 获取凭证时又要求填写应用所在业务空间的接入域名，两处口径存在差异，实际部署请以错误码文档为准并优先使用默认空间。

## 三、支持的模型与功能

### 语音识别（ASR）
Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、qwen3-asr-flash-realtime，以及轻量版 AppSpecificASR-Realtime。

### 语音合成（TTS）
CosyVoice v2 / v3-flash / v3-plus / v3.5-flash / v3.5-plus、Qwen-Audio-3.0-TTS-Plus / Flash、qwen3-tts、qwen3-tts-instruct、qwen3-tts-vd（声音设计）、qwen3-tts-vc（声音复刻）、Sambert，以及轻量版 AppSpecificTTS。音色列表在控制台选定模型后于体验区查看；使用复刻音色前需确认状态为 `OK`。

### 官方 Agent
新闻电台、语音翻译、拍照问答、视频通话、极速视频通话、儿童故事等，各自的入参与触发指令见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。要点：

- **语音翻译**：仅 duplex 模式，全程持续上传音频；`modelName` 固定 `gummy`，通过 `sourceLanguage` / `translationLanguages` 指定语种，目标语言当前只支持传一个。
- **视频通话 / 极速视频通话**：客户端每 500ms 通过 `UpdateInfo` 上传一张截图，建议 720p 或 480p JPEG，单张不超过 180KB，base64 直填、每条指令只能带一张图。极速版基于千问-Omni，响应更快但只支持闲聊，不支持指令与插件。
- **拍照问答**：服务端下发 `visual_qa` 指令后，客户端须等状态回到 `Listening` 再上传图片。

### 插件
分推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等，默认启用）、插件广场插件、自定义插件三类。自定义插件必须完成「创建插件」+「创建工具并发布」两步才能在控制台选中。调用方式统一为 `biz_params.user_defined_params.<plugin_code>.<param>`，参见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

### 三方语音替换
可用外部 ASR/TTS 替换内置能力：把三方识别文本以 `RequestToRespond`（`type=prompt`）送入对话链路，并将输出设为纯文本后交给三方 TTS 流式合成。注意需在 `Listening` 状态下发送，否则先 `Interrupt` 打断当前播报。详见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

## 四、关键参数

### HTTP 请求体

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 固定 `multimodal-dialog` |
| `input.directive` | 是 | `Request` |
| `input.app_id` | 是 | 控制台「我的应用」中的应用 ID |
| `input.dialog_id` | 否 | 不填为新对话，服务端生成并下发；续聊时回传 |
| `input.text` | 是 | 待处理文本；部分 Agent 可传空串，靠 images/biz_params 驱动 |
| `parameters.client_info` | 是 | `user_id`（≤36 字符）、`device.uuid`（≤40 字符）、`network.ip`、`location.latitude/longitude/city_name` |
| `parameters.history` | 否 | 自组织问答历史，会覆盖服务端默认历史并影响后续所有问答；role 仅支持 `user`/`assistant`，不支持 `system` |
| `parameters.images` | 否 | `type` 取 `base64` 或 `url`，`value` 为对应内容；仅多模态应用支持 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传 Agent/插件）、`user_prompt_params`（提示词变量）、`user_query_params`（对话变量） |

### WebSocket 消息约定

- 文本帧结构为 `header` + `payload`；`header.task_id` 由客户端生成，建议 36 位 UUID。
- **时序硬约束**：收到 `Started` 后**不得立即发音频**，必须等到 `DialogStateChanged` 且 `state=Listening` 才能开始上行。
- 上行音频：16bit、单声道、有符号、little-endian PCM；可改用 Opus 并设置格式为 `raw-opus` 降低带宽。
- 上传节奏：`tap2talk` / `duplex` 需持续上传，建议每 100ms 一包（16kHz/16bit 下为 3200 字节）；`push2talk` 需用 `SendSpeech` / `StopSpeech` 界定区间，发出 `SendSpeech` 后立即送音频。
- 下行音频前后分别有 `RespondingStarted` / `RespondingEnded`，播放完成后客户端须上报 `LocalRespondingEnded`。
- RTOS 或旧版 Linux 需 TLS ≥ 1.2、开启 SNI、配置 GlobalSign Root CA - R46 证书。

### 结果解析：extra_info

`RespondingContent` 事件返回 `text`（对外文本）、`spoken`（合成用文本）、`finished`，均为流式全量输出。扩展字段 `extra_info` 包含：

- `commands`：**JSON 字符串，需二次解析**，承载 Agent/技能下发指令，含 `name`、`params[]`、`command_request_id`、`intent_infos[]`。
- `agent_info`：`device.device_id`、`round`（进入 Agent 后的轮次）、`intent_infos`（domain 即 Agent id）。
- `tool_calls`：插件/技能调用结果，`type` 一般为 `FUNCTION`。

若控制台技能配置为「根据执行情况回复」，端侧执行后需按 `command_request_id` 回传 `biz_params.command_results[]`，其中 `invoke_result.structuredContent.success` 标识成败。字段定义见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

> **注意**：`extra_info.commands` 在不同文档中示例形态不一致——有的直接给出 JSON 数组对象，有的给出转义后的字符串。以「JSON 字符串需二次解析」为准，解析前先判断类型，避免反序列化失败。

## 五、辅助 OpenAPI

### 热词管理
Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`，通过 `action` 区分 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，词条含 `text`、`lang`、`type`。RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建应用的账号同属一个主账号。创建后在 Start 指令的 `parameters.upstream.vocabulary_id` 指定，会**覆盖控制台热词配置**。详见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆
Endpoint `sfmmultimodalapp.cn-beijing.aliyuncs.com`（Region `cn-beijing`），SDK 为 `sfmmultimodalapp20250909`。需先在应用配置中开启长期记忆开关，默认按 `user_id` 维度存储个人信息、兴趣爱好、近期行为并自动召回。开放接口支持用户画像 schema 的 CreateProfile / UpdateProfile / DeleteProfile / QueryProfile 及 QueryUserProfile 数据查询，配置后即时生效并覆盖默认策略。属性 `name` 应语义唯一（如「姓名/名称/名字」不要同时出现），`immutable=true` 时 `defaultValue` 必填。RAM 需 `AliyunSFMMultiModalAppFullAcces` 权限并具备该工作空间访问权。详见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python SDK 安装命令指向内网源 `yum.tbsite.net`，公网环境不可用，请改用公共 PyPI 源安装 `alibabacloud-sfmmultimodalapp20250909`。此外该文档给出的权限名 `AliyunSFMMultiModalAppFullAcces` 疑似拼写截断，授权时请在 RAM 控制台核对实际策略名。

## 六、限制与常见错误

| 错误码 | 位置 | 原因与处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | header | 未开通百炼服务，前往模型广场开通 |
| `Model.AccessDenied` | header | 使用了非默认业务空间的 Key，改用默认空间 |
| `ResponseTimeout` | header | 超过 1 分钟无交互被网关断开，定期发送 `HeartBeat` 保活 |
| `421 InvalidParameter` | header | 参数取值错误，连接断开。`RequestToRespond.type` 只能是 `transcript`（直接转语音）或 `prompt`（送大模型） |
| `422 DirectiveNotSupported` | header | 指令名不在支持列表内 |
| `432 AppConfigError` | header | 应用配置获取异常，按 `status_message` 修正 |
| `433 BillingAuthError` | header | 账号未开通多模态交互服务 |
| `444 ClientAudioTimeout` | header | 长时间收不到上行音频，按各 mode 要求持续送音 |
| `449 TooManyInterrupt` | header | 短时间大量 `RequestToRespond`/`RequestToSpeak`，排查调用逻辑 |
| `424 AudioFormatError` | header | 音频格式不合规，ASR 无法解码 |
| `425 NoInputAudioError` | payload | 无有效音频输入，**连接不断开**，补送正确音频即可 |

完整列表见 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。

> **注意**：错误码文档中 `RequestTimeOut` 小节的标题与实际返回的 `error_code`（`ResponseTimeout`）不一致，做错误分支匹配时请以报文中的 `error_code` 字段为准。另需区分错误位置：出现在 `header` 的错误通常伴随断连，出现在 `payload.output` 的错误（如 425）不影响连接。

### 其他注意事项

- 传入 `parameters.history` 会覆盖服务端维护的历史，且影响后续所有轮次，谨慎使用。
- 视频类 Agent 的截图上传必须在状态切回 `Listening` 之后开始，退出时及时停止上传，否则易触发音频/参数类错误。
- 使用三方 TTS 时建议采用流式合成（分片送入、分片返回），可显著降低端到端延迟；引入三方语音本身可能增加整体时延，以实测为准。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)


