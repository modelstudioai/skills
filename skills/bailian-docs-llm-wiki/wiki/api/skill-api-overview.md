# skill api overview

Skill API 是阿里云百炼平台用于管理自定义 Skill 与官方 Skill 的核心接口集合，支持 Skill 的创建、查询、删除以及版本的全生命周期管理。通过该 API，开发者可以上传 ZIP 包形式的技能定义，实现技能的自动化部署、状态监控及多版本迭代控制。

## 核心功能与接口列表

Skill API 主要涵盖两大模块：**Skill 管理**和**版本管理**。所有接口均基于 RESTful 风格设计，统一使用 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills` 作为基础 Endpoint [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

### 1. Skill 管理
针对 Skill 实体的基本操作，包括：
*   **创建 Skill** (`POST /api/v1/skills`)：上传 ZIP 包创建新的自定义 Skill，初始版本为 `1.0`。
*   **获取 Skill** (`GET /api/v1/skills/{skill_id}`)：查询单个 Skill 的元数据（如状态、最新版本号）。
*   **列出 Skill** (`GET /api/v1/skills`)：分页查询当前工作空间下的自定义 Skill 及官方 Skill。
*   **删除 Skill** (`DELETE /api/v1/skills/{skill_id}`)：删除自定义 Skill 及其所有历史版本，此操作不可恢复。

### 2. 版本管理
针对 Skill 具体版本的迭代与控制，包括：
*   **创建版本** (`POST /api/v1/skills/{skill_id}/versions`)：为已有自定义 Skill 上传新版本 ZIP 包，版本号由服务端自动递增。
*   **列出版本** (`GET /api/v1/skills/{skill_id}/versions`)：分页查询指定 Skill 的所有版本记录。
*   **获取版本详情** (`GET /api/v1/skills/{skill_id}/versions/{version}`)：查询特定版本的详细状态及安全扫描结果。
*   **下载版本 ZIP** (`GET /api/v1/skills/{skill_id}/versions/{version}/content`)：获取版本包的临时预签名下载地址。

> **注意**：根据 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) 文档说明，只有状态为 `active` 的 Skill 才能挂载到智能体中；若处于 `checking`（安全扫描中）或 `rejected`（未通过扫描）状态，则无法被引用。

## 关键参数与数据结构

### 认证与请求头
调用 Skill API 必须携带有效的 API Key。请在 HTTP Header 中配置 `Authorization: Bearer $DASHSCOPE_API_KEY` [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

### 核心数据结构
API 返回的数据结构遵循统一的响应信封格式，业务数据位于 `data` 字段中。

#### SkillDTO (Skill 对象)
用于表示一个 Skill 实体，关键字段包括：
*   `id`: Skill 唯一标识符。
*   `source`: 来源类型，`customer`（自定义）或 `official`（官方）。
*   `status`: 当前状态，枚举值包括 `checking`、`active`、`rejected`、`deleted`。
*   `latest_version`: 最新可用版本号。

#### SkillVersionDTO (版本对象)
用于表示一个具体的版本记录，关键字段包括：
*   `version`: 版本号，格式为 `major.minor`（如 `1.0`, `1.1`）。
*   `status`: 该版本的安全扫描状态。
*   `additional_properties`: 扩展信息，若扫描失败，此处包含 `error_info` 映射，指出具体文件的问题。

### 分页参数
列表接口（列出 Skill、列出版本）支持标准分页参数：
*   `pageNo`: 页码，默认 1，最小 1。
*   `pageSize`: 每页条数，默认 20，范围 1-100。
*   **限制**：`pageNo × pageSize` 不能超过 10000。

## 使用方式与最佳实践

### 1. 创建与更新流程
*   **新建 Skill**：使用 `multipart/form-data` 上传 `.zip` 包。ZIP 根目录必须包含 `SKILL.md`，且 Front Matter 中需定义 `name` 和 `description`。
*   **更新版本**：对已存在的自定义 Skill，调用“创建版本”接口上传新 ZIP。系统会自动在 `latest_version` 基础上递增版本号（例如从 `1.0` 变为 `1.1`），旧版本保留但不影响已挂载的智能体。

### 2. 可见性与权限
*   **自定义 Skill**：仅主账号和工作空间成员可见，可查询所有状态（含 `checking` 和 `rejected`）。
*   **官方 Skill**：对所有用户可见，但仅能查询和下载状态为 `active` 的版本。非 `active` 状态的官方版本视为不存在。

### 3. 错误处理
所有接口返回统一的 JSON 结构，包含 `success`、`error_code`、`error_msg` 和 `request_id`。常见错误场景包括：
*   `401 WORKSPACE_ID_ILLEGAL`：API Key 无效或工作空间 ID 不匹配。
*   `400 SKILL_PACKAGE_TOO_LARGE`：上传的 ZIP 包超过 50MB 限制。
*   `500 SKILL_NAME_DUPLICATE`：`SKILL.md` 中的 `name` 与现有 Skill 重名。

建议开发者在捕获异常时，记录 `request_id` 以便联系技术支持进行排查 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 限制与注意事项

1.  **文件大小限制**：上传的 ZIP 包大小不得超过 **50MB**。解压后的累计文件大小不得超过 **100MB**。
2.  **并发冲突**：同一 Skill 在短时间内频繁创建版本可能导致 `SKILL_UPDATE_LOCK_ERROR`，建议客户端实施重试机制或串行化处理。
3.  **异步状态更新**：Skill 列表数据存在异步更新延迟。在执行创建或删除操作后，立即调用列表接口可能无法反映最新状态，应以“获取 Skill”接口的实时结果为准。
4.  **下载地址时效性**：“下载版本 ZIP”接口返回的 URL 为预签名地址，有效期仅为 **2 小时**。过期后需重新调用接口获取新链接。
5.  **名称唯一性**：自定义 Skill 的 `name`（取自 `SKILL.md`）不能与官方 Skill 或当前工作空间内其他自定义 Skill 重名。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)


