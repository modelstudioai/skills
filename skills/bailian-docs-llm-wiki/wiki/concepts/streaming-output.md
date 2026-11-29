# 流式输出

流式输出（Streaming Output）是指模型推理结果以增量、分块的方式实时返回给客户端，而非等待整个响应生成完毕后一次性返回。这种方式显著降低用户感知延迟，适用于对话交互、实时翻译、代码补全等对响应速度敏感的场景。

## 在百炼平台的不同场景中如何使用

- **文本生成（LLM）**：调用 `text-generation` 接口时，设置 `stream=true`，服务端将按 token 或语义片段通过 Server-Sent Events (SSE) 协议持续推送 `delta.content`；客户端可逐块渲染，实现“打字机”效果。
- **多模态生成**：`bl image generate --stream` 或 `bl speech synthesize --stream` 支持流式返回图像分块（如 base64 片段）或音频流（如 PCM/Opus chunk），便于前端边生成边播放/预览。
- **实时音视频（AOQ）**：`Qwen-Omni-Realtime` 等模型通过 AOQ 协议建立双向长连接，支持毫秒级音频/视频流的实时输入与模型侧流式输出（如语音合成流、实时字幕流），不依赖 HTTP SSE。
- **CLI 工具**：`bailian chat --stream` 或 `bl text chat --stream` 自动启用流式模式，终端逐行打印生成内容，提升交互沉浸感。
- **SDK 调用**：Python SDK 中使用 `Generation.stream()` 方法（非 `call()`），返回可迭代的 `StreamResponse` 对象，开发者可通过 `for event in response:` 遍历每个 `delta` 事件。

> ⚠️ 注意：流式输出不可与 `response_format=json_object` 共存；且必须设置请求头 `Accept: text/event-stream`（HTTP API）或使用对应流式 SDK 方法（CLI/SDK）。

## 关键参数和配置

| 参数 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `stream` | boolean | 启用流式响应的核心开关 | `true`（默认 `false`） |
| `Accept` header | string | HTTP 请求头，声明期望接收 SSE 格式 | `text/event-stream` |
| `X-DashScope-Source` | string | 必须声明来源，流式请求同样需包含 | `bailian` |
| `max_tokens` | integer | 仍生效，控制总生成长度上限（流式下为累计 token 数） | `512` |

- **SDK 层封装**：  
  - Python SDK（≥2.0.0）：`dashscope.Generation().stream(...)` 返回 `Generator[StreamResponse, None, None]`，每个 `event` 包含 `event.output.choices[0].delta.content`。  
  - CLI：`--stream` 参数自动处理头信息与解析逻辑，无需手动处理 SSE。  
- **错误处理**：流式请求失败时，服务端会在流末尾发送 `event: error` 消息并附带 `data: {"code": "...", "message": "..."}`，客户端需监听并解析该事件。

## 面向开发者：简洁实用建议

- ✅ **推荐做法**：对交互类应用（聊天界面、IDE 插件）默认启用流式；用 `try/except` 包裹流式迭代，并检查 `event.output` 是否为空（首帧可能仅含 `usage`）。  
- ✅ **性能提示**：流式不降低单 token 计算耗时，但可掩盖延迟——建议配合 `temperature=0.3~0.7` 提升输出稳定性，避免因高随机性导致频繁重绘。  
- ❌ **禁止组合**：勿在流式请求中设置 `response_format=json_object`，否则返回 `400 Bad Request`。  
- 📦 **前端示例（JavaScript Fetch）**：  
  ```javascript
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Accept': 'text/event-stream', 'Authorization': 'Bearer ...' },
    body: JSON.stringify({ model: 'qwen-turbo', input: { messages: [...] }, stream: true })
  });
  const reader = response.body.getReader();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = new TextDecoder().decode(value);
    // 解析 SSE：提取 data: {...} 中的 content 字段
  }
  ```  
- 🧪 **调试技巧**：使用 `curl -N -H "Accept: text/event-stream" ...` 直接观察原始 SSE 流，验证服务端是否正常推送。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with models](../guides/get-started-with-models.md)
- [preparations](../api/preparations.md)
- [capabilities](../guides/capabilities.md)
- [more about models](../api/more-about-models.md)


