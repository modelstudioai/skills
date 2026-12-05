# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP-SSE 三种接入方式，用于与多模态应用进行实时音视频或文本/图片交互。本文汇总各协议的适用场景、关键请求参数、官方 Agent 与插件的调用方式，以及热词、长期记忆等辅助 OpenAPI 的使用要点，供开发者快速定位所需接口。完整协议定义与字段清单以 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) 及其子文档为准。

## 接入方式选择

| 协议 | 服务地址 | 适用场景 |
| --- | --- | --- |
| WebSocket | `wss://dashscope.aliyuncs.com/api-ws/v1/inference` | 实时语音/视频对话，延迟低、资源占用少，**首选方案** |
| AOQ | `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog`（获取凭证） | 通过 AOQ SDK 传输媒体轨 + Data 轨，适合移动端/嵌入式音视频链路 |
| HTTP-SSE | `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | 纯文本或图片问答，无需长连接 |

- **WebSocket**：全双工持久连接，二进制帧传音频、文本帧传 JSON 指令与事件。详见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)。RTOS / 旧版 Linux 需 TLS 1.2+、开启 SNI，并配置 GlobalSign Root CA - R46 证书。
- **AOQ**：由业务 AppServer 用 API Key 换取临时连接凭证（`aoqTokenForClient`、`sid`、`certFingerprint`、`relayEndpoints`、`workspaceIdHash`），下发给客户端后由 SDK 建连；会话指令仍复用 WebSocket 协议的 Start/Stop 等消息。参见 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。
- **HTTP**：请求头必须带 `X-DashScope-SSE: enable`，响应以 SSE 流式返回。限制见下文。

> **注意**：[HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) 明确不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。这些能力只能通过 WebSocket 或 AOQ 接入。

## 鉴权

所有协议均使用 `Authorization: Bearer your_api_key`（WebSocket 放在握手请求头，HTTP 放在请求头）。建议将 API Key 配置到环境变量而非硬编码。客户端直连场景应由服务端签发临时 Token 后下发，避免密钥泄露。

热词、长期记忆等管控类 OpenAPI 走阿里云 AccessKey 体系，需要为 RAM 用户授予对应策略（`AliyunMultimodalDialogFullAccess` / `AliyunSFMMultiModalAppFullAcces`），且账号需与创建应用的账号属于同一主账号。

> **注意**：错误码文档指出「目前多模态交互只支持从默认业务空间调用」（`Model.AccessDenied`），而 AOQ 接入文档要求按应用所在业务空间的接入域名请求凭证。若使用非默认业务空间出现建连失败，请优先改用默认业务空间的 API Key 验证。

## 支持的模型

语音交互开启后可在控制台选择 ASR / TTS 模型：

- **语音识别**：Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、qwen3-asr-flash-realtime、AppSpecificASR-Realtime（轻量版）。
- **语音合成**：cosyvoice-v2、cosyvoice-v3-flash / v3-plus / v3.5-flash / v3.5-plus、qwen-audio-3.0-tts-plus / flash、qwen3-tts、qwen3-tts-instruct、qwen3-tts-vd（声音设计）、qwen3-tts-vc（声音复刻）、sambert、AppSpecificTTS（轻量版）。

音色列表在控制台选定模型后于体验区右上角查看；sambert 音色取值需去掉官方音色名开头的 `sambert-` 和末尾的 `-v1`。使用复刻音色前须确认其状态为 `OK`。

若内置语种或音色不满足需求，可用三方 ASR/TTS 替换：把三方识别文本以 `RequestToRespond`（`type=prompt`）送入对话链路，并将输出设为仅文本后交给三方 TTS 合成。推荐两端都使用流式以降低延迟，详见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。

## 关键参数

### HTTP 请求体

```json
{
  "model": "multimodal-dialog",
  "input": {
    "directive": "Request",
    "app_id": "****************",
    "text": "你好，北京今天的天气怎么样？"
  },
  "parameters": {
    "client_info": {
      "user_id": "bi**********07",
      "device": { "uuid": "432k*********k449" },
      "network": { "ip": "x.x.x.x" },
      "location": { "city_name": "北京市" }
    },
    "images": [{ "type": "base64", "value": "base64String" }]
  }
}
```

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 固定 `multimodal-dialog` |
| `input.directive` | 是 | 固定 `Request` |
| `input.app_id` | 是 | 多模态应用 ID，控制台「我的应用」查看 |
| `input.dialog_id` | 否 | 不填为新对话；续聊时回传服务端下发的 36 字符 ID |
| `input.text` | 是 | 待处理文本；部分 Agent 允许为空串，改由 `images` / `biz_params` 驱动 |
| `parameters.client_info.user_id` | 是 | 终端用户 ID，≤36 字符，长期记忆按此维度存储 |
| `parameters.client_info.device.uuid` | 否 | 设备唯一 ID，≤40 字符 |
| `parameters.history` | 否 | 自定义问答历史，会覆盖服务端维护的历史；`role` 仅支持 `user`/`assistant`，**不支持 system** |
| `parameters.images` | 否 | `type` 取 `base64` 或 `url`，`value` 为对应内容；仅多模态应用支持 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传给 Agent/插件）、`user_prompt_params`（提示词变量）、`user_query_params`（对话变量） |

### WebSocket 消息约定

文本消息统一为 `header` + `payload` 结构，`header.task_id` 由客户端生成（建议 36 位 UUID），用于全链路追踪。输入方向称 directive，输出方向称 event。

**关键时序约束**：收到 `Started` 仅表示会话创建成功，**禁止立即发送音频**；必须等到 `DialogStateChanged` 且 `state` 为 `Listening` 后才能开始上行音频。AOQ 接入同样遵循该约束。

音频规格与上传节奏：

- 上行为 16bit、单声道、有符号、little-endian PCM，采样率由 `Start.parameters.upstream.sample_rate` 指定；可编码为 Opus 并设置格式 `raw-opus` 以节省带宽。
- `tap2talk` / `duplex`：持续上传，建议每 100ms 一包。字节数 = 采样率 × 位深/8 × 间隔(ms)/1000，例如 16kHz/16bit/100ms → 3200 字节。
- `push2talk`：发送 `SendSpeech` 后立即上传，直到 `StopSpeech`。
- 下行音频前后分别有 `RespondingStarted` / `RespondingEnded` 事件，客户端播放完毕需上报 `LocalRespondingEnded`。
- 超过 1 分钟无交互会被网关断开，空闲时请定期发送 `HeartBeat`。

## 官方 Agent 与插件

官方 Agent 通过语音指令或 `biz_params` 触发，服务端在 `RespondingContent.extra_info.commands` 中下发控制指令，客户端据此执行动作。常用 Agent 的参数与指令见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)：

| Agent | 触发/参数要点 |
| --- | --- |
| 新闻电台 | 说「进入新闻电台」；`user_defined_params.news_radio.podcast_channel` 取 `technology`/`entertainment`/`social` |
| 语音翻译 | **仅 duplex 模式**，全程持续上传音频；`voice_translate` 下设 `modelName=gummy`、`sourceLanguage`、`translationLanguages` |
| 拍照问答 | 服务下发 `visual_qa` 指令，客户端待状态回到 `Listening` 后用 `RequestToRespond` + `images` 上传照片 |
| 视频通话 | `biz_params.videos` 的 `action=connect/exit`、`type=voicechat_video_channel`；进入后每 500ms 通过 `UpdateInfo` 上传一张截图 |
| 极速视频通话 | 基于千问-Omni，**仅多模态应用 duplex 模式**；响应更快但只支持闲聊，不支持指令与插件；由 `send_video_stream` / `stop_video_stream` 控制 |

视频截图建议 720p 或 480p JPEG，单张不超过 180KB，base64 直接放入 `parameters.images`，每条指令只能携带一张图。

插件分三类：推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等，默认启用且 SDK 已集成）、插件广场插件、自定义插件。后两者需在控制台绑定后由客户端传参调用，参数路径为 `biz_params.user_defined_params.<your_plugin_code>.<param>`：

```json
{
  "biz_params": {
    "user_defined_params": {
      "${your_plugin_code}": { "article_index": 2 }
    }
  }
}
```

自定义插件必须完成「创建插件」和「创建工具」两步并发布，否则在多模态控制台无法选中。详见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

## 解析对话结果：extra_info

`RespondingContent` 事件承载 LLM、Agent 与插件结果，核心字段包括 `dialog_id`、`round_id`、`llm_request_id`、`text`（对外文本）、`spoken`（合成语音所用文本）、`finished`，均为流式全量输出。扩展信息位于 `extra_info`：

- `commands`：多模态应用下发的指令，**值为 JSON 字符串，需二次解析**；含 `name`、`params[]`、可选 `command_request_id` 与 `intent_infos[]`。
- `agent_info`：智能体信息，含 `device.device_id`、`round`（进入 Agent 后的轮次）、`intent_infos[]`（`domain` 即 Agent ID）。
- `tool_calls`：插件与语音应用技能调用结果，`type` 一般为 `FUNCTION`，`function.name` / `function.arguments` 为函数名与参数。

当技能配置为「根据执行情况回复」时，下发结果会带 `command_request_id`，客户端执行后需通过 `biz_params.command_results[]` 回传 `invoke_result.content` 与 `invoke_result.structuredContent.success`，服务端据此生成回复；配置为「自动回复」则下发指令的同时直接生成回复。字段细节见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

## 辅助 OpenAPI

### 热词管理

Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`，通过 `action` 区分 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，热词条目形如 `{"text":"张三","lang":"zh","type":"contact_name"}`。创建返回的 `vocabularyId` 在 `Start` 指令的 `parameters.upstream.vocabulary_id` 中指定即可生效，**会覆盖控制台的热词配置**。参见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆

Endpoint `sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region `cn-beijing`，SDK 为 `sfmmultimodalapp20250909`（Java `com.aliyun:sfmmultimodalapp20250909:1.1.2`）。需先在应用配置中开启长期记忆开关，默认按 `user_id` 维度挖掘个人信息、兴趣爱好、近期行为并自动召回。

自定义策略接口包括 `CreateProfile` / `UpdateProfile` / `DeleteProfile` / `QueryProfile`（画像 schema）与 `QueryUserProfile`（画像数据）、`QueryMemoryConfig` 等，公共入参为 `workspaceId`、`appId`、`userDefinedId`。画像属性名应语义唯一（如「姓名/名称/名字」不要同时出现），`immutable=true` 时 `defaultValue` 必填；`UpdateProfile` 通过 `attributesOperations[].op`（`add`/`update`/`delete`）增删改属性。**接口配置即时生效并覆盖系统默认策略**。详见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中的 Python 安装命令指向内网 PyPI 源（`yum.tbsite.net`），外部开发者无法访问，请改用公共源安装 `alibabacloud-sfmmultimodalapp20250909==1.1.2`。

## 常见错误码

错误分两类：`error_code` 出现在 `header` 的多为建连级错误；`status_code` 出现在 `header` 的错误会导致连接断开；`error_code` 出现在 `payload` 的（如 425）不断连。

| 错误 | 原因与处理 |
| --- | --- |
| `AccessDenied.Unpurchased` | 未开通百炼服务，前往模型广场开通 |
| `Model.AccessDenied` | 使用了非默认业务空间，改用默认业务空间 API Key |
| `ResponseTimeout` | 超过 1 分钟无交互，定期发送 `HeartBeat` |
| `421 InvalidParameter` | 参数取值错误，如 `RequestToRespond.type` 只能是 `transcript`（直接转语音）或 `prompt`（送大模型） |
| `422 DirectiveNotSupported` | 指令名不在协议支持列表内 |
| `432 AppConfigError` / `433 BillingAuthError` | 应用配置异常 / 账号未开通多模态交互服务 |
| `444 ClientAudioTimeout` | 长时间收不到上行音频，按各 mode 的要求持续上传 |
| `449 TooManyInterrupt` | 短时间内过多 `RequestToRespond`/`RequestToSpeak`，排查调用逻辑 |
| `424 AudioFormatError` / `425 NoInputAudioError` | 音频格式不合规 / 无有效音频数据 |

完整列表与报文样例见 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。

## 开发注意事项

1. 先确认应用类型（语音应用 / 多模态交互应用）与交互模式（`duplex` / `tap2talk` / `push2talk`），再选择协议——多数视觉类 Agent 只在多模态应用的特定模式下可用。
2. 严格遵守 `Started` → `DialogStateChanged(Listening)` → 上行音频的时序；收到 Agent 指令后同样要等状态切回 `Listening` 再发 `RequestToRespond`。
3. `extra_info.commands` 是字符串化的 JSON，务必二次解析；需要回执的技能记得保存并回传 `command_request_id`。
4. 客户端不要持有长期 API Key，统一由服务端签发临时凭证（HTTP/WebSocket 用临时 API Key，AOQ 用建连 Token）。AOQ 响应中的 `sidExpiresInSecs` 表示建连 Token 有效期，不是会话时长。
5. 浏览器端实时通话可参考 WebRTC 接入教程中的示例工程。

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


