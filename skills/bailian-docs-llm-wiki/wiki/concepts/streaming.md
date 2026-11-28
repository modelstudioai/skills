# 流式输出

流式输出（Streaming Output）是百炼平台提供的一种实时响应机制，允许模型在生成过程中逐 token（或逐 chunk）向客户端推送结果，而非等待全部内容生成完毕后一次性返回。该机制显著降低端到端延迟，提升用户体验，尤其适用于长文本生成、实时对话、TTS 音频流、Agent 增量思考等交互场景。

## 在百炼平台的不同场景中如何使用

- **标准文本生成**：调用 `/v1/chat/completions` 或 `/api/v1/services/aigc/text-generation/generation` 时，设置 `stream: true`，服务端以 Server-Sent Events（SSE）格式返回 `data: {...}` 消息流，每个事件包含 `output.choices[0].delta.content` 字段（新增 token），最终以 `data: [DONE]` 结束。
- **语音合成（TTS）**：`speech-tts` 模型支持流式输出音频片段（如 PCM 或 Opus 分块），需配合 `stream: true` 及客户端音频解码/播放能力，实现低延迟语音播报。
- **实时交互模型（如 Qwen-Omni-Realtime、Qwen-Audio-Realtime）**：不通过 HTTP SSE，而是基于 AOQ SDK 建立 WebSocket/WebTransport 双向流，实现毫秒级音频/视频帧级实时收发，属于更底层的“媒体流式”而非文本流式。
- **Agent 应用与前端渲染**：启用 `stream: true` 后，前端可结合 `incremental_output: true`（仅返回增量内容，避免重复渲染），实时解析并流式渲染 Markdown、代码块、链接等富文本格式。
- **不支持场景**：全模态模型（如 `qwen-omni`）当前明确不支持流式输出，设置 `stream: true` 将直接返回 `400 Bad Request`；异步任务类模型（如文生图、文生视频）也不适用流式，必须通过轮询或事件总线获取最终结果。

## 关键参数和配置

- `stream`: 布尔值，必填参数（默认为 `false`）。设为 `true` 启用流式响应。CLI 工具需显式传入 `--stream`（v0.8.0+ 支持，旧版本静默忽略）。
- `incremental_output`: 布尔值，仅在 `stream: true` 时生效（部分 SDK/应用层支持）。设为 `true` 表示服务端只返回本次新增内容（delta），而非累计全文本，便于前端高效更新 DOM。
- 客户端要求：
  - HTTP 流式请求需正确处理 SSE 协议（监听 `message` 事件，按行解析 `data:` 字段）；
  - 推荐设置合理的 `timeout`（建议 ≥ 120s），避免因长生成过程触发连接中断；
  - Python SDK 默认启用流式自动解析；JavaScript/TypeScript SDK 提供 `on('chunk')` 事件回调；Java SDK 需使用 `StreamResponseHandler`。

> ⚠️ 注意：`stream: true` 时，响应体结构与非流式不同——无 `output.text` 字段，所有内容均位于 `output.choices[0].delta.content` 中；错误仍通过 HTTP 状态码（如 `400`, `429`, `500`）和标准 error body 返回，**不会**混入 SSE 流。

## 面向开发者，简洁实用

- ✅ **推荐做法**：对用户可见的生成场景（如聊天界面、代码补全、报告生成）一律启用 `stream: true`，搭配前端防抖/节流与 Markdown 增量解析，获得“打字机”般自然体验。
- ✅ **性能优化**：高并发下，复用 HTTP 连接池（如 Python 的 `httpx.AsyncClient`、Java 的 `OkHttpClient` 连接池配置），避免流式请求频繁建连。
- ❌ **避免陷阱**：
  - 不要对 `stream: true` 请求做同步阻塞等待（如 Python `requests.get(...).json()`），必须使用流式读取接口；
  - 全模态模型（`qwen-omni`）禁用 `stream`，否则报错；
  - CLI 旧版本（< v0.8.0）不识别 `--stream`，请升级或改用 API/SDK；
  - 流式响应中不包含 `usage` 字段，如需统计 token 消耗，须在 `data: [DONE]` 后单独发起计费查询（部分 SDK 自动聚合）。

如需调试流式行为，可使用 `curl` 直接观察原始 SSE 输出：
```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-plus","messages":[{"role":"user","content":"写一首五言绝句"}],"stream":true}'
```

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with models](../guides/get-started-with-models.md)
- [more about models](../api/more-about-models.md)
- [model experience](../guides/model-experience.md)
- [application support](../guides/application-support.md)


