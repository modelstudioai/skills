# 流式输出

流式输出（Streaming Output）是百炼平台提供的一种实时响应机制，允许模型在生成结果过程中，将输出内容以增量方式分块（通常为 token 级别）持续返回给客户端，而非等待全部推理完成后再一次性返回完整响应。该机制显著降低端到端延迟，提升用户体验，尤其适用于长文本生成、实时对话、前端渐进渲染等场景。

## 在百炼平台的不同场景中如何使用

- **标准文本生成（Qwen 系列）**：调用 `Generation` SDK 或 OpenAI 兼容 `/v1/chat/completions` 接口时，设置 `stream=True` 即可启用流式响应；服务端以 Server-Sent Events（SSE）格式逐帧推送 `delta.content` 片段。
- **Agent 应用与 RAG 场景**：在启用了插件调用或知识库检索的 Agent 请求中，同样支持 `stream=True`；此时流式输出包含模型思考过程、工具调用决策及最终答案片段，便于构建带中间状态反馈的智能界面。
- **[OpenAI 兼容接口](openai-compatible-interface.md)（Responses / Conversations）**：`responses` 接口原生支持流式，且自动维护对话上下文；`conversations` API 结合 `previous_response_id` 可实现跨请求的流式会话延续。
- **实时音视频交互（AOQ SDK）**：虽不属传统 HTTP 流式，但 AOQ 的双向媒体流（如 `Qwen-Omni-Realtime`）本质是低延迟流式数据通道，需配合 `enableSendMediaStream` 等控制方法实现帧级流控，属于流式输出在实时模态下的延伸实践。
- **批量与文件处理**：`batch-chat` 接口支持同步批量流式（单请求多会话并行流式），而异步任务（如文生图）本身不支持流式，需通过事件回调获取最终结果。

> ⚠️ 注意：流式输出仅适用于**同步请求类接口**；异步任务（`/tasks`）、文件上传、Embedding 等非生成类接口不支持流式。

## 关键参数和配置

| 参数 | 类型 | 作用 | 是否必需 | 说明 |
|------|------|------|----------|------|
| `stream` | `bool` | 启用流式响应模式 | 否（默认 `False`） | 设为 `True` 后，响应头为 `Content-Type: text/event-stream`，客户端需按 SSE 协议解析。 |
| `incremental_output` | `bool` | 启用增量式流式（避免重复返回历史 tokens） | 否（仅当 `stream=True` 时生效） | 默认 `False`；设为 `True` 时，每帧 `delta.content` 仅含本次新增 token，而非累积内容，推荐前端直接追加渲染。 |
| `timeout` | `int`（秒） | 客户端 HTTP 连接超时时间 | 推荐显式设置 | 流式请求易受网络抖动影响，建议设为 `60` 秒以上（如 `120`），避免连接过早中断；SDK 初始化时可通过 `timeout` 参数全局配置。 |

- **SDK 示例（Python）**：
  ```python
  from dashscope import Generation
  response = Generation.call(
      model='qwen-plus',
      messages=[{'role': 'user', 'content': '写一首五言绝句'}],
      stream=True,
      incremental_output=True,  # 关键：启用增量输出
      timeout=120
  )
  for chunk in response:
      if chunk.output and chunk.output.text:
          print(chunk.output.text, end='', flush=True)  # 实时打印新 token
  ```

- **[OpenAI 兼容接口](openai-compatible-interface.md)示例（cURL）**：
  ```bash
  curl -X POST "https://dashscope.aliyuncs.com/api/v1/chat/completions" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
          "model": "qwen-plus",
          "messages": [{"role": "user", "content": "解释量子纠缠"}],
          "stream": true,
          "incremental_output": true
        }'
  ```

## 面向开发者的重要提示

- ✅ **必须按 SSE 协议解析**：流式响应为多行文本，每行以 `data:` 开头，末尾空行分隔；不可当作普通 JSON 解析。
- ✅ **增量输出是最佳实践**：务必设置 `incremental_output=True`，否则每帧会重复返回全部已生成内容，造成带宽浪费与前端重复渲染。
- ✅ **错误仍需完整捕获**：流式请求中若发生错误（如鉴权失败、模型不可用），服务端会在流末尾发送 `error` 事件，客户端需监听并处理。
- ❌ **不支持部分功能组合**：`stream=True` 与 `tool_choice="none"` 或强制禁用工具调用的场景可能被忽略；流式下 `max_tokens` 仍生效，但截断发生在流结束时。
- 📌 **调试建议**：本地开发可用 `curl` + `--no-buffer` 查看原始流；生产环境建议使用成熟 SSE 客户端库（如 Python 的 `sseclient-py`、JS 的 `EventSource`）。

## 关联主题页

- [preparations](../api/preparations.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [more about models](../api/more-about-models.md)
- [application support](../guides/application-support.md)


