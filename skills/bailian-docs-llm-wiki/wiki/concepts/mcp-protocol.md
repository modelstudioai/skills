# 模型上下文协议 (MCP)

模型上下文协议（Model Context Protocol, MCP）是阿里云百炼平台用于标准化大模型与外部工具、数据源及 API 交互的开放协议。它旨在搭建信息传递通道，使智能体和工作流能够无缝接入海量第三方服务，无需为每个工具编写复杂的定制接口。

## 在百炼平台中的应用场景

MCP 贯穿了百炼平台的多个核心模块，主要应用于以下场景：

### 1. Agent Store（应用能力扩展中心）
Agent Store 是 MCP 服务的集中管理与分发平台，包含“广场 MCP”和“自定义 MCP”两类资源：
*   **广场 MCP**：上架于市场的官方或第三方服务。部分支持 **One Key Service**（仅需 `DASHSCOPE_API_KEY` 即可调用），部分需手动开通并配置第三方密钥。
*   **自定义 MCP**：开发者可上传遵循 MCP 协议的代码包（Node.js/Python）、从 AI 网关导入 RESTful API，或将阿里云 OpenAPI 快速封装为 MCP 服务。

### 2. Managed Agents（智能体托管运行时）
在构建复杂智能体时，MCP 作为核心扩展能力挂载到 Agent 配置中：
*   **工具集成**：Agent 可直接引用市场中的官方 MCP 或用户自定义的 MCP Server。挂载后，其下属工具默认启用，支持按需关闭单个工具以控制成本和安全风险。
*   **多步任务执行**：结合沙箱环境，MCP 允许智能体在长时运行任务中调用外部工具（如搜索、文件处理、API 请求），并保持上下文状态。

### 3. 工作流与智能体应用
*   **平台内集成**：在可视化编排的工作流中，每个 MCP 节点只能指定一个具体工具，需手动映射输入输出参数。在智能体应用中，通常支持添加最多 5 个 MCP 服务以增强能力边界。
*   **外部调用**：支持通过 SDK（Python/Java）、CLI (`bl mcp call`) 或直接 HTTP 请求从平台外部调用已部署的 MCP 服务，实现跨系统的能力复用。

## 关键参数与配置

### 服务类型与协议
创建或管理 MCP 服务时，需指定 `server_type`（协议类型）：
*   **STDIO**：本地启动模式（如 `npx`/`uvx`），实际部署在函数计算 FC 上。需提供 `command`, `args`, `env`。
*   **HTTP**：远程 Streamable HTTP 服务。需提供 `url`，可选 `headers`。
*   **SSE**：远程 Server-Sent Events 服务。**注意**：平台已从旧版 SSE 升级为新版 Streamable HTTP，建议新服务优先使用 HTTP 类型。
*   **OPENAPI**：将现有 HTTP API 转换为 MCP。需提供 `api_host` 和 `api_list`（包含路径、方法、入参 Schema）。

### 计费模式
*   **广场 MCP**：按量后付费，费率因服务商而异（例如联网搜索可能免费额度用尽后按次计费）。
*   **自定义 MCP**：
    *   **基础模式**：无部署费，调用时按时长计费（约 0.000156 元/秒），适合低频场景。
    *   **极速模式**：有部署费 + 调用费，适合高频且对延迟敏感的场景。

### API 鉴权与响应结构
所有 MCP API 调用均需通过 Header 携带认证信息：
```http
Authorization: Bearer <DASHSCOPE_API_KEY>
```
统一响应结构包含 `success`（布尔值，注意工具执行失败时此字段可能仍为 true，需检查 `data.isError`）、`error_code`、`error_msg`、`data` 和 `request_id`。

## 开发者最佳实践

1.  **协议升级**：若正在使用旧版 SSE 协议的 MCP 服务，建议在控制台取消开通后重新开通，以迁移至性能更优的 Streamable HTTP 协议。
2.  **工具推荐**：利用 `GET /tools/recommend` 接口，传入自然语言查询（`query`），让平台自动匹配最合适的 MCP 工具及其参数结构，降低集成复杂度。
3.  **安全配置**：在 Managed Agents 中配置内置工具集时，避免直接设置 `default_config.enabled: true`，应显式列出所需启用的工具，以防意外触发高成本或高风险操作。
4.  **SDK 版本**：使用 Python 或 Java SDK 进行深度开发时，请确保版本满足要求（高级功能如 MCP 请求头覆盖需 Python SDK ≥ v1.27.7 或 Java SDK ≥ v2.23.2）。

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [managed agents api](../api/managed-agents-api.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)


