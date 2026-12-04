# 流式输出

流式输出（Streaming）是指模型在生成过程中逐步返回结果，而非等待全部生成完毕后一次性响应。百炼平台在文本对话、实时音视频、应用调用等场景中均支持流式输出，开发者可通过 SSE（Server-Sent Events）或 WebSocket 协议接收增量数据，显著降低首字延迟，提升交互体验。

## 各场景中的使用方式

### 1. 文本对话 API（HTTP SSE）

通过 OpenAI 兼容 Chat Completions、Responses、Anthropic Messages 及 DashScope 原生接口调用千问系列模型时，均可启用流式输出。服务端以 SSE 格式逐块推送生成内容，客户端逐条解析 `data:` 事件即可实现打字机效果。

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

stream = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你好"}],
    stream=True
)

for chunk in stream:
    delta = chunk.choices[0].delta.content
    if delta:
        print(delta, end="", flush=True)
```

**适用协议与端点：**

| 协议 | 端点路径 | 流式参数 |
|------|----------|----------|
| OpenAI 兼容 Chat | `/compatible-mode/v1/chat/completions` | `stream: true` |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | `stream: true` |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | `stream: true` |
| DashScope 原生 | `/api/v1/services/aigc/text-generation/generation` | 请求头 `X-DashScope-SSE: enable` 或 SDK 参数 |

> **注意**：Batch Chat（同步批量请求）强制非流式，不支持 `stream` 参数。

### 2. 实时音视频 API（WebSocket）

实时多模态对话（Omni）、语音识别（ASR）、语音合成（TTS）、实时翻译（LiveTranslate）等场景基于 WebSocket 长连接实现双向流式交互。与 HTTP SSE 的单向推送不同，WebSocket 允许客户端持续推送音频/视频帧，服务端实时返回处理结果。

核心流程：

1. **建立连接** — 通过 `wss://dashscope.aliyuncs.com/api-ws/v1/inference` 发起握手，携带 API Key 鉴权。
2. **发送配置帧** — 指定模型名称、音频格式（采样率、编码）、输出模式等。
3. **流式交互** — 客户端持续推送数据帧，服务端实时返回识别文本、合成音频或模型响应。
4. **关闭会话** — 发送结束信号或断开连接。

```python
import websocket, json

ws = websocket.create_connection(
    "wss://dashscope.aliyuncs.com/api-ws/v1/inference",
    header={"Authorization": "Bearer <YOUR_API_KEY>"}
)

ws.send(json.dumps({
    "header": {"action": "run-task", "task_id": "<uuid>"},
    "payload": {
        "model": "<model-name>",
        "input": {},
        "parameters": {"format": "pcm", "sample_rate": 16000}
    }
}))

# 持续发送音频帧，接收流式响应 ...
```

> **注意**：实时 API 不支持普通 HTTP REST 调用；长时间无数据推送的连接可能被服务端主动断开，建议实现心跳保活。

### 3. 应用调用（智能体 / 工作流）

调用已发布的智能体应用或工作流应用时，支持同步和流式（SSE）两种响应模式。流式模式下，应用内部模型的生成结果会逐步推送到客户端，适用于需要即时反馈的对话场景。工作流应用因涉及多节点执行，流式输出可让用户更早看到中间结果。

### 4. CLI 工具

百炼 CLI（`bl`）的文本对话命令默认在终端（TTY）环境下开启流式输出：

```bash
bl text chat --message "你好" --stream
```

语音合成同样支持流式：

```bash
bl speech synthesize --text "你好世界" --stream
```

非 TTY 环境（如管道、脚本）下需显式传入 `--stream` 才会启用。

### 5. LangChain 等框架集成

通过 [OpenAI 兼容接口](openai-compatible-api.md)接入 LangChain 时，在 Chain 或 Agent 中设置 `streaming=True` 即可利用流式输出，配合回调处理器实现逐 token 展示。

## 关键参数速查

| 参数 / 配置 | 说明 | 适用场景 |
|-------------|------|----------|
| `stream: true` | 启用 SSE 流式响应 | Chat / Responses / Anthropic API |
| `X-DashScope-SSE: enable` | DashScope HTTP 流式请求头 | DashScope 原生 API |
| `--stream` | CLI 流式开关（TTY 下默认开启） | `bl text chat` / `bl speech synthesize` |
| WebSocket 连接 | 双向流式，无需额外 stream 参数 | 实时 ASR / TTS / Omni / LiveTranslate |
| `audio_format` / `sample_rate` | 音频流格式配置 | 实时音视频 WebSocket 首帧 |

## 开发注意事项

- **错误处理**：流式传输过程中仍可能返回错误事件（如限流、内容安全拦截），客户端需解析每个 chunk 的状态，不能仅依赖 HTTP 状态码。
- **超时与重试**：流式连接耗时较长，客户端应设置合理的读超时；断连后建议实现退避重试，但需注意幂等性。
- **并发配额**：实时 WebSocket 会话占用长连接资源，受账号级并发上限约束；HTTP SSE 请求计入 QPM/TPM 限流。
- **兼容性差异**：[OpenAI 兼容接口](openai-compatible-api.md)的流式行为并非完全等价于 OpenAI 原生 API，部分高级参数（如 `stream_options`）的支持情况请以各协议子文档为准。
- **模型限制**：Qwen-Audio 仅支持 DashScope 协议，不支持 [OpenAI 兼容接口](openai-compatible-api.md)的流式调用；需使用 Qwen-Audio-Realtime 或 Qwen-Audio-Live 的 WebSocket 接口实现实时流式交互。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [capabilities](../guides/capabilities.md)
- [get started with models](../guides/get-started-with-models.md)
- [bailian application calling](../guides/bailian-application-calling.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


