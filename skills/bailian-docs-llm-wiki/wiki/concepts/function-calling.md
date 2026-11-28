# 函数调用

函数调用（Function Calling）是百炼平台支持的一种结构化工具协同能力，允许大模型在生成响应前，根据用户意图自动识别并调用预定义的外部函数（如查询数据库、调用天气 API、执行计算等），再将函数返回结果整合进最终回复。该能力无需额外开启，对所有支持的文本生成模型（如 `qwen-max`、`qwen-plus`、`qwen-turbo`）默认启用。

## 在百炼平台的不同场景中如何使用

- **标准同步调用（HTTP/API/CLI）**：在 `input.messages` 中传入 `tools` 数组（定义函数 schema）和 `tool_choice` 策略（如 `"auto"` 或 `"required"`），模型会在必要时返回 `tool_calls` 字段，包含函数名与参数；开发者需自行执行对应函数，并将结果以 `tool_message` 形式追加到消息历史中，再次请求完成终态响应。  
- **[OpenAI 兼容接口](openai-compatible-api.md)**：完全遵循 OpenAI 的 `tools` / `tool_choice` / `tool_calls` 协议，可直接使用 `openai==1.45.0+` SDK 调用，无需修改逻辑；注意 `model` 参数必须填百炼原生模型 ID（如 `qwen-plus`），不可填 `gpt-4o` 等 OpenAI 模型名。  
- **LangChain 集成**：通过 `BailianChatModel` 的 `bind_tools()` 方法绑定工具列表，调用 `invoke()` 后可获取 `AIMessage.tool_calls`，支持原生解析与自动执行（需配合 LangChain 的 `ToolNode` 或自定义 `Runnable`）。  
- **不支持场景**：函数调用仅适用于文本生成类模型；多模态（VL）、文生图/视频、实时音视频等异步或流式模型暂不支持该能力。

## 关键参数和配置

- `tools`: 必填数组，每个元素为符合 OpenAI Tool Schema 规范的 JSON 对象（含 `type="function"`、`function.name`、`function.description`、`function.parameters`）；参数 schema 建议使用 JSON Schema Draft 07 子集（不支持 `anyOf`/`oneOf` 等高级关键字）。  
- `tool_choice`: 可选字符串或对象，控制调用策略：  
  - `"auto"`（默认）：由模型自主决定是否调用及调用哪个函数；  
  - `"none"`：禁止调用任何函数；  
  - `"required"`：强制调用至少一个函数；  
  - `{"type": "function", "function": {"name": "xxx"}}`：指定必须调用某函数。  
- `parallel_tool_calls`: ❌ 不支持 — 百炼当前仅支持单次请求最多触发一个函数调用（即 `tool_calls` 数组长度 ≤ 1），若需并发调用，请自行拆分为多次请求。  
- 工具执行后，需将结果构造为 `tool_message` 并追加至 `input.messages`，格式为：  
  ```json
  {
    "role": "tool",
    "content": "<JSON string of function result>",
    "tool_call_id": "<id from original tool_calls[0].id>"
  }
  ```  
  注意：`content` 必须为合法 JSON 字符串（非对象），且 `tool_call_id` 必须严格匹配模型返回的 ID。

面向开发者提示：函数调用是“模型决策 + 开发者执行”的协作模式，平台不执行函数本身。务必校验 `tool_calls` 是否存在、参数是否符合 schema、执行结果是否为有效 JSON 字符串，避免因格式错误导致后续请求失败。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [more about models](../api/more-about-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


