# 模型上下文协议

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台定义的标准化接口规范，用于声明式描述大模型如何安全、可靠地调用外部工具与服务。它抽象了工具发现、参数校验、执行调用与结果解析的全过程，使模型无需硬编码集成逻辑，即可动态感知并使用注册在 [agent store](../guides/agent-store.md) 中的能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **MCP 服务管理（`/api/v1/mcp/servers`）**：开发者通过该 API 创建、启停、调用自定义或官方 MCP 服务。每个 MCP 实例需指定 `mcp_type`（如 `HTTP`/`SSE`/`OPENAPI`/`STDIO`）和对应 `mcp_config`，平台据此生成符合协议语义的工具调用链路。
- **Agent 编排与运行时**：在 Agent YAML 配置中，通过 `tools: [{type: "mcp", name: "shell"}]` 声明所需 MCP 工具；运行时平台自动解析工具元信息（如 `inputSchema`）、注入认证凭据，并按协议约定发起调用（如 HTTP POST 或 SSE 流式请求）。
- **Agent Store 注册中心**：MCP Server 必须提供符合 [MCP v0.3 规范](https://modelcontextprotocol.org) 的 `/.well-known/mcp.json` 描述文件（通过 HTTPS 访问），Store 将自动探测、验证其工具列表与能力契约，完成元数据注册与发现。
- **工具推荐与智能编排**：当用户输入自然语言指令（如“把当前目录下所有 .log 文件压缩成 zip”），平台基于 MCP 描述中的 `description` 和 `inputSchema`，结合语义匹配算法，从已注册 MCP 工具中推荐最适配的 `tool_name` 并构造参数。

## 关键参数和配置

| 参数 | 位置 | 说明 |
|------|------|------|
| `mcpCode` | 路径参数（如 `/servers/{mcpCode}`） | MCP 实例唯一编码，由平台生成或用户指定（自定义 MCP），用于资源寻址与调用路由。 |
| `mcp_type` + `mcp_config` | 请求体（创建/更新时必填） | 协议类型与具体配置的组合：<br>• `HTTP`: `url`, `method`, `headers`（敏感字段需脱敏）<br>• `SSE`: `url`, `headers`, `event_field`（默认 `data`）<br>• `OPENAPI`: `spec_url`（OpenAPI 3.0 JSON/YAML 地址）<br>• `STDIO`: `function_arn`（FC 函数 ARN，需 FC 授权） |
| `tool_name` | 调用请求体（`/tools/call`） | 必须与 `GET /servers/{mcpCode}/tools` 返回的 `name` 字段**完全一致**，区分大小写，不可缩写或别名。 |
| `tool_params` | 调用请求体（`/tools/call`） | JSON 对象，字段必须严格匹配该工具 `inputSchema` 定义（含类型、必填性、枚举值等），否则返回 `McpToolParameterInvalid` 错误。 |
| `mcp_server_url` | Agent Store 注册字段 | MCP Server 的根 URL（HTTPS），用于自动拉取 `/.well-known/mcp.json`；要求启用 CORS，P95 延迟 < 2s。 |

> ⚠️ 注意：`mcp_config.headers`、`mcp_config.auth` 等字段可能包含密钥，**禁止在前端、日志或调试输出中直接打印**；所有 MCP 调用均使用 `DASHSCOPE_API_KEY` 鉴权，不透传用户侧 Header（除 `Authorization` 外）。

## 面向开发者，简洁实用

- ✅ **快速起步**：从一个 `OPENAPI` 类型 MCP 开始——只需提供合规的 OpenAPI 3.0 `spec_url`，平台自动解析端点、参数与响应结构，生成可调用工具。
- ✅ **调试技巧**：调用失败时，先检查 `GET /servers/{mcpCode}/tools` 返回的工具列表是否包含目标 `tool_name`；再验证 `tool_params` 是否满足 `inputSchema` 的 `required` 和 `type` 约束。
- ✅ **安全底线**：自定义 MCP 的 `mcp_config` 中若含 Token，请使用百炼密钥管理服务（KMS）加密后存入环境变量，避免硬编码。
- ❌ **避坑提示**：官方 One Key MCP（如天气、日程）不支持 `ENABLE`/`DISABLE`，仅支持 `ACTIVATE`/`DEACTIVATE`；混用状态操作将返回 `400 Bad Request`。

## 关联主题页

- [overview](../api/overview.md)
- [overview 1e06e5e20b81f10d](../api/overview-1e06e5e20b81f10d.md)
- [agent store](../guides/agent-store.md)
- [application support](../guides/application-support.md)


