# agent development multimodal api references

百炼多模态交互开发套件（Multimodal Dialog）提供实时音视频对话能力的 API 接入层，支持 WebSocket、AOQ 与 HTTP-SSE 三种链路，并通过官方 Agent、插件、热词与长期记忆开放接口扩展业务能力。本页汇总各协议的服务地址、鉴权方式、核心参数、可用模型与 Agent 清单，以及调用时序约束和常见错误码，供客户端/服务端开发者集成时查阅。完整入口见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 一、接入协议与适用场景

| 协议 | 服务地址 / 入口 | 传输内容 | 适用场景 |
| --- | --- | --- | --- |
| WebSocket | `wss://dashscope.aliyuncs.com/api-ws/v1/inference` | 二进制音频 + JSON 指令/事件 | 实时语音对话，延迟低、资源占用少 |
| AOQ | AppServer 请求 `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog` 获取凭证，SDK 建连 | 音视频走媒体轨，指令/事件走 Data 轨 | 需要原生音视频轨、回声消除等媒体能力的端侧 SDK |
| HTTP | `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | 纯文本 JSON，SSE 流式返回 | 文本或图片问答，无实时音频链路 |

- WebSocket 与 AOQ 共用同一套会话协议：Input Message（客户端指令）与 Output Message（服务端事件）语义一致，AOQ 只是把这套 JSON 消息放到 Data 轨传输。详见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) 与 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。
- HTTP 请求必须携带 Header `X-DashScope-SSE: enable`，`model` 固定为 `multimodal-dialog`，`input.directive` 固定为 `Request`。

### 鉴权

- WebSocket / HTTP：握手或请求 Header 中携带 `Authorization: Bearer your_api_key`。
- AOQ：API Key **只保存在业务 AppServer**，由 AppServer 调用凭证接口（Header 需带 `x-dashscope-rtc-transport: moq`），把 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash` 映射为 SDK 的 `AoqConnectConfig` 字段下发客户端。
- 客户端直连场景建议服务端换取临时 Token 后下发，不要在端上硬编码 API Key。

> **注意**：[多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) 中 `Model.AccessDenied` 仍写明"多模态交互只支持从默认业务空间调用"，而 AOQ 接入与长期记忆接口均已要求传入业务空间 ID / 接入域名。该限制描述可能已过时，非默认业务空间调用前请以实际控制台与最新错误提示为准。

## 二、支持的模型与功能

### 语音识别（ASR）

Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、qwen3-asr-flash-realtime、AppSpecificASR-Realtime（轻量版）。

### 语音合成（TTS）

cosyvoice-v2 / v3-flash / v3-plus / v3.5-flash / v3.5-plus、qwen-audio-3.0-tts-plus / -flash、qwen3-tts、qwen3-tts-instruct、qwen3-tts-vd（声音设计）、qwen3-tts-vc（声音复刻）、sambert、AppSpecificTTS（轻量版）。

- 音色取值取决于所选 TTS 模型；sambert 音色需去掉官方音色名的 `sambert-` 前缀与 `-v1` 后缀。
- 使用复刻音色前必须确认音色状态为 `OK`。

### 官方 Agent

| Agent | 触发方式 | 关键约束 |
| --- | --- | --- |
| 新闻电台 | 语音说"进入新闻电台" | 仅多模态交互应用；`podcast_channel` 取 technology/entertainment/social |
| 语音翻译 | "打开语音翻译" | **仅 duplex 模式**，全程持续上传音频；模型仅 `gummy` |
| 拍照问答 | 视觉理解意图自动触发 | 收到 `visual_qa` 指令后，等状态回到 `Listening` 再上传图片 |
| 视频通话 | `biz_params.videos` 的 `connect` / `exit` | 每 500ms 通过 `UpdateInfo` 上传一张截图 |
| 极速视频通话 | 自定义启动指令 | 基于千问-Omni，**仅 duplex**；只支持闲聊，不支持指令与插件 |
| 儿童故事 | 语音点播 | 支持中途打断、故事问答与续改写 |

参数与指令样例见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。

### 插件

推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等）默认启用且 SDK 已集成，无需客户端调用；插件广场插件与自定义插件需客户端通过 `biz_params.user_defined_params` 传参。自定义插件必须完成"创建插件 + 创建工具 + 发布"三步，否则控制台无法选中。参见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

## 三、关键参数

### 消息结构

文本消息为 JSON，固定包含 `header` 与 `payload`：

- `header.task_id`：本次连接唯一标识，客户端生成，建议 36 位 UUID。
- `header.action` / `streaming`：如 `continue-task`、`duplex`。
- `payload.input.directive`：客户端指令名；`payload.output.event`：服务端事件名。

### 上行音频（Start.parameters.upstream）

- 格式：16bit、单声道、有符号、little-endian PCM；采样率由 `upstream.sample_rate` 指定。可编码为 Opus 并设置上传格式 `raw-opus` 以节省带宽。
- `upstream.mode`：
  - `tap2talk` / `duplex`：持续上传，服务端做 VAD；建议每 100ms 一包。
  - `push2talk`：由 `SendSpeech` / `StopSpeech` 界定音频边界，发出 `SendSpeech` 后须立即上传。
- 分包字节数 = `采样率 × 位深/8 × 间隔(ms)/1000`，16kHz/16bit/100ms 即 3200 字节。
- `upstream.vocabulary_id`：指定热词表 ID，**会覆盖管控台热词配置**。

### 图片与视频

- `parameters.images[]`：`type` 取 `base64` 或 `url`，`value` 为对应内容。
- 视频通话截图：建议 720p 或 480p JPEG，单张 ≤180KB，base64 直接放入参数，**每条指令只能传一张图**，频率约每秒 2 张。

### HTTP 请求体要点

- `input`：`directive=Request`、`app_id`（必填）、`text`（必填，部分 Agent 可为空串）、`dialog_id`（不填为新对话，续聊时回传服务端下发值）。
- `parameters.client_info`：`user_id` 必填（≤36 字符）；可选 `device.uuid`（≤40 字符）、`network.ip`、`location.latitude/longitude/city_name`。
- `parameters.history`：仅支持 `user` / `assistant` 两种 role，**不支持 system**；传入后覆盖服务端维护的历史并影响后续所有问答。
- `parameters.biz_params`：`user_defined_params`（透传 Agent/插件参数）、`user_prompt_params`（自定义 prompt 变量）、`user_query_params`（自定义对话变量）。

完整字段表见 [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

### 结果解析：RespondingContent

`output` 中包含 `dialog_id`、`round_id`、`llm_request_id`、`text`（对外文本，流式全量）、`spoken`（合成用文本，流式全量）、`finished`，以及可选 `extra_info`：

- `commands`：**JSON 字符串，需二次解析**，承载端侧指令（如 `VOLUME_SET`、`visual_qa`、`open_videochat`、`send_video_stream`）。
- `agent_info`：`intent_infos[].domain/intent`、`device.device_id`、`round`。
- `tool_calls`：插件/语音应用技能调用结果，`type` 一般为 `FUNCTION`。

若管控台技能回复方式选择"根据执行情况回复"，下发结果会带 `command_request_id`，端侧执行后需通过 `biz_params.command_results[]` 回传 `invoke_result.content` 与 `invoke_result.structuredContent.success`。详见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

## 四、使用方式

### WebSocket 会话时序（强约束）

1. 握手建连 → 发送 `Start`（携带应用、工作空间、upstream/downstream 配置）。
2. 收到 `Started` 表示会话创建成功，**此时禁止发送音频**。
3. 必须等到 `DialogStateChanged` 且 `state=Listening`，才可开始推送音频流。
4. 服务端播报前发 `RespondingStarted`，结束发 `RespondingEnded`；客户端播放完成后上报 `LocalRespondingEnded`。
5. 结束发送 `Stop`，收到 `Stopped` 后关闭连接。

### AOQ 建连流程

初始化引擎并注册连接/Data/错误回调 → 配置并发布订阅 Audio + Data 轨（按应用能力配置上下行 Video 轨），**建连前关闭媒体上行** → 建连成功后经 Data 轨发 `Start` → 同样等待 `Listening` 后再开音频上行 → 结束时停上行、发 `Stop`、收到 `Stopped` 后释放资源。

### 文本直调（含三方 ASR 结果）

在 `Listening` 状态下发送 `RequestToRespond`，`type=prompt` 表示送大模型回答，`type=transcript` 表示直接转语音；非 `Listening` 状态需先 `Interrupt` 打断播报。

```java
UpdateParams params = new UpdateParams(); // 第三个参数不能为 null
dialog.requestToRespond("prompt", "今天天气怎么样？", params);
```

```python
dialog.request_to_respond("prompt", "今天天气怎么样？", parameters=None)
```

### 替换为三方语音模型

三方 ASR 结果以文本方式请求对话；把输出配置为"仅文本"，再用三方 TTS 合成。建议三方 TTS 支持流式合成，将流式文本片段边到边发送以降低端到端延迟。参见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

### 热词管理 OpenAPI

- Endpoint：`multimodaldialog.cn-beijing.aliyuncs.com`，API 版本 `2025-09-03`，Action `Vocabulary`。
- 使用 AccessKey 调用；RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建应用的账号属于同一主账号。
- `action` 取 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`；词条结构 `{"text","lang","type"}`。
- 创建返回的 `vocabularyId` 通过 Start 的 `parameters.upstream.vocabulary_id` 生效。详见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆开放接口

- Endpoint：`sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region `cn-beijing`；SDK `sfmmultimodalapp20250909`。
- 先在应用配置中开启长期记忆开关，默认按 `userId` 维度存储通用记忆并自动召回；调用接口配置后即时生效并覆盖默认策略。
- 画像接口：`CreateProfile` / `UpdateProfile` / `DeleteProfile` / `QueryProfile` / `QueryUserProfile` / `QueryMemoryConfig`，公共入参 `workspaceId`、`appId`、可选 `userDefinedId`。
- 属性 `name` 需语义唯一（避免"姓名/名称/名字"同时存在）；`immutable=true` 时 `defaultValue` 必填；`UpdateProfile` 的 `attributesOperations[].op` 取 `add/update/delete`。
- 权限：RAM 需 `AliyunSFMMultiModalAppFullAccess`，且该账号在百炼拥有对应工作空间权限。详见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python 安装命令使用了内网源 `yum.tbsite.net`，公网环境不可达；请改用公共 PyPI 安装 `alibabacloud-sfmmultimodalapp20250909==1.1.2`。文档中权限名写作 `AliyunSFMMultiModalAppFullAcces`（结尾缺 `s`），以 RAM 控制台实际策略名为准。

## 五、限制与注意事项

### 协议能力差异

- HTTP 链路**不支持纯视觉应用**，且不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。
- 语音翻译、极速视频通话**仅在 duplex 模式**可用，且无论用户是否说话都必须持续上传音频。
- 极速视频通话只支持闲聊，不支持任何指令与插件功能。
- 新闻电台、拍照问答、视频通话仅在多模态交互应用中支持。
- 视频截图上传通道按链路区分：WebSocket 走 `UpdateInfo` 指令，AOQ 走 Video 媒体轨。

> **注意**：`API参考` 与 `HTTP 协议` 对不可用 Agent 的列举不完全一致（后者出现"极速视频/语音通话"，而 `调用官方Agent` 仅描述"极速视频通话"）。以 HTTP 文档的排除清单为保守基线，实时 Agent 一律走 WebSocket/AOQ。

### 时序与频率约束

- `Started` ≠ 可发音频，必须等 `Listening`；拍照问答、视频通话的进入/退出指令同样要等状态切回 `Listening` 后再发请求。
- 音频分包间隔建议 100ms，过长或过短都会劣化延时与处理效率。
- 短时间大量 `RequestToRespond` / `RequestToSpeak` 会触发 449 并断连，通常是客户端逻辑 bug。
- 网关要求持续通信，**超过 1 分钟无交互会超时**；空闲时定期发送 `HeartBeat` 保活。

### 常见错误码

| 错误码 / 状态码 | 位置 | 含义与处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | header | 未开通百炼服务，前往模型广场开通 |
| `Model.AccessDenied` | header | 业务空间问题，改用默认业务空间 API Key |
| `ResponseTimeout` | header | 网关超时无交互，增加 HeartBeat |
| 421 `InvalidParameter` | header | 参数取值错误（如 `RequestToRespond.type` 非 transcript/prompt），**断连** |
| 422 `DirectiveNotSupported` | header | 指令名不支持，**断连** |
| 423 / 424 `AudioFormatError` | header | 音频格式不合规，ASR 解码失败，**断连** |
| 432 `AppConfigError` | header | 应用配置获取失败，按 `status_message` 修正 |
| 433 `BillingAuthError` | header | 账号未开通多模态交互服务，**断连** |
| 444 `ClientAudioTimeout` | header | 长时间收不到音频，按模式要求持续上传，**断连** |
| 449 `TooManyInterrupt` | header | 打断指令过密，**断连** |
| 425 `NoInputAudioError` | payload | 无有效输入音频，**不断连**，可重试 |
| 426 `InvalidTtsVoice` | — | 音色取值非法或与所选 TTS 模型不匹配 |

> **注意**：错误码文档存在两处表述不一致：章节标题为 `RequestTimeOut`，实际返回的 `error_code` 为 `ResponseTimeout`；`425-NoInputAudioError` 示例中 `header.status_code` 为 200，真正的错误码在 `payload.output.error_code`。解析时应同时检查 `header.error_code`、`header.status_code` 与 `payload.output.error_code`，不要只依赖单一字段。

### 其他易错点

- `extra_info.commands` 是字符串而非对象，必须二次 JSON 解析。
- 语音翻译的 `translationLanguages` 目前只支持传入一个目标语种，且需以字符串形式传 JSON 数组（如 `"[\"en\"]"`）；文档中"语种代码与 `source_language` 一致"实际对应的入参名为 `sourceLanguage`。
- 翻译语音播报：目标语为中/英时使用用户指定音色，为日/韩时使用系统默认音色。
- `parameters.history` 一旦传入即覆盖服务端历史，且影响后续所有轮次，多设备/多端场景需谨慎。
- RTOS 或旧版 Linux 建立 WSS 需 TLS ≥1.2、开启 SNI，并配置 GlobalSign Root CA - R46 证书。

## 来源文档

- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)


