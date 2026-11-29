# flow agent api

Flow Agent API 是百炼平台提供的用于构建和调用流程化智能体（Flow Agent）的核心接口，支持将多个模型节点、工具调用与条件分支编排为可复用的业务流程。该 API 采用 RESTful 设计，兼容标准 HTTP 请求，适用于需要复杂推理链路或人机协同决策的场景。详细设计原则与能力边界请参考 [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)。

## 支持的模型与功能

- **模型支持**：当前仅支持百炼平台托管的 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 等 Qwen 系列大模型作为节点执行引擎；不支持第三方模型或自定义模型权重接入。
- **核心功能**：
  - 多节点流程编排（含 LLM 节点、工具节点、条件分支、循环节点）
  - 内置工具调用（如知识库检索、HTTP 请求、数据库查询等）
  - 运行时上下文传递与变量注入（通过 `input_variables` 定义）
  - 异步执行与状态轮询（`/v1/flows/{flow_id}/run` 返回 `run_id` 后需轮询 `/v1/runs/{run_id}`）

> **注意**：原始文档中提及的“[长期记忆](../concepts/long-term-memory.md)（旧）”功能已废弃，其对应路径 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) 不再适用；新版本统一使用 [Prompt 模板](../../raw/application-api-reference/flow-agent-api.md) 中定义的记忆管理机制（如 `memory_key` 字段 + 向量库绑定）。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `flow_id` | string | 是 | 在控制台创建 Flow 后分配的唯一 ID，非模型 ID |
| `input` | object | 是 | 用户输入数据，结构需与 Flow 中定义的 `input_schema` 严格匹配 |
| `timeout` | integer | 否 | 最大执行超时（秒），默认 300，最大 1800 |
| `stream` | boolean | 否 | 是否启用流式响应（仅对含 LLM 节点的 Flow 有效），默认 `false` |

所有请求必须携带有效的 `Authorization: Bearer <access_token>`，认证方式详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)。

## 使用方式

1. **准备 Flow**：在百炼控制台创建并发布 Flow，获取 `flow_id`；
2. **构造请求**：
   ```bash
   curl -X POST "https://dashscope.aliyuncs.com/api/v1/flows/{flow_id}/run" \
     -H "Authorization: Bearer $API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"input": {"query": "今天杭州天气如何？"}, "timeout": 120}'
   ```
3. **处理响应**：同步模式返回完整结果；异步模式需解析 `run_id` 并轮询 `GET /v1/runs/{run_id}` 获取最终状态。

错误处理应基于 [错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) 文档进行分类重试或告警。

## 限制和注意事项

- 单次 Flow 执行最大节点数：50；单个节点最大 token 输入：32768（受底层模型限制）；
- `stream=true` 时，响应体为 Server-Sent Events（SSE），需客户端正确解析 `data:` 字段；
- Flow 中引用的 Prompt 模板必须已发布，未发布的模板会导致 `404 NOT_FOUND` 错误；
- 不支持跨账号 Flow 调用，`flow_id` 仅对创建者所属主账号及其 RAM 子账号可见。

> **注意**：[应用调用](../../raw/application-api-reference/flow-agent-api.md) 页面中描述的“通过 SDK 直接调用 Flow”方式已过时；当前推荐使用标准 REST API 或最新版 `dashscope` Python SDK（≥v1.20.0）中的 `FlowClient.run()` 方法。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)


