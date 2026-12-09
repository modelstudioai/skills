# mcp api overview

MCP API 用于管理阿里云百炼平台上的 MCP（Model Context Protocol）服务，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停和删除，并提供工具列表查询、工具调用与工具推荐能力。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数与调用约定，便于开发者快速接入。

## 前提条件与认证

1. 已开通阿里云百炼并创建 API Key。
2. 已获取工作空间 ID：登录[百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制。

请求 Endpoint 为工作空间级地址：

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

> **注意**：API Key 具有工作空间级权限，不要写入代码仓库或公开渠道。此外，查询详情接口会按保存值原样返回 `mcp_config.headers`，其中可能包含下游服务的 API Key，请妥善保护响应内容。

## 支持的服务类型与状态

MCP 服务按归属分为两类（`type`）：`OFFICIAL`（官方 MCP）与 `CUSTOMER`（自定义 MCP）。自定义 MCP 支持四种服务类型（`server_type` / 创建时的 `mcp_type`）：

| 类型 | 说明 | 关键配置 |
| --- | --- | --- |
| STDIO | 通过 npx/uvx 启动，部署在函数计算 FC | `command`、`args`、`env`、`fc_deploy_region`；需先为账号授权 FC |
| HTTP | 远程 Streamable HTTP 服务 | `url`（公网地址）、`headers`；无路径时默认 `/mcp` |
| SSE | 远程 SSE 服务 | `url`、`headers`；无路径时默认 `/sse` |
| OPENAPI | 将已有 HTTP API 转换为 MCP | `api_host`、`headers`、`api_list`（含 `path`、`method`、`input_params`） |

服务状态（`server_status`）取值：`INACTIVE`（未启用/未开通）、`ACTIVATING`（部署中/开通中）、`ACTIVATED`（已启用）、`ACTIVATE_FAILED`（部署失败/开通失败）、`DELETED`（已删除，仅自定义 MCP）。完整枚举与数据结构定义见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 接口清单

### 服务管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 分页查询官方与自定义 MCP，支持 `type`、`keywords`、`classification` 筛选 |
| 创建自定义 MCP | POST `/` | 创建并立即部署，返回 `201` 与 `Location` 头 |
| 查询 MCP 详情 | GET `/{mcpCode}` | 返回完整 `DetailResponse` |
| 更新自定义 MCP | POST `/{mcpCode}` | 更新名称、描述或配置 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 仅自定义 MCP，删除后不可恢复 |

### 生命周期

| 接口 | 方法与路径 | 适用对象 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 官方 MCP |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 官方 MCP（One Key MCP 不支持） |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 自定义 MCP，保留定义与配置 |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 自定义 MCP，用已保存配置重新部署 |

### 工具

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回工具 `name`、`description`、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传入 `tool_name` 与 `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 按自然语言 `query` 推荐，`topN` 控制条数 |

## 关键参数与命名约定

- **命名风格**：分页参数用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体与响应字段使用 snake_case。例外：工具 schema 沿用 MCP 协议字段 `inputSchema`、`additionalProperties`，工具调用结果使用 `isError`。
- **分页限制**：`pageSize` 取值 1–100（默认 20），且 `pageNo × pageSize` 不能超过 10000。
- **创建请求体**：`server_name`、`description`、`mcp_type`、`mcp_config` 均必填，`mcp_config` 结构随 `mcp_type` 变化，约束细节见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。OPENAPI 类型中 `GET` 方法不能定义顶层 `Body` 参数，顶层对象/数组参数只能放在 `Body`，全部枚举值区分大小写。
- **更新语义**：只改名称或描述不会重新部署；`mcp_type` 与 `mcp_config` 必须同时提交，且为**完整替换**而非局部合并，提交后触发重新部署。
- **开通官方 MCP**：服务声明的必填环境变量（`env`）必须全部传入且非空白；`fc_deploy_region` 需与控制台当前地域一致。云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP 不支持通过 API 开通（返回 `OperationNotSupported`）。
- **推荐工具**：`topN` 是目标条数，不保证严格等于该值；小于等于 0 时使用默认值 10。

## 响应结构与错误处理

成功与业务错误统一返回以下结构，响应头包含 `x-request-id`：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "6f1c2a8e-3b0d-4c55-9a0e-2f7d1c9b8a11"
}
```

常见错误码：`400 InvalidParameter`（参数错误）、`400 OperationNotSupported`（服务类型不支持该操作）、`403 AccessDenied`、`404 McpServerNotFound` / `McpServerUnavailable`、`409 McpServerBusy` / `McpServerStateConflict` / `McpServerNotActivated`、`500 InternalError`、`502 McpUpstreamError`、`503 McpUpstreamThrottled`、`504 McpUpstreamTimeout`。完整列表与排查建议见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。

> **注意**：工具调用的成功判定有两层——HTTP 层的 `success` 只表示请求成功，工具自身执行出错时接口可能返回 `200`、`success=true` 但 `data.isError=true`。务必同时检查 HTTP 状态码和 `data.isError`，参见 [调用工具](../../raw/application-api-reference/overview/overview/call.md)。

## 典型调用流程

1. **发现服务**：`GET /list` 查询可用 MCP，或用 `GET /tools/recommend?query=...` 按需求直接找工具。
2. **准备服务**：官方 MCP 调用 `POST /{mcpCode}/activate` 开通（异步，状态经 `ACTIVATING` → `ACTIVATED`，可通过详情接口轮询）；自定义 MCP 通过 `POST /` 创建即部署。
3. **获取工具 schema**：`GET /{mcpCode}/tools` 拿到 `inputSchema`，据此构造参数。
4. **调用工具**：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/mcp-a1b2c3d4e5f6g7h8/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

5. **运维**：不再使用时对自定义 MCP 执行 `disable`（保留配置）或 `DELETE`（不可恢复）；官方 MCP 用 `deactivate` 关闭。

## 限制与注意事项

- **创建部署失败仍返回 201**：部署失败时 HTTP 状态码依然是 `201`，需检查 `server_status` 是否为 `ACTIVATE_FAILED`，失败原因在 `activate_fail_reason`。
- **One Key MCP 的特殊行为**：无需提前开通，首次查询工具或调用工具时可能自动完成开通**并产生费用**；推荐结果不代表服务已开通。One Key MCP 不支持 `deactivate`。
- **操作互斥**：服务有操作执行中时返回 `409 McpServerBusy`；部署中的服务不能停用或关闭。
- **enable 不接受新配置**：启用接口只使用已保存配置重新部署，修改配置请走更新接口。
- **列表与详情的差异**：列表项中 `mcp_config` 恒为 `null`，需查详情获取；官方 MCP 的 `mcp_config` 始终为 `null`。`dashscope_endpoint` 仅在已启用或开通中时返回。
- **删除不可逆**：已删除服务不能重复删除，再操作会返回 `404 McpServerUnavailable`。
- **敏感信息回显**：详情接口原样返回 `mcp_config.headers`，日志与前端展示时需脱敏。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)


