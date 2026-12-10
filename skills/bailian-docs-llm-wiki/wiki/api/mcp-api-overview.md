# mcp api overview

MCP API 用于管理阿里云百炼平台上的 MCP（Model Context Protocol）服务，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停和删除，并提供工具列表查询、工具调用与工具推荐能力。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。

## 前提条件与认证

1. 已开通阿里云百炼并创建 API Key。
2. 获取工作空间 ID：登录[百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制。

**Endpoint：**

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

每个请求通过 `Authorization: Bearer <API_KEY>` Header 携带凭证。详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

> **注意**：API Key 具有工作空间级权限，请勿写入代码仓库或公开渠道。RAM 子账号需获得对应权限授权后才能调用。

## 支持的服务类型

| server_type | 说明 |
|---|---|
| STDIO | 通过 npx/uvx 启动，部署在函数计算 FC |
| HTTP | 远程 Streamable HTTP 服务 |
| SSE | 远程 SSE 服务 |
| OPENAPI | 将已有 HTTP API 转换为 MCP |

服务归属分为 `OFFICIAL`（官方 MCP）和 `CUSTOMER`（自定义 MCP）。官方 MCP 由平台提供，需先开通；自定义 MCP 由用户创建并部署。

## 统一响应结构

所有接口返回以下 JSON 结构，响应头包含 `x-request-id`：

| 字段 | 类型 | 说明 |
|---|---|---|
| success | boolean | 请求是否成功 |
| error_code | string / null | 错误码，成功时为 null |
| error_msg | string / null | 错误信息，成功时为 null |
| data | object / array / null | 业务数据，失败时为 null |
| request_id | string | 请求 ID |

> **注意**：工具调用接口中，`success=true` 不代表工具执行成功，还需检查 `data.isError` 字段。详见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。

## 接口总览

### 服务管理

| 接口 | 方法 | 路径 | 说明 |
|---|---|---|---|
| 查询 MCP 列表 | GET | `/list` | 分页查询，支持按类型、关键词、分类筛选 |
| 创建自定义 MCP | POST | `/` | 创建并立即部署，返回 201 |
| 查询 MCP 详情 | GET | `/{mcpCode}` | 返回完整 DetailResponse |
| 更新自定义 MCP | POST | `/{mcpCode}` | 修改名称/描述不重新部署；修改配置会重新部署 |
| 删除自定义 MCP | DELETE | `/{mcpCode}` | 不可恢复，仅限自定义 MCP |

详见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 中的数据结构定义。

### 生命周期管理

| 接口 | 方法 | 路径 | 适用对象 |
|---|---|---|---|
| 开通 MCP | POST | `/{mcpCode}/activate` | 官方 MCP |
| 关闭官方 MCP | POST | `/{mcpCode}/deactivate` | 官方 MCP（One Key 不支持） |
| 停用自定义 MCP | POST | `/{mcpCode}/disable` | 自定义 MCP |
| 启用自定义 MCP | POST | `/{mcpCode}/enable` | 自定义 MCP |

### 工具操作

| 接口 | 方法 | 路径 | 说明 |
|---|---|---|---|
| 查询工具列表 | GET | `/{mcpCode}/tools` | 返回工具名称、描述和 inputSchema |
| 调用工具 | POST | `/{mcpCode}/tools/call` | 传入 tool_name 和 tool_params |
| 推荐工具 | GET | `/tools/recommend` | 按自然语言需求推荐，参数 query + topN |

## 关键参数与命名约定

- **分页参数**：`pageNo`（从 1 开始）、`pageSize`（1–100，默认 20），`pageNo × pageSize` 不超过 10000。
- **路径参数**：`mcpCode` 为 MCP 唯一编码。
- **请求体与响应字段**：使用 snake_case。工具 schema 沿用 MCP 协议字段名（`inputSchema`、`additionalProperties`），工具调用结果使用 `isError`。
- **创建自定义 MCP** 时必填 `server_name`、`description`、`mcp_type`、`mcp_config`，配置结构因类型而异。详见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。

## 服务状态流转

| 状态 | 自定义 MCP 含义 | 官方 MCP 含义 |
|---|---|---|
| INACTIVE | 未启用 | 未开通 |
| ACTIVATING | 部署中 | 开通中 |
| ACTIVATED | 已启用 | 已启用 |
| ACTIVATE_FAILED | 部署失败 | 开通失败 |
| DELETED | 已删除 | — |

`dashscope_endpoint`（MCP 接入地址）仅在 ACTIVATED 或 ACTIVATING 状态时返回。

## 常见错误码

| HTTP 状态码 | error_code | 说明 |
|---|---|---|
| 400 | InvalidParameter | 参数缺失、格式错误或超出范围 |
| 400 | OperationNotSupported | 当前服务不支持该操作 |
| 403 | AccessDenied | 无权限 |
| 404 | McpServerNotFound | 服务不存在 |
| 409 | McpServerBusy | 有操作执行中 |
| 409 | McpServerStateConflict | 当前状态不允许该操作 |
| 502 | McpUpstreamError | 下游 MCP 操作失败 |
| 503 | McpUpstreamThrottled | 下游限流 |
| 504 | McpUpstreamTimeout | 下游超时 |

## 限制与注意事项

- **STDIO 类型**需提前为账号授权函数计算 FC，`args` 每项须匹配 `[A-Za-z0-9_@./:=,+-]+`。
- **HTTP/SSE 类型**的 `url` 不能包含凭据、`#` 片段或反斜杠；不含路径时 HTTP 默认 `/mcp`，SSE 默认 `/sse`。
- **OPENAPI 类型**中 GET 方法不能定义顶层 Body 参数；`api_list` 内工具名不能重复。
- **更新配置**是完整替换而非局部合并，`mcp_type` 和 `mcp_config` 必须同时提交。
- **One Key MCP** 无需提前开通，首次查询工具或调用时可能自动开通并产生费用；不支持通过 deactivate 接口关闭。
- **敏感信息**：查询详情接口会原样返回 `mcp_config.headers`，可能包含 API Key，请妥善保护响应内容。
- **删除不可恢复**，已删除的服务不能重复删除。
- 排查问题时优先使用 `request_id` 定位请求，确认服务状态为 ACTIVATED 后再调用工具。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)


