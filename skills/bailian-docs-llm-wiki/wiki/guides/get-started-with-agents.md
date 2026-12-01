# get started with agents

百炼平台的 Agent 功能支持开发者快速构建具备规划、工具调用和多步推理能力的智能体应用。它基于大模型驱动，提供标准化接口与灵活的控制参数，适用于客服助手、数据查询、自动化工作流等场景。本文档聚焦于基础接入路径与关键实践要点。

## 支持的模型/功能

当前 Agent 服务支持 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 三类模型（详见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)），其中 `qwen-max` 推荐用于复杂任务规划，`qwen-turbo` 适用于低延迟轻量级调用。Agent 内置工具发现、[函数调用](../concepts/function-calling.md)自动编排、多轮状态维护能力，并支持自定义工具注册（参见 [Agent 服务概览](../../raw/get-started-with-agents/agent-overview.md)）。

> **注意**：原始文档中未明确说明 `qwen2.5-72b` 是否支持 Agent 模式；根据 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 的模型列表，该型号暂未列入官方支持范围，实际调用将返回 `model_not_supported` 错误。

## 关键参数

调用 Agent 接口时，必需参数包括：
- `model`: 必须为上述支持的模型之一；
- `input.messages`: 至少包含一条用户消息（role: `user`）；
- `tools`: 工具定义数组，每项含 `name`、`description` 和 `parameters`（OpenAPI 3.0 格式）；
- `enable_thinking`: 布尔值，启用后触发多步推理（默认 `true`）。

其他常用参数：`max_iterations`（默认 10，最大 20）、`temperature`（影响工具选择多样性）、`tool_choice`（可设为 `"auto"` 或指定工具名）。

## 使用方式

1. 在控制台创建 Agent 应用，获取 `app_id`；  
2. 调用 `/v1/agents/chat/completions` 接口（HTTP POST），携带 `Authorization: Bearer <api_key>`；  
3. 请求体需符合 OpenAI 兼容格式，工具定义需严格校验 JSON Schema（参考 [Agent 服务概览](../../raw/get-started-with-agents/agent-overview.md) 中的 schema 示例）；  
4. 响应中 `choices[0].message.tool_calls` 字段返回工具调用计划，`content` 字段可能含中间思考过程（当 `enable_thinking=true` 时）。

## 限制和注意事项

- 单次请求最大 `max_iterations` 为 20，超出将被截断并返回 `stopped_by_max_iterations`；  
- 工具参数 `parameters` 中若含 `required` 字段，其值必须为字符串数组（非布尔值），否则触发校验失败；  
- Agent 不支持流式响应（`stream: true` 将被忽略），所有输出为完整 JSON 响应；  
- 自定义工具的 `name` 仅允许小写字母、数字和下划线，且长度 ≤ 64 字符。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


