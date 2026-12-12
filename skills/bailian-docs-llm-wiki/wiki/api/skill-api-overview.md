# skill api overview

Skill API 是百炼平台用于管理 Skill（技能包）的 REST 接口集合，覆盖自定义 Skill 的创建、查询、删除，以及版本的上传、查询与下载，同时支持读取官方 Skill。Skill 以 ZIP 包形式上传，包内必须包含带 Front Matter 的 `SKILL.md`，上传后经安全扫描进入 `active` 状态才可挂载到智能体。本文汇总接口清单、关键参数、调用方式与限制，细节以各接口原文为准。

## 功能范围

Skill API 只做资源管理，不涉及模型推理调用。能力分两组：

- **Skill 管理**：创建自定义 Skill、获取单个 Skill、分页列出 Skill、删除自定义 Skill。参见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)。
- **版本管理**：为自定义 Skill 上传新版本、列出版本、获取版本详情、获取版本 ZIP 的临时下载地址。参见 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

官方 Skill 只读：不能创建版本，也不能删除（返回 `SKILL_DELETE_OFFICIAL_NOT_ALLOWED`）。

## 前提条件与认证

1. 已开通百炼并创建 API Key。
2. 已获取工作空间 ID（控制台右上角工作空间菜单中复制）。

Endpoint 按工作空间隔离：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求通过 Header 携带 API Key：`Authorization: Bearer $DASHSCOPE_API_KEY`。主账号可调用全部接口，RAM 子账号需授权；身份信息缺失或无效返回 `401 WORKSPACE_ID_ILLEGAL`。详见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

## 接口列表

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | POST `/api/v1/skills` | multipart 上传 ZIP，初始版本 `1.0` |
| 获取 Skill | GET `/api/v1/skills/{skill_id}` | 返回 `SkillDTO`，不含版本列表 |
| 列出 Skill | GET `/api/v1/skills` | 分页，支持 `type`、`keywords` |
| 删除 Skill | DELETE `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及全部版本，不可恢复 |
| 创建版本 | POST `/api/v1/skills/{skill_id}/versions` | multipart 上传新 ZIP，版本号服务端递增 |
| 列出版本 | GET `/api/v1/skills/{skill_id}/versions` | 分页，新版本在前 |
| 获取版本详情 | GET `/api/v1/skills/{skill_id}/versions/{version}` | 版本精确匹配，不回退到最新版本 |
| 下载版本 ZIP | GET `/api/v1/skills/{skill_id}/versions/{version}/content` | 返回预签名 URL，不返回二进制流 |

完整清单与数据结构见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

`multipart/form-data`：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| file | file | 是 | `.zip` 包，≤ 50MB，解压后累计 ≤ 100MB |
| display_name | string | 否 | 为空时取 `SKILL.md` 的 `name` |
| display_description | string | 否 | 为空时取 `SKILL.md` 的 `description` |

包结构要求：根目录含 `SKILL.md`，Front Matter 含 `name` 与 `description`；`name` 不得与官方 Skill 或当前工作空间的其他自定义 Skill 重名。文件名编码仅支持 UTF-8 或 GBK。约束细节见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md)。

### 列表与分页

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| type | string | 不传 | `OFFICIAL` 或 `CUSTOMER`，**区分大小写**；不传则两类合并返回 |
| keywords | string | — | 关键词，去首尾空白后为空则忽略 |
| pageNo | integer | 1 | 最小 1 |
| pageSize | integer | 20 | 1–100 |

`pageNo × pageSize` 不得超过 10000。响应 `data` 为分页对象：`items`、`total`、`page_no`、`page_size`。筛选行为见 [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md)。

> **注意**：查询参数 `type` 使用大写枚举（`OFFICIAL`/`CUSTOMER`），而响应中的 `source` 字段为小写（`official`/`customer`），二者不可互换使用。

### 数据结构与枚举

- **SkillDTO**：`id`、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。自定义 Skill 的 `classification` 与 `meta_info` 恒为 `null`。
- **SkillVersionDTO**：`id`（`skillver_` 前缀）、`type=skill_version`、`skill_id`、`version`、`status`、展示字段、时间戳、`additional_properties`。扫描未通过时 `additional_properties.error_info` 为 `文件路径 → 问题描述` 的映射。
- **VersionDownloadResponse**：`skill_id`、`version`、`file_url`（有效期 2 小时）。
- **status**：`checking`（扫描中，不可用）、`active`（可用）、`rejected`（扫描未通过）、`deleted`（正常查询不返回）。
- **source**：`customer`（主账号+工作空间下的自定义 Skill）、`official`。

## 使用方式

典型流程：上传包 → 轮询状态 → 挂载指定版本 → 需要时下载或迭代新版本。

```bash
export DASHSCOPE_API_KEY="sk-xxxx"
BASE="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills"

# 1. 创建 Skill（初始版本 1.0，status 通常为 checking）
curl -X POST "$BASE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0"

# 2. 轮询状态直至 active / rejected
curl "$BASE/skill_abc123" -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 上传新版本（版本号由服务端递增，如 1.0 → 1.1）
curl -X POST "$BASE/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill-v2.zip"

# 4. 获取 ZIP 临时下载地址（2 小时有效）
curl "$BASE/skill_abc123/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

统一响应结构：`success`、`error_code`、`error_msg`、`data`、`request_id`（同时通过响应头 `X-Request-Id` 返回）。业务失败时 `success=false`、`data=null`，需同时判断 HTTP 状态码与 `error_code`。

挂载到智能体时通过 Agent 的 `skills` 字段指定**具体版本**；后续上传新版本或删除 Skill 不影响已挂载的智能体。

## 限制和注意事项

- **包体限制**：ZIP ≤ 50MB，解压后累计 ≤ 100MB，扩展名与文件头都必须是 ZIP。
- **版本号不可指定**：格式 `major.minor`，由服务端在 `latest_version` 基础上递增，旧版本保留。
- **扫描期间禁止发版**：Skill 处于 `checking` 时创建新版本返回 `SKILL_UPDATE_SECURITY_ERROR`；`rejected` 可重新上传。同一 Skill 并发写入返回 `SKILL_UPDATE_LOCK_ERROR`。
- **可见性规则**：自定义 Skill 及其版本对主账号+工作空间可见（含 `checking`、`rejected`）；官方 Skill 及其版本仅 `active` 可见。不可见对象一律按“不存在”处理（`SKILL_NOT_EXIST` / `SKILL_VERSION_NOT_EXIST`）。
- **下载链接**：每次请求实时生成，有效期 2 小时，过期需重新调用接口，不要持久化 `file_url`。
- **删除不可恢复**：重复删除返回 `SKILL_NOT_EXIST`；官方 Skill 不可删除。
- **列表最终一致**：列表数据异步更新，新建/删除/状态变更后可能短暂滞后，判断状态请以 [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) 或 [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) 为准。

> **注意**：`SKILL_FILE_FORMATER_ERROR` 与 `SKILL_PACKAGE_TOO_LARGE` 在不同阶段对应不同 HTTP 状态码：上传校验阶段为 `400`（扩展名/文件头不合法、包 > 50MB），解析阶段为 `500`（缺少 `SKILL.md` 或 Front Matter 字段、解压后 > 100MB）。不要仅按 HTTP 状态码分支处理，应结合 `error_code` 与 `error_msg` 判断。

> **注意**：响应字段 `data` 的类型在文档间描述不一致——[Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 标为 `object / array / null`，[Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) 标为 `object / null`。按各接口示例，列表接口的 `data` 为分页对象（数组在 `data.items` 中），客户端应按具体接口解析。

## 错误处理速查

| HTTP | error_code | 常见原因 |
| --- | --- | --- |
| 401 | WORKSPACE_ID_ILLEGAL | API Key / 工作空间 ID 缺失或无效 |
| 400 | INVALID_PARAMETER | `type` 枚举错误、分页越界、multipart 格式错误 |
| 400 | SKILL_ID_IS_NULL / SKILL_VERSION_IS_NULL | 路径参数为空白 |
| 400 | SKILL_FILE_IS_NULL | 未上传文件或文件为空 |
| 500 | SKILL_NOT_EXIST / SKILL_VERSION_NOT_EXIST | 不存在、已删除、无权访问或不可见 |
| 500 | SKILL_NAME_OFFICIAL_DUPLICATE / SKILL_NAME_CUSTOMER_DUPLICATE | `SKILL.md` 的 `name` 重名 |
| 500 | SKILL_EXTRA_ZIP_ERROR | 解压失败或文件名编码非 UTF-8/GBK |
| 500 | SYSTEM_ERROR | 服务内部错误、下载地址生成失败 |

排查顺序：用 `request_id` 定位请求 → 校验 API Key / 工作空间 ID / Endpoint → 检查包大小与 `SKILL.md` → 查询 Skill 状态确认无扫描中或并发操作。完整列表见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)


