# mcp api overview

MCP API 用于管理阿里云百炼平台上的 MCP（Model Context Protocol）服务，涵盖官方与自定义服务的生命周期管理及工具调用。该接口支持查询、创建、更新、启停、删除 MCP 服务，并提供工具列表获取、直接调用及基于自然语言的智能推荐能力。开发者需通过工作空间 Endpoint 和 API Key 进行鉴权访问。

## 核心功能与接口概览

MCP API 主要划分为服务管理、生命周期管理和工具操作三大模块。根据 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)，所有接口均遵循统一的 RESTful 风格，基础路径为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`。

### 1. 服务管理
针对自定义 MCP 的全生命周期 CRUD 操作：
*   **查询列表**：`GET /list`，支持按类型（OFFICIAL/CUSTOMER）、关键词和分类筛选。
*   **创建服务**：`POST /`，支持 STDIO、HTTP、SSE 和 OPENAPI 四种类型，创建后自动触发部署。
*   **查询详情**：`GET /{mcpCode}`，返回包含配置、状态及元信息的完整数据。
*   **更新服务**：`POST /{mcpCode}`，仅支持自定义 MCP；修改配置会重新部署，仅修改名称/描述则不重启。
*   **删除服务**：`DELETE /{mcpCode}`，不可恢复，仅支持自定义 MCP。

### 2. 生命周期管理
控制服务的启用状态：
*   **开通/关闭官方 MCP**：`POST /{mcpCode}/activate` 和 `POST /{mcpCode}/deactivate`。注意 One Key MCP 不支持关闭操作。
*   **停用/启用自定义 MCP**：`POST /{mcpCode}/disable` 和 `POST /{mcpCode}/enable`。停用保留配置但关闭实例，启用使用已保存配置重新部署。

### 3. 工具操作
与 MCP 内部工具交互的能力：
*   **查询工具列表**：`GET /{mcpCode}/tools`，获取当前可用工具的名称、描述及入参 Schema。
*   **调用工具**：`POST /{mcpCode}/tools/call`，传入 `tool_name` 和 `tool_params` 执行具体逻辑。
*   **推荐工具**：`GET /tools/recommend`，根据自然语言需求（`query`）推荐最匹配的工具及其参数结构。

## 关键参数与数据结构

### 认证与请求头
所有请求必须在 Header 中携带 `Authorization: Bearer <DASHSCOPE_API_KEY>`。详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

### 统一响应结构
无论成功或业务错误，响应体均包含以下字段：
| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `success` | boolean | HTTP 请求是否成功。**注意**：工具执行失败时此字段可能仍为 `true`，需检查 `data.isError`。 |
| `error_code` | string/null | 错误码，成功时为 null。 |
| `error_msg` | string/null | 错误信息。 |
| `data` | object/array/null | 业务数据。 |
| `request_id` | string | 用于排查问题的唯一请求 ID。 |

### 枚举值定义
*   **type (归属)**: `OFFICIAL` (官方), `CUSTOMER` (自定义)
*   **server_type (协议)**:
    *   `STDIO`: 本地启动 (npx/uvx)，部署在函数计算 FC。
    *   `HTTP`: 远程 Streamable HTTP 服务。
    *   `SSE`: 远程 Server-Sent Events 服务。
    *   `OPENAPI`: 将现有 HTTP API 转换为 MCP。
*   **server_status**: `INACTIVE`, `ACTIVATING`, `ACTIVATED`, `ACTIVATE_FAILED`, `DELETED`。

### 创建自定义 MCP 的关键配置
在调用创建接口时，`mcp_config` 对象的结构取决于 `mcp_type`：
*   **STDIO**: 需提供 `command` (npx/uvx), `args`, `env`。需授权函数计算 FC。
*   **HTTP/SSE**: 需提供 `url`，可选 `headers`。
*   **OPENAPI**: 需提供 `api_host`, `api_list` (包含 name, path, method, input_params 等)。

## 使用方式示例

以创建一个 HTTP 类型的自定义 MCP 为例：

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
      "headers": {
        "Authorization": "Bearer downstream-key"
      }
    }
  }'
```

调用工具示例：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/{mcpCode}/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "get_weather",
    "tool_params": {
      "city": "杭州"
    }
  }'
```

## 限制与注意事项

1.  **分页限制**：查询列表时，`pageNo × pageSize` 不能超过 10000。
2.  **敏感信息保护**：查询 MCP 详情时，`mcp_config.headers` 会原样返回，可能包含下游服务的 API Key 等敏感信息，请务必妥善保管响应内容。
3.  **One Key MCP 特性**：
    *   One Key MCP 无需提前手动开通，首次查询工具或调用工具时会自动完成开通并产生费用。
    *   One Key MCP 不支持通过 API 关闭（Deactivate）。
4.  **错误处理复杂性**：
    *   HTTP 状态码 `200` 且 `success=true` 不代表工具执行成功。必须检查 `data.isError` 字段。若 `isError=true`，表示工具内部逻辑出错。
    *   常见错误码包括 `InvalidParameter` (400), `AccessDenied` (403), `McpServerNotFound` (404), `McpServerBusy` (409) 等。详细映射见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。
5.  **命名规范**：请求体和响应字段使用 snake_case，但工具 Schema 沿用 MCP 协议标准（如 `inputSchema`, `additionalProperties`），工具调用结果中的错误标志为 `isError` (camelCase)。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/overview)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)


