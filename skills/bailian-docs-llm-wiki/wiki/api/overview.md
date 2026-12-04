# overview

百炼应用 API 提供 MCP 服务管理和 Skill 技能管理两大能力模块，支持通过 RESTful API 对 MCP 服务进行全生命周期管理（创建、查询、开通、停用、删除）以及工具调用，同时支持上传和管理自定义 Skill 包并挂载到智能体。所有接口使用统一的百炼 API Key 鉴权机制，通过工作空间级 Endpoint 访问。

## 认证与接入

两套 API 共享相同的认证方式：使用百炼 API Key，通过 HTTP Header `Authorization: Bearer <API_KEY>` 携带凭证。Endpoint 格式为：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/...
```

- **MCP API** 基础路径：`/api/v1/mcp/servers`
- **Skill API** 基础路径：`/api/v1/skills`

`workspace_id` 在百炼控制台右上角工作空间菜单中获取。详见 [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) 和 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

> **注意**：MCP API 认证失败返回 `403 AccessDenied`，而 Skill API 认证失败返回 `401 WORKSPACE_ID_ILLEGAL`，两者错误码体系不同，集成时需分别处理。

## MCP 服务管理

### 服务类型

MCP 分为**官方 MCP**（平台预置）和**自定义 MCP**（用户创建）。自定义 MCP 支持四种协议类型：

| 类型 | 说明 | 关键配置 |
|------|------|----------|
| `STDIO` | 通过 npx/uvx 启动进程 | `command`、`args`、`env`；需授权函数计算 FC |
| `HTTP` | 公网 HTTP(S) 地址 | `url`（默认路径 `/mcp`）、`headers` |
| `SSE` | Server-Sent Events | `url`（默认路径 `/sse`）、`headers` |
| `OPENAPI` | OpenAPI 规范定义的工具集 | `api_host`、`api_list`（含 path/method/input_params） |

创建自定义 MCP 的完整参数说明见 [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md)。

### 核心接口一览

| 操作 | 方法 | 路径 | 适用对象 |
|------|------|------|----------|
| 查询列表 | GET | `/list` | 官方 + 自定义 |
| 创建 | POST | `/` | 自定义 |
| 查询详情 | GET | `/{mcpCode}` | 官方 + 自定义 |
| 更新 | POST | `/{mcpCode}` | 仅自定义 |
| 删除 | DELETE | `/{mcpCode}` | 仅自定义 |
| 开通 | POST | `/{mcpCode}/activate` | 仅官方 |
| 关闭 | POST | `/{mcpCode}/deactivate` | 仅官方（One Key 除外） |
| 停用 | POST | `/{mcpCode}/disable` | 仅自定义 |
| 启用 | POST | `/{mcpCode}/enable` | 仅自定义 |

### 生命周期状态

- `ACTIVATING` → `ACTIVATED` / `ACTIVATE_FAILED`（开通流程）
- `INACTIVE`（停用/未开通）→ `ACTIVATED`（启用后）
- `DELETED`（删除后不可恢复）

> **注意**：创建自定义 MCP 时即使部署失败也返回 HTTP `201`，需检查响应中的 `server_status` 是否为 `ACTIVATE_FAILED` 及 `activate_fail_reason` 字段。

### 工具调用

MCP 服务提供三个工具相关接口：

1. **查询工具列表** — `GET /{mcpCode}/tools`：返回工具名称、描述和 `inputSchema`
2. **调用工具** — `POST /{mcpCode}/tools/call`：传入 `tool_name` 和 `tool_params`
3. **推荐工具** — `GET /tools/recommend`：根据自然语言 `query` 推荐匹配工具

调用工具时务必同时检查 HTTP 状态码和 `data.isError`——工具自身执行出错可能返回 `200` + `success=true` + `isError=true`。详见 [调用工具](../../raw/application-api-reference/overview/overview/call.md)。

## Skill 技能管理

### 核心概念

- **Skill**：以 ZIP 包形式上传的技能单元，根目录须包含 `SKILL.md`（Front Matter 含 `name` 和 `description`）
- **版本**：格式为 `major.minor`，由服务端自动递增（如 `1.0` → `1.1`），不可指定
- **来源**：`official`（官方）或 `customer`（自定义）
- **状态**：`checking`（安全扫描中）、`active`（可用）、`rejected`（扫描未通过）

只有 `active` 状态的 Skill 才能挂载到智能体。

### 核心接口一览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 Skill | POST | `/api/v1/skills`（multipart/form-data） |
| 查询 Skill | GET | `/api/v1/skills/{skill_id}` |
| 列出 Skill | GET | `/api/v1/skills` |
| 删除 Skill | DELETE | `/api/v1/skills/{skill_id}` |
| 创建版本 | POST | `/api/v1/skills/{skill_id}/versions` |
| 列出版本 | GET | `/api/v1/skills/{skill_id}/versions` |
| 获取版本详情 | GET | `/api/v1/skills/{skill_id}/versions/{version}` |
| 下载版本 ZIP | GET | `/api/v1/skills/{skill_id}/versions/{version}/content` |

### 关键限制

| 约束项 | 限制值 |
|--------|--------|
| ZIP 包大小 | ≤ 50 MB |
| ZIP 解压后累计大小 | ≤ 100 MB |
| 分页 pageSize | 1–100，默认 20 |
| MCP 分页 pageNo × pageSize | ≤ 10000 |
| 下载链接有效期 | 2 小时 |
| Skill name 唯一性 | 不能与官方或同空间其他自定义 Skill 重名 |

### 版本管理注意事项

- `checking` 状态下不能创建新版本，需等待扫描结束
- `rejected` 状态可重新上传
- 删除 Skill 会删除全部版本，但已挂载旧版本的智能体不受影响
- 列表数据异步更新，新建/删除后短暂不一致属正常现象，以单条查询结果为准

## 统一响应结构与错误处理

两套 API 均使用统一的 JSON 响应信封：

```json
{
  "success": true/false,
  "error_code": "...",
  "error_msg": "...",
  "data": { ... },
  "request_id": "..."
}
```

排查问题时优先使用 `request_id` 定位请求。MCP API 常见错误码包括 `InvalidParameter`(400)、`AccessDenied`(403)、`McpServerNotFound`(404)、`McpServerBusy`(409) 等；Skill API 使用大写下划线风格如 `SKILL_NOT_EXIST`(500)、`INVALID_PARAMETER`(400)。完整错误码参见 [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) 和 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 安全注意事项

- API Key 具有工作空间级权限，禁止写入代码仓库或公开渠道
- 查询 MCP 详情时 `mcp_config.headers` 可能包含敏感凭据（如第三方 API Key），需保护响应内容
- RAM 子账号需单独授权才能调用对应接口
- One Key MCP 首次调用可能自动开通并产生费用，推荐工具结果不代表已开通

## 来源文档

- [认证](../../raw/application-api-reference/overview/authentication-58370587ddc046ee.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/authentication)
- [MCP API 错误码](../../raw/application-api-reference/overview/errors-972b4127b84f4429.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/errors)
- [服务管理](../../raw/application-api-reference/overview/overview-448e7f104037b903.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/overview)
- [查询 MCP 列表](../../raw/application-api-reference/overview/overview/list-c680a6eef36ba755.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/list)
- [创建自定义 MCP](../../raw/application-api-reference/overview/overview/create-a29c49f8a08e5095.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/create)
- [查询 MCP 详情](../../raw/application-api-reference/overview/overview/get-b57e1839b6840677.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/get)
- [删除自定义 MCP](../../raw/application-api-reference/overview/overview/delete-23f946e3aa963ba8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/delete)
- [工具](../../raw/application-api-reference/overview/overview-743a72f61b3a54f8.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/overview)
- [查询工具列表](../../raw/application-api-reference/overview/overview/list-64eddd50625ee03f.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/list)
- [调用工具](../../raw/application-api-reference/overview/overview/call.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/call)
- [推荐工具](../../raw/application-api-reference/overview/overview/recommend.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/tool/recommend)
- [生命周期](../../raw/application-api-reference/overview/overview-fc1e2b9f062d93f5.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/overview)
- [开通官方 MCP](../../raw/application-api-reference/overview/overview/activate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/activate)
- [停用自定义 MCP](../../raw/application-api-reference/overview/overview/disable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/disable)
- [启用自定义 MCP](../../raw/application-api-reference/overview/overview/enable.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/enable)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)
- [更新自定义 MCP](../../raw/application-api-reference/overview/overview/update.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/server/update)
- [关闭官方 MCP](../../raw/application-api-reference/overview/overview/deactivate.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-api/lifecycle/deactivate)


