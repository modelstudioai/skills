# [overview](overview.md) 1efecd5ed9835b67

Skill API 是百炼平台用于管理 Skill 资源的 RESTful 接口集合，覆盖自定义 Skill 与官方 Skill 的创建、查询、删除，以及版本的上传、查询和下载。所有接口共享统一的 Endpoint、响应结构、分页规则和可见性规则，调用前需完成认证配置。本文汇总 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 中的公共约定，便于在对接具体接口前快速建立整体认知。

## 功能范围

Skill API 面向两类对象：

- **自定义 Skill（`source=customer`）**：主账号和工作空间下由用户上传 ZIP 包创建的 Skill，支持完整的增删改查与版本管理。
- **官方 Skill（`source=official`）**：平台预置 Skill，仅支持查询与下载，且只有 `active` 状态可见。

按操作维度可分为两组：Skill 主记录管理（创建 / 获取 / 列出 / 删除）与版本管理（创建版本 / 列出版本 / 获取版本详情 / 下载版本 ZIP）。完整接口清单见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

## 前提条件与 Endpoint

调用前需满足：

1. 已开通阿里云百炼并创建 API Key。
2. 已获取工作空间 ID（在百炼控制台右上角工作空间菜单中复制）。
3. 已完成认证配置；错误码定义参见 Skill API 错误码文档。

统一 Endpoint：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

其中 `workspace_id` 为工作空间 ID，直接作为子域名的一部分参与路由。

## 接口列表

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 创建 Skill | POST | `/api/v1/skills` | 上传 ZIP 包创建自定义 Skill |
| 获取 Skill | GET | `/api/v1/skills/{skill_id}` | 查询单个 Skill |
| 列出 Skill | GET | `/api/v1/skills` | 分页查询自定义和官方 Skill |
| 删除 Skill | DELETE | `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本 |
| 创建版本 | POST | `/api/v1/skills/{skill_id}/versions` | 为自定义 Skill 上传新版本 |
| 列出版本 | GET | `/api/v1/skills/{skill_id}/versions` | 分页查询版本 |
| 获取版本详情 | GET | `/api/v1/skills/{skill_id}/versions/{version}` | 查询指定版本 |
| 下载版本 ZIP | GET | `/api/v1/skills/{skill_id}/versions/{version}/content` | 获取 ZIP 包的临时下载地址 |

> **注意**：删除接口仅作用于自定义 Skill，会连带删除其全部版本；官方 Skill 不可通过该接口删除。

## 关键参数

### 分页参数

Skill 列表与版本列表均采用页码分页：

| 参数 | 类型 | 默认值 | 约束 |
| --- | --- | --- | --- |
| `pageNo` | integer | 1 | 最小 1 |
| `pageSize` | integer | 20 | 取值 1–100 |

`pageNo × pageSize` 不得超过 **10000**。响应体返回 `total`、`page_no`、`page_size`，调用方据此计算总页数。深度翻页需求应通过过滤条件收窄结果集，而非无限增大页码。

### 枚举值

**status（Skill / 版本状态）**

| 值 | 含义 |
| --- | --- |
| `checking` | 安全扫描中，暂不可用 |
| `active` | 可用 |
| `rejected` | 未通过安全扫描，不可用 |
| `deleted` | 已删除，正常查询不返回 |

**source（来源）**

| 值 | 含义 |
| --- | --- |
| `customer` | 主账号和工作空间下的自定义 Skill |
| `official` | 官方 Skill |

## 使用方式

### 统一响应结构

成功与业务错误共用同一外层结构：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `success` | boolean | 请求是否成功 |
| `error_code` | string / null | 错误码，成功时为 `null` |
| `error_msg` | string / null | 错误信息，成功时为 `null` |
| `data` | object / array / null | 业务数据，失败时为 `null` |
| `request_id` | string | 请求 ID，同时通过响应头 `X-Request-Id` 返回 |

示例：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

排查问题时建议记录 `request_id`（或响应头 `X-Request-Id`），便于定位服务端日志。

### 核心数据结构

- **SkillDTO**：创建 / 获取 / 列出 Skill 返回。关键字段包括 `id`（即路径参数 `skill_id`）、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。其中 `display_name` / `display_description` 为空时回退取 SKILL.md 中的 `name` / `description`；`classification` 与 `meta_info` 仅官方 Skill 有值。
- **SkillVersionDTO**：版本相关接口返回。`id` 带 `skillver_` 前缀，`type` 固定为 `skill_version`，`version` 格式为 `major.minor`（如 `1.0`、`1.1`）。`additional_properties.error_info` 为 `map<string,string>`，在安全扫描未通过时给出「文件路径 → 问题描述」的明细。
- **SkillDeletedResponse**：删除接口返回，含 `id` 与固定值 `type=skill_deleted`。
- **VersionDownloadResponse**：下载接口返回 `skill_id`、`version` 与 `file_url`（ZIP 包预签名地址）。
- **Page**：列表接口的 `data` 结构，含 `items`、`total`、`page_no`、`page_size`。

各字段完整定义以 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 为准。

## 限制和注意事项

- **下载链接有效期**：`VersionDownloadResponse.file_url` 为预签名地址，**有效期 2 小时**，过期需重新调用下载接口获取，不应长期缓存或持久化该 URL。
- **分页上限**：`pageNo × pageSize ≤ 10000`，超出将无法正常翻页。
- **版本号格式**：必须为 `major.minor` 两段式，不支持语义化版本的第三段或预发布标签。
- **可见性规则**：按 `skill_id` 访问的接口先校验可见性，**不可见时按「不存在」处理**（而非返回权限错误），调用方需注意区分。具体规则：

  | 对象 | 自定义 Skill | 官方 Skill |
  | --- | --- | --- |
  | Skill | 主账号和工作空间下未删除的记录 | 未删除且状态为 `active` |
  | 版本 | 未删除的全部状态（含 `checking`、`rejected`） | 仅 `active` |

- **状态可用性**：`checking` 与 `rejected` 状态的 Skill / 版本不可用于实际调用；自定义 Skill 的版本即使处于这两种状态仍可被查询到，便于排查扫描问题（参考 `error_info`）。
- **时间字段**：`created_at` / `updated_at` 均为 ISO 8601 UTC 格式，展示时需自行转换时区。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)


