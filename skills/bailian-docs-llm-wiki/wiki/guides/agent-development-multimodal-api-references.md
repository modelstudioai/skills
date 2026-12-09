# agent development multimodal api references

百炼多模态交互开发套件提供 WebSocket、AOQ 和 HTTP 三种接入协议，支持实时语音对话、视频通话、图片理解等多模态交互能力。开发者可通过 API 调用官方 Agent、集成三方语音模型、管理热词与长期记忆，构建面向终端设备的智能交互应用。本文汇总各协议的核心参数、使用方式及注意事项，供快速查阅。

---

## 接入协议概览

| 协议 | 适用场景 | 服务地址 |
|------|---------|---------|
| **WebSocket** | 实时音视频交互（首选） | `wss://dashscope.aliyuncs.com/api-ws/v1/inference` |
| **AOQ** | 基于 WebRTC/MoQ 的实时音视频交互 | 通过 AppServer 获取连接凭证后由 SDK 建连 |
| **HTTP (SSE)** | 纯文本或图片问答 | `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` |

详细协议说明参见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md)。

> **注意**：HTTP 协议不支持纯视觉应用，也不支持视频通话、极速视频/语音通话、语音翻译、新闻电台、儿童故事、录音纪要、主动导览、主动陪伴等 Agent。需要这些功能时必须使用 WebSocket 或 AOQ 协议。

---

## 鉴权与安全

所有协议统一使用 API Key 进行鉴权：

```text
"Authorization": "Bearer your_api_key"
```

- WebSocket：在 HTTP Upgrade 握手请求的 Header 中携带。
- HTTP：在请求 Header 中携带，同时需设置 `X-DashScope-SSE: enable`。
- AOQ：API Key 仅保存在业务 AppServer，由 AppServer 请求临时凭证后下发给客户端。

**安全建议**：将 API Key 配置到环境变量，禁止硬编码。客户端场景应从服务端获取临时鉴权 Token 再下发，避免 Key 泄露。

---

## 支持的语音模型

### 语音识别（ASR）

Paraformer、FunASR、Qwen-Audio-3.0-ASR-Flash-Streaming、千问3-ASR-Flash-Realtime、AppSpecificASR-Realtime（轻量版）。

### 语音合成（TTS）

CosyVoice-v2 / v3-Flash / v3-Plus / v3.5-Flash / v3.5-Plus、Qwen-Audio-3.0-TTS-Plus / Flash、千问3-TTS-Flash-Realtime / Instruct-Flash-Realtime、千问3-声音设计 / 声音复刻、Sambert、AppSpecificTTS（轻量版）。

完整模型列表及音色信息参见 [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) 中的语音交互章节。

---

## WebSocket 关键流程与参数

### 调用时序

1. 建立 WebSocket 连接并发送 **Start** 指令。
2. 收到 `Started` 事件后，**必须等待** `DialogStateChanged` 且 `state` 为 `Listening`，才能开始上传音频。
3. 交互过程中通过 Input Message（指令）控制流程，通过 Output Message（事件）接收结果。
4. 结束时发送 **Stop** 指令，收到 `Stopped` 后断开连接。

### 音频上传要求

- 格式：16bit、单声道、有符号、little-endian PCM；可选 Opus 编码（设置 `upstream.mode` 为 `raw-opus`）。
- 上传节奏：建议每 100ms 上传一次。以 16kHz/16bit 为例，每次 3200 字节。
- `tap2talk` / `duplex` 模式：持续上传，服务端自动 VAD。
- `push2talk` 模式：通过 `SendSpeech` / `StopSpeech` 控制起止。

### 文本消息结构

```json
{
  "header": {
    "task_id": "uuid-string",
    "action": "run-task",
    "streaming": "duplex"
  },
  "payload": { ... }
}
```

`task_id` 为本次连接唯一标识（建议 36 位 UUID），贯穿整个会话生命周期。

---

## HTTP 协议关键参数

请求体核心字段：

| 参数 | 说明 |
|------|------|
| `model` | 固定 `"multimodal-dialog"` |
| `input.directive` | 固定 `"Request"` |
| `input.app_id` | 应用 ID |
| `input.dialog_id` | 对话 ID（不填则新建对话） |
| `input.text` | 输入文本 |
| `parameters.client_info.user_id` | 终端用户 ID（必填，≤36字符） |
| `parameters.images[]` | 图片数据，支持 `base64` / `url` 两种 type |
| `parameters.biz_params` | 透传给 Agent/插件的业务参数 |

响应通过 SSE 流式返回 `RespondingContent` 事件，包含 `text`（展示文本）、`spoken`（合成语音文本）、`finished`（是否结束）等字段。

详细参数说明参见 [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md)。

---

## AOQ 协议接入要点

1. **获取凭证**：AppServer 向 `https://{endpoint}/api/v1/webrtc/inference?model=multimodal-dialog` 发起 POST 请求，Header 中携带 `x-dashscope-rtc-transport: moq`。
2. **建连**：客户端使用返回的 `token`、`sid`、`relayEndpoints` 等参数初始化 AOQ SDK，配置 Audio/Video/Data 轨道。
3. **交互**：音视频走媒体轨，会话指令和事件走 Data 轨，消息格式与 WebSocket 协议一致。
4. **结束**：发送 Stop 指令 → 收到 Stopped → 停止采集播放 → 断开连接。

详见 [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md)。

---

## 官方 Agent 调用

套件内置多种场景 Agent，通过 `biz_params.user_defined_params` 传参激活：

| Agent | 关键参数 | 限制 |
|-------|---------|------|
| 新闻电台 | `news_radio.podcast_channel`（technology/entertainment/social） | 仅多模态应用 |
| 语音翻译 | `voice_translate.sourceLanguage` / `translationLanguages` | 仅 duplex 模式，需持续上传音频 |
| 拍照问答 | 服务端下发 `visual_qa` 指令后客户端上传图片 | 仅多模态应用 |
| 视频通话 | `videos[].action`（connect/exit），每 500ms 上传一帧截图（≤180KB） | 仅多模态应用 |
| 极速视频通话 | 基于千问-Omni，更快但不支持指令和插件 | 仅 duplex 模式 |

Agent 指令通过 `extra_info.commands` 下发（JSON 字符串，需二次解析），执行结果通过 `command_results` 回传。详见 [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) 和 [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md)。

---

## 插件与三方语音集成

### 插件调用

通过 `biz_params.user_defined_params.{plugin_code}` 传入插件参数：

```json
{
  "biz_params": {
    "user_defined_params": {
      "your_plugin_code": { "article_index": 2 }
    }
  }
}
```

推荐插件（天气、万年历、股价等）默认启用无需额外调用；自定义插件需完成创建+发布后绑定。

### 三方语音模型

可替换套件内置 ASR/TTS：
- **三方 ASR → 套件对话**：在 Listening 状态下调用 `requestToRespond("prompt", text, params)`。
- **套件文本 → 三方 TTS**：设置输出为纯文本模式，流式转发给三方合成服务以降低延迟。

---

## 热词管理

通过 OpenAPI（Endpoint: `multimodaldialog.cn-beijing.aliyuncs.com`）程序化管理热词表，支持 CRUD 操作。在 Start 指令中通过 `parameters.upstream.vocabulary_id` 指定热词 ID，会覆盖管控台配置。

RAM 账号需授予 `AliyunMultimodalDialogFullAccess` 权限。

---

## 长期记忆接口

Endpoint: `sfmmultimodalapp.cn-beijing.aliyuncs.com`，Region: `cn-beijing`。

- 开启后默认按 `user_id` 维度存储用户画像（个人信息、兴趣爱好、行为偏好）。
- 支持自定义 Profile Schema（CreateProfile / UpdateProfile / DeleteProfile / QueryProfile）及用户画像数据查询。
- RAM 账号需授予 `AliyunSFMMultiModalAppFullAccess` 权限，且拥有对应工作空间访问权限。

---

## 常见错误码速查

| 错误码 | 含义 | 解决方案 |
|--------|------|---------|
| `AccessDenied.Unpurchased` | 未开通百炼服务 | 前往模型广场开通 |
| `Model.AccessDenied` | 非默认业务空间 | 使用默认业务空间的 API Key |
| `ResponseTimeout` | 超过 1 分钟无交互 | 定期发送 HeartBeat 心跳 |
| `421-InvalidParameter` | 参数取值错误（如 type 不是 transcript/[prompt](prompt.md)） | 修正参数 |
| `424-AudioFormatError` | 音频格式不合规 | 检查 PCM 编码参数 |
| `444-ClientAudioTimeout` | 长时间未收到客户端音频 | 按模式要求持续上传 |
| `449-TooManyInterrupt` | 短时间过多打断请求 | 排查调用逻辑 |

完整错误码列表参见 [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md)。

---

## 限制与注意事项

> **注意**：多模态交互目前仅支持从**默认业务空间**调用（WebSocket/HTTP），使用非默认空间的 API Key 会返回 `Model.AccessDenied`。AOQ 协议通过工作空间级 endpoint 接入，不受此限制。

- WebSocket 连接空闲超过 1 分钟会被网关断开，需发送心跳保活。
- 使用复刻音色前须确认状态为 "OK"。
- TLS 要求 ≥ 1.2，需开启 SNI 并配置 GlobalSign Root CA - R46 证书（RTOS/旧版 Linux 场景）。
- `RequestToRespond` 的 `type` 仅支持 `transcript`（直接转语音）和 `prompt`（送大模型回答），其他值会导致连接断开。
- 视频通话截图建议 720p/480p JPEG，单张 ≤ 180KB，每条指令仅传一张。

## 来源文档

- [WebSocket 协议](../../raw/_short/multimodal-interaction-protocol-23b12b66c717437f.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-interaction-protocol)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-api-references)
- [HTTP 协议](../../raw/_short/multimodal-http-protocol-858f15c248c0bdb9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-http-protocol)
- [AOQ 协议](../../raw/_short/multimodal-aoq-access-86d2558b6e5bb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-aoq-access)
- [调用三方语音模型](../../raw/_short/third-party-voice-integration-8ea83955d322380a.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-voice-integration)
- [调用官方Agent](../../raw/_short/official-agent-297b22931e69e622.md) · [官网](https://help.aliyun.com/zh/model-studio/official-agent)
- [管理热词](../../raw/_short/management-hot-words-6959c66e49ef4b42.md) · [官网](https://help.aliyun.com/zh/model-studio/management-hot-words)
- [多模态对话结果 extra_info 说明](../../raw/_short/extra-info-description-4c92bdeb30ee1ef8.md) · [官网](https://help.aliyun.com/zh/model-studio/extra-info-description)
- [多模态交互套件-错误码](../../raw/_short/multimodal-error-code-27e8073eb3267722.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-error-code)
- [长期记忆开放接口](../../raw/_short/long-term-memory-api-d931e1e652900b01.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api)
- [调用插件](../../raw/_short/call-plugins-14618bf7fd2d95ca.md) · [官网](https://help.aliyun.com/zh/model-studio/call-plugins)


