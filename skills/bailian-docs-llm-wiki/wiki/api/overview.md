# overview

百炼平台的 MCP（Model Calling Protocol）与 Skill 两大能力模块，为开发者提供标准化的模型工具集成与自定义技能管理能力。MCP 用于接入和编排外部服务（如天气、地图、数据库等），支持 STDIO/HTTP/SSE/OPENAPI 四种协议；Skill 则用于封装前端逻辑与 UI 的可复用自动化单元（如 PDF 处理、文档摘要）。二者均通过统一的 API Key 鉴权、工作空间 Endpoint 访问，并共享一致的错误响应结构与排查机制。

## 支持的模型/功能

- **MCP 功能**：支持查询、创建、更新、删除自定义 MCP；开通/关闭官方 MCP；停用/启用自定义 MCP；查询工具列表、调用工具、按自然语言推荐工具。详见[服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)与[工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md)。
- **Skill 功能**：支持创建、查询、删除 Skill；上传新版本、查询版本列表与详情、下载 ZIP 包。所有 Skill 均需包含 `SKILL.md` 文件并声明 `name` 和 `description`，ZIP 包大小上限为 50MB，解压后总大小上限为 100MB。详见[Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)与[版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。
- **协议支持**：
  - MCP：`STDIO`（需 FC 授权）、`HTTP`、`SSE`、`OPENAPI`（支持 `GET`/`POST`，路径占位符 `{param}`，多类型参数定义）；
  - Skill：仅支持 ZIP 包格式，必须含 UTF-8 或 GBK 编码的 `SKILL.md`。

> **注意**：文档 16（Skill API 认证）与文档 7（MCP API 认证）均要求使用 `DASHSCOPE_API_KEY`，但 Endpoint 路径不同（`/api/v1/skills` vs `/api/v1/mcp/servers`），且错误码体系独立——MCP 使用 `Mcp*` 前缀错误码（如 `McpServerNotFound`），Skill 使用 `SKILL_*` 或 `INVALID_PARAMETER` 等（如 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) 所示），不可混用。

## 关键参数

- **通用参数**：
  - `workspace_id`：从百炼控制台右上角复制，用于构造 Endpoint；
  - `DASHSCOPE_API_KEY`：通过控制台 [API Key 页面](../../model-api-reference/preparations/get-api-key.md) 创建，需通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 传递。
- **MCP 特有参数**：
  - `mcpCode`：MCP 唯一编码，用于所有资源路径（如 `/servers/{mcpCode}`）；
  - `mcp_type` + `mcp_config`：创建或更新时必填组合，`mcp_config` 结构依 `mcp_type` 而异（如 `HTTP` 类型需 `url` 字段）；
  - `tool_name`：调用工具时必需，须与[查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md)返回的 `name` 完全一致。
- **Skill 特有参数**：
  - `skill_id`：Skill 唯一标识，由创建接口返回；
  - `version`：版本号格式为 `major.minor`（如 `1.0`），由服务端自动递增，不可手动指定；
  - `file`：`multipart/form-data` 中的 ZIP 文件字段，必须存在且非空。

## 使用方式

1. **认证与 Endpoint**：配置 `DASHSCOPE_API_KEY` 环境变量，并使用对应模块的 Endpoint（MCP：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`；Skill：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills`）。
2. **MCP 流程示例**：
   - 查询可用 MCP：`GET /api/v1/mcp/servers/list?type=CUSTOMER`；
   - 创建自定义 MCP：`POST /api/v1/mcp/servers`，传入 `server_name`、`mcp_type`、`mcp_config`；
   - 查询其工具：`GET /api/v1/mcp/servers/{mcpCode}/tools`；
   - 调用工具：`POST /api/v1/mcp/servers/{mcpCode}/tools/call`，传 `tool_name` 和 `tool_params`。
3. **Skill 流程示例**：
   - 创建 Skill：`POST /api/v1/skills`，上传 ZIP 包；
   - 上传新版本：`POST /api/v1/skills/{skill_id}/versions`；
   - 查询版本列表：`GET /api/v1/skills/{skill_id}/versions`；
   - 下载 ZIP：`GET /api/v1/skills/{skill_id}/versions/{version}/content` 获取临时 URL。

## 限制和注意事项

- **分页限制**：MCP 列表与 Skill 列表均限制 `pageNo × pageSize ≤ 10000`；Skill 版本列表同理。
- **状态依赖**：
  - 更新 MCP 配置前必须先停用（`/disable`），否则返回 `400 OperationNotSupported`；
  - One Key MCP 服务不支持手动关闭（`/deactivate` 返回 `400 DeActivateFailed`）；
  - Skill 安全扫描中（`status=checking`）禁止创建新版本，需等待完成。
- **敏感信息**：MCP 详情响应中的 `mcp_config.headers` 可能包含 API Key 等凭据，[查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) 文档明确警告需妥善保护响应内容。
- **错误处理**：所有接口均返回统一响应结构（含 `success`、`error_code`、`error_msg`、`request_id`），但需同时检查 HTTP 状态码与 `data.isError` 字段（例如工具调用失败可能返回 `200` + `data.isError=true`）。

## 来源文档

- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md)
- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md)


