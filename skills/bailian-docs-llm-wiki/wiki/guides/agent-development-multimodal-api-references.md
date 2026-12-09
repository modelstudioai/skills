# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP-SSE 三种接入协议，用于构建实时音视频对话应用。本页汇总各协议的适用场景、核心参数、官方 Agent 与插件的调用方式，以及热词、长期记忆等配套 OpenAPI，便于开发者快速定位所需接口。完整接口清单见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

## 协议选型

| 协议 | 传输内容 | 典型场景 |
| --- | --- | --- |
| WebSocket | 音频二进制流 + JSON 指令/事件 | 首选方案，延迟低、资源占用少，支持全双工语音对话 |
| AOQ | 媒体轨（音/视频）+ Data 轨（指令/事件） | 需要摄像头视频轨、移动端 SDK 集成 |
| HTTP-SSE | 纯文本或图片，SSE 返回结果 | 无音频链路的文本问答、图片理解 |

### WebSocket

服务地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`，握手时在 HTTP Header 中携带 `Authorization: Bearer your_api_key`。详细消息定义见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md)。

关键时序约束：收到 `Started` 仅表示会话创建成功，**必须等到 `DialogStateChanged` 且 `state` 为 `Listening` 后才能发送音频**。

上行音频要求 16bit、单声道、有符号、little-endian PCM；可编码为 Opus 并将上传格式设为 `raw-opus` 以节省带宽。上传节奏按 `upstream.mode` 区分：

- `tap2talk` / `duplex`：持续上传，服务端做 VAD。建议每 100ms 一包，字节数 = `采样率 × 位深/8 × 间隔ms/1000`（16kHz/16bit/100ms → 3200 字节）。
- `push2talk`：由 `SendSpeech` / `StopSpeech` 界定识别区间，发出 `SendSpeech` 后须立即上传音频。

下行音频前发 `RespondingStarted`，结束发 `RespondingEnded`；客户端播放完毕后需上报 `LocalRespondingEnded`。

嵌入式设备注意 TLS 配置：TLS 1.2 及以上、开启 SNI、配置 GlobalSign Root CA - R46 证书。

### AOQ

先由业务 AppServer 换取临时连接凭证，API Key 不下发到客户端：

```bash
curl -X POST \
  "https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

响应字段映射到 `AoqConnectConfig`：`aoqTokenForClient→token`、`sid→sid`、`clientRelayCertFingerprint→certFingerprint`、`clientRelayEndpoints→relayEndpoints`、`extraInfo.workspaceIdHash→workspaceIdHash`。建连后通过 Data 轨发送 Start/Stop 指令，复用 WebSocket 的 Input/Output Message 协议。流程见 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。

> **注意**：仅当请求显式指定 `tokenExpiresInSecs` 时，响应才返回 `sidExpiresInSecs`，它表示**建连 Token 有效期**，不是会话时长，不要用它做会话超时控制。

### HTTP-SSE

服务地址 `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`，请求头必须包含 `X-DashScope-SSE: enable` 和 `Authorization: Bearer your_api_key`。

请求体固定 `model` 为 `multimodal-dialog`，`input.directive` 为 `Request`：

```json
{
  "model": "multimodal-dialog",
  "input": {
    "directive": "Request",
    "app_id": "****************",
    "text": "你好，北京今天的天气怎么样？"
  },
  "parameters": {
    "client_info": { "user_id": "bi**********07" },
    "images": [{ "type": "base64", "value": "base64String" }]
  }
}
```

主要参数：

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `input.app_id` | 是 | 控制台"我的应用"中的应用 ID |
| `input.dialog_id` | 否 | 不填为新对话；续聊时回传服务端下发的值（36 字符） |
| `input.text` | 是 | 待处理文本；部分 Agent 允许空串，改由 `images`/`biz_params` 驱动 |
| `parameters.client_info.user_id` | 是 | 终端用户 ID，最长 36 字符 |
| `parameters.history` | 否 | 自定义问答历史，会覆盖服务端维护的历史并影响后续所有轮次；`role` 仅支持 `user`/`assistant`，不支持 `system` |
| `parameters.images` | 否 | `type` 取 `base64` 或 `url`，仅多模态应用支持 |
| `parameters.biz_params` | 否 | `user_defined_params`（透传给 Agent/插件）、`user_prompt_params`、`user_query_params` |

完整字段表见 [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

> **注意**：HTTP 协议不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。这些能力只能走 WebSocket 或 AOQ。

## 支持的语音模型

语音识别（ASR）：Paraformer 实时识别、FunASR 实时识别、Qwen-Audio-3.0-ASR-Flash-Streaming、qwen3-asr-flash-realtime、AppSpecificASR-Realtime（轻量版）。

语音合成（TTS）：cosyvoice-v2、cosyvoice-v3-flash / v3-plus / v3.5-flash / v3.5-plus、qwen-audio-3.0-tts-plus / flash、qwen3-tts、qwen3-tts-instruct、qwen3-tts-vd（声音设计）、qwen3-tts-vc（声音复刻）、sambert、AppSpecificTTS（轻量版）。

音色取值在控制台选定模型后于体验区查看；sambert 音色需去掉列表中的 `sambert-` 前缀和 `-v1` 后缀。使用复刻音色前须确认其状态为 `OK`。

若内置语种或音色不满足需求，可用三方 ASR/TTS 替换：把三方识别文本以 `requestToRespond("prompt", text, params)` 送入对话链路，并将输出设为纯文本模式再交给三方 TTS。推荐两端都用流式以降低端到端延迟，详见 [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md)。发起 `requestToRespond` 前客户端须处于 `Listening`，否则先调 `Interrupt` 打断播报。

## 官方 Agent 与插件

Agent 参数统一放在 `biz_params.user_defined_params.<agent_code>` 下，服务端意图指令通过 `RespondingContent.output.extra_info.commands` 下发（JSON 字符串，需二次解析）。各 Agent 的入参、触发语与指令名见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md)。

几个高频约束：

- **语音翻译**：仅 `duplex` 模式，全程持续上传音频；`modelName` 目前只支持 `gummy`，`translationLanguages` 虽是列表但只接受一个目标语种。中/英译文用指定音色播报，日/韩用系统默认音色。
- **视频通话**：进入后每 500ms 通过 `UpdateInfo` 上传一张截图，建议 720p/480p JPEG、≤180KB，每条指令只能带一张图，base64 裸数据不加前缀。
- **极速视频通话**：基于千问-Omni，仅多模态应用的 `duplex` 模式，响应更快但只支持闲聊，不支持任何指令与插件。
- **拍照问答**：收到 `visual_qa` 指令后，等状态回到 `Listening` 再以 `RequestToRespond` 上传图片。

插件分三类：推荐插件（天气、万年历、股价、油价、金价、银价、汇率、新闻资讯、路线规划、本地生活等，默认启用且 SDK 已集成，无需自行调用）、插件广场插件、自定义插件。后两者通过 `biz_params.user_defined_params.${your_plugin_code}` 传参：

```json
{
  "biz_params": {
    "user_defined_params": {
      "${your_plugin_code}": { "article_index": 2 }
    }
  }
}
```

自定义插件必须完成【创建插件】和【创建工具】两步并发布，否则在多模态控制台无法选中。参见 [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md)。

## 结果解析与端侧回调

`RespondingContent` 事件承载 LLM、Agent、插件的输出，关键字段：`dialog_id`、`round_id`、`llm_request_id`、`text`（对外文本，流式全量）、`spoken`（合成语音所用文本，流式全量）、`finished`、`extra_info`。

`extra_info` 三个子结构：

- `commands`：多模态应用下发的端侧指令，含 `name`、`params[]`、`command_request_id`、`intent_infos[]`。
- `agent_info`：`device.device_id`、`round`（进入 Agent 后的轮次）、`intent_infos[]`（`domain` 即 Agent ID）。
- `tool_calls`：插件与语音应用技能调用结果，`type` 固定 `FUNCTION`，含 `function.name` 与 `arguments`。

技能回复方式在控制台配置为"根据执行情况回复"或"自动回复"。选择前者时下发结果带 `command_request_id`，端侧执行完须回传：

```json
[
  {
    "command_request_id": "xxxx",
    "invoke_result": {
      "content": { "type": "text", "text": "成功打开" },
      "structuredContent": { "success": true }
    }
  }
]
```

字段细节见 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

## 配套 OpenAPI

### 热词管理

Endpoint `multimodaldialog.cn-beijing.aliyuncs.com`，API 版本 `2025-09-03`，使用 AccessKey 鉴权，RAM 用户需授予 `AliyunMultimodalDialogFullAccess`，且与创建应用的账号同属一个阿里云主账号。

支持 `createVocabulary` / `deleteVocabulary` / `updateVocabulary` / `queryVocabulary`，热词条目形如 `{"text": "张三", "lang": "zh", "type": "contact_name"}`。创建返回 `vocabularyId`，在 Start 指令的 `parameters.upstream.vocabulary_id` 中引用即可生效——**该参数会覆盖管控台的热词配置**。详见 [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md)。

### 长期记忆

Endpoint `sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region `cn-beijing`，SDK 为 `sfmmultimodalapp20250909`（Java）/ `alibabacloud-sfmmultimodalapp20250909`（Python），示例版本 1.1.2。RAM 账号需具备多模态交互开发套件管理权限，且在百炼拥有对应工作空间权限。

使用前先在应用配置中开启长期记忆开关。默认启用通用记忆策略（个人信息、兴趣爱好、近期行为），按 userId 维度存储并自动召回。自定义接口即时生效并覆盖默认策略：

- 画像 schema：`CreateProfile` / `UpdateProfile` / `DeleteProfile` / `QueryProfile`
- 画像数据：`QueryUserProfile`、`QueryMemoryConfig` 等

公共入参为 `workspaceId`、`appId`、`userDefinedId`（用户级配置时必填）。属性 `name` 应语义唯一，避免同时定义"姓名/名称/名字"这类近义项，否则影响抽取效果；`immutable=true` 时 `defaultValue` 必填。更新操作用 `attributesOperations[].op`（`add`/`update`/`delete`），`update`/`delete` 必须带 `attributeId`。接口清单见 [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md)。

> **注意**：长期记忆文档中 RAM 策略名写作 `AliyunSFMMultiModalAppFullAcces`（疑似缺尾字母），且 Python 安装命令指向内网源 `yum.tbsite.net`，公网环境不可用。实际授权请以 RAM 控制台中的策略名为准，安装请改用公共 PyPI 源。

## 限制与常见错误

鉴权与安全：API Key 一律配置到环境变量，禁止硬编码；客户端场景应由服务端签发临时 Token 下发，不要在端上保存 API Key。

> **注意**：[多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) 中 `Model.AccessDenied` 明确"目前多模态交互只支持从默认业务空间调用"，而 AOQ 接入文档要求按应用所在业务空间的接入域名请求凭证。两处口径不一致，跨业务空间调用前建议先用默认业务空间 API Key 验证连通性。

高频错误码速查：

| 错误码 | 位置 | 原因与处理 |
| --- | --- | --- |
| `AccessDenied.Unpurchased` | header | 未开通百炼服务，前往模型广场开通 |
| `Model.AccessDenied` | header | 使用了非默认业务空间的 API Key |
| `ResponseTimeout` | header | 超过 1 分钟无交互被网关断开，定期发送 `HeartBeat` |
| `421 InvalidParameter` | header | 参数取值错误，连接断开。`RequestToRespond.type` 只能是 `transcript`（直接转语音）或 `prompt`（送大模型） |
| `422 DirectiveNotSupported` | header | 指令名不在支持列表内 |
| `432 AppConfigError` | header | 应用配置获取失败，按 `status_message` 修正 |
| `433 BillingAuthError` | header | 账号未开通多模态交互服务 |
| `444 ClientAudioTimeout` | header | 长时间收不到上行音频，按 mode 检查上传逻辑 |
| `449 TooManyInterrupt` | header | 短时间内过多 `RequestToRespond`/`RequestToSpeak`，通常是调用逻辑 bug |
| `424 AudioFormatError` | header | 音频格式不合规，ASR 无法解码 |
| `425 NoInputAudioError` | payload | 无有效音频输入，**连接不断开**，补发正确音频即可 |

区分要点：`error_code` 在 `header` 中的错误会断开连接，需重新建连；出现在 `payload` 中的错误（如 425）不影响连接，可在当前会话内恢复。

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
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)


