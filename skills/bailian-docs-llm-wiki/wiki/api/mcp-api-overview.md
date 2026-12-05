# mcp api overview

MCP API 用于管理阿里云百炼平台上的 MCP（Model Context Protocol）服务，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停和删除，并提供工具列表查询、工具调用与工具推荐能力。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总各接口的路径、关键参数与约束，便于开发者快速集成。

## 前提条件与认证

1. 已开通阿里云百炼并创建 API Key。
2. 已获取工作空间 ID（登录[百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制）。

请求通过 HTTP Header `Authorization: Bearer <API_KEY>` 携带凭据，Endpoint 格式为：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

阿里云主账号可直接调用全部接口；RAM 子账号需获得对应权限授权。认证失败或缺少工作空间信息时返回 `403 AccessDenied`。详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

> **注意**：API Key 具有工作空间级权限，不要写入代码仓库或公开渠道。建议配置到环境变量 `DASHSCOPE_API_KEY` 后引用。

## 统一响应结构

成功和业务错误均返回以下结构，响应头包含 `x-request-id`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| success | boolean | 请求是否成功；工具是否执行成功还需查看 `data.isError` |
| error_code | string / null | 错误码，成功时为 `null` |
| error_msg | string / null | 错误信息，成功时为 `null` |
| data | object / array / null | 业务数据，失败时为 `null` |
| request_id | string | 请求 ID，用于排查定位 |

命名约定：分页参数用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体和响应字段使用 snake_case，但工具 schema 沿用 MCP 协议字段 `inputSchema`、`additionalProperties`，工具调用结果使用 `isError`。完整定义见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 核心枚举

- **type（归属类型）**：`OFFICIAL`（官方 MCP）、`CUSTOMER`（自定义 MCP）。
- **server_type（服务类型）**：`STDIO`（npx/uvx 启动，部署在函数计算 FC）、`HTTP`（远程 Streamable HTTP）、`SSE`（远程 SSE）、`OPENAPI`（将已有 HTTP API 转换为 MCP）。
- **server_status（服务状态）**：`INACTIVE`、`ACTIVATING`、`ACTIVATED`、`ACTIVATE_FAILED`、`DELETED`。同一状态在官方与自定义 MCP 下文案不同（如 `INACTIVE` 对官方为"未开通"，对自定义为"未启用"）。

## 接口一览

### 服务管理

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 分页查询官方和自定义 MCP |
| 创建自定义 MCP | POST `/` | 创建并立即部署 |
| 查询 MCP 详情 | GET `/{mcpCode}` | 查询详情、状态和配置 |
| 更新自定义 MCP | POST `/{mcpCode}` | 更新名称、描述或配置 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 删除，不可恢复 |

### 生命周期

| 接口 | 方法 | 适用对象 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 官方 MCP |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 官方 MCP（不支持 One Key） |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 自定义 MCP |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 自定义 MCP |

### 工具

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回工具名称、描述、入参 schema |
| 调用工具 | POST `/{mcpCode}/tools/call` | 调用指定工具 |
| 推荐工具 | GET `/tools/recommend` | 按自然语言需求推荐工具 |

## 关键参数与使用方式

### 查询列表

支持 `type`（区分大小写）、`keywords`（全文匹配）、`classification`（分类 code，`ALL` 表示不筛选）、`pageNo`（默认 1）、`pageSize`（1–100，默认 20）。约束：`pageNo × pageSize` 不能超过 10000。列表项中 `mcp_config` 恒为 `null`，需通过详情接口获取配置。参见 [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md)。

### 创建自定义 MCP

必填 `server_name`、`description`、`mcp_type`、`mcp_config`，按类型传入配置：

- **STDIO**：`command`（`npx`/`uvx`）、`args`（非空，每项匹配 `[A-Za-z0-9_@./:=,+-]+`）、可选 `env`、`fc_deploy_region`。使用前需为账号授权函数计算 FC。
- **HTTP / SSE**：`url`（公网地址，不含凭据、`#` 片段或反斜杠）、可选 `headers`。无路径时 HTTP 默认 `/mcp`，SSE 默认 `/sse`。
- **OPENAPI**：`api_host`、可选 `headers`、`api_list`（含 `name`/`description`/`path`/`method`/`input_params`）。`GET` 不能定义顶层 `Body` 参数；`Object`/`Array<Object>` 必须提供非空子属性。

创建成功返回 `201` 及 `Location` 头。**部署失败仍返回 `201`**，状态为 `ACTIVATE_FAILED`，原因在 `activate_fail_reason`。详见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。

### 更新与删除

更新时只改名称/描述不会重新部署；同时提交 `mcp_type` 和 `mcp_config` 会**完整替换**配置（非局部合并）并重新部署，二者必须同时提交。删除仅支持自定义 MCP，删除后不可恢复、不能重复删除。

### 调用工具

请求体 `tool_name`（必填，取自工具列表）、`tool_params`（可选，按 schema 传入，省略按空对象处理）。响应 `data` 含 `isError` 与 `content`（`type`/`text`）。

```bash
curl -X POST ".../api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

### 推荐工具

`query`（必填，自然语言）、`topN`（默认 10，≤0 时用默认值）。返回 `mcp_code`、`tool_name`、`tool_description`、`tool_input_schema`，可直接用于后续调用。`topN` 为目标条数，不保证严格等于该值。

## 限制与注意事项

- **双层错误判断**：工具自身执行出错时可能返回 `200`、`success=true`、`data.isError=true`。务必同时检查 HTTP 状态码和 `data.isError`，不能仅凭 `success` 判定成功。详见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。
- **敏感信息泄露风险**：详情接口的 `mcp_config.headers` 按保存值原样返回，可能包含 API Key 等凭据，请妥善保护响应内容。
- **状态冲突**：服务处于部署中或有操作执行中时，更新/启停/开通等操作会返回 `409 McpServerBusy` 或 `OperationNotSupported`。
- **One Key MCP 特殊性**：无需提前开通，首次查询工具或调用工具时可能自动完成开通并产生费用；且不支持关闭（`deactivate`）。推荐结果不代表服务已开通。
- **开通限制**：云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP 不支持通过 `activate` 接口开通（返回 `OperationNotSupported`）。
- **启用接口不接受新配置**：`enable` 使用已保存配置重新部署，不能提交新配置或环境变量，无需请求体。

> **注意**：`dashscope_endpoint` 仅在服务"已启用"或"开通中"时返回。开通官方 MCP 的响应示例中，服务处于 `ACTIVATING` 状态即已返回接入地址；而启用自定义 MCP 的响应示例中 `dashscope_endpoint` 为 `null`（因该接口仅填充状态字段）。判断接入地址是否可用应以详情接口为准，不要依赖启停/开通接口响应中的该字段。

## 常见错误码

| HTTP | error_code | 说明 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数缺失、格式错误或超范围 |
| 400 | OperationNotSupported | 当前 MCP 不支持该操作 |
| 403 | AccessDenied | 无权限访问 |
| 404 | McpServerNotFound | 服务不存在或不属于当前工作空间 |
| 404 | McpServerUnavailable | 服务已删除或已下架 |
| 409 | McpServerBusy | 有操作执行中 |
| 409 | McpServerStateConflict | 当前状态不允许该操作 |
| 409 | McpServerNotActivated | 服务尚未开通 |
| 500 | InternalError | 服务内部错误 |
| 502 | McpUpstreamError | 下游 MCP 操作失败 |
| 503 | McpUpstreamThrottled | 下游 MCP 被限流 |
| 504 | McpUpstreamTimeout | 下游 MCP 超时 |

排查时优先使用 `request_id` 定位请求，核对 API Key、工作空间 ID 与 Endpoint，并确认服务已开通且状态为已启用。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)



