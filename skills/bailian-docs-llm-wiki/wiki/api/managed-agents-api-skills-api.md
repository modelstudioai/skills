# managed agents api skills api

Managed Agents API 的 Skills 模块允许开发者通过 zip 包封装工具组合与文档，实现技能的创建、版本管理及挂载。技能上传后需经过安全扫描，仅状态为 `active` 的版本可被智能体使用，且挂载时必须锁定具体版本号而非 `latest`。本文档涵盖 Skill 及其版本的全生命周期管理接口，包括创建、查询、列表、删除及下载等操作。

## 核心概念与前提

技能（Skill）以 `.zip` 包形式存在，根目录必须包含 `SKILL.md` 文件，服务端将从中解析出技能的名称（name）和描述（description）。在调用任何 Skills API 之前，需完成 Endpoint 配置与鉴权，并先通过 [File API](../../raw/application-api-reference/managed-agents-api/files-api.md) 上传 zip 包获取 `file_id`。

> **注意**：所有接口均基于 RESTful 风格，请求头需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 技能生命周期管理

### 1. 创建技能
通过 POST `/skills` 接口从已上传的文件创建技能。请求体仅需包含 `file_id`。新建技能初始状态为 `checking`，扫描通过后变为 `active`，若命中安全风险则变为 `rejected`。详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

**关键响应字段：**
*   `id`: 技能 ID (`skill_xxx`)
*   `status`: 当前状态 (`checking` / `active` / `rejected` / `deleted`)
*   `latest_version`: 最新版本号

### 2. 查询与列出技能
*   **查询单个技能**：GET `/skills/{skill_id}`，返回技能元数据及最新版本信息。详见 [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md)。
*   **列出技能**：GET `/skills`，支持 cursor 分页，按 `created_at` 倒序排列。可通过 `source` 参数筛选自建 (`customer`) 或官方 (`official`) 技能。详见 [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md)。

### 3. 删除技能
DELETE `/skills/{skill_id}` 将删除技能及其全部版本。删除后不可再挂载到新智能体，但已挂载旧版本的智能体仍可正常使用，历史会话不受影响。详见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)。

## 版本管理

技能支持多版本迭代，每次上传新 zip 包即生成新版本。

### 1. 上传新版本
POST `/skills/{skill_id}/versions`，请求体含 `file_id`。版本号由服务端自动生成，新版本同样需经过安全扫描。已挂载旧版本的智能体不受新版本上传的影响。详见 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md)。

### 2. 查询版本详情
*   **列出版本**：GET `/skills/{skill_id}/versions`，按版本号倒序返回。若版本状态为 `rejected`，响应中的 `additional_properties.error_info` 会列出具体的安全审查问题。详见 [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md)。
*   **查询特定版本**：GET `/skills/{skill_id}/versions/{version}`，返回指定版本的元数据与状态。详见 [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md)。

### 3. 下载技能包
GET `/skills/{skill_id}/versions/{version}/content`，返回一个有效期为 2 小时的 OSS 预签名 URL (`file_url`)，可直接 GET 该 URL 下载 zip 包内容。详见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

## 关键限制与注意事项

1.  **挂载约束**：只有状态为 `active` 的技能版本才能挂载到智能体。
2.  **版本锁定**：在将技能挂载到智能体时，**严禁**使用 `latest` 作为版本号，必须指定具体的数字版本号（如 `1.0`, `1.1`），以确保智能体行为的稳定性。
3.  **安全扫描**：所有新创建或更新的技能版本都会进入 `checking` 状态进行安全扫描。如果扫描失败（`rejected`），无法挂载，需根据错误信息修改 zip 包内容后重新上传。
4.  **数据来源**：技能来源分为 `customer`（用户自建）和 `official`（阿里云百炼官方），在列表查询时需注意区分。

## 来源文档

- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)
- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)


