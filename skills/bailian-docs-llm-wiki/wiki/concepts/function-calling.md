# 函数调用

函数调用（Function Calling）是百炼平台支持的一种结构化工具协同能力，允许大模型在推理过程中主动识别用户意图、生成符合预定义 Schema 的函数调用请求（而非仅输出自然语言），从而将复杂任务分解为可执行的程序逻辑。该能力使模型具备与外部系统（如数据库、API、业务服务）安全、可控交互的能力，是构建智能 Agent、自动化工作流和增强型 RAG 应用的核心机制。

## 在百炼平台的不同场景中，这个概念如何使用

- **标准文本生成模型（如 `qwen-max`、`qwen-plus`）**：通过在请求中传入 `tools` 数组（定义函数名、描述、参数 Schema）及 `tool_choice` 策略（如 `"auto"` 或 `"required"`），模型可在响应中返回 `tool_calls` 字段，包含函数名与 JSON 参数；开发者需解析并执行对应函数，再将结果以 `tool_message` 形式追加到对话历史中继续调用。
- **[OpenAI 兼容接口](openai-compatible-api.md)（`/chat/completions`）**：完全兼容 OpenAI 的 `tools` / `tool_choice` / `tool_calls` 协议，无需修改现有 LangChain、LlamaIndex 等框架代码，只需切换 `base_url` 和模型名即可启用。
- **Conversations API（会话管理）**：支持在持久化会话中跨轮次维持工具调用上下文，配合 `previous_response_id` 可实现多步函数编排（例如：查天气 → 查航班 → 预订酒店），状态由平台自动管理。
- **不适用场景**：函数调用目前**不支持**异步多模态任务（如文生图）、实时音视频 AOQ 流式接口、Embedding 模型及批量 Batch 接口；也不适用于 `response_format=json_object` 模式（二者互斥）。

## 关键参数和配置

| 参数 | 说明 | 示例值 | 注意事项 |
|------|------|--------|----------|
| `tools` | 必填，函数定义列表，每个元素含 `type="function"`、`function.name`、`function.description`、`function.parameters`（JSON Schema 格式） | `[{"type":"function","function":{"name":"get_weather","description":"获取指定城市当前天气","parameters":{"type":"object","properties":{"city":{"type":"string"}}}}}]` | `parameters` 必须为合法 JSON Schema，不支持 `anyOf`/`oneOf`；建议使用 `required` 字段明确必填项 |
| `tool_choice` | 可选，控制模型是否及如何调用函数：<br>• `"auto"`（默认）：由模型自主决定<br>• `"none"`：禁止调用<br>• `{"type":"function","function":{"name":"xxx"}}`：强制调用指定函数 | `"auto"` 或 `{"type":"function","function":{"name":"get_weather"}}` | 强制调用时，若模型无法匹配参数，将返回错误而非降级为文本回复 |
| `parallel_tool_calls` | 可选，布尔值，默认 `true`；设为 `false` 时模型每次仅生成一个 `tool_call`，便于串行处理 | `false` | 对依赖执行顺序的工具链（如“查库存→扣库存→创建订单”）建议关闭并显式控制流程 |
| `enable_thinking`（仅部分模型） | 可选，启用思维链推理辅助函数选择，可能提升复杂意图识别准确率，但增加延迟与 token 消耗 | `true` | 仅 `qwen4-max` 等新版模型支持，旧模型忽略该参数 |

> ⚠️ 重要限制：  
> - `tools` 中函数名与参数名**区分大小写**，且不可含空格或特殊字符；  
> - 单次请求最多支持 10 个 `tools`；  
> - 工具调用返回结果（`tool_message`）需严格按 `{ "role": "tool", "content": "...", "tool_call_id": "..." }` 格式构造，否则后续调用将失败；  
> - 函数调用本身不计费，但模型生成 `tool_calls` 及后续响应均计入 token 消耗。

## 面向开发者，简洁实用

- ✅ **快速验证**：CLI 中使用 `bailian chat --model qwen-max --message "帮我查北京明天的天气" --tools '[{"function":{"name":"get_weather","parameters":{"city":"string"}}}]'`  
- ✅ **SDK 推荐模式（Python）**：  
  ```python
  response = client.chat.completions.create(
      model="qwen-max",
      messages=[{"role": "user", "content": "查上海和杭州的PM2.5"}],
      tools=tools,  # 预定义的 tools 列表
      tool_choice="auto"
  )
  if response.choices[0].message.tool_calls:
      for call in response.choices[0].message.tool_calls:
          result = execute_tool(call.function.name, json.loads(call.function.arguments))
          # 构造 tool_message 并再次调用
          messages.append({"role": "tool", "content": json.dumps(result), "tool_call_id": call.id})
  ```
- ✅ **调试技巧**：开启 `stream=False` + `response_format=text` 可先观察模型是否理解工具意图；生产环境务必校验 `tool_calls` 中的 `arguments` 是否符合 Schema，避免 JSON 解析异常。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [more about models](../api/more-about-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


