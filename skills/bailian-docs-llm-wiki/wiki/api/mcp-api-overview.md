# mcp api overview

MCP API 是阿里云百炼提供的 MCP（Model Context Protocol）服务管理接口，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停和删除，并提供工具列表查询、工具调用与自然语言工具推荐能力。所有接口通过工作空间 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数与调用约定，细节以各接口文档为准。

## 前提条件与认证

1. 已开通阿里云百炼，并在控制台创建 API Key。
2. 已获取工作空间 ID（控制台右上角工作空间菜单中复制）。

Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

每个请求通过 HTTP Header 携带 API Key：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限说明：主账号可调用全部接口；RAM 子账号需单独授权；API Key 权限范围由控制台配置决定。认证失败或缺少工作空间信息时返回 `403 AccessDenied`。完整流程见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

> **注意**：API Key 具有工作空间级权限，不要写入代码仓库或公开渠道。此外，[查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) 返回的 `mcp_config.headers` 会按保存值原样输出，可能包含下游服务的 API Key，请妥善保护响应内容。

## 支持的服务类型与状态

MCP 分为两类归属（`type`）：`OFFICIAL`（官方 MCP）和 `CUSTOMER`（自定义 MCP）。自定义 MCP 支持四种服务类型（`server_type` / 创建时的 `mcp_type`）：

| 类型 | 说明 | 关键配置 |
| --- | --- | --- |
| STDIO | 通过 `npx`/`uvx` 启动，部署在函数计算 FC | `command`、`args`、`env`、`fc_deploy_region` |
| HTTP | 远程 Streamable HTTP 服务 | `url`、`headers`；无路径时默认 `/mcp` |
| SSE | 远程 SSE 服务 | `url`、`headers`；无路径时默认 `/sse` |
| OPENAPI | 将已有 HTTP API 转换为 MCP | `api_host`、`headers`、`api_list` |

服务状态（`server_status`）：`INACTIVE`（未启用/未开通）、`ACTIVATING`（部署中/开通中）、`ACTIVATED`（已启用）、`ACTIVATE_FAILED`（部署失败/开通失败）、`DELETED`（已删除，仅自定义 MCP）。同一状态在官方与自定义 MCP 下的文案不同，判断逻辑请以枚举值为准，不要匹配 `server_status_text`。

枚举与数据结构（`DetailResponse`、`CreateResponse`、`meta_info`）的完整定义见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 接口清单

以下路径均相对于 Endpoint `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`。

### 服务管理

| 接口 | 方法与路径 | 适用范围 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 官方 + 自定义 |
| 创建自定义 MCP | POST `/` | 自定义 |
| 查询 MCP 详情 | GET `/{mcpCode}` | 官方 + 自定义 |
| 更新自定义 MCP | POST `/{mcpCode}` | 自定义 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 自定义 |

### 生命周期

| 接口 | 方法与路径 | 适用范围 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 官方 |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 官方（One Key MCP 不支持） |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 自定义 |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 自定义 |

### 工具

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回工具名称、描述、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传入 `tool_name` 与 `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 按自然语言 `query` 推荐，`topN` 控制条数 |

## 关键参数与命名约定

- **分页**：`pageNo`（从 1 开始，默认 1）、`pageSize`（1–100，默认 20），且 `pageNo × pageSize ≤ 10000`。
- **筛选**：列表接口支持 `type`（`OFFICIAL`/`CUSTOMER`，区分大小写）、`keywords`（全文匹配）、`classification`（分类 code，`ALL` 表示不筛选）。
- **推荐条数**：`topN` 默认 10，小于等于 0 时回落到默认值；它是目标条数，不保证严格等于返回值数量。
- **路径参数**：统一使用 `mcpCode`。
- **字段命名**：请求体与响应字段使用 snake_case；**例外**是工具相关字段沿用 MCP 协议命名——工具 schema 用 `inputSchema`、`additionalProperties`，调用结果用 `isError`。推荐接口返回的是 `tool_input_schema`（snake_case），其内部结构与 `inputSchema` 相同。

### 创建自定义 MCP

必填字段：`server_name`、`description`、`mcp_type`、`mcp_config`。创建成功立即触发部署，返回 `201` 与 `Location` 响应头。

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "server_name": "weather-mcp",
    "description": "天气查询 MCP",
    "mcp_type": "HTTP",
    "mcp_config": {
      "url": "https://mcp.example.com/mcp",
      "headers": {"Authorization": "Bearer sk-xxxx"}
    }
  }'
```

各类型的校验约束（STDIO 的 `args` 字符集与环境变量名规则、HTTP/SSE 的 URL 限制、OPENAPI 的 `api_list` 与 `InputParam` 定义等）详见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。要点：

- STDIO 需要先为账号授权函数计算 FC，`fc_deploy_region` 必须是控制台支持的地域。
- HTTP/SSE 的 `url` 必须为公网 HTTP(S) 地址，不能包含凭据、`#` 片段或反斜杠；`headers` 值不能含 CR/LF。
- OPENAPI 的 `method` 仅支持 `GET`/`POST`；`GET` 不能定义顶层 `Body` 参数，顶层对象和数组参数只能放在 `Body`；`Object` 与 `Array<Object>` 必须提供非空 `properties`；所有枚举值区分大小写。

> **注意**：部署失败时创建接口仍返回 `201`，需检查 `data.server_status` 是否为 `ACTIVATE_FAILED`，失败原因在 `activate_fail_reason`。不要把 HTTP 2xx 等同于部署成功。

### 更新与启停的差异

- 更新接口只改 `server_name`/`description` 时不会重新部署，也不返回状态字段；`mcp_type` 与 `mcp_config` **必须同时提交**，且为**完整替换**而非局部合并，会触发重新部署。
- `enable` 使用已保存配置重新部署，不接受新配置或环境变量，无需请求体；需要改配置请走更新接口。
- `disable` 关闭实例但保留服务定义与配置；`delete` 不可恢复，且已删除服务不能重复删除（返回 `404 McpServerUnavailable`）。
- `activate` 用于官方 MCP，需按服务声明传入全部必填 `env`；云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP 不支持通过 API 开通（`400 OperationNotSupported`）。

### 调用工具

```bash
curl -X POST ".../api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

`tool_name` 必填，取自查询工具列表返回的名称；`tool_params` 可选，省略时按空对象处理。响应 `data` 包含 `isError` 与 `content` 数组（`type`、`text`）。

## 响应结构与错误处理

成功与业务错误使用统一结构，响应头包含 `x-request-id`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| success | boolean | 请求是否成功；工具是否执行成功还需看 `data.isError` |
| error_code | string / null | 错误码，成功时为 `null` |
| error_msg | string / null | 错误信息，成功时为 `null` |
| data | object / array / null | 业务数据，失败时为 `null` |
| request_id | string | 请求 ID，用于排查定位 |

常见错误码：`400 InvalidParameter`、`400 OperationNotSupported`、`403 AccessDenied`、`404 McpServerNotFound` / `McpServerUnavailable`、`409 McpServerBusy` / `McpServerStateConflict` / `McpServerNotActivated`、`500 InternalError`、`502 McpUpstreamError`、`503 McpUpstreamThrottled`、`504 McpUpstreamTimeout`。部分接口另有专用错误码，如 `DeleteFailed`、`DeActivateFailed`、`DisableFailed`、`EnableFailed`。完整列表与排查步骤见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。

> **注意**：工具调用存在"双层错误"。`tools/call` 可能返回 `400` 并透传下游 MCP 的 `error_code`/`error_msg`；也可能返回 `200` + `success=true` 但 `data.isError=true`（工具自身执行出错）。客户端必须同时检查 HTTP 状态码、`success` 和 `data.isError`，三者缺一不可。

## 限制与注意事项

- **地域**：Endpoint 固定为 `cn-beijing`；STDIO 的 `fc_deploy_region` 与官方 MCP 开通时的部署地域需与控制台支持/当前地域一致，否则返回 `400 InvalidParameter`。
- **并发互斥**：服务有操作执行中时，更新、启停、开通等接口返回 `409 McpServerBusy`；服务正在运行或部署中时更新配置返回 `400 OperationNotSupported`。建议先查详情确认状态再发起变更。
- **GET/DELETE 接口不接受额外参数**：查询详情、删除、关闭、停用、启用等接口若携带查询参数或请求体，会返回 `400 InvalidParameter`。
- **列表与详情的配置差异**：列表接口中每项的 `mcp_config` 恒为 `null`；只有详情接口返回自定义 MCP 的已保存配置（无法恢复时为 `null`），官方 MCP 的 `mcp_config` 始终为 `null`。
- **接入地址**：`dashscope_endpoint` 仅在服务已启用或开通中时返回，形如 `.../api/v1/mcps/{mcpCode}/mcp`（注意是 `mcps`，与管理接口的 `mcp/servers` 不同）。
- **One Key MCP**：无需提前开通，首次查询工具或调用工具时可能自动完成开通；推荐结果不代表服务已开通，调用可能自动开通并产生费用；One Key MCP 不支持 `deactivate`。
- **异步状态**：`activate` 提交后进入 `ACTIVATING`，需轮询详情接口确认最终状态；已开通的服务可能直接返回当前详情。
- **敏感信息**：`mcp_config.headers`、`env` 中的密钥会按保存值回显，日志与前端展示需做脱敏。

## 来源文档

- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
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


