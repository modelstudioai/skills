# mcp api overview

MCP API 是百炼提供的 MCP 服务管理接口，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、删除、开通/关闭、停用/启用，以及工具列表查询、工具调用和按自然语言推荐工具。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的响应信封。本页汇总接口清单、关键参数、调用流程与限制，详细字段见各接口原文。

## 能力范围与接口清单

基址：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`，下表路径均相对该基址。完整说明见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

**服务管理**（详见 [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)）

| 接口 | 方法与路径 | 适用对象 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 官方 + 自定义 |
| 创建自定义 MCP | POST `/` | 自定义 |
| 查询 MCP 详情 | GET `/{mcpCode}` | 官方 + 自定义 |
| 更新自定义 MCP | POST `/{mcpCode}` | 仅自定义 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 仅自定义 |

**生命周期**（详见 [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md)）

| 接口 | 方法与路径 | 适用对象 |
| --- | --- | --- |
| 开通 MCP | POST `/{mcpCode}/activate` | 仅官方 |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | 仅官方，One Key MCP 不支持 |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 仅自定义 |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 仅自定义 |

**工具**（详见 [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md)）

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回 `name`/`description`/`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传 `tool_name` + `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 按自然语言 `query` 推荐 |

> **注意**：官方 MCP 与自定义 MCP 的操作互不通用。对官方 MCP 调用 update/delete/disable/enable，或对自定义 MCP 调用 activate/deactivate，均返回 `400 OperationNotSupported`。

## 认证与 Endpoint

1. 在百炼控制台创建 API Key，并复制右上角工作空间菜单中的工作空间 ID。
2. 将 Key 放入环境变量，请求携带 `Authorization: Bearer <API Key>`。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- API Key 具有工作空间级权限，不要写入代码仓库或公开渠道。
- 主账号可调用全部接口；RAM 子账号需单独授权。
- 认证失败或缺少工作空间信息返回 `403 AccessDenied`。

详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

## 响应结构与命名约定

成功与业务错误共用同一信封，响应头含 `x-request-id`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| success | boolean | 请求是否成功；工具是否执行成功另看 `data.isError` |
| error_code | string / null | 错误码，成功为 `null` |
| error_msg | string / null | 错误信息，成功为 `null` |
| data | object / array / null | 业务数据，失败为 `null` |
| request_id | string | 请求 ID，用于排查 |

命名规则：分页用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体与响应字段为 snake_case，**工具相关字段例外**——schema 沿用 MCP 协议的 `inputSchema`、`additionalProperties`，调用结果用 `isError`。

主要数据结构：

- `DetailResponse`：详情、列表项、生命周期与删除接口返回。含 `mcp_code`、`server_name`、`description`、`type`、`server_type`、`server_status`、`server_status_text`、`dashscope_endpoint`、`meta_info`、`mcp_config`。
- `CreateResponse`：创建/更新返回，未赋值字段不输出；含 `activate_fail_reason`（仅部署失败时）。
- `meta_info`：`console_detail_url`、`classification`、`activate_user_count`、`call_total_count`、`average_call_time`（毫秒）、`call_success_rate`（0~1）；`icon`、`provider`、`is_onekey` 仅官方 MCP 有。

## 关键参数

### 枚举

- `type`：`OFFICIAL`（官方）/ `CUSTOMER`（自定义）。
- `server_type` / `mcp_type`：`STDIO`（npx/uvx 启动，部署在函数计算 FC）、`HTTP`（Streamable HTTP）、`SSE`、`OPENAPI`（已有 HTTP API 转 MCP）。
- `server_status`：`INACTIVE`（未启用/未开通）、`ACTIVATING`（部署中/开通中）、`ACTIVATED`（已启用）、`ACTIVATE_FAILED`（部署/开通失败）、`DELETED`（已删除，仅自定义）。

所有枚举值区分大小写。

### 查询与分页

- 列表：`type`、`keywords`（全文匹配）、`classification`（分类 code，`ALL` 不筛选）、`pageNo`（默认 1）、`pageSize`（1~100，默认 20），且 `pageNo × pageSize ≤ 10000`。列表项的 `mcp_config` 恒为 `null`。
- 推荐：`query` 必填非空白，`topN` 默认 10（≤0 时取默认），为目标条数而非严格数量。

### mcp_config（按类型）

| 类型 | 必填 | 可选 | 约束要点 |
| --- | --- | --- | --- |
| STDIO | `command`（`npx`/`uvx`）、`args` | `env`、`fc_deploy_region` | `args` 非空且每项匹配 `[A-Za-z0-9_@./:=,+-]+`；env 名匹配 `[A-Za-z_][A-Za-z0-9_]*`，值必须为字符串；需先授权函数计算 FC |
| HTTP / SSE | `url` | `headers` | 公网 HTTP(S)，不含凭据、`#` 片段、反斜杠；无路径时 HTTP 默认 `/mcp`、SSE 默认 `/sse`；header 值不含 CR/LF |
| OPENAPI | `api_host`、`api_list` | `headers` | `api_host` 不含查询串/片段/凭据/反斜杠；`api_list` 非空，`name` 不重复 |

OPENAPI 的 `Api`：`name`、`description`、`path`（以 `/` 开头，支持 `{param}`）、`method`（`GET`/`POST`）、`content_type`（默认 `application/json`，或 `application/x-www-form-urlencoded`）、`input_params`。
`InputParam`：`name`、`description`、`type`（`String`/`Number`/`Integer`/`Boolean`/`Object`/`Array<...>`）、`location`（`Query`/`Path`/`Header`/`Body`，顶层必填）、`required`（默认 false）、`properties`（Object 与 Array\<Object\> 必须非空）。`GET` 不允许顶层 `Body` 参数；顶层对象/数组参数只能放 `Body`。字段规则详见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。

### 更新与开通

- 更新：`server_name`、`description` 可单独提交（不触发重新部署）；`mcp_type` 与 `mcp_config` **必须同时提交**，且为完整替换而非局部合并，会触发重新部署。
- 开通官方 MCP：`env`（服务声明的必填变量必须全部传入且非空白）、`fc_deploy_region`（需与控制台当前地域一致）。
- 启用自定义 MCP：无请求体，使用已保存配置重新部署，不能提交新配置或环境变量。

## 使用方式

典型流程：查询/创建服务 → 确认状态为 `ACTIVATED` → 查询工具列表 → 调用工具。

```bash
# 1. 创建 HTTP 类型自定义 MCP（创建即部署）
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "server_name": "weather-mcp",
    "description": "天气查询 MCP",
    "mcp_type": "HTTP",
    "mcp_config": {"url": "https://mcp.example.com/mcp"}
  }'

# 2. 查询工具列表，拿到 name 与 inputSchema
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/{mcpCode}/tools" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 调用工具
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

- 创建成功返回 `201` 与 `Location: /api/v1/mcp/servers/{mcpCode}`；**部署失败同样返回 `201`**，需检查 `server_status=ACTIVATE_FAILED` 与 `activate_fail_reason`。
- 开通官方 MCP 为异步过程，返回 `ACTIVATING` 时通过详情接口轮询结果；已开通的服务可能直接返回当前详情。
- 不知道用哪个工具时，先调 `GET /tools/recommend`，用返回的 `mcp_code` 与 `tool_name` 直接发起调用，见 [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)。
- `tool_params` 省略时按空对象处理；调用结果为 `isError` + `content[]`（`type`、`text`），见 [调用工具](../../raw/application-api-reference/overview/overview/call.md)。

## 错误处理

| HTTP | error_code | 说明 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数缺失、格式错误或超范围 |
| 400 | OperationNotSupported | 当前 MCP 不支持该操作 |
| 403 | AccessDenied | 无权限访问目标资源 |
| 404 | McpServerNotFound / McpServerUnavailable | 服务不存在 / 已删除或已下架 |
| 409 | McpServerBusy / McpServerStateConflict / McpServerNotActivated | 有操作执行中 / 状态不允许 / 尚未开通 |
| 500 | InternalError | 服务内部错误 |
| 502 / 503 / 504 | McpUpstreamError / McpUpstreamThrottled / McpUpstreamTimeout | 下游 MCP 失败 / 限流 / 超时 |

此外还有操作专属错误码：`DeleteFailed`、`DisableFailed`、`EnableFailed`、`DeActivateFailed`。

工具调用的三层判定：
1. HTTP 状态码非 2xx → 平台或参数错误。
2. `success=false` → 业务错误，`tools/call` 可能返回 `400` 并透传下游 MCP 的 `error_code`/`error_msg`。
3. `200` + `success=true` + `data.isError=true` → 工具自身执行出错，**必须同时检查 `data.isError`**。

排查顺序：用 `request_id` 定位请求 → 核对 API Key / 工作空间 ID / Endpoint → 确认服务已开通且为已启用 → 核对字段名与类型。完整列表见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。

## 限制与注意事项

- **仅自定义 MCP 可改可删**：更新、删除、停用、启用只作用于自定义 MCP；删除不可恢复，且已删除服务不能重复删除。
- **One Key MCP**：不支持关闭（`deactivate` 返回 `400 DeActivateFailed`）；无需提前开通，首次查询工具或调用工具时可能自动开通并**产生费用**；推荐结果不代表服务已开通。
- **不支持通过 API 开通的场景**：云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP，`activate` 返回 `400 OperationNotSupported`，需在控制台处理。
- **敏感信息回显**：详情接口的 `mcp_config.headers` 按保存值原样返回，可能包含 API Key，需保护响应内容与日志，见 [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md)。
- **无请求体的接口不要带 body/query**：get、delete、disable、enable、deactivate 携带查询参数或请求体会返回 `400 InvalidParameter`。
- **并发互斥**：服务有操作执行中时返回 `409 McpServerBusy`；运行中或部署中的服务不允许更新配置。
- **分页上限**：`pageNo × pageSize` 不得超过 10000，深翻页需改用筛选条件收窄结果。

> **注意**：`dashscope_endpoint` 的返回条件在文档间不一致。[MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 与详情文档说明"仅已启用或开通中时返回"，但 [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) 的响应示例中 `server_status=ACTIVATED` 而 `dashscope_endpoint` 为 `null`（该接口仅填充状态字段）。请以详情接口 GET `/{mcpCode}` 的返回值作为接入地址的权威来源。

> **注意**：`fc_deploy_region` 的约束表述不统一——创建 STDIO 时描述为"需使用控制台支持的地域"，开通官方 MCP 时要求"与控制台当前地域一致"，不一致会返回 `400 InvalidParameter`。建议统一按控制台当前地域填写。

> **注意**：错误码表中的 `409 McpServerNotActivated`（服务尚未开通）与 One Key MCP "首次调用自动开通"的说明存在例外关系：该行为仅适用于 One Key MCP，普通官方 MCP 仍需先 `activate`。

## 来源文档

- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)


