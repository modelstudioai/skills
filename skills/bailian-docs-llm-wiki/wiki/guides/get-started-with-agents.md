# get started with agents

Agent 是百炼平台提供的可编程智能体服务，支持开发者通过定义工具、提示词和执行逻辑快速构建具备推理与调用能力的 AI 应用。本文档指导你完成 Agent 的基础配置、调用与调试流程。所有操作均基于百炼 API v3 接口规范，适用于生产环境集成。

## 支持的模型与功能

当前 Agent 服务**仅支持 `qwen-max` 和 `qwen-plus` 两个模型版本**，不支持 `qwen-turbo` 或历史旧版模型（如 `qwen-14b-chat`）。Agent 内置支持多轮对话状态管理、工具自动选择（Tool Calling）、结构化输出约束（JSON Schema）及异步任务轮询。详细能力说明见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

> **注意**：原始文档中提及的“支持任意百炼大模型”已过时；实际接口校验会拒绝非白名单模型请求，该描述与 [Agent 服务概览](../../raw/get-started-with-agents/agent-overview.md) 中的模型兼容性表格存在矛盾，请以后者为准。

## 关键参数

调用 Agent 必须传入以下参数：
- `model`: 固定为 `qwen-max` 或 `qwen-plus`
- `input.messages`: 至少包含一条用户消息（role=`user`），内容为 UTF-8 编码字符串
- `tools`: 工具列表，每项含 `function.name`、`function.description` 和 `function.parameters`（JSON Schema 格式）
- `parameters.tool_choice`: 可选值为 `"auto"`（默认）、`"none"` 或指定工具名（如 `"get_weather"`）

其他可选参数（如 `stream`、`max_tokens`）行为与标准百炼聊天接口一致，详见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 使用方式

1. **创建 Agent 实例**：在控制台「Agent 管理」页新建实例，绑定工具集并保存；
2. **获取 Agent ID**：实例创建后生成唯一 `agent_id`（形如 `agt-xxx`），用于 API 调用；
3. **发起调用**：向 `POST /v3/agents/{agent_id}/chat` 发送请求，携带上述关键参数；
4. **处理响应**：同步模式返回完整结果；若启用 `stream=true`，需按 SSE 格式解析 `event: tool_call` 和 `event: message` 事件。

完整示例代码与错误码说明请参考 [Agent 服务概览](../../raw/get-started-with-agents/agent-overview.md)。

## 限制和注意事项

- 单次请求最大 `input.messages` 长度为 32768 token（按模型 tokenizer 计算）；
- 工具调用深度限制为 5 层嵌套（即工具内再调用工具最多 4 次）；
- 不支持在工具函数中直接访问百炼控制台密钥或用户 OAuth 上下文；
- 所有工具参数必须严格符合声明的 JSON Schema，否则触发 `400 Bad Request` 并返回具体校验失败字段。

首次部署建议使用 `qwen-plus` 进行功能验证，因其工具调用稳定性优于 `qwen-max` —— 此结论已在多个客户案例中复现，与 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 中的模型选型建议一致。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


