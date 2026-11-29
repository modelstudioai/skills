# [overview](overview.md) 1efecd5ed9835b67

Skill API 是百炼平台用于管理 Skill（技能）的核心接口集合，支持自定义 Skill 与官方 Skill 的全生命周期操作，包括创建、查询、删除、版本管理及内容下载。该 API 采用 RESTful 设计，所有请求需携带认证凭据并指定工作空间上下文。详细行为规范和错误处理逻辑请参阅 [原文标题](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

## 支持的模型/功能

- **Skill 管理**：创建（ZIP 包上传）、获取单个 Skill、分页列出全部 Skill（含 `customer` 和 `official` 来源）、删除 Skill 及其所有版本。
- **版本管理**：为自定义 Skill 创建新版本、分页列出版本、获取指定版本详情、下载 ZIP 包（返回 2 小时有效期预签名 URL）。
- **状态与可见性控制**：支持 `checking` / `active` / `rejected` / `deleted` 四种状态；官方 Skill 仅 `active` 版本可被访问，而自定义 Skill 的 `checking` 和 `rejected` 版本仍可通过版本 ID 查询（见 [原文标题](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中“可见性”章节）。
- **数据结构标准化**：统一响应格式（含 `success`, `error_code`, `data`, `request_id`），并明确定义 `SkillDTO`、`SkillVersionDTO`、`Page` 等核心数据模型。

## 关键参数

- **Endpoint 模板**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills`，其中 `workspace_id` 必须从百炼控制台右上角工作空间菜单中复制获取（[原文标题](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)）。
- **分页参数**（适用于 `/skills` 和 `/skills/{skill_id}/versions`）：
  - `pageNo`: 整数，最小值 1，默认 1；
  - `pageSize`: 整数，取值范围 1–100，默认 20；
  - `pageNo × pageSize ≤ 10000`，否则返回 400 错误。
- **路径参数**：
  - `skill_id`: Skill 唯一标识（如 `sk_abc123`），由创建接口返回；
  - `version`: 版本号，格式为 `major.minor`（如 `1.0`）。

## 使用方式

1. **前置准备**：开通百炼服务，[创建 API Key](../model-api-reference/preparations/get-api-key.md)，并获取工作空间 ID（详见 [原文标题](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) “前提条件”）。
2. **认证**：在请求头中添加 `Authorization: Bearer <api_key>`，并确保已配置 [认证](overview/authentication-26822a11844efd00.md)。
3. **调用示例（创建 Skill）**：
   ```bash
   curl -X POST "https://my-workspace.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
     -H "Authorization: Bearer ak-xxx" \
     -F "file=@skill-v1.0.zip"
   ```
4. **错误处理**：所有接口统一返回结构化响应；业务错误码与含义详见 [Skill API 错误码](overview/errors-9f5f81ed72f2a1c6.md)。

## 限制和注意事项

- **权限隔离**：按 `skill_id` 访问的接口会校验可见性；对不可见 Skill 或版本，服务端返回 404（而非 403），以避免信息泄露。
- **版本状态差异**：官方 Skill 的 `rejected` 或 `checking` 版本**不可访问**；但自定义 Skill 的同状态版本仍可通过 `/versions/{version}` 获取详情（含 `error_info` 字段）。> **注意**：此行为与部分旧版文档中“所有非 active 版本均不可查”的描述矛盾，请以 [原文标题](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中“可见性”表格为准。
- **ZIP 包限制**：上传 ZIP 须包含合法 `SKILL.md`，且解压后总大小不超过 50 MB；安全扫描失败时，`additional_properties.error_info` 提供具体文件级问题。
- **删除语义**：`DELETE /skills/{skill_id}` 将**级联删除该 Skill 下所有版本记录**，不可恢复。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)


