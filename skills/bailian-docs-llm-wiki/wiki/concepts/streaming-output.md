# 流式输出

流式输出（Streaming Output）是百炼平台提供的一种实时响应机制，允许模型在生成结果过程中，将输出内容以增量、分块（chunk）的形式持续返回给客户端，而非等待全部推理完成后再一次性返回完整响应。该机制显著降低端到端延迟，提升用户体验，尤其适用于长文本生成、实时对话、前端渐进式渲染等场景。

## 在百炼平台的不同场景中如何使用

- **文本生成（LLM）**：调用 `/v1/chat/completions` 或 `/v1/services/aigc/text-generation/generation` 时，设置 `stream: true` 即可启用 SSE（Server-Sent Events）流式响应。每个 chunk 包含 `delta.content` 字段（当前新增文本），以及可选的 `delta.tool_calls`（[函数调用](function-calling.md)参数片段）。最终 chunk 包含完整的 `usage` 统计和 `finish_reason`。
  
- **多模态模型（如 qwen-vl-plus、qwen2-vl）**：支持流式输出图像理解类任务的文本描述部分（如“这张图显示……”），但图像/视频本身不流式返回——媒体内容始终通过非流式方式一次性返回或由独立 URL 引用。

- **实时音视频模型（如 Qwen-Omni-Realtime）**：不使用 HTTP 流式（SSE），而是基于 AOQ SDK 的低延迟音视频帧级流式通道，实现毫秒级语音识别与合成反馈。此为协议层流式，与 HTTP `stream` 参数无关，需使用专用 SDK 接入。

- **异步任务（文生图、文生视频）**：**不支持流式输出**。此类任务采用异步工作流（返回 `task_id` + 回调/轮询），因生成过程不可预测且耗时长，不适合 HTTP 流式语义。

> ⚠️ 注意：流式响应下，`messages` 中的 `system` 角色消息可能被部分模型忽略；`delta.content` 在[函数调用](function-calling.md)场景中可能为空字符串，客户端必须容错处理；`usage` 字段仅出现在最后一个 chunk 中。

## 关键参数和配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `stream` | boolean | `false` | 必须显式设为 `true` 才启用流式响应。所有支持流式的模型均通过此统一参数控制。 |
| `stream_options.include_usage` | boolean | `false` | （实验性支持）设为 `true` 可在**每个 chunk** 中包含 `usage` 字段（含已消耗 token 数），便于实时监控；当前仅部分新版模型支持，生产环境建议依赖末尾 chunk 的 `usage`。 |

- **HTTP 头要求**：流式请求需设置 `Accept: text/event-stream`（SDK 通常自动处理）；客户端必须按 SSE 协议解析响应（每行以 `data:` 开头，空行分隔 chunk）。
- **SDK 支持**：推荐使用 `dashscope>=1.20.0` Python SDK 或最新版 TypeScript SDK，内置健壮的流式解析器，自动合并 `delta.content`、拼接 `tool_calls`、提取 `finish_reason`。
- **CLI 工具**：`bailian chat --stream` 命令自动启用并格式化流式输出，适合调试。

## 面向开发者提示

- ✅ **务必检查 `finish_reason`**：`stop`（自然结束）、`length`（达到 `max_tokens`）、`tool_calls`（触发[函数调用](function-calling.md)）等值决定后续逻辑（如是否继续调用工具）。
- ✅ **不要假设 `delta.content` 非空**：尤其在函数调用或结构化输出（`response_format: { "type": "json_object" }`）场景中，中间 chunk 的 `content` 可能为空，仅 `delta.tool_calls` 或 `delta.refusal` 有值。
- ✅ **流式 ≠ 实时语音流**：HTTP `stream: true` 仅适用于文本类模型的 HTTP 接口；实时音视频需使用 AOQ SDK，二者不可混用。
- ❌ **避免手动拼接 JSON**：流式返回的是多个独立 JSON 对象（每个 chunk 是一个完整 JSON），而非一个 JSON 数组。请逐行解析，勿尝试 `json.loads(response_text)` 整体解析。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with models](../guides/get-started-with-models.md)
- [model experience](../guides/model-experience.md)
- [more about models](../api/more-about-models.md)


