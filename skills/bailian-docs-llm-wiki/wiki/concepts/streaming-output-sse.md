# 流式输出与 SSE

流式输出（Streaming Output）是指服务端在生成内容过程中，通过 Server-Sent Events (SSE) 协议将数据分块实时推送给客户端的技术机制。在百炼平台中，该机制主要用于降低首包延迟、提升长文本或复杂任务的用户体验，并支持实时展示模型思考过程及中间状态。

## 应用场景

百炼平台的多个核心 API 均依赖 SSE 实现流式交互，具体场景如下：

### 1. RAG 知识问答
在 DashScope 应用网关体系中，知识问答接口 (`POST /api/v2/apps/knowledge/chat`) **强制要求**使用流式响应。
*   **行为特征**：`stream` 参数必须设置为 `true`，否则请求失败。
*   **阶段划分**：SSE 事件流依次包含规划（Planning）、工具调用（Tool Calling）和生成（Generating）三个阶段的状态更新及最终答案片段。
*   **优势**：结合显式上下文缓存（`enable_cache_control`），可显著降低首包延迟。

### 2. Managed Agents Session API
智能体会话通过订阅 Event SSE 事件流 (`GET /sessions/{session_id}/events/stream`) 实现实时状态同步。
*   **事件类型**：包括助手输出 (`message`)、思考过程 (`reasoning`)、工具调用请求 (`tool_call`) 以及会话状态变更 (`session_status`)。
*   **交互模式**：客户端通过 POST 发送指令（如用户消息、中断、审批），并通过 GET 建立的长连接接收服务端异步推送的执行结果和统计信息（如 Token 消耗）。

### 3. 通义法睿 (Tongyi Farui)
法律行业大模型 API 支持可选的流式返回，适用于法律咨询和合同审查等耗时较长的任务。
*   **配置方式**：在通用请求参数中设置 `stream=true`。
*   **深度思考支持**：开启 `extra.deepThink` 后，SSE 流不仅返回最终结论，还会实时推送推理过程及引用的法规/案例来源，增强可信度。

### 4. 非实时语音合成 (TTS)
部分 TTS 模型（如 MiniMax、Qwen-Audio-TTS）支持流式音频输出，允许在合成过程中逐步接收音频数据块。
*   **适用场景**：当输入文本较长（如超过 3000 字符）时，推荐启用流式输出以优化内存占用和播放启动速度。
*   **功能限制**：某些高级特性（如字级时间戳 `word_timestamp_enabled`）**仅在流式模式下可用**。

## 关键参数与配置

不同 API 对 SSE 的控制参数略有差异，开发者需注意以下核心配置：

| 参数名 | 所属 API | 说明 |
| :--- | :--- | :--- |
| `stream` | RAG, Farui, TTS | 布尔值。RAG 问答中必填且为 `true`；Farui/TTS 中用于切换同步/异步流式模式。 |
| `enable_cache_control` | RAG | 布尔值。开启后可利用上下文缓存加速流式首包返回，但首次写入有计费溢价。 |
| `extra.deepThink` | Farui | 布尔值。开启后 SSE 流中包含思维链（CoT）及引用源信息。 |
| `word_timestamp_enabled` | TTS | 布尔值。仅当 `stream=true` 时生效，返回每个字词的时间戳，用于字幕同步。 |
| `Content-Type` | All | 客户端需处理 `text/event-stream` 类型的响应头。 |

## 开发者注意事项

1.  **连接管理**：SSE 基于 HTTP 长连接。在 Managed Agents 场景中，若会话进入 `idle` 状态，建议关闭连接以释放资源；若需持续监听后续事件，需保持连接活跃或重新建立订阅。
2.  **错误处理**：流式响应中的错误通常通过特定的 SSE 事件类型（如 `error` 或状态码变化）传递，而非直接抛出 HTTP 异常。开发者需在解析流时捕获这些特殊事件。
3.  **超时设置**：由于流式传输可能持续较长时间（尤其是涉及多步工具调用的 Agent 场景），客户端 HTTP 库的读取超时（Read Timeout）应设置得足够大，避免连接意外中断。
4.  **去重逻辑**：在 Agent 事件中，工具审批的 `batch_id` 与 `call_id` 构成复合身份。在处理流式推送的工具调用请求时，务必同时匹配这两个字段进行去重，不能仅依赖 `call_id`。

## 关联主题页

- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [rag api knowledge](../api/rag-api-knowledge.md)


