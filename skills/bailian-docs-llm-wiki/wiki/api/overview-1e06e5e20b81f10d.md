# [overview](overview.md) 1e06e5e20b81f10d

MCP API 是百炼平台提供的服务管理接口，用于统一管控官方 MCP 和自定义 MCP 的全生命周期（查询、创建、启停、开通/关闭、删除）及工具能力（列表、调用、推荐）。该 API 面向开发者设计，需配合工作空间 ID 和 API Key 使用，所有响应遵循统一结构并携带 `x-request-id`。详细协议规范与错误处理请参考 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)。

## 支持的模型/功能

- **服务类型支持**：`STDIO`（FC 函数部署）、`HTTP`（远程流式 HTTP）、`SSE`（远程 SSE）、`OPENAPI`（HTTP API 封装为 MCP）。
- **服务归属类型**：`OFFICIAL`（平台预置，需开通/关闭）和 `CUSTOMER`（用户自建，可创建/更新/启停/删除）。
- **核心功能**：
  - 官方 MCP：开通（`activate`）、关闭（`deactivate`）；
  - 自定义 MCP：创建（`POST /`）、更新（`POST /{mcpCode}`）、启用（`enable`）、停用（`disable`）、删除（`DELETE /{mcpCode}`）；
  - 工具能力：查询工具列表（`GET /{mcpCode}/tools`）、调用工具（`POST /{mcpCode}/tools/call`）、自然语言推荐工具（`GET /tools/recommend`）。
  
> **注意**：`OPENAPI` 类型服务仅支持将已有 HTTP 接口转换为 MCP 协议，不支持反向生成 OpenAPI Spec；其配置方式与 `HTTP`/`SSE` 不同，具体见 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) 中 `server_type` 枚举说明。

## 关键参数

- **Endpoint 路径**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`，其中 `workspace_id` 必须为控制台右上角复制的真实工作空间 ID。
- **分页与筛选**：使用 `pageNo`（从 1 开始）、`pageSize`；工具推荐使用 `topN`。
- **路径参数**：`mcpCode` 为必填，区分大小写，对应 MCP 唯一编码。
- **请求体/响应字段命名**：全部采用 `snake_case`（如 `server_name`, `mcp_config`），但工具调用结果中保留 MCP 协议字段名 `inputSchema`、`additionalProperties` 和 `isError`。
- **敏感字段警示**：`mcp_config.headers` 等配置字段可能含密钥等敏感信息，响应中会原样返回，请在可信环境调用并避免日志泄露 —— 此限制在 [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md) “警告”段落中明确强调。

## 使用方式

1. **前置准备**：
   - 开通百炼服务，[创建 API Key](../model-api-reference/preparations/get-api-key.md)；
   - 登录[百炼控制台](https://bailian.console.aliyun.com/)获取工作空间 ID。
2. **认证**：所有请求需在 `Authorization` Header 中携带 `Bearer <api_key>`（详见 [认证](overview/authentication-58370587ddc046ee.md) 文档）。
3. **调用示例（查询列表）**：
   ```bash
   curl -X GET "https://<workspace_id>.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
        -H "Authorization: Bearer <your_api_key>"
   ```
4. **响应解析**：统一结构含 `success`（协议层成功）、`data`（业务数据）、`request_id`（用于问题排查）；工具执行是否成功需进一步检查 `data.isError`。

## 限制和注意事项

- **状态一致性**：`server_status` 枚举值对 `OFFICIAL` 和 `CUSTOMER` 类型含义不同（如 `INACTIVE` 对应“未开通” vs “未启用”），务必结合 `type` 字段判断语义，不可直接映射文案。
- **元信息差异**：`meta_info` 中 `icon`、`provider`、`is_onekey` 仅存在于官方 MCP，自定义 MCP 返回 `null` 或缺失；若业务逻辑依赖这些字段，需先校验 `type`。
- **错误处理**：所有错误（包括参数错误、权限不足、服务不可用）均返回统一 JSON 结构，`error_code` 和 `error_msg` 用于定位问题，完整码表见 [MCP API 错误码](overview/errors-972b4127b84f4429.md)。
- **资源隔离**：API 调用作用域严格限定于当前 `workspace_id`，跨工作空间操作将被拒绝。

## 来源文档

- [MCP API 概览](../../raw/application-api-reference/overview-1e06e5e20b81f10d.md)


