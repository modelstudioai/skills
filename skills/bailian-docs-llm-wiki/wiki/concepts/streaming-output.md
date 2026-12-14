# 流式输出

流式输出（Streaming Output）是指模型在生成响应时，不等待完整结果生成完毕，而是以增量数据块的形式实时返回给客户端的技术机制。在百炼平台中，这通常通过 Server-Sent Events (SSE) 协议实现，旨在显著降低首字延迟（Time to First Token, TTFT），提升用户交互的即时感与体验流畅度。

## 百炼平台中的应用场景

流式输出是百炼平台多个核心 API 模块的标准或推荐调用方式，具体应用如下：

### 1. 文本生成与大模型对话
在调用 Qwen Plus、Max、Flash 等通用大模型时，开启流式输出可避免长文本生成导致的请求超时。
*   **[OpenAI 兼容接口](openai-compatible-interface.md)**：设置 `stream=True`。响应内容位于每个数据块的 `choices[0].delta.content` 字段中，客户端需自行拼接。
*   **深度思考模式**：部分模型（如 Qwen3 开源版、Omni 系列）在开启 `enable_thinking: true` 时，**仅支持**流式输出方式调用，以便实时展示思维链 (`reasoning_content`)。
*   **Token 统计**：若需在流式结束时获取 Token 消耗详情，需额外配置 `stream_options={"include_usage": True}`。

### 2. RAG 知识问答
在百炼的知识检索与问答 API 中，流式输出是**强制要求**。
*   **接口限制**：调用 `/api/v2/apps/knowledge/chat` 时，参数 `stream` **必须为 `true`**。非流式请求将直接失败。
*   **过程可见性**：流式响应不仅包含最终答案，还允许开发者接收中间过程（如规划步骤、工具调用状态），便于前端展示“正在搜索...”、“正在分析...”等动态状态。

### 3. 语音识别 (ASR)
对于实时或近实时的语音转文字场景，流式输出支持逐字或分句返回结果。
*   **HTTP API (Qwen-Audio-ASR Flash)**：通过在请求头中设置 `X-DashScope-SSE: enable` 开启。注意：该模式下，通常仅当音频时长不少于 1 分钟时，系统才会以 SSE 方式分多次返回结果；短音频可能仍采用同步返回。
*   **Realtime API**：在 WebSocket 连接中，ASR 模型天然支持流式传输，分为 Message 模式（整句返回）和 Streaming 模式（逐字/片段返回），适用于低延迟字幕生成等场景。

### 4. 垂直领域智能体 (如通义法睿)
在法律咨询、合同审查等复杂任务中，建议开启流式输出以提升用户体验。
*   **参数配置**：在 API 请求体中设置 `stream: true`。
*   **优势**：法律推理过程较长，流式输出允许用户在模型逐步生成回答时即开始阅读，减少等待焦虑。

## 关键参数与配置指南

不同接入方式下，启用流式输出的配置项有所差异，开发者需注意区分：

| 接入方式 / 场景 | 关键参数/头部 | 值/说明 | 备注 |
| :--- | :--- | :--- | :--- |
| **OpenAI 兼容 SDK** | `stream` | `True` | Python/Node.js 等 SDK 中常用布尔值。 |
| **DashScope HTTP API** | `X-DashScope-SSE` | `enable` | 需在 HTTP Header 中显式设置。 |
| **RAG 知识问答 API** | `stream` | `true` | **必填**，否则报错。 |
| **通义法睿 API** | `stream` | `true` | 建议开启，以 SSE 方式接收增量数据。 |
| **流式 Token 统计** | `stream_options` | `{"include_usage": True}` | 仅在 [OpenAI 兼容接口](openai-compatible-interface.md)中有效，用于最后获取用量。 |

## 开发者最佳实践

1.  **客户端处理逻辑**：
    *   流式响应由多个 JSON 数据块组成，每个块以 `data:` 开头，以 `\n\n` 结尾。
    *   最后一个数据块通常为 `[DONE]`，表示流结束。
    *   务必实现缓冲机制，将接收到的 `delta` 内容追加到本地字符串变量中，而非直接覆盖。

2.  **错误处理**：
    *   流式连接可能在传输过程中中断。建议在客户端实现重连机制或超时检测。
    *   若遇到 HTTP 429（限流），流式请求同样会失败，需结合指数退避策略进行重试。

3.  **性能优化**：
    *   对于高频短回复场景（如简单闲聊），非流式调用可能因网络开销更小而在总耗时上略优，但流式在感知速度上始终占优。
    *   在 RAG 场景中，结合 `enable_cache_control: true` 使用流式输出，可有效降低多轮对话的首包延迟并节省成本。

## 关联主题页

- [realtime api directory](../api/realtime-api-directory.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [model experience text generation model](../guides/model-experience-text-generation-model.md)


