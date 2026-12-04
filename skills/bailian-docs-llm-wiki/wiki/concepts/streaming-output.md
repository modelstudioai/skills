# 流式输出与实时交互

流式输出是指模型在生成过程中逐步返回结果，而非等待全部完成后一次性响应；实时交互则进一步通过长连接实现客户端与服务端之间的双向持续通信。百炼平台在文本生成、智能体应用和音视频处理等场景中均提供了流式能力，开发者可根据延迟要求和交互模式选择合适的接入方式。

---

## 两种流式模式

百炼平台的流式能力分为两大类，协议机制和适用场景不同：

| 模式 | 协议 | 数据方向 | 典型场景 |
|------|------|----------|----------|
| **SSE 流式输出** | HTTP（Server-Sent Events） | 单向：服务端 → 客户端 | 文本对话逐 token 输出、智能体应用实时响应 |
| **WebSocket 实时交互** | WebSocket 长连接 | 双向：客户端 ⇄ 服务端 | 实时语音识别、语音合成、多模态对话、实时翻译 |

**选择原则**：如果只需要"边生成边展示"的文本/多模态结果，使用 SSE 流式输出即可；如果需要持续推送音频帧并实时获取处理结果，使用 WebSocket 实时 API。

---

## 各场景中的使用方式

### 1. Qwen 模型文本对话（Chat Completions / Responses）

在 [OpenAI 兼容接口](openai-compatible-interface.md)中设置 `stream=True`，服务端以 SSE 格式逐 chunk 返回生成内容。适用于聊天界面打字机效果、长文本渐进展示等场景。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    stream=True,
    stream_options={"include_usage": True},
)

for chunk in completion:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

Responses API 同样支持流式，且可通过 `previous_response_id` 自动串联多轮上下文，无需手动拼接消息历史。

### 2. 智能体与工作流应用（Flow Agent API）

DashScope 应用调用接口通过 `stream` 参数控制是否流式输出：

- **DashScope API**：请求体中设置 `"stream": true`，默认 `false`。
- **Responses API（同步）**：兼容 OpenAI SDK 的流式调用方式，适合需要实时交互的智能体场景。
- **Responses API（异步）**：设置 `background=true` 后提交任务再轮询结果，适用于耗时较长的多步工具调用，此时不使用流式输出。

> 工作流与旧版智能体还支持 `messages` 数组传入多轮上下文，配合流式输出可实现连续对话体验。

### 3. CLI 命令行工具

CLI 通过 `--stream` 标志启用流式输出，适合本地调试时观察模型逐步生成的过程：

```bash
bailian chat --model qwen-turbo --prompt "解释量子计算" --stream
```

### 4. 实时音视频 API（WebSocket）

面向低延迟音视频场景，平台提供以下实时模块，均通过 WebSocket 协议通信：

| 模块 | 能力 |
|------|------|
| Omni Realtime | 音频 + 视频 + 文本多模态实时交互 |
| Realtime ASR | 流式语音转文字（实时字幕、会议记录） |
| Realtime TTS | 流式文本转语音（边生成边播放） |
| Qwen-Audio-Realtime | 基于 Qwen 音频模型的实时对话 |
| LiveTranslate | 跨语言实时语音翻译 |

核心交互流程：

1. **建立连接** — 通过 WebSocket 端点发起连接，携带 API Key 鉴权。
2. **发送配置** — 首帧消息指定模型名称、音频格式（采样率、编码）、输出模式。
3. **流式交互** — 客户端持续推送音频/视频帧，服务端实时返回识别结果、合成音频或模型响应。
4. **关闭连接** — 发送结束信号或主动断开。

AOQ SDK 封装了上述 WebSocket 协议细节，支持 Windows (C++)、macOS (ObjC) 等平台，降低实时音视频集成门槛。

### 5. 非实时音视频 API（对比参考）

非实时（离线）音视频 API 采用普通 HTTP 请求，一次性提交完整音频后等待结果返回，**不支持流式处理**。如需实时能力，务必使用对应的实时 API 模块，避免混用接口导致调用失败。

---

## 关键参数速查

### SSE 流式输出相关

| 参数 | 位置 | 说明 |
|------|------|------|
| `stream` | 请求体 | `true` 启用流式，`false`（默认）同步返回 |
| `stream_options.include_usage` | 请求体 | 设为 `true` 时在最后一个 chunk 中返回 token 用量统计 |
| `background` | Responses API 请求体 | `true` 转为异步任务模式，不走流式 |

### WebSocket 实时交互相关

| 配置项 | 说明 |
|--------|------|
| 音频格式 | 多数接口要求 PCM 或特定编码，需在连接时声明采样率和声道数 |
| 并发连接数 | 单账号受配额约束，超出后拒绝新连接 |
| 超时机制 | 长时间无数据推送会被服务端断开，建议实现心跳或重连逻辑 |

### 连接复用优化（高并发场景）

Java SDK（≥ 2.12.0）关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `connectionPoolSize` | 32 | 最大连接数 |
| `maximumAsyncRequests` | 32 | 全局最大并发请求数 |
| `readTimeout` | 300s | 读取超时，流式场景下需确保足够长 |
| `connectionIdleTimeout` | 300s | 空闲连接回收时间 |

Python SDK 通过传入自定义 HTTP 客户端实现连接复用。

---

## 注意事项

- **协议不可混用**：实时 API 仅支持 WebSocket，不接受普通 HTTP REST 调用；SSE 流式输出走标准 HTTP，两者端点和消息格式完全不同。
- **各模块协议差异**：不同实时子模块的 WebSocket 端点和消息协议可能存在差异，请以各模块具体文档为准。
- **计费独立**：语音识别按音频时长计费，语音合成按字符数计费，多模态对话按 token 计费，文本流式与非流式调用计费一致。
- **权限前置**：部分实时模型处于邀测或公测阶段，需先在控制台开通权限。
- **临时 API Key**：在浏览器或移动端等不可信环境中发起流式请求时，应通过后端生成临时 Key（有效期 1–1800 秒），避免永久 Key 泄露。

## 关联主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [getting started](../guides/getting-started.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [more about models](../api/more-about-models.md)
- [audio api directory](../api/audio-api-directory.md)
- [flow agent api](../api/flow-agent-api.md)


