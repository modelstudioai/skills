# mcp api overview

MCP API 用于管理阿里云百炼上的 MCP（Model Context Protocol）服务，覆盖官方 MCP 与自定义 MCP 的查询、创建、更新、开通、启停、删除，以及工具列表查询、工具调用和工具推荐。所有接口通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的响应结构。本文汇总接口清单、关键参数、调用方式与限制，便于开发者快速集成。

## 功能范围

MCP API 分为三组能力：

| 分组 | 能力 | 适用对象 |
| --- | --- | --- |
| [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) | 列表、详情、创建、更新、删除 | 查询：官方 + 自定义；写操作：仅自定义 |
| [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) | 开通 / 关闭（官方）、启用 / 停用（自定义） | 按归属类型区分 |
| [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) | 查询工具列表、调用工具、按自然语言推荐工具 | 已可用的 MCP 服务 |

自定义 MCP 支持四种服务类型（`server_type` / 创建时的 `mcp_type`）：

- `STDIO`：通过 `npx` / `uvx` 启动，部署在函数计算 FC，需先为账号授权 FC。
- `HTTP`：远程 Streamable HTTP 服务，URL 无路径时默认 `/mcp`。
- `SSE`：远程 SSE 服务，URL 无路径时默认 `/sse`。
- `OPENAPI`：把已有 HTTP API 转换为 MCP 工具。

## 接入准备与认证

1. 开通百炼并创建 API Key；在控制台右上角工作空间菜单中复制工作空间 ID。
2. Endpoint 固定为：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

3. 每个请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。主账号可调用全部接口，RAM 子账号需单独授权；认证失败或缺少工作空间信息返回 `403 AccessDenied`。详见[认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 接口一览

以下路径均相对于上述 Endpoint。

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询 MCP 列表 | GET `/list` | 分页查询官方与自定义 MCP |
| 创建自定义 MCP | POST `/` | 创建并立即部署，返回 `201` + `Location` |
| 查询 MCP 详情 | GET `/{mcpCode}` | 返回完整详情与已保存配置 |
| 更新自定义 MCP | POST `/{mcpCode}` | 改名称/描述或整体替换配置 |
| 删除自定义 MCP | DELETE `/{mcpCode}` | 不可恢复，不可重复删除 |
| 开通官方 MCP | POST `/{mcpCode}/activate` | 异步开通，需轮询详情 |
| 关闭官方 MCP | POST `/{mcpCode}/deactivate` | One Key MCP 不支持 |
| 停用自定义 MCP | POST `/{mcpCode}/disable` | 保留定义与配置 |
| 启用自定义 MCP | POST `/{mcpCode}/enable` | 用已保存配置重新部署，无请求体 |
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回 `name`/`description`/`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传 `tool_name` + `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 传 `query`、`topN` |

## 关键参数

### 命名约定

请求侧的分页参数为 `pageNo`、`pageSize`，推荐条数为 `topN`，路径参数为 `mcpCode`（camelCase）；请求体与响应字段为 snake_case。例外：工具 schema 沿用 MCP 协议的 `inputSchema`、`additionalProperties`，工具调用结果使用 `isError`。

> **注意**：创建/更新请求体中的服务类型字段名为 `mcp_type`，而响应与详情中的字段名为 `server_type`，两者取值相同但字段名不同，集成时不要混用。参见[创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。

### 枚举

- `type`：`OFFICIAL`（官方）/ `CUSTOMER`（自定义），区分大小写。
- `server_status`：`INACTIVE`、`ACTIVATING`、`ACTIVATED`、`ACTIVATE_FAILED`、`DELETED`。同一状态在自定义 MCP 下文案为“未启用/部署中/已启用/部署失败/已删除”，官方 MCP 下为“未开通/开通中/已启用/开通失败”。

### 查询与分页

- `type`、`keywords`（名称/描述全文匹配）、`classification`（分类 code，`ALL` 表示不筛选）。
- `pageNo` 默认 1；`pageSize` 默认 20，取值 1–100；`pageNo × pageSize` 不得超过 10000。
- 列表项为完整 `DetailResponse`，但 `mcp_config` 恒为 `null`；需要配置请调用详情接口。

### 创建配置要点

| 类型 | 必填 | 可选 | 约束 |
| --- | --- | --- | --- |
| STDIO | `command`（`npx`/`uvx`）、`args` | `env`、`fc_deploy_region` | `args` 每项匹配 `[A-Za-z0-9_@./:=,+-]+`；`env` 名匹配 `[A-Za-z_][A-Za-z0-9_]*`，值必须为字符串 |
| HTTP / SSE | `url` | `headers` | 公网 HTTP(S)，不含凭据、`#` 片段、反斜杠；Header 值不含 CR/LF |
| OPENAPI | `api_host`、`api_list` | `headers` | `api_host` 不含查询串/片段/凭据；`api_list` 非空且工具名不重复 |

OPENAPI 的 `Api` 需指定 `name`、`description`、`path`（以 `/` 开头，支持 `{param}`）、`method`（`GET`/`POST`），可选 `content_type`（默认 `application/json`）与 `input_params`。`InputParam` 的 `location` 取 `Query`/`Path`/`Header`/`Body`（顶层必填，子属性可省略）；`Object` 与 `Array<Object>` 必须提供非空 `properties`；`GET` 不允许顶层 `Body` 参数，顶层对象/数组参数只能放在 `Body`。所有枚举值区分大小写。

### 响应结构

成功与业务错误共用同一信封，响应头含 `x-request-id`：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "6f1c2a8e-3b0d-4c55-9a0e-2f7d1c9b8a11"
}
```

- `DetailResponse`：详情、列表项、开通/关闭/启停/删除返回。含 `mcp_code`、`server_name`、`description`、`type`、`server_type`、`server_status`、`server_status_text`、`dashscope_endpoint`、`meta_info`、`mcp_config`。生命周期与删除接口只填充 `mcp_code` 与状态字段，其余为 `null`。
- `CreateResponse`：创建与更新返回，未赋值字段不输出；部署失败时附 `activate_fail_reason`。
- `meta_info`：`console_detail_url`、`classification`、`activate_user_count`、`call_total_count`、`average_call_time`（毫秒）、`call_success_rate`（0–1）；`icon`、`provider`、`is_onekey` 仅官方 MCP 有。

完整字段定义见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 使用方式

### 1. 创建自定义 MCP（HTTP）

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

创建即触发部署。**部署失败仍返回 `201`**，需检查 `server_status` 是否为 `ACTIVATE_FAILED` 并读取 `activate_fail_reason`。

### 2. 更新配置

只改 `server_name` / `description` 不重新部署，也不返回状态字段；`mcp_type` 与 `mcp_config` 必须同时提交，且为**完整替换而非局部合并**，会触发重新部署。详见[更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md)。

### 3. 查询工具并调用

```bash
# 工具列表
curl ".../api/v1/mcp/servers/{mcpCode}/tools" -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 调用
curl -X POST ".../api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"tool_name": "get_weather", "tool_params": {"city": "杭州"}}'
```

`tool_name` 必须来自工具列表返回值；`tool_params` 省略时按空对象处理。返回 `data.isError` 与 `data.content[]`（`type`、`text`）。参见[调用工具](../../raw/application-api-reference/overview/overview/call.md)。

### 4. 按需求推荐工具

```bash
curl -G ".../api/v1/mcp/servers/tools/recommend" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --data-urlencode "query=根据订单号查询订单" --data-urlencode "topN=5"
```

返回 `mcp_code`、`tool_name`、`tool_description`、`tool_input_schema`，可直接拼接后续调用。`topN` 默认 10（≤0 时回落默认值），是目标条数而非严格数量。

### 5. 官方 MCP 开通

`POST /{mcpCode}/activate`，按服务声明传入必填 `env`（不能为空白），可选 `fc_deploy_region`（须与控制台当前地域一致）。提交后状态为 `ACTIVATING`，通过详情接口轮询至 `ACTIVATED` 或 `ACTIVATE_FAILED`；已开通的服务可能直接返回当前详情。

## 限制与注意事项

- **写操作只针对自定义 MCP**：更新、删除、启用、停用对官方 MCP 返回 `400 OperationNotSupported`；开通、关闭仅适用于官方 MCP。
- **One Key MCP**：不支持 `deactivate`（返回 `DeActivateFailed`）；无需提前开通，首次查询工具或调用工具时可能自动开通并**产生费用**，推荐结果也不代表服务已开通。
- **不支持通过 API 开通的官方 MCP**：云市场 MCP、需要 KMS 凭据或 RAM 角色的 MCP，`activate` 返回 `400 OperationNotSupported`。
- **敏感信息**：详情接口的 `mcp_config.headers` 按保存值原样返回，可能含 API Key，需保护响应内容与日志。
- **状态冲突**：服务有操作执行中返回 `409 McpServerBusy`；状态不允许该操作返回 `409 McpServerStateConflict`；未开通返回 `409 McpServerNotActivated`。删除后不可恢复且不可重复删除。
- **GET/DELETE 类接口不接受额外参数**：详情、删除、启停等携带查询参数或请求体会返回 `400 InvalidParameter`。
- **接入地址**：`dashscope_endpoint` 形如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcps/{mcpCode}/mcp`，仅在已启用或开通中时返回。

> **注意**：概览与详情文档说明 `dashscope_endpoint` 在“已启用”时返回，但[启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md)的响应示例中状态为 `ACTIVATED` 而 `dashscope_endpoint` 为 `null`（该接口只填充状态字段）。启用后请再调用详情接口获取接入地址，不要依赖启停接口的返回值。

> **注意**：更新接口把“服务正在运行、部署中”列为 `OperationNotSupported` 的触发条件，但同文档又说明只改名称/描述不会重新部署。对运行中的服务做变更时，建议先 `disable` 再更新，或做好 `400`/`409` 的重试处理。

## 错误处理

统一错误码（节选自 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)）：

| HTTP | error_code | 含义 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数缺失、格式错误或超范围 |
| 400 | OperationNotSupported | 当前 MCP 不支持该操作 |
| 403 | AccessDenied | 无权限访问目标资源 |
| 404 | McpServerNotFound / McpServerUnavailable | 服务不存在 / 已删除或下架 |
| 409 | McpServerBusy / McpServerStateConflict / McpServerNotActivated | 操作冲突 / 状态不允许 / 未开通 |
| 500 | InternalError | 服务内部错误 |
| 502 / 503 / 504 | McpUpstreamError / McpUpstreamThrottled / McpUpstreamTimeout | 下游 MCP 失败 / 限流 / 超时 |

此外还有操作专属错误码：`DeleteFailed`、`DisableFailed`、`EnableFailed`、`DeActivateFailed`。

工具相关的错误判定需特别注意：

- `tools/call` 调用失败可能返回 `400`，并透传下游 MCP 的 `error_code`、`error_msg`。
- 工具自身执行出错时可能返回 `200` + `success=true` + `data.isError=true`。**必须同时检查 HTTP 状态码、`success` 和 `data.isError`**。
- `tools` 查询失败可能返回 `400`（服务未开通、实例异常、工具列表为空）或 `500 InternalError`。

排查顺序：用 `request_id` 定位请求 → 校验 API Key / 工作空间 ID / Endpoint → 确认服务已开通且为已启用 → 核对请求体字段名与类型。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)


