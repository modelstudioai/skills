# [overview](overview.md) 1e06e5e20b81f10d

MCP API 是百炼平台用于管理 MCP（Model Context Protocol）服务的 REST 接口集合，覆盖官方 MCP 与自定义 MCP 的全生命周期操作。该 API 支持服务的查询、创建、更新、开通、启停、删除，以及工具列表获取、工具调用和智能推荐等能力。开发者可通过统一的 Endpoint 和响应结构完成所有 MCP 服务的管理与集成。

## 前提条件

在调用 MCP API 之前，需满足以下条件：

1. **开通百炼并创建 API Key**：已开通阿里云百炼服务，并完成 API Key 的创建。
2. **获取工作空间 ID**：登录 [百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制工作空间 ID。
3. **配置认证**：调用前请先完成认证配置，错误处理可参考 MCP API 错误码文档。

详细的前提说明见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## Endpoint

所有 MCP API 请求的基础地址为：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

其中 `workspace_id` 替换为实际的工作空间 ID。各接口在此基础上拼接对应路径。

## 统一响应结构

成功和业务错误均返回以下 JSON 结构，响应头包含 `x-request-id`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `success` | `boolean` | 请求是否成功（工具执行结果需另查 `data.isError`） |
| `error_code` | `string / null` | 错误码，成功时为 `null` |
| `error_msg` | `string / null` | 错误信息，成功时为 `null` |
| `data` | `object / array / null` | 业务数据，失败时为 `null` |
| `request_id` | `string` | 请求 ID |

> **注意**：`success` 仅表示 API 请求本身是否成功，工具调用的实际执行结果需通过 `data.isError` 判断，两者含义不同。

## 核心枚举值

### type（归属类型）

| 值 | 说明 |
| --- | --- |
| `OFFICIAL` | 官方 MCP |
| `CUSTOMER` | 自定义 MCP |

### server_type（服务类型）

| 值 | 说明 |
| --- | --- |
| `STDIO` | 通过 npx/uvx 启动，部署在函数计算 FC |
| `HTTP` | 远程 Streamable HTTP 服务 |
| `SSE` | 远程 SSE 服务 |
| `OPENAPI` | 将已有 HTTP API 转换为 MCP |

### server_status（服务状态）

| 值 | 自定义 MCP | 官方 MCP |
| --- | --- | --- |
| `INACTIVE` | 未启用 | 未开通 |
| `ACTIVATING` | 部署中 | 开通中 |
| `ACTIVATED` | 已启用 | 已启用 |
| `ACTIVATE_FAILED` | 部署失败 | 开通失败 |
| `DELETED` | 已删除 | — |

完整枚举定义参见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 关键数据结构

### DetailResponse

详情、列表项及生命周期操作接口返回的服务信息，主要字段包括：

- `mcp_code`：MCP 唯一编码
- `server_name` / `description`：名称与描述
- `type` / `server_type` / `server_status`：归属类型、服务类型、状态
- `dashscope_endpoint`：MCP 接入地址（仅已启用或开通中时返回）
- `meta_info`：服务元信息（官方 MCP 包含 `icon`、`provider`、`is_onekey` 等；自定义 MCP 不含这些字段）
- `mcp_config`：自定义 MCP 的已保存配置（官方 MCP 为 `null`）

### CreateResponse

创建和更新接口返回的精简信息，包含 `mcp_code`、`server_name`、`server_status`、`server_status_text`，部署失败时额外返回 `activate_fail_reason`。

## 接口列表

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 查询 MCP 列表 | GET | `/list` | 分页查询官方和自定义 MCP |
| 创建自定义 MCP | POST | `/` | 创建并部署自定义 MCP |
| 查询 MCP 详情 | GET | `/{mcpCode}` | 查询指定 MCP 详情 |
| 更新自定义 MCP | POST | `/{mcpCode}` | 更新名称、描述或配置 |
| 删除自定义 MCP | DELETE | `/{mcpCode}` | 删除自定义 MCP |
| 查询工具列表 | GET | `/{mcpCode}/tools` | 查询 MCP 提供的工具 |
| 调用工具 | POST | `/{mcpCode}/tools/call` | 调用指定工具 |
| 推荐工具 | GET | `/tools/recommend` | 按自然语言需求推荐工具 |
| 开通官方 MCP | POST | `/{mcpCode}/activate` | 开通官方 MCP |
| 关闭官方 MCP | POST | `/{mcpCode}/deactivate` | 关闭官方 MCP |
| 停用自定义 MCP | POST | `/{mcpCode}/disable` | 停用自定义 MCP |
| 启用自定义 MCP | POST | `/{mcpCode}/enable` | 启用自定义 MCP |

## 请求命名规范

- **分页参数**：使用 `pageNo`、`pageSize`（camelCase）
- **推荐条数**：使用 `topN`
- **路径参数**：使用 `mcpCode`
- **请求体与响应字段**：使用 snake_case
- **例外**：工具 schema 沿用 MCP 协议字段（`inputSchema`、`additionalProperties`），工具调用结果使用 `isError`

## 限制与注意事项

1. **敏感信息泄露风险**：`mcp_config` 中的 `headers` 等配置会按保存值原样返回，可能包含密钥等敏感信息。请仅在可信环境调用，并妥善保护响应内容。
2. **官方与自定义 MCP 的操作差异**：官方 MCP 使用 `activate` / `deactivate`（开通/关闭），自定义 MCP 使用 `enable` / `disable`（启用/停用），不可混用。
3. **接入地址的条件返回**：`dashscope_endpoint` 仅在服务状态为已启用（`ACTIVATED`）或开通中（`ACTIVATING`）时返回，其他状态下为 `null`。
4. **meta_info 字段差异**：自定义 MCP 的 `meta_info` 不包含 `icon`、`provider`、`is_onekey` 字段，开发时需做空值兼容处理。

更多接口细节与完整字段说明请参考 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)


