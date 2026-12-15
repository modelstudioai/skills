# openai compatible agents api openai compatible agents api agent

百炼平台提供兼容 OpenAI 协议的 Agents API，允许开发者创建、管理和复用包含模型配置、指令及工具定义的 Agent 对象。该接口支持 Function Calling、MCP 服务集成、Web Search 及多 Agent 协作等高级功能，通过标准化的 RESTful 接口实现 Agent 生命周期的全链路管理。

## 核心功能与支持的模型

Agent 配置主要绑定特定的大语言模型，并定义其推理行为、输出格式及可用工具。根据 [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) 文档，当前支持以下主流模型：

| 品牌 | 模型 ID | 能力特性 |
| :--- | :--- | :--- |
| 千问 | `qwen4-max` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.8-max` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.7-max` | 推理、文本生成 |
| 千问 | `qwen3.7-plus` | 推理、视觉理解、文本生成 |
| DeepSeek | `deepseek-v4-pro` | 推理、文本生成 |
| 智谱 AI | `glm-5.3` / `glm-5.2` | 推理、文本生成 |
| 月之暗面 | `kimi-k3` | 推理、视觉理解、文本生成 |

> **注意**：具备视觉理解能力的模型（如 `qwen3.8-max`）可在后续创建 Session 时处理图片输入。模型列表会持续更新，建议以控制台实际下拉选项为准。

## 关键参数说明

在创建或更新 Agent 时，需重点关注以下配置字段：

*   **model (必填)**: 指定绑定的模型 ID。若模型不在当前工作空间可用列表中，将返回 `404 model_not_found`。
*   **instructions**: 自定义系统指令，最大长度 1,048,576 字符。
*   **reasoning**: 控制推理强度 (`effort`) 和摘要模式 (`summary`)。`effort` 可选值包括 `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`。
*   **tools**: 定义 Agent 可调用的工具集合，支持以下类型：
    *   `function`: 标准函数调用，需提供 JSON Schema 参数定义。
    *   `mcp`: Model Context Protocol 服务，支持 `http` 或 `stdio` 传输协议。
    *   `web_search`: 启用联网搜索能力。
    *   `automations`: 自动化任务触发器。
*   **multi_agent**: 子 Agent 配置。启用后，父 Agent 可调度子 Agent。`max_concurrent_subagents` 默认值为 6，执行侧当前支持范围 `1..32`。

## 使用方式

所有请求均需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 头部，并建议添加 `OpenAI-Beta: agents=v1` 以标识 Beta 版本兼容性。

### 1. 创建 Agent
发送 `POST /agents` 请求保存配置。此操作仅持久化元数据，不会立即启动会话或连接 MCP 服务。

```bash
curl -sS -X POST "$BASE_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.8-max",
    "name": "support-agent",
    "instructions": "回答简洁，必要时给出操作步骤。",
    "tools": [{"type": "web_search"}]
  }'
```

### 2. 获取与列出 Agent
*   **获取详情**: `GET /agents/{agent_id}` 返回完整的 Agent 对象。
*   **分页列表**: `GET /agents` 支持 `limit` (默认 20), `order` (`asc`/`desc`) 和 `after` (游标) 参数。详见 [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md)。

### 3. 更新 Agent
发送 `POST /agents/{agent_id}` 进行更新。**注意语义差异**：省略的顶层字段保持原值，但传入的对象或数组（如 `metadata`, `tools`）会**整体替换**而非合并。例如，更新 `metadata` 时未包含的旧 Key 将被删除。

### 4. 删除 Agent
发送 `DELETE /agents/{agent_id}` 执行软归档。删除后 Agent 不可再被获取，但已创建的 Session 不受影响，因为它们使用的是创建时的快照。参考 [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md)。

## 限制与注意事项

1.  **幂等性与重复创建**: 相同的请求体重复提交 `POST /agents` 会创建新的资源实例，而非更新现有资源。
2.  **未知字段处理**: 请求体中的未知顶层字段不会报错，但可能被服务端过滤且不生效。请勿依赖“请求成功”来判断非标准字段是否被识别。
3.  **并发更新冲突**: 更新操作在服务端内部最多重试 3 次以解决冲突。若耗尽重试次数仍失败，将返回 `500 server_error`。API 不提供公开的 `version` 或 ETag 条件更新机制。
4.  **工具执行验证**: 创建或更新 Agent 时配置的 `tools` 仅保存定义，不代表工具在当前环境下可执行。实际执行错误将在 Session 运行阶段抛出。
5.  **鉴权与工作空间隔离**: 所有操作严格限定在当前 API Key 对应的工作空间内。跨工作空间访问 Agent ID 将返回 `404 not_found_error`。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


