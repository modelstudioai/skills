# overview

百炼平台的 MCP（Model Calling Protocol）与 Skill 两大能力体系，为开发者提供标准化的模型服务集成与可复用技能管理能力。MCP 用于接入和编排外部工具服务（如天气、地图、数据库等），Skill 则用于封装和分发基于百炼模型的自动化工作流逻辑。二者均通过统一的 API Key 鉴权、工作空间 Endpoint 访问，并支持细粒度生命周期管理。

## 支持的模型/功能

- **MCP 服务**：支持四种接入类型：`STDIO`（本地进程）、`HTTP`（RESTful）、`SSE`（服务端事件）、`OPENAPI`（OpenAPI 3.0 规范）。官方 MCP（如高德地图）需开通后使用；自定义 MCP 可由用户自主创建、配置并部署。详情见 [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)。
- **Skill 技能**：支持 ZIP 包形式上传自定义技能，包含 `SKILL.md`（定义元信息）及执行代码（如 JavaScript）。Skill 分为官方（预置）与自定义两类，支持多版本管理、安全扫描与状态隔离（`checking`/`active`/`rejected`）。详情见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)。
- **工具发现与调用**：提供统一工具查询（`/tools`）、自然语言推荐（`/tools/recommend`）和参数化调用（`/tools/call`）能力，屏蔽底层 MCP 类型差异，面向语义而非协议。

## 关键参数

- **认证参数**：`DASHSCOPE_API_KEY`（环境变量或 `Authorization: Bearer` Header），配合工作空间 ID 构成 Endpoint（如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`）。[认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) 文档明确要求 API Key 不得硬编码。
- **分页参数**：`pageNo`（≥1）与 `pageSize`（1–100），二者乘积不得超过 10000，适用于 MCP 列表、Skill 列表及版本列表等接口。
- **MCP 配置字段**：
  - `STDIO`：`command`（如 `npx`）、`args`（启动参数数组）、`env`（环境变量映射）；
  - `HTTP`/`SSE`：`url`（公网地址）、`headers`（下游请求头）；
  - `OPENAPI`：`api_host`、`api_list`（含 `name`、`path`、`method`、`input_params` 等完整 OpenAPI 描述）。
- **Skill 版本规则**：版本号格式为 `major.minor`，由服务端自动递增（如 `1.0` → `1.1`），不可手动指定；旧版本永久保留，不影响已挂载智能体。

## 使用方式

1. **认证与初始化**：获取 API Key 并配置环境变量，确认工作空间 ID 后构造 Endpoint。
2. **MCP 流程**：
   - 查询：用 `GET /api/v1/mcp/servers/list` 获取可用 MCP 列表；
   - 创建/更新：`POST /api/v1/mcp/servers` 提交配置，`POST /api/v1/mcp/servers/{mcpCode}` 修改名称/描述/配置；
   - 生命周期：官方 MCP 用 `/activate`/`/deactivate`；自定义 MCP 用 `/enable`/`/disable`；
   - 工具调用：先 `GET /api/v1/mcp/servers/{mcpCode}/tools` 获取 schema，再 `POST /api/v1/mcp/servers/{mcpCode}/tools/call` 执行。
3. **Skill 流程**：
   - 创建：`POST /api/v1/skills` 上传 ZIP 包；
   - 版本管理：`POST /api/v1/skills/{skill_id}/versions` 上传新版本，`GET /api/v1/skills/{skill_id}/versions` 查看历史；
   - 挂载：在智能体配置中通过 `skills` 字段引用 `skill_id` 和具体 `version`。

> **注意**：文档 15（关闭官方 MCP）明确指出“One Key MCP 不支持关闭”，但文档 13（开通官方 MCP）未对 One Key 类型做状态限制说明，实际操作前请以控制台提示为准。

## 限制和注意事项

- **权限与安全**：
  - API Key 具有工作空间级权限，严禁泄露；[认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) 文档强调“不要写入代码仓库或公开渠道”。
  - `mcp_config.headers` 可能包含敏感凭据（如 API Key），查询详情时需防范响应泄露。
- **资源限制**：
  - Skill ZIP 包 ≤ 50MB，解压后内容 ≤ 100MB；
  - MCP 列表分页上限 `pageNo × pageSize ≤ 10000`；
  - `tools/recommend` 的 `topN` 参数仅作目标值，不保证返回数量严格匹配。
- **状态与并发**：
  - 自定义 MCP 修改配置前必须停用（`/disable`），否则返回 `400 OperationNotSupported`；
  - Skill 正在安全扫描（`status=checking`）时，禁止创建新版本，需等待扫描完成；
  - 多个操作并发时可能触发 `409 McpServerBusy` 或 `500 SKILL_UPDATE_LOCK_ERROR`。
- **错误处理**：
  - 工具调用成功但业务失败时，HTTP 状态码仍为 `200`，需检查响应体 `data.isError === true`；
  - MCP 与 Skill 的错误码体系独立（见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) 与 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)），须分别对照排查。

## 来源文档

- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md)


