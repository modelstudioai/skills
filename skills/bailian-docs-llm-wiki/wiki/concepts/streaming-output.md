# 流式输出与实时交互

流式输出指模型在生成过程中逐块返回结果，客户端无需等待完整响应即可开始渲染；实时交互则进一步要求双向、低延迟的持续数据交换。百炼平台通过 HTTP SSE（Server-Sent Events）和 WebSocket/WebTransport 两类协议分别支撑这两种模式，覆盖文本对话、语音识别/合成、多模态音视频等场景。

---

## 两种流式机制的区别

| 维度 | HTTP 流式输出（SSE） | 实时交互（WebSocket / WebTransport） |
|------|---------------------|--------------------------------------|
| 协议 | HTTPS + `text/event-stream` | WebSocket 长连接；Web SDK 使用 WebTransport (HTTP/3) |
| 方向 | 单向：请求发出后服务端持续推送 | 双向：客户端可随时发送音频/视频帧，服务端同步返回结果 |
| 典型延迟 | 首 token 数百毫秒，后续逐 token 到达 | 端到端毫秒级，适合对话打断、实时字幕 |
| 适用场景 | 文本聊天、Function Calling、思考链展示 | 语音对话、实时 ASR/TTS、多模态直播、实时翻译 |

---

## 场景一：文本生成的流式输出

### Chat Completions / Responses API

在 OpenAI 兼容协议的请求体中设置 `stream: true`，服务端以 SSE 格式逐块返回 `delta`。Chat Completions 和 Responses 均支持此参数。

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

stream = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "解释量子计算"}],
    stream=True
)
for chunk in stream:
    print(chunk.choices[0].delta.content or "", end="", flush=True)
```

**关键参数：**

- `stream`（bool）：开启流式输出。默认 `false`。
- `stream_options.include_usage`（bool）：流式结束时在最后一个 chunk 中附带 token 用量统计。
- `enable_thinking` + `thinking_budget`：开启思考模式时，思考过程同样以流式 delta 返回，客户端可据此分区渲染"思考"与"回答"。

### DashScope 原生协议

DashScope 通过请求头 `X-DashScope-SSE: enable` 或参数 `incremental_output: true` 启用增量流式输出。每次回调仅包含新增内容，而非累积全文。

### CLI

`bl text chat` 在终端（TTY）环境下默认开启流式输出（`--stream`）。管道或脚本中需显式传入 `--stream` 才会启用。注意 `--batch` 模式强制非流式，二者互斥。

---

## 场景二：实时语音识别（Realtime ASR）

通过 WebSocket 建立长连接，客户端持续推送音频帧，服务端返回中间识别结果和最终结果。适用于实时字幕、语音指令、会议转写等场景。

**通用接入要点：**

- 协议：WebSocket，握手时通过 Header 或 URL 参数传递 `api-key`。
- 音频格式：采样率、编码格式、声道数因模型而异，需按子模块文档配置。
- 中间结果：服务端在语句未完成时即返回 partial transcript，客户端可实时展示。

---

## 场景三：实时语音合成（Realtime TTS）

与非实时 TTS（提交全文、等待完整音频）不同，Realtime TTS 支持逐句或逐段输入文本，服务端流式返回音频片段。适用于对话系统的语音回复、流式播报等需要"边生成边播放"的场景。

---

## 场景四：实时多模态对话（Omni Realtime）

Qwen-Omni-Realtime 支持音频 + 视频的端到端实时交互。客户端通过长连接同时发送音频流和视频帧，模型实时理解并生成语音/文本回复。

**AOQ SDK 核心流程：**

```
createEngine → connect → enableSendMediaStream → 音视频操作 → disconnect → destroy
```

- **声明式状态管理**：设置目标状态后 SDK 自动完成切换，通过回调通知进度。
- **媒体流控制**：部分模型要求收到 `session.updated` 事件后才能开始接收媒体数据，需通过 `enableSendMediaStream` 精确控制发送时机。
- **自定义采集/播放**：支持外部 PCM 音频注入和原始/编码视频帧推送（两种模式不可混用）。

**平台覆盖：** Windows (C++)、macOS (ObjC)、Electron (TS)、Linux (C++/Python)、Android (Java)、iOS (ObjC)、HarmonyOS (ArkTS)、Web (JS)。

**Web 端特殊要求：**
- 依赖 WebTransport（HTTP/3 / QUIC），必须在 HTTPS 安全上下文中运行。
- 调用 `AoqClientEngine.isAoqSupported()` 检查浏览器兼容性。
- npm 包名：`aoq-web-sdk`。

---

## 场景五：实时翻译（LiveTranslate）

Qwen-LiveTranslate-Realtime 面向跨语言的流式音视频内容转换，支持持续音频输入的实时翻译输出。与 Qwen-Audio-Realtime（侧重交互式音频推理）和 Qwen-Audio-Live（侧重持续流处理）定位不同，选型时需区分。

---

## 关键配置与注意事项

### 连接管理

| 关注点 | 建议 |
|--------|------|
| 网络稳定性 | 实时 API 依赖长连接，务必实现超时检测与自动重连 |
| 并发限制 | 不同模型对并发连接数、单次会话时长有独立限制，查阅对应子模块文档 |
| SDK 连接池 | Java SDK 默认 `connectionPoolSize=32`、`readTimeout=300s`；高并发场景按需调大，`maximumAsyncRequests` 须 ≤ 连接池大小 |
| 临时鉴权 | 浏览器/移动端应通过后端生成临时 API Key（有效期 1–1800 秒），避免永久 Key 泄露 |

### 非实时 vs 实时的选型边界

非实时音视频 API（audio-api-directory）采用 HTTP RESTful 接口，面向文件级离线处理，**不适用于实时对话、直播字幕等毫秒级响应场景**。如果业务需要流式 ASR 或流式 TTS，必须使用 realtime-api-directory 下的对应模块，而非简单地在非实时接口上开启 streaming 参数。

### Batch 模式与流式互斥

CLI 的 `--batch` 参数触发单次同步批量推理，强制关闭流式输出（超时 60–3600 秒）。异步文件批量推理（`bl batch create`）同样不支持流式。需要流式输出时不要使用任何 batch 模式。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [audio api directory](../api/audio-api-directory.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [cli capabilities](../guides/cli-capabilities.md)
- [use cases](../guides/use-cases.md)
- [more about models](../api/more-about-models.md)



