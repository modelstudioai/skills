# mcp api overview

MCP API 用于管理阿里云百炼平台上的 MCP（Model Context Protocol）服务，涵盖官方与自定义服务的生命周期管理及工具调用。该接口支持查询、创建、更新、启停、删除 MCP 服务，并提供工具列表获取、具体工具执行及基于自然语言的工具推荐能力。开发者需通过工作空间 Endpoint 和 API Key 进行鉴权访问。

## 核心功能与接口概览

MCP API 主要包含三大类操作：服务管理、生命周期控制和工具交互。所有接口均遵循统一的 RESTful 风格，基础路径为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`。

### 1. 服务管理
针对官方 MCP 和自定义 MCP 的基础 CRUD 操作：
*   **查询列表**：分页获取官方及当前工作空间下的自定义 MCP，支持按类型、关键词筛选。详见 [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md)。
*   **创建自定义 MCP**：支持 STDIO、HTTP、SSE 和 OPENAPI 四种类型的服务创建与部署。详见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。
*   **查询详情**：获取特定 MCP 服务的状态、配置及元信息。
*   **更新与删除**：仅支持对自定义 MCP 进行配置修改或删除操作。

### 2. 生命周期控制
管理服务的开通、停用与启用状态：
*   **官方 MCP**：支持开通（Activate）和关闭（Deactivate）。注意 One Key MCP 不支持关闭操作。
*   **自定义 MCP**：支持停用（Disable）和启用（Enable）。停用会保留配置但关闭实例，启用则使用已保存配置重新部署。

### 3. 工具交互
直接与 MCP 提供的工具进行交互：
*   **查询工具列表**：获取指定 MCP 服务可用的工具名称、描述及入参 Schema。
*   **调用工具**：传入参数执行具体工具逻辑。
*   **推荐工具**：根据自然语言需求（Query）智能推荐合适的 MCP 工具。详见 [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)。

## 关键参数与数据结构

### 认证与 Endpoint
调用前必须配置正确的 Endpoint 和 API Key。Endpoint 格式如下：
```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```
请求头需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。关于 API Key 的获取与安全存储，请参考 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)。

### 统一响应结构
所有接口返回统一的 JSON 结构，包含业务数据与错误信息：

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `success` | boolean | 请求是否成功。**注意**：工具调用时，即使 HTTP 状态码为 200 且 `success=true`，仍需检查 `data.isError` 判断工具本身是否执行出错。 |
| `error_code` | string/null | 错误码，成功时为 null。常见错误码如 `InvalidParameter`, `AccessDenied`, `McpServerNotFound` 等。 |
| `error_msg` | string/null | 错误描述信息。 |
| `data` | object/array/null | 业务数据载荷。失败时为 null。 |
| `request_id` | string | 请求唯一标识，用于排查问题。 |

### 枚举值定义
*   **type (归属)**: `OFFICIAL` (官方), `CUSTOMER` (自定义)
*   **server_type (服务类型)**:
    *   `STDIO`: 通过 npx/uvx 启动，部署在函数计算 FC。
    *   `HTTP`: 远程 Streamable HTTP 服务。
    *   `SSE`: 远程 SSE 服务。
    *   `OPENAPI`: 将已有 HTTP API 转换为 MCP。
*   **server_status (状态)**: `INACTIVE` (未启用/未开通), `ACTIVATING` (部署中/开通中), `ACTIVATED` (已启用), `ACTIVATE_FAILED` (部署/开通失败), `DELETED` (已删除)。

## 使用方式示例

### 创建 HTTP 类型自定义 MCP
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
        "Authorization": "Bearer sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
      }
    }
  }'
```

### 调用工具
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

1.  **权限与安全**：API Key 具有工作空间级权限，严禁硬编码在客户端代码或公开仓库中。RAM 子账号需单独授权才能调用接口。
2.  **敏感信息泄露风险**：查询 MCP 详情接口 (`GET /{mcpCode}`) 会返回完整的 `mcp_config`，其中可能包含下游服务的 API Key 等敏感 Header 信息。开发者在处理响应时需格外小心，避免日志记录明文密钥。
3.  **One Key MCP 特性**：One Key MCP 服务无需提前手动开通，首次查询工具或调用工具时会自动完成开通并产生费用。此类服务不支持“关闭”操作。
4.  **分页限制**：查询列表接口中，`pageNo × pageSize` 不能超过 10000。
5.  **错误处理复杂性**：
    > **注意**：工具调用的成功与否不能仅依赖 HTTP 状态码或顶层 `success` 字段。当工具内部逻辑报错时，API 可能返回 `200 OK` 且 `success=true`，但 `data.isError=true`。务必同时检查这两个字段以准确判断执行结果。详细错误码对照见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)。
6.  **STDIO 类型依赖**：创建 STDIO 类型的 MCP 需要账号已授权函数计算 (FC) 服务，且部署地域需在控制台支持范围内。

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
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)


