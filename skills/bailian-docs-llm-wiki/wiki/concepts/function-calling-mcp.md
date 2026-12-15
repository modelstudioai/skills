# 函数调用与 MCP 协议

**函数调用（Function Calling）**是大型语言模型根据用户意图动态选择并执行外部工具的核心机制；**MCP（Model Context Protocol）**则是阿里云百炼平台用于标准化连接大模型与外部数据源、API 及工具的通用协议，旨在通过统一的接口规范实现智能体能力的无缝扩展。

## 在百炼平台中的应用场景

在百炼平台中，函数调用与 MCP 协议主要应用于以下三个核心场景，开发者可根据需求选择合适的集成方式：

### 1. Agent Store 中的能力扩展
Agent Store 是百炼平台的组件库，通过 MCP 协议将外部工具封装为标准能力供智能体调用。
*   **官方 MCP 服务**：包括联网搜索、文件解析等预置服务。部分为 One Key Service，直接使用 `DASHSCOPE_API_KEY` 即可调用；部分需手动开通或配置第三方凭证。
*   **自定义 MCP 服务**：开发者可将自研代码（STDIO）、远程 HTTP/SSE 服务或已有 OpenAPI 转换为 MCP 服务。支持部署在函数计算 FC 上，提供基础模式（按调用计费）和极速模式（低延迟）。
*   **Connector 连接器**：针对企业系统（如钉钉、语雀、MySQL），通过 Connector 自动生成 MCP 工具，实现数据实时访问，无需编写底层接口封装代码。

### 2. Agents API 中的工具定义
在兼容 OpenAI 协议的 Agents API 中，MCP 作为 `tools` 参数的一种类型被直接集成。
*   **配置方式**：在创建 Agent 时，可在 `tools` 数组中添加 `{"type": "mcp", ...}` 对象，指定传输协议（HTTP/Stdio）及服务地址。
*   **混合使用**：Agent 可同时绑定标准 Function Calling（JSON Schema 定义）、MCP 服务、Web Search 及多 Agent 协作配置，由模型自动判断何时调用何种工具。

### 3. Managed Agents API 中的运行时执行
Managed Agents API 提供全托管的智能体运行时，MCP 在此场景中作为沙箱环境内的工具执行通道。
*   **会话级配置**：支持在 Session 级别覆盖 Agent 的默认 MCP 配置，允许不同会话使用不同的工具集或请求头。
*   **事件流交互**：工具调用结果通过 SSE 事件流返回，开发者需监听 `session_status` 变化以处理异步执行结果或人工审批（Human-in-the-loop）。

## 关键参数与配置

### MCP 服务类型 (`server_type`)
在创建或管理自定义 MCP 服务时，需指定以下类型之一：
| 类型 | 说明 | 适用场景 |
| :--- | :--- | :--- |
| `STDIO` | 通过 npx/uvx 启动本地进程，部署于函数计算 FC | 开源社区包、轻量级脚本 |
| `HTTP` | 远程 Streamable HTTP 服务 | 高性能、无状态远程服务 |
| `SSE` | 远程 Server-Sent Events 服务 | 需要长连接推送的场景 |
| `OPENAPI` | 将现有 RESTful API 自动转换为 MCP | 快速接入已有业务系统 |

### 认证与 Endpoint
所有 MCP 相关 API 调用均需遵循统一的鉴权规范：
*   **Header**: `Authorization: Bearer $DASHSCOPE_API_KEY`
*   **Endpoint 格式**:
    ```text
    https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
    ```
    *注：Connector 生成的 MCP 地址通常为 `/api/v2/connector/mcp`。*

### 响应结构注意事项
调用 MCP 工具时，即使 HTTP 状态码为 200 且顶层 `success=true`，仍需检查 `data.isError` 字段以确认工具内部逻辑是否执行成功。常见错误码包括 `McpServerNotFound`、`InvalidParameter` 及网络相关的 `MCP_CONNECTION_REFUSED`。

## 开发者最佳实践

1.  **描述优化**：对于自定义 Skill 或 MCP 工具，务必在 `description` 字段中清晰列出触发条件、输入输出格式及不适用场景，这直接影响大模型选择工具的准确率。
2.  **版本同步**：通过 `npx/uvx` 部署的 STDIO 类型 MCP 服务，若上游代码包更新，**不会**自动同步，需手动重新部署。
3.  **网络与安全**：云部署的 MCP Server 无固定出口公网 IP。若需访问内网资源（如 RDS），需配置函数计算 FC 的 VPC 打通或 IP 白名单。敏感凭证在创建时会自动通过 KMS 加密存储。
4.  **SDK 版本要求**：若需在 Managed Agents API 中使用“会话级 MCP 请求头”或“会话级 Agent 覆盖”，请确保 Python SDK >= v1.27.7 或 Java SDK >= v2.23.2。

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [managed agents api](../api/managed-agents-api.md)
- [agent context overview](../guides/agent-context-overview.md)


