# mcp api overview

MCP API 用于管理阿里云百炼上的 MCP（Model Context Protocol）服务，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停和删除，并提供工具列表查询、工具调用与自然语言工具推荐能力。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的响应结构。本文汇总接入方式、核心参数与常见限制，便于开发者快速集成。

## 前提条件与认证

1. 已开通阿里云百炼并创建 API Key。
2. 已获取工作空间 ID：登录[百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制。

请求 Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

每个请求通过 HTTP Header 携带 API Key：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限说明：主账号可调用全部接口；RAM 子账号需获得对应授权；API Key 权限范围由控制台配置决定。认证失败或缺少工作空间信息时返回 `403 AccessDenied`。详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

> **注意**：API Key 具有工作空间级权限，不要写入代码仓库或公开渠道。此外，[查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) 返回的 `mcp_config.headers` 按保存值原样输出，可能包含下游服务的 API Key 等敏感信息，请妥善保护响应内容。

## 统一响应结构

成功和业务错误均返回以下结构，响应头包含 `x-request-id`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| success | boolean | 请求是否成功；工具是否执行成功还需查看 `data.isError` |
| error_code | string / null | 错误码，成功时为 `null` |
| error_msg | string / null | 错误信息，成功时为 `null` |
| data | object / array / null | 业务数据，失败时为 `null` |
| request_id | string | 请求 ID，用于问题排查 |

命名约定：分页参数用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体和响应字段使用 snake_case，但工具 schema 沿用 MCP 协议字段（`inputSchema`、`additionalProperties`），工具调用结果使用 `isError`。完整定义见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 关键枚举与数据结构

**type（归属类型）**：`OFFICIAL`（官方 MCP）、`CUSTOMER`（自定义 MCP）。

**server_type（服务类型）**：

| 值 | 说明 |
| --- | --- |
| STDIO | 通过 npx/uvx 启动，部署在函数计算 FC |
| HTTP | 远程 Streamable HTTP 服务 |
| SSE | 远程 SSE 服务 |
| OPENAPI | 将已有 HTTP API 转换为 MCP |

**server_status（服务状态）**：`INACTIVE`（未启用/未开通）、`ACTIVATING`（部署中/开通中）、`ACTIVATED`（已启用）、`ACTIVATE_FAILED`（部署失败/开通失败）、`DELETED`（已删除，仅自定义 MCP）。

主要数据结构：

- **DetailResponse**：详情、列表项及生命周期接口返回的服务信息，含 `mcp_code`、`server_name`、`description`、`type`、`server_type`、`server_status`、`dashscope_endpoint`（仅已启用或开通中时返回）、`meta_info`、`mcp_config`（官方 MCP 始终为 `null`）。
- **CreateResponse**：创建/更新接口返回，含 `mcp_code`、`server_name`、`server_status`、`server_status_text`、`activate_fail_reason`（仅部署失败时返回），未赋值字段不输出。
- **meta_info**：含 `console_detail_url`、`classification`、`activate_user_count`、`call_total_count`、`average_call_time`（毫秒）、`call_success_rate`（0~1）；`icon`、`provider`、`is_onekey` 仅官方 MCP 有。

## 接口一览

### 服务管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 分页查询官方和自定义 MCP，支持 `type`、`keywords`、`classification` 筛选 |
| 创建自定义 MCP | POST `/` | 创建并立即部署，返回 `201` 和 `Location` 头 |
| 查询 MCP 详情 | GET `/{mcpCode}` | 返回完整 DetailResponse |
| 更新自定义 MCP | POST `/{mcpCode}` | 更新名称、描述或配置 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 删除后不可恢复 |

关键约束：

- 列表分页：`pageSize` 取值 1~100（默认 20），且 `pageNo × pageSize ≤ 10000`；列表项中 `mcp_config` 恒为 `null`，需查详情获取配置。
- 创建时 `server_name`、`description`、`mcp_type`、`mcp_config` 均必填。**部署失败仍返回 `201`**，需检查 `server_status` 是否为 `ACTIVATE_FAILED` 及 `activate_fail_reason`。各类型配置要点见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)：
  - STDIO：`command` 限 `npx`/`uvx`，`args` 每项匹配 `[A-Za-z0-9_@./:=,+-]+`；使用前需为账号授权函数计算 FC。
  - HTTP/SSE：`url` 须为公网地址，不含凭据、`#` 片段或反斜杠；无路径时 HTTP 默认 `/mcp`、SSE 默认 `/sse`。
  - OPENAPI：`api_list` 定义工具，`GET` 不能定义顶层 `Body` 参数，顶层对象/数组参数只能放在 `Body`；枚举值区分大小写。
- 更新时 `mcp_type` 与 `mcp_config` 必须同时提交，配置为**完整替换而非局部合并**，且会触发重新部署；只改名称/描述不会重新部署。

### 生命周期

| 接口 | 方法与路径 | 适用对象 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 官方 MCP |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 官方 MCP（One Key MCP 不支持） |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 自定义 MCP，保留定义和配置 |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 自定义 MCP，用已保存配置重新部署，无需请求体 |

开通官方 MCP 时，服务声明的必填 `env` 变量必须全部传入且非空白；`fc_deploy_region` 需与控制台当前地域一致。开通为异步过程，提交后状态为 `ACTIVATING`，可通过详情接口轮询结果。云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP 不支持通过 API 开通（返回 `OperationNotSupported`），详见 [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md)。

### 工具

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回 `name`、`description`、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传 `tool_name`（必填）和 `tool_params`（可选，默认空对象） |
| 推荐工具 | GET `/tools/recommend` | 按自然语言 `query` 推荐，`topN` 默认 10 |

调用示例：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

调用结果为 `data.isError` + `data.content[]`（`type`/`text`）。推荐接口返回 `mcp_code`、`tool_name`、`tool_description`、`tool_input_schema`，可直接用于后续调用；`topN` 是目标条数，不保证严格等于该值。详见 [调用工具](../../raw/application-api-reference/overview/overview/call.md) 与 [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)。

## 错误处理

常见错误码（完整列表见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)）：

| HTTP 状态码 | error_code | 说明 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数缺失、格式错误或超出范围 |
| 400 | OperationNotSupported | 当前 MCP 不支持该操作（如对官方 MCP 调用 disable） |
| 403 | AccessDenied | 无权限 |
| 404 | McpServerNotFound / McpServerUnavailable | 服务不存在 / 已删除或下架 |
| 409 | McpServerBusy / McpServerStateConflict / McpServerNotActivated | 操作冲突 / 状态不允许 / 未开通 |
| 500 | InternalError | 服务内部错误 |
| 502 / 503 / 504 | McpUpstreamError / McpUpstreamThrottled / McpUpstreamTimeout | 下游 MCP 失败 / 限流 / 超时 |

> **注意**：工具调用的错误判定有两层——HTTP 层失败可能返回 `400` 并透传下游 MCP 的错误码；而工具自身执行出错时接口返回 `200`、`success=true` 但 `data.isError=true`。**必须同时检查 HTTP 状态码和 `data.isError`**，不能只看 `success` 字段。

排查建议：用 `request_id` 定位请求 → 核对 API Key、工作空间 ID 与 Endpoint → 确认服务已开通且状态为 `ACTIVATED` → 核对请求体字段名和类型。

## 限制与注意事项

- **官方 vs 自定义的操作边界**：创建、更新、删除、停用、启用仅限自定义 MCP；开通、关闭仅限官方 MCP。混用会返回 `OperationNotSupported`。
- **One Key MCP 特殊行为**：无需提前开通，首次查询工具或调用工具时可能自动完成开通**并产生费用**；推荐结果不代表服务已开通；One Key MCP 不支持通过 deactivate 关闭。
- **删除不可恢复**，已删除的服务不能重复删除（返回 `McpServerUnavailable`）。
- **并发限制**：服务有操作执行中时，更新、开通、启停等会返回 `409 McpServerBusy`；服务运行中或部署中不允许更新配置。
- **dashscope_endpoint** 仅在服务已启用或开通中时返回，其余状态为 `null`；停用/启用/删除等接口的响应仅填充 `mcp_code` 和状态字段，完整信息需另查详情接口。
- STDIO 类型依赖函数计算 FC 授权，部署地域需使用控制台支持的地域。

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
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)



