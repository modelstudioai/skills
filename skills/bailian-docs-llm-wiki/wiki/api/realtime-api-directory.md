# realtime api directory

百炼平台的实时音视频 API 目录汇总了所有支持流式交互的模型接口，涵盖多模态对话、语音识别、语音合成及实时翻译等场景。开发者可通过 WebSocket 协议与模型建立长连接，实现低延迟的音视频输入输出处理。本页面梳理各子模块的能力范围与接入方式，帮助快速定位所需接口。

## 支持的模型与功能

根据 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 文档，平台提供以下实时 API 子模块：

| 子模块 | 说明 |
|--------|------|
| **概述** | 实时 API 的整体架构、协议规范与通用接入流程 |
| **实时多模态（Omni）** | 支持音频、视频、文本等多模态输入的实时交互 |
| **实时语音识别（ASR）** | 流式语音转文字，适用于实时字幕、会议记录等场景 |
| **实时语音合成（TTS）** | 流式文本转语音，支持低延迟逐句输出 |
| **Qwen-Audio-Realtime** | 基于 Qwen-Audio 的实时音频理解与对话 |
| **Qwen-Audio-Live** | Qwen-Audio 的直播/持续音频流处理模式 |
| **实时音视频翻译（LiveTranslate）** | 实时语音翻译，支持跨语言的流式音视频转换 |

## 关键参数与使用方式

各子模块共享统一的 WebSocket 接入范式，核心流程如下：

1. **建立连接** — 通过 WebSocket 端点发起握手，携带 API Key 进行鉴权。
2. **发送配置** — 在首帧消息中指定模型名称、音频格式（采样率、编码）、输出模式等参数。
3. **流式交互** — 客户端持续推送音频/视频帧，服务端实时返回识别结果、合成音频或模型响应。
4. **关闭会话** — 发送结束信号或断开连接，释放资源。

> **注意**：不同子模块的具体参数（如 `model`、`audio_format`、`sample_rate`）存在差异，请以各子模块的详细文档为准。建议先阅读 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 中的概述部分了解通用协议规范，再进入对应子模块查阅专属参数。

### 典型接入示例（伪代码）

```python
import websocket

ws = websocket.create_connection(
    "wss://dashscope.aliyuncs.com/api-ws/v1/inference",
    header={"Authorization": "Bearer <YOUR_API_KEY>"}
)

# 发送任务启动帧
ws.send(json.dumps({
    "header": {"action": "run-task", "task_id": "<uuid>"},
    "payload": {
        "model": "<model-name>",
        "input": {},
        "parameters": {"format": "pcm", "sample_rate": 16000}
    }
}))

# 持续发送音频数据帧 ...
# 接收服务端流式响应 ...
```

## 限制与注意事项

- **协议要求**：实时 API 均基于 WebSocket，不支持普通 HTTP REST 调用。
- **并发与配额**：实时会话占用长连接资源，需关注账号级别的并发上限和 QPS 限制。
- **音频格式**：各模型对输入音频的采样率、位深、编码格式有明确要求，不匹配会导致识别失败或静默错误。
- **超时机制**：长时间无数据推送的连接可能被服务端主动断开，建议实现心跳或保活逻辑。
- **模型选择**：Qwen-Audio-Realtime 与 Qwen-Audio-Live 面向不同使用场景，前者侧重交互式对话，后者侧重持续流处理，请根据业务需求选择。详细区别参见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 下各子模块文档。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)


