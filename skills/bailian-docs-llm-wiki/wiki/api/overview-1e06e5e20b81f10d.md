# [overview](overview.md) 1e06e5e20b81f10d

MCP API 是百炼平台提供的服务管理接口，用于统一管控官方 MCP 和自定义 MCP 的全生命周期（查询、创建、启停、开通、删除）及工具能力（列表、调用、推荐）。该 API 面向开发者设计，需配合工作空间 ID 和 API Key 使用，所有请求均通过 RESTful 接口交互。详细行为规范与错误处理请参考 [原文标题](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 支持的模型/功能

- **服务类型支持**：`STDIO`（FC 函数部署）、`HTTP`（远程流式 HTTP）、`SSE`（远程 SSE）、`OPENAPI`（HTTP API 自动封装）。
- **MCP 类型支持**：`OFFICIAL`（平台预置，如天气、日程等 One Key MCP）和 `CUSTOMER`（用户自主开发并部署的 MCP）。
- **核心功能**：
  - 全生命周期管理：创建、更新、启用/停用（自定义）、开通/关闭（官方）、删除；
  - 工具能力：获取工具列表、按自然语言推荐工具、同步调用单个工具；
  - 元信息聚合：提供调用量、成功率、平均耗时等可观测指标（仅 `meta_info` 中返回）。

> **注意**：[原文标题](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 中 `server_status` 枚举值对 `OFFICIAL` 和 `CUSTOMER` 的文案描述不一致（如 `INACTIVE` 对应“未开通” vs “未启用”），实际响应中 `server_status_text` 字段已做语义适配，开发者应以该字段为准，而非硬编码比对 `server_status` 值。

## 关键参数

- **Endpoint 路径**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`，其中 `workspace_id` 为必填路径前缀（非 query 参数）。
- **分页与筛选**：统一使用 `pageNo`（从 1 开始）、`pageSize`；工具推荐使用 `topN`。
- **路径参数**：资源操作均以 `mcpCode` 作为路径变量（如 `GET /{mcpCode}`）。
- **请求/响应格式**：主体字段采用 `snake_case`（如 `mcp_code`, `server_name`），但工具调用结果保留 MCP 协议字段名（如 `inputSchema`, `isError`）。
- **敏感字段**：`mcp_config.headers` 等配置项可能含密钥或 Token，[原文标题](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 明确警告需在可信环境调用并保护响应内容。

## 使用方式

1. **前置准备**：
   - 开通百炼服务，[创建 API Key](../model-api-reference/preparations/get-api-key.md)；
   - 登录控制台获取工作空间 ID（右上角菜单复制）。
2. **认证**：所有请求需携带 `Authorization: Bearer <api_key>` 头（详见 [原文标题](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 中的认证说明）。
3. **调用示例（查询列表）**：
   ```bash
   curl -X GET "https://<workspace_id>.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
        -H "Authorization: Bearer <your_api_key>"
   ```
4. **响应解析**：统一结构含 `success`、`error_code`、`data` 和 `request_id`；工具执行结果需进一步检查 `data.isError`（非顶层 `success`）。

## 限制和注意事项

- **状态机约束**：官方 MCP 仅支持 `ACTIVATE`/`DEACTIVATE`，不可 `ENABLE`/`DISABLE`；自定义 MCP 不支持 `ACTIVATE`/`DEACTIVATE`，仅支持 `ENABLE`/`DISABLE`。混用将返回 `400 Bad Request`。
- **配置安全**：`mcp_config` 中的 `headers`、`auth` 等字段会原样返回，禁止在前端或日志中直接打印。
- **枚举兼容性**：`server_type` 中 `OPENAPI` 类型要求用户提供符合 OpenAPI 3.0 规范的 `spec_url`，否则创建失败；该约束未在 [原文标题](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 的枚举表中体现，需查阅具体接口文档确认。
- **错误处理**：业务错误（如参数校验失败、资源不存在）仍返回 `200 OK`，需依赖 `success: false` 及 `error_code` 判断；网络层错误（如超时、连接拒绝）才返回标准 HTTP 错误码。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)


