# [overview](overview.md) 1efecd5ed9835b67

Skill API 是百炼平台用于全生命周期管理 Skill（技能）的核心接口，支持自定义 Skill 与官方 Skill 的创建、查询、删除及版本控制。该 API 采用 RESTful 设计，所有操作均基于工作空间隔离，需通过 API Key 认证。详细错误处理机制和统一响应结构已在 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中明确定义。

## 支持的模型/功能

- **Skill 管理**：创建、获取、列出、删除 Skill（仅限自定义 Skill）  
- **版本管理**：为自定义 Skill 创建、列出、获取指定版本，以及下载 ZIP 包  
- **可见性控制**：按 `source`（`customer` / `official`）和 `status`（`active` / `checking` / `rejected` / `deleted`）自动过滤返回结果  
- **元数据支持**：`SkillDTO` 和 `SkillVersionDTO` 包含展示名称、描述、分类、安全扫描状态等字段，详见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中的数据结构定义  

> **注意**：官方 Skill 不支持创建或删除，仅可查询；其 `classification` 和 `meta_info` 字段仅在官方 Skill 中非空，该行为与 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 的枚举与数据结构说明一致，无矛盾。

## 关键参数

- **Endpoint 路径变量**：`{workspace_id}` —— 必须从百炼控制台右上角工作空间菜单中复制，不可替换为区域或服务域名  
- **分页参数**（`GET /skills`, `GET /skills/{id}/versions`）：  
  - `pageNo`（整数，默认 1，最小 1）  
  - `pageSize`（整数，默认 20，范围 1–100），且 `pageNo × pageSize ≤ 10000`  
- **路径参数**：`skill_id`（如 `sk_abc123`）、`version`（如 `1.0`）  
- **认证头**：`Authorization: Bearer <api_key>`，API Key 需按 [创建 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 流程获取  

## 使用方式

1. **前置准备**：开通百炼服务，[创建 API Key](../../raw/model-api-reference/preparations/get-api-key.md)，并获取工作空间 ID  
2. **构造请求 URL**：例如 `https://my-workspace-id.cn-beijing.maas.aliyuncs.com/api/v1/skills`  
3. **调用接口**：参考 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中的接口列表，按方法、路径和参数要求发送请求  
4. **解析响应**：所有接口统一返回 `success`、`error_code`、`error_msg`、`data` 和 `request_id` 字段，失败时 `data` 为 `null`  

## 限制和注意事项

- 自定义 Skill 删除后，其所有版本一并清除，不可恢复  
- 官方 Skill 的版本仅返回 `active` 状态；而自定义 Skill 的版本列表包含 `checking` 和 `rejected` 状态（用于调试安全扫描问题）  
- 下载 ZIP 包的 `file_url` 为预签名链接，有效期仅 **2 小时**，需及时使用  
- `additional_properties.error_info` 仅在版本 `status === "rejected"` 时存在，用于定位安全扫描失败的具体文件与问题  
- 所有按 `skill_id` 访问的接口（如 `GET /skills/{id}`）均先校验可见性：若不可见，则返回 404（而非 403），行为与 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 的“可见性”章节完全一致

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)


