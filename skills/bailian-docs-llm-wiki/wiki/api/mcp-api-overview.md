# mcp api overview

MCP API 是百炼提供的 MCP 服务管理接口，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停、删除，以及工具列表查询、工具调用和工具推荐。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的响应结构。本文汇总接口清单、关键参数、调用方式与限制，便于快速集成。

## 功能与接口清单

接口按职责分为三组：服务管理、生命周期、工具。基础路径为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`。

### 服务管理

| 接口 | 方法与路径 | 适用范围 | 说明 |
| --- | --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 官方 + 自定义 | 分页，支持类型/关键词/分类筛选 |
| 创建自定义 MCP | POST `/` | 自定义 | 创建后立即部署，返回 `201` 与 `Location` |
| 查询 MCP 详情 | GET `/{mcpCode}` | 官方 + 自定义 | 返回状态与已保存配置 |
| 更新自定义 MCP | POST `/{mcpCode}` | 自定义 | 改名称/描述或整体替换配置 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 自定义 | 不可恢复，不可重复删除 |

详见 [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)。

### 生命周期

| 接口 | 方法与路径 | 适用范围 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 官方 MCP |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 官方 MCP（One Key MCP 不支持） |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 自定义 MCP |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 自定义 MCP |

`disable` 关闭实例但保留服务定义和配置；`enable` 使用已保存配置重新部署，**不接受新配置或环境变量**，无需请求体。参见 [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) 与 [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md)。

### 工具

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回 `name`、`description`、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传 `tool_name` + `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 自然语言检索，返回 `mcp_code` + `tool_name` |

推荐接口返回的 `mcp_code` 可直接作为路径参数 `mcpCode`，`tool_name` 可直接用于调用工具，适合做「需求 → 工具 → 调用」的自动编排，见 [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)。

## 支持的服务类型与状态

**type（归属）**：`OFFICIAL`（官方）、`CUSTOMER`（自定义）。

**server_type（服务类型）**：

| 值 | 说明 |
| --- | --- |
| STDIO | 通过 `npx`/`uvx` 启动，部署在函数计算 FC，需先为账号授权 FC |
| HTTP | 远程 Streamable HTTP 服务，无路径时默认 `/mcp` |
| SSE | 远程 SSE 服务，无路径时默认 `/sse` |
| OPENAPI | 将已有 HTTP API 转换为 MCP 工具 |

**server_status（状态）**：`INACTIVE`（未启用/未开通）、`ACTIVATING`（部署中/开通中）、`ACTIVATED`（已启用）、`ACTIVATE_FAILED`（部署/开通失败）、`DELETED`（已删除，仅自定义）。

## 关键参数

### 命名约定

分页用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体与响应字段为 snake_case。例外：工具 schema 沿用 MCP 协议的 `inputSchema`、`additionalProperties`，调用结果用 `isError`。

### 查询与分页

- `type`：`OFFICIAL` / `CUSTOMER`，区分大小写；不传则返回官方 + 当前工作空间自定义。
- `keywords`：名称、描述等全文匹配；`classification`：分类 code 精确匹配，`ALL` 表示不筛选。
- `pageNo` 默认 1；`pageSize` 默认 20，取值 1–100；**`pageNo × pageSize` 不得超过 10000**。
- 列表项中 `mcp_config` 恒为 `null`，需要配置请调用详情接口。

### 创建/更新请求体

创建时 `server_name`、`description`、`mcp_type`、`mcp_config` 均必填，`mcp_config` 按类型传入：

- **STDIO**：`command`（`npx`/`uvx`）、`args`（非空，每项匹配 `[A-Za-z0-9_@./:=,+-]+`）、`env`（名称匹配 `[A-Za-z_][A-Za-z0-9_]*`，值必须为字符串）、`fc_deploy_region`（需为控制台支持地域）。
- **HTTP / SSE**：`url`（公网 HTTP(S)，不含凭据、`#` 片段、反斜杠）、`headers`（合法 Header 名，值不含 CR/LF）。
- **OPENAPI**：`api_host`（不含查询串、片段、凭据）、`headers`、`api_list`。每个 Api 含 `name`（同列表内唯一）、`description`、`path`（以 `/` 开头，支持 `{param}`）、`method`（`GET`/`POST`）、`content_type`、`input_params`。`InputParam` 的 `location` 取 `Query`/`Path`/`Header`/`Body`，`type` 支持基础类型与 `Array<...>`；`Object` 与 `Array<Object>` 必须提供非空 `properties`。**`GET` 不能定义顶层 `Body` 参数，顶层对象/数组参数只能放在 `Body`**。

更新时 `mcp_type` 与 `mcp_config` 必须同时提交，且为**完整替换而非局部合并**；只改名称或描述不会重新部署，也不返回状态字段。完整字段说明见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) 与 [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md)。

### 开通官方 MCP

`env` 需覆盖服务声明的全部必填变量且不能为空白；`fc_deploy_region` 需与控制台当前地域一致。云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP 返回 `400 OperationNotSupported`，需在控制台完成开通。

### 工具调用与推荐

- `tool_name` 必填，取自工具列表；`tool_params` 为 JSON 对象，省略按空对象处理。
- 推荐接口 `query` 必填非空白，`topN` 默认 10（≤0 时回落默认值），且**不保证返回数量严格等于 `topN`**。

## 使用方式

1. 开通百炼并创建 API Key，在控制台右上角工作空间菜单复制工作空间 ID。
2. 将 Key 写入环境变量，请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?type=CUSTOMER&pageNo=1&pageSize=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

3. 调用工具：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

主账号可调用全部接口；RAM 子账号需单独授权，API Key 权限范围由控制台配置决定。认证细节见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

### 统一响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| success | boolean | 请求是否成功（工具执行结果另看 `data.isError`） |
| error_code | string / null | 错误码，成功为 `null` |
| error_msg | string / null | 错误信息，成功为 `null` |
| data | object / array / null | 业务数据，失败为 `null` |
| request_id | string | 请求 ID，响应头同时返回 `x-request-id` |

详情类接口返回 `DetailResponse`（含 `meta_info` 统计与 `mcp_config`）；创建/更新返回 `CreateResponse`（未赋值字段不输出，失败时带 `activate_fail_reason`）；删除、停用、启用、关闭仅填充 `mcp_code`、`server_status`、`server_status_text`，其余为 `null`。字段全集见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 错误处理

| HTTP | error_code | 含义 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数缺失、格式错误或超范围 |
| 400 | OperationNotSupported | 当前 MCP 不支持该操作（如官方 MCP 调用 disable） |
| 403 | AccessDenied | 无权限或认证/工作空间信息缺失 |
| 404 | McpServerNotFound / McpServerUnavailable | 不存在、不属于本工作空间 / 已删除或下架 |
| 409 | McpServerBusy / McpServerStateConflict / McpServerNotActivated | 有操作执行中 / 状态不允许 / 未开通 |
| 500 | InternalError | 服务内部错误 |
| 502 / 503 / 504 | McpUpstreamError / McpUpstreamThrottled / McpUpstreamTimeout | 下游 MCP 失败 / 限流 / 超时 |

此外还有操作专属错误码：`DeleteFailed`、`DisableFailed`、`EnableFailed`、`DeActivateFailed`。

**双层错误判断**：`tools/call` 可能返回 `400` 并透传下游 MCP 的错误码；工具自身执行出错时也可能返回 `200` + `success=true` + `data.isError=true`。必须同时检查 HTTP 状态码、`success` 和 `data.isError`。排查时用 `request_id` 定位请求，详见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。

## 限制与注意事项

- **管理 Endpoint ≠ MCP 接入地址**：管理接口为 `/api/v1/mcp/servers`，而 `dashscope_endpoint` 形如 `/api/v1/mcps/{mcpCode}/mcp`，后者用于 MCP 协议接入，不要混用。
- **敏感信息回显**：详情接口的 `mcp_config.headers` 按保存值原样返回，可能包含 API Key，需妥善保护响应内容与日志。
- **官方与自定义操作不可互换**：创建/更新/删除/disable/enable 仅自定义；activate/deactivate 仅官方。误用返回 `400 OperationNotSupported`。
- **部署是异步的**：创建即使部署失败也返回 `201`，需读取 `server_status` 与 `activate_fail_reason`；开通返回 `ACTIVATING` 时应轮询详情接口确认结果。
- **删除不可恢复**，已删除服务重复删除返回 `404 McpServerUnavailable`。
- **One Key MCP 计费风险**：One Key MCP 无需提前开通，首次查询工具或调用工具可能自动开通并产生费用；推荐结果不代表服务已开通，且 One Key MCP 不支持 `deactivate` 关闭。
- 携带不支持的查询参数或请求体（如 GET 详情、DELETE、disable 等）会直接返回 `400 InvalidParameter`。

> **注意**：[更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) 的错误码表将「服务正在运行、部署中」列为 `400 OperationNotSupported`，这与正文「修改配置会重新部署」的表述存在歧义。稳妥做法是先 `disable` 再更新配置，最后 `enable`，并在遇到 `409 McpServerBusy` 时重试。

> **注意**：概览中 `dashscope_endpoint` 描述为「仅已启用或开通中时返回」，但 [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) 的响应示例在 `ACTIVATED` 状态下该字段为 `null`。生命周期类接口只填充状态字段，接入地址请以详情接口（GET `/{mcpCode}`）的返回为准。

> **注意**：[查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) 将「服务未开通」归为 `400`（错误码由下游 MCP 返回），而错误码总表列有 `409 McpServerNotActivated`。客户端应兼容两种返回，不要仅依赖单一错误码判断开通状态。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)


