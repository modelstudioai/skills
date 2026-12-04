# 流式输出

流式输出（Streaming）是指模型在生成过程中逐步返回结果，而非等待全部生成完毕后一次性响应。百炼平台通过 SSE（Server-Sent Events）和 WebSocket 两种协议支持流式输出，适用于需要低延迟、实时交互的场景。

## 在不同场景中的使用方式

### 文本生成（Chat Completions / DashScope）

在 [OpenAI 兼容接口](openai-compatible-api.md)和 DashScope 原生接口中，设置 `stream=True` 即可启用流式输出。服务端以 SSE 格式逐块推送生成内容，客户端迭代读取每个 chunk 并拼接或即时展示。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
stream = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    stream=True,
)
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

**思考模式下的流式输出**：启用 `enable_thinking` 后，流式响应中会包含两个字段——`reasoning_content`（思考过程）和 `content`（最终回复），开发者可分别处理或选择性展示。

### 实时音视频（WebSocket）

实时类 API（Omni Realtime、Realtime ASR、Realtime TTS、Qwen-Audio-Realtime 等）基于 WebSocket 长连接，输入和输出均为流式。客户端持续发送音频/视频数据帧，同时监听服务端推送的识别结果或合成音频片段。这类场景天然为流式设计，无需额外开关参数。

### 非实时音视频（异步任务）

非实时音视频接口（离线语音识别、音频打标等）采用异步提交 + 轮询模式，**不支持流式输出**。如需低延迟流式处理，应选用对应的实时 API。

### 特定模型的强制流式

部分模型仅支持流式输出，例如 **QVQ** 模型。调用此类模型时必须设置 `stream=True`，否则请求将失败。

## 关键参数与配置

| 参数 | 说明 | 适用接口 |
|------|------|----------|
| `stream` | 布尔值，设为 `true` 启用 SSE 流式输出 | Chat Completions、Responses、DashScope |
| `stream_options` | 控制流式响应的附加行为（如是否返回 usage 统计） | [OpenAI 兼容接口](openai-compatible-api.md) |
| `incremental_output` | DashScope 原生接口的增量输出控制，决定每次推送是全量还是增量 | DashScope |

### 协议差异速查

| 协议 | 传输方式 | 启用方式 |
|------|----------|----------|
| OpenAI 兼容 | HTTP SSE | `stream=True` |
| Anthropic 兼容 | HTTP SSE | `stream=True` |
| DashScope 原生 | HTTP SSE | 请求头或参数指定流式 |
| 实时音视频 | WebSocket | 默认流式，无需额外参数 |

## 开发注意事项

1. **错误处理**：流式连接中途可能因超时或限流断开，客户端需实现重试逻辑；WebSocket 场景还需心跳保活与自动重连。
2. **Token 计量**：流式输出的计费与非流式一致，按实际生成的总 token 数计算，不会因分块推送而额外收费。
3. **并发限制**：流式连接占用时间更长，高并发场景下更容易触及 RPM/TPM 配额上限，建议提前申请配额提升。
4. **框架集成**：LangChain 等框架通常提供 `streaming=True` 参数或 `.stream()` 方法，底层仍映射到上述 `stream` 参数。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [audio api directory](../api/audio-api-directory.md)
- [use cases](../guides/use-cases.md)


