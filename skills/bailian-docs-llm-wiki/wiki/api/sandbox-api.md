# sandbox api

Sandbox API 是阿里云百炼提供的沙箱环境生命周期管理接口，兼容 E2B 协议，支持沙箱实例与模版的创建、查询、控制及文件挂载。所有请求需通过阿里云百炼 API Key 鉴权，并经由工作空间专属 Endpoint 转发。管控面能力（如模版构建、实例调度）与数据面访问（如 envd 连接）分离，开发者需按阶段分步调用。

## 支持的模型/功能

- **沙箱实例管理**：支持创建、列举、获取详情、连接、暂停、恢复和释放实例，状态包括 `running`、`paused` 和 `terminated`；暂停后内存与文件系统保留，恢复即续跑。
- **沙箱模版管理**：支持创建、列举、获取、更新和删除模版；每次创建或更新均触发镜像构建，需轮询 `/templates/{templateCode}/builds/{buildID}/status` 等待 `status: "ready"` 后方可创建实例。
- **文件挂载能力**：仅支持通过 [文件上传](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md) 接口上传 `source=sandbox_template` 且 `status=available` 的文件，并在 `mntConfig` 中声明挂载路径（必须以 `/home/user/workspace/uploads/` 开头）。
- **网络与生命周期配置**：实例级支持 `allowOut`/`denyOut` 出口规则、`allow_internet_access` 开关；支持 `timeout`、`autoPause`、`on_timeout`（`pause` 或 `kill`）等生命周期策略。

> **注意**：文档中 `GET /sandboxes`（实例列举）与 `GET /v2/sandboxes` 均被标记为“兼容”，但 [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md) 明确说明推荐使用 `/v2/sandboxes`，而 `/sandboxes` 仅为兼容路由，不保证长期可用。

## 关键参数

| 参数 | 位置 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| `workspace_id` | Endpoint 路径 | string | 是 | 阿里云百炼控制台右上角获取的工作空间 ID，用于拼装 Base URL：<br>`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `Authorization` | Header | string | 是 | `Bearer <your-api-key>`，API Key 须在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建，详见 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) |
| `templateID` | 请求体（创建实例）/路径（模版操作） | string | 是（创建实例时） | 模版唯一标识，来自 `/v3/templates` 或 `/templates/{templateCode}` 响应；模版构建状态必须为 `ready` 才可使用 |
| `sandboxID` | 路径 | string | 是 | 实例唯一 ID，格式如 `sbx-xxx`，来自 `/sandboxes` 创建响应或 `/v2/sandboxes` 列举结果 |
| `originFileId` | `mntConfig` 数组元素 | string | 是（若挂载文件） | 文件上传后返回的 `id`，且该文件 `source=sandbox_template` 且 `status=available` |

## 使用方式

1. **前置准备**：完成 SLR 服务授权（见[快速开始](../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)），获取 `workspace_id` 与 API Key；
2. **上传文件（可选）**：调用 `POST /api/v1/agentstudio/files` 上传模版所需文件，指定 `source=sandbox_template`，轮询至 `status=available`；
3. **创建模版**：`POST /v3/templates` 提交模版定义（含 `cpuCount`/`memoryMB` 规格、`mntConfig`、`networkConfig` 等），记录返回的 `templateID` 与 `buildID`；
4. **等待构建就绪**：轮询 `GET /templates/{templateID}/builds/{buildID}/status`，直至 `status="ready"`；
5. **创建实例**：`POST /sandboxes` 传入 `templateID` 及可选 `timeout`、`lifecycle`、`envVars` 等参数；
6. **连接与操作**：调用 `/sandboxes/{sandboxID}/connect` 获取 `envdAccessToken` 和 `domain`，或直接调用 `/pause`/`/resume`/`/delete` 控制实例状态。

> **注意**：E2B SDK 可直接接入，但需注意其 `X-API-Key` 仅作协议占位，实际鉴权仍依赖 HTTP Header 中的 `Authorization: Bearer <your-api-key>` —— 此点与 [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md) 文档明确一致，无矛盾。

## 限制和注意事项

- **地域限制**：当前仅支持 `cn-beijing` 地域，Endpoint 中 `region` 固定为此值；
- **文件限制**：单文件 ≤ 50 MB，工作空间总容量 ≤ 100 GB，保存时效 30 天；支持 `.yaml`，不支持 `.csv`、`.yml`、`.sh`、`.whl`、`.tar.gz`、`.ts` 等（[文件上传](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)）；
- **模版规格约束**：`cpuCount` 与 `memoryMB` 必须同时提供，且需匹配平台预设的资源组合（如 1 vCPU + 2048 MB）；
- **实例生命周期**：`timeout` 最小 300 秒（5 分钟），最大 604800 秒（7 天）；`maxRunningTimeout` 优先级高于 `autoPauseTime`；
- **删除保护**：模版存在任何活跃实例（`running` 或 `paused`）时，`DELETE /templates/{templateCode}` 返回 409，必须先释放所有关联实例；
- **错误处理**：HTTP 状态码语义遵循标准（400 参数错、401 鉴权失败、404 资源不存在、409 状态冲突、500 内部错误），具体错误码详见 [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)。

## 来源文档

- [概览](../../raw/application-api-reference/sandbox-api/sandbox-api-overview.md)
- [认证](../../raw/application-api-reference/sandbox-api/sandbox-api-authentication.md)
- [Sandbox API 错误码](../../raw/application-api-reference/sandbox-api/sandbox-api-errors.md)
- [实例管理](../../raw/application-api-reference/sandbox-api/sandbox-api-instances.md)
- [创建实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-create.md)
- [列举实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-list.md)
- [获取实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-get.md)
- [连接实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-connect.md)
- [暂停实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-pause.md)
- [恢复实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-resume.md)
- [释放实例](../../raw/application-api-reference/sandbox-api/sandbox-api-instances/sandbox-api-delete.md)
- [模版管理](../../raw/application-api-reference/sandbox-api/sandbox-api-templates.md)
- [创建模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)
- [获取模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-get.md)
- [列举模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-list.md)
- [更新模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-update.md)
- [获取构建状态](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-build-status.md)
- [删除模版](../../raw/application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-delete.md)


