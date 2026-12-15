# skill api overview

Skill API 是阿里云百炼平台用于管理自定义 Skill 和官方 Skill 的核心接口集合，支持 Skill 的创建、查询、删除以及版本的全生命周期管理。通过该 API，开发者可以上传 ZIP 包形式的技能定义，并获取其安全扫描状态及元数据信息。本文档旨在为开发者提供关于 Endpoint 配置、认证方式、核心数据结构及常见限制的技术参考。

## 前提条件与认证

在调用 Skill API 之前，必须完成以下准备工作：
1.  **开通服务**：已开通阿里云百炼服务。
2.  **获取凭证**：在控制台创建 API Key，并获取工作空间 ID（Workspace ID）。
3.  **权限配置**：确保使用的 API Key 具有对应工作空间的访问权限。RAM 子账号需获得相应授权。

所有请求均需通过 HTTP Header 携带 `Authorization: Bearer <API_KEY>` 进行鉴权。若身份信息缺失或无效，接口将返回 `401` 错误码 `WORKSPACE_ID_ILLEGAL`。详细认证流程请参考 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

## Endpoint 结构

Skill API 采用基于工作空间的域名结构，基础 URL 格式如下：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

其中 `{workspace_id}` 需替换为实际的工作空间 ID。所有具体操作接口均在此基础路径下扩展。

## 核心功能与接口列表

Skill API 主要涵盖两类资源的管理：**Skill 主体**和 **Skill 版本**。

### 1. Skill 主体管理
用于创建新的自定义 Skill、查询现有 Skill 详情、列出可用 Skill 以及删除 Skill。
*   **创建 Skill** (`POST /api/v1/skills`)：上传 ZIP 包创建新 Skill，初始版本自动设为 `1.0`。
*   **获取/列出 Skill** (`GET ...`)：支持按 ID 查询单个 Skill 或分页查询列表。注意，列表接口支持按 `source`（customer/official）筛选。
*   **删除 Skill** (`DELETE ...`)：仅允许删除自定义 Skill，删除后不可恢复。

更多细节可查阅 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)。

### 2. 版本管理
用于为已有的自定义 Skill 上传新版本、查询版本历史及下载版本内容。
*   **创建版本** (`POST /api/v1/skills/{skill_id}/versions`)：版本号由服务端自动递增（如从 `1.0` 到 `1.1`），不支持手动指定。
*   **列出版本/获取详情** (`GET ...`)：查询特定 Skill 下的所有版本或指定版本的元数据。
*   **下载版本** (`GET .../content`)：获取 ZIP 包的临时预签名下载地址，有效期通常为 2 小时。

版本管理的完整逻辑参见 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

## 关键参数与数据结构

### 统一响应结构
无论成功与否，API 均返回统一的 JSON 结构：
*   `success`: boolean，请求是否成功。
*   `error_code`: string/null，失败时的错误码。
*   `data`: object/array/null，业务数据载荷。
*   `request_id`: string，用于排查问题的唯一请求 ID。

### 核心对象：SkillDTO
代表一个 Skill 的基本信息，关键字段包括：
*   `id`: Skill 唯一标识。
*   `status`: 当前状态，枚举值包括 `checking`（安全扫描中）、`active`（可用）、`rejected`（扫描未通过）、`deleted`。
*   `source`: `customer`（自定义）或 `official`（官方）。
*   `latest_version`: 最新版本号字符串。

### 核心对象：SkillVersionDTO
代表一个具体的版本记录，包含 `version`、`status` 以及 `additional_properties`。当版本状态为 `rejected` 时，`additional_properties.error_info` 会提供安全扫描失败的具体文件路径和问题描述。

### 分页参数
列表接口使用页码分页：
*   `pageNo`: 页码，默认 1。
*   `pageSize`: 每页条数，默认 20，最大 100。
*   **限制**：`pageNo × pageSize` 不能超过 10000。

## 限制与注意事项

> **注意**：
> 1. **文件大小限制**：上传的 ZIP 包原始大小不得超过 **50MB**。解压后的累计文件大小不得超过 **100MB**。超出限制将分别触发 `SKILL_PACKAGE_TOO_LARGE` (400) 或 (500) 错误。
> 2. **文件格式要求**：ZIP 包根目录必须包含 `SKILL.md` 文件，且其 Front Matter 中必须包含 `name` 和 `description` 字段。文件名编码仅支持 UTF-8 或 GBK。
> 3. **并发与状态锁**：当 Skill 处于 `checking` 状态时，无法创建新版本或删除操作，需等待安全扫描结束。同一 Skill 的保存操作存在并发冲突风险，可能返回 `SKILL_UPDATE_LOCK_ERROR`。
> 4. **可见性差异**：
>    *   **自定义 Skill**：用户可看到自己工作空间下所有未删除的记录，包括 `checking` 和 `rejected` 状态的版本。
>    *   **官方 Skill**：用户仅能看到状态为 `active` 的 Skill 及其版本。非 `active` 状态的官方 Skill 对普通用户不可见，查询时视为不存在。
> 5. **名称唯一性**：自定义 Skill 的 `name` 不能与官方 Skill 重名，也不能与当前工作空间内其他自定义 Skill 重名。

遇到错误时，建议首先检查 `request_id` 并结合 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) 中的说明进行排查。常见的 400 错误多源于参数格式或文件校验失败，而 500 错误通常涉及服务端处理逻辑或存储问题。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)


