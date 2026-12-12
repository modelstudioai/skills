# agent development multimodal api references

百炼多模态交互开发套件（`multimodal-dialog`）提供实时音视频对话能力的 API 接入层，包含 WebSocket、AOQ、HTTP-SSE 三种链路，以及热词、长期记忆等管控 OpenAPI。本页汇总各链路的适用场景、鉴权方式、关键参数、消息时序与限制，便于开发者选型和排错。完整子文档索引见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 接入方式选型

| 链路 | 传输内容 | 适用场景 | 主要限制 |
| --- | --- | --- | --- |
| WebSocket | 二进制音频 + JSON 指令/事件 | 实时语音、视频通话，延迟低、资源占用少，**首选方案** | 需自行实现状态机与音频推送节奏 |
| AOQ | 媒体轨（Audio/Video）+ Data 轨（指令/事件） | 移动端/嵌入式 SDK 接入，需摄像头视频轨 | 需 AppServer 下发临时连接凭证 |
| HTTP-SSE | 纯文本或图片输入，SSE 流式文本输出 | 无音频链路、只需文本/图片问答 | 不支持纯视觉应用；不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent |

协议细节分别见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)、[AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)、[HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

## 服务地址与鉴权

- WebSocket：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`，握手（HTTP Upgrade）请求头携带 `Authorization: Bearer your_api_key`。
- HTTP：`https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`，除 `Authorization` 外**必须**带 `X-DashScope-SSE: enable`。
- AOQ：由 AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog`，请求头需带 `x-dashscope-rtc-transport: moq`；`{endpoint}` 为业务空间接入域名。可在 body 传 `clientIp` 供网关选择 Relay 接入点。

AOQ 网关响应字段到 SDK `AoqConnectConfig` 的映射：`aoqTokenForClient→token`、`sid→sid`、`clientRelayCertFingerprint→certFingerprint`、`clientRelayEndpoints→relayEndpoints`（逐项转换 `endpoint`/`port`/`route_index`）、`extraInfo.workspaceIdHash→workspaceIdHash`。仅当请求显式指定 `tokenExpiresInSecs` 时才返回 `sidExpiresInSecs`，它表示**建连 Token 有效期**，不是会话时长。

安全约定：API Key 只保存在服务端，通过环境变量注入；客户端场景由服务端换取临时鉴权 Token 后下发。

> **注意**：[多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) 中 `Model.AccessDenied` 说明"目前多模态交互只支持从默认业务空间调用"，而 AOQ 接入与长期记忆接口均以 `workspaceId`/业务空间接入域名组织调用。以默认业务空间的 API Key 为准，非默认空间调用前需确认该限制是否已放开。

## 支持的模型与能力

### 语音识别（ASR）
Paraformer 实时识别、FunASR 实时识别、`qwen-audio-3.0-asr-flash-streaming`、`qwen3-asr-flash-realtime`、轻量版 `AppSpecificASR-Realtime`。

### 语音合成（TTS）
`cosyvoice-v2`、`cosyvoice-v3-flash`/`v3-plus`、`cosyvoice-v3.5-flash`/`v3.5-plus`、`qwen-audio-3.0-tts-plus`/`-flash`、`qwen3-tts`、`qwen3-tts-instruct`、`qwen3-tts-vd`（声音设计）、`qwen3-tts-vc`（声音复刻）、`sambert`、轻量版 `AppSpecificTTS`。

音色取值以控制台所选模型的音色列表为准；Sambert 音色需去掉官方列表中的 `sambert-` 前缀与 `-v1` 后缀。使用复刻音色前必须确认其状态为 `OK`。

### 官方 Agent
新闻电台、语音翻译、拍照问答、视频通话、极速视频通话、儿童故事等，参数与触发方式见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。要点：

- **新闻电台**：`biz_params.user_defined_params.news_radio.podcast_channel` 取 `technology`/`entertainment`/`social`；节目名与双主播音色在控制台配置。
- **语音翻译**：仅 `duplex` 模式，全程持续上传音频；`modelName` 目前仅 `gummy`，`sourceLanguage` + `translationLanguages`（当前仅支持一个目标语种，值为 JSON 字符串如 `"[\"en\"]"`）。中/英目标语用指定音色播报，日/韩用系统默认音色。
- **拍照问答**：服务下发 `extra_info.commands` 中 `name=visual_qa`，客户端待状态回到 `Listening` 后用 `RequestToRespond` + `parameters.images` 上传照片。
- **视频通话**：`biz_params.videos[].action=connect|exit`，`type=voicechat_video_channel`；进入后每 500ms 通过 `UpdateInfo` 上传一张截图。
- **极速视频通话**：基于 Qwen-Omni，仅多模态应用 `duplex` 模式；只支持闲聊，**不支持任何指令与插件**；按 `send_video_stream`/`stop_video_stream` 指令启停截图上传。

### 插件
推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等）默认启用且 SDK 已集成，无需自行调用；插件广场插件与自定义插件需客户端透传参数，详见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)：

```json
{ "biz_params": { "user_defined_params": { "${your_plugin_code}": { "article_index": 2 } } } }
```

自定义插件必须完成【创建插件】+【创建工具】并**发布**，否则在多模态控制台无法选中。

### 三方语音替换
可用三方 ASR 文本结果驱动对话、并只取文本输出交给三方 TTS，见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。在 `Listening` 状态下发送 `RequestToRespond`，`type="prompt"`、`text` 为识别文本；非 `Listening` 需先 `Interrupt`。建议三方 TTS 支持流式合成，以匹配对话文本的流式输出。

> **注意**：三方语音文档中 Java 示例注释"第三个参数不能为 null"，而 Python 示例传入 `parameters=None`，二者相互矛盾；同时该文档使用 `requestToRespond` 小写开头，与协议指令名 `RequestToRespond` 不一致。实际以 WebSocket 协议中的指令拼写为准，参数对象建议显式构造空对象。

## 关键参数

### HTTP Request 请求体

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `model` | 是 | 固定 `multimodal-dialog` |
| `input.directive` | 是 | 固定 `Request` |
| `input.app_id` | 是 | 多模态应用 ID |
| `input.dialog_id` | 否 | 不传为新对话，服务端生成并下发；续聊时回传 |
| `input.text` | 是 | 待处理文本；部分 Agent 允许空串，改由 `images`/`biz_params` 驱动 |
| `parameters.client_info` | 是 | `user_id`（≤36 字符）、`device.uuid`（≤40 字符）、`network.ip`、`location.latitude/longitude/city_name` |
| `parameters.history` | 否 | 自组织问答历史，**覆盖服务端默认历史并影响后续所有问答**；`role` 仅 `user`/`assistant`，不支持 `system` |
| `parameters.images` | 否 | 每项 `type` 为 `base64`/`url`，`value` 为对应内容；仅多模态应用支持图片问答 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传 Agent/插件）、`user_prompt_params`（提示词变量）、`user_query_params`（对话变量） |

### WebSocket Start 常用参数

- `parameters.upstream.mode`：`tap2talk` / `duplex` / `push2talk`。
- `parameters.upstream.sample_rate`：上行采样率。
- `parameters.upstream.vocabulary_id`：热词表 ID，设置后**覆盖控制台热词配置**。
- `payload.biz_params`：与 HTTP 的 `biz_params` 语义一致，用于 Agent/插件透传。
- `header.task_id`：客户端生成，建议 36 位 UUID，用于全链路追踪。

### 音频与图像规格

- 上行音频：16bit、单声道、有符号、little-endian PCM；可编码为 Opus 并将上行格式设为 `raw-opus` 以省带宽。
- 推送节奏：`tap2talk`/`duplex` 持续上传，建议每 100ms 一包。字节数 = `采样率 × 位深/8 × 间隔ms / 1000`，16kHz/16bit/100ms 即 3200 字节。`push2talk` 由 `SendSpeech`/`StopSpeech` 界定，发出 `SendSpeech` 后须立即上传。
- 下行音频：16bit 单声道，采样率与编码由 Start 定义；`RespondingStarted`/`RespondingEnded` 界定下发，播放完成后客户端须上报 `LocalRespondingEnded`。
- 视频截图：建议 720p 或 480p JPEG，单张 ≤180KB，base64 直接放入 `parameters.images`，**每条指令仅一张**。

## 交互时序要点

1. 建连后发送 `Start`，收到 `Started` 表示会话创建成功。
2. **禁止**在 `Started` 后立即发送音频；必须等到 `DialogStateChanged` 且 `payload.output.state = Listening` 才可开启音频上行（AOQ 同样遵循此约束，先关闭媒体上行再建连）。
3. 按需发送 `RequestToRespond`（`type` 仅 `transcript` 直接转语音 / `prompt` 送大模型）、`UpdateInfo`、`Interrupt`、`SendSpeech`/`StopSpeech`。
4. 结束发送 `Stop`，收到 `Stopped` 后停止采集播放并断连、释放资源。
5. 网关要求持续通信，**超过 1 分钟无交互会超时**；空闲时定期发送 `HeartBeat`。

AOQ 场景下音视频走媒体轨、指令与事件走 Data 轨，指令构造与事件解析复用 WebSocket 协议定义。

## 结果解析：extra_info

`RespondingContent` 事件返回 `dialog_id`、`round_id`、`llm_request_id`、`text`（对外文本，流式全量）、`spoken`（合成用文本，流式全量）、`finished`，以及可选 `extra_info`：

- `commands`：多模态应用下发的端侧指令，含 `name`、`params[]`、`command_request_id`、`intent_infos[]`。
- `agent_info`：`intent_infos[]`（`domain` 为 Agent ID）、`device.device_id`、`round`（进入 Agent 后的轮次）。
- `tool_calls`：插件/语音应用技能调用结果，`type` 固定 `FUNCTION`，`function.name`/`function.arguments`。

技能配置为"根据执行情况回复"时，端侧执行后需回传 `biz_params.command_results[]`，以 `command_request_id` 为 key，`invoke_result.structuredContent.success` 表示成败，`invoke_result.content` 携带文本结果。字段定义见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

> **注意**：`extra_info.commands` 在实际报文中是**JSON 字符串**（需二次解析），但 extra_info 文档 1.1 小节示例将其展示为对象数组；`tool_calls[].function.arguments` 在参数表中标为 `list`，示例却是字符串 `"{}"`。解析时应做兼容处理，以实际报文为准。

## 管控类 OpenAPI

### 热词管理
Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`，API 版本 `2025-09-03`（Vocabulary）。使用 AccessKey 调用，RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建多模态应用的账号属于同一阿里云主账号。`action` 支持 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，热词项形如 `{"text":"张三","lang":"zh","type":"contact_name"}`。创建返回的 `vocabularyId` 用于 Start 指令的 `parameters.upstream.vocabulary_id`。详见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆
Endpoint `sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region `cn-beijing`，SDK `sfmmultimodalapp20250909`（示例版本 1.1.2）。需先在应用配置中开启长期记忆开关；默认按 `userId` 维度存储个人信息、兴趣爱好、近期行为并自动召回。接口配置**即时生效并覆盖默认策略**。

- 策略类：`CreateProfile` / `UpdateProfile` / `DeleteProfile` / `QueryProfile`，属性含 `name`、`description`、`immutable`、`defaultValue`（`immutable=true` 时 `defaultValue` 必填）；`UpdateProfile` 用 `attributesOperations[].op`（`add`/`update`/`delete`），`update`/`delete` 必须带 `attributeId`。
- 数据类：`QueryUserProfile`、`QueryMemoryConfig` 等，公共入参 `workspaceId`、`appId`、`userDefinedId`。
- 属性命名需语义唯一，避免同时定义"姓名/名称/名字"这类同义属性，否则影响抽取效果；变更 `name` 可能导致历史值异常。

详见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python 安装命令指向内网源 `yum.tbsite.net`，外部开发者不可达，应改用公共 PyPI 安装 `alibabacloud_sfmmultimodalapp20250909==1.1.2`；文中权限名写作 `AliyunSFMMultiModalAppFullAcces`（疑似缺尾字母 s），授权时以 RAM 控制台实际策略名为准。热词与长期记忆分属 `MultimodalDialog` 与 `sfmmultimodalapp` 两套权限体系，需分别授权。

## 常见错误码

错误码位置决定连接是否断开：出现在 `header` 通常断连，出现在 `payload`（如 425）不断连。

| 错误码 | 含义 | 处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | 未开通百炼服务 | 前往模型广场开通 |
| `Model.AccessDenied` | 非默认业务空间调用 | 改用默认业务空间 API Key |
| `ResponseTimeout` | 超过 1 分钟无交互 | 定期发送 `HeartBeat` |
| 421 `InvalidParameter` | 参数取值错误（如 `RequestToRespond.type` 非 `transcript`/`prompt`） | 按 `status_message` 修正 |
| 422 `DirectiveNotSupported` | 指令名不支持 | 核对协议指令列表 |
| 432 `AppConfigError` | 应用配置获取异常 | 按 `status_message` 修正配置 |
| 433 `BillingAuthError` | 未开通多模态交互服务 | 开通或换已开通账号 |
| 444 `ClientAudioTimeout` | 长时间收不到上行音频 | 按 mode 要求持续/及时上传 |
| 449 `TooManyInterrupt` | 短时间过多 `RequestToRespond`/`RequestToSpeak` | 排查打断逻辑 |
| 424 `AudioFormatError` | 音频格式不合规 | 校验 PCM/Opus 编码与采样率 |
| 425 `NoInputAudioError` | 无有效音频（payload 内，不断连） | 检查是否真的发送了音频 |
| 426 `InvalidTtsVoice` | 音色取值非法 | 核对模型音色列表、复刻音色状态 |

完整列表见 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。

## 其他限制与注意事项

- 旧版 Linux / RTOS 设备建立 WSS 需 TLS ≥ 1.2、开启 SNI，并配置 GlobalSign Root CA - R46 证书。
- HTTP 链路无音频与视频流能力，视觉类、实时翻译类 Agent 必须走 WebSocket 或 AOQ。
- `history` 一旦传入即接管上下文，需自行保证完整性与角色合法性。
- 极速视频通话不支持插件与指令，需要工具调用的场景应选普通视频通话 Agent。
- 使用三方 ASR/TTS 会引入额外链路延迟，需实测端到端首包时延。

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
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)


