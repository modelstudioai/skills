# skill api overview

Skill API 用于管理阿里云百炼上的 Skill，覆盖自定义 Skill 的创建、查询、删除，以及版本的上传、查询和下载，同时支持读取官方 Skill。所有接口通过工作空间专属 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数、调用方式与限制，细节以各接口文档为准（见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)）。

## 前提条件与认证

1. 已开通阿里云百炼并创建 API Key。
2. 已获取工作空间 ID：登录[百炼控制台](https://bailian.console.aliyun.com/)，在右上角工作空间菜单中复制。

Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求通过 `Authorization: Bearer <API_KEY>` 携带凭证：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限说明：主账号可调用全部接口；RAM 子账号需获得对应授权；API Key 的权限范围由控制台配置决定。身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。详见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

> **注意**：API Key 具有访问百炼资源的权限，不要写入代码仓库或公开渠道。

## 接口列表

### Skill 管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | POST `/api/v1/skills` | `multipart/form-data` 上传 ZIP 包，初始版本 `1.0` |
| 获取 Skill | GET `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据与最新版本号，不含版本列表和下载地址 |
| 列出 Skill | GET `/api/v1/skills` | 分页查询自定义与官方 Skill，支持来源与关键词筛选 |
| 删除 Skill | DELETE `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本，不可恢复 |

### 版本管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建版本 | POST `/api/v1/skills/{skill_id}/versions` | 上传新版本 ZIP 包，版本号服务端递增 |
| 列出版本 | GET `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET `/api/v1/skills/{skill_id}/versions/{version}` | 版本号精确匹配，不回退到最新版本 |
| 下载版本 ZIP | GET `/api/v1/skills/{skill_id}/versions/{version}/content` | 返回预签名下载地址，不返回二进制流 |

分组说明分别见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) 与 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

请求体为 `multipart/form-data`：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| file | file | 是 | `.zip` 包，不超过 50MB；根目录须含 `SKILL.md`，Front Matter 须含 `name` 和 `description` |
| display_name | string | 否 | 展示名称；不传或空白时取 `SKILL.md` 的 `name` |
| display_description | string | 否 | 展示描述；不传或空白时取 `SKILL.md` 的 `description` |

创建 Skill 只新增记录，不更新已有 Skill；更新请走创建版本接口，参见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md)。创建版本时传入的 `display_name` / `display_description` 会同步更新 Skill 主记录的展示信息。

### 列表查询参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| type | string | 无 | `OFFICIAL` 或 `CUSTOMER`，区分大小写；不传时两类合并返回，`total` 为合计 |
| keywords | string | 无 | 关键词，去首尾空白后为空则忽略（仅 Skill 列表支持） |
| pageNo | integer | 1 | 页码，最小 1 |
| pageSize | integer | 20 | 单页条数，1–100 |

分页约束：`pageNo × pageSize` 不得超过 10000，超出返回 `400 INVALID_PARAMETER`。响应 `data` 为分页对象，含 `items`、`total`、`page_no`、`page_size`。

### 路径参数

- `skill_id`：Skill 唯一标识（`SkillDTO.id`）。
- `version`：版本号，格式 `major.minor`（如 `1.0`、`1.1`），精确匹配。

## 响应结构与数据结构

成功与业务错误统一返回：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，排查问题时优先提供该值。

主要数据结构：

- **SkillDTO**：`id`、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。自定义 Skill 的 `classification` 与 `meta_info` 固定为 `null`。
- **SkillVersionDTO**：`id`（`skillver_` 前缀）、`type`（`skill_version`）、`skill_id`、`display_name`、`display_description`、`version`、`status`、时间字段、`additional_properties`。扫描未通过时 `additional_properties.error_info` 为 `map<文件路径, 问题描述>`。
- **SkillDeletedResponse**：`id` + `type`（`skill_deleted`）。
- **VersionDownloadResponse**：`skill_id`、`version`、`file_url`（有效期 2 小时，过期后重新调用接口获取）。

时间字段均为 ISO 8601 UTC。

## 状态与可见性

**status**

| 值 | 说明 |
| --- | --- |
| checking | 安全扫描中，暂不可用 |
| active | 可用 |
| rejected | 未通过安全扫描，不可用 |
| deleted | 已删除，正常查询不返回 |

**source**：`customer`（当前主账号与工作空间下的自定义 Skill）、`official`（官方 Skill）。

按 `skill_id` 访问的接口先校验可见性，不可见时按不存在处理（`SKILL_NOT_EXIST` / `SKILL_VERSION_NOT_EXIST`）：

| 对象 | 自定义 Skill | 官方 Skill |
| --- | --- | --- |
| Skill | 未删除的全部记录 | 未删除且 `active` |
| 版本 | 未删除的全部状态，含 `checking`、`rejected` | 仅 `active` |

只有 `active` 状态的 Skill 才能挂载到智能体，挂载时需指定具体版本号。

## 典型调用流程

```bash
# 1. 创建 Skill（初始版本 1.0，进入 checking）
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0"

# 2. 轮询状态，等待变为 active
curl ".../api/v1/skills/skill_abc123" -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 上传新版本（版本号自动递增为 1.1）
curl -X POST ".../api/v1/skills/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill-v2.zip"

# 4. 获取下载地址后再下载 ZIP
curl ".../api/v1/skills/skill_abc123/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

若版本被判定为 `rejected`，通过获取版本详情或列出版本读取 `additional_properties.error_info` 定位问题文件与行号，修正后重新上传，参见 [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) 与 [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md)。

## 限制与注意事项

- **包体积**：ZIP 上传不超过 50MB（`400 SKILL_PACKAGE_TOO_LARGE`），解压后累计不超过 100MB（`500 SKILL_PACKAGE_TOO_LARGE`）。文件名编码仅支持 UTF-8 或 GBK，否则报 `SKILL_EXTRA_ZIP_ERROR`。
- **命名唯一**：`SKILL.md` 的 `name` 不能与官方 Skill 或当前工作空间的其他自定义 Skill 重名。
- **版本号不可指定**：由服务端在 `latest_version` 基础上递增 minor（`1.0` → `1.1`），旧版本保留。
- **扫描期间禁止发版**：Skill 处于 `checking` 时创建版本返回 `SKILL_UPDATE_SECURITY_ERROR`；`rejected` 状态允许重新上传。同一 Skill 并发保存会触发 `SKILL_UPDATE_LOCK_ERROR`。
- **官方 Skill 只读**：不能创建版本或删除，删除官方 Skill 返回 `SKILL_DELETE_OFFICIAL_NOT_ALLOWED`。
- **删除不可恢复**：删除自定义 Skill 会连带删除全部版本；重复删除返回 `SKILL_NOT_EXIST`。已挂载旧版本的智能体不受影响。
- **列表异步更新**：新建、删除或状态变化后列表可能短暂滞后，以单条查询结果为准。

> **注意**：`SKILL_FILE_FORMATER_ERROR` 与 `SKILL_PACKAGE_TOO_LARGE` 在 400 和 500 下含义不同——400 表示扩展名/文件头非法或上传包超 50MB，500 表示缺少 `SKILL.md`（或 Front Matter 缺字段）、解压后超 100MB。判断原因时必须同时看 HTTP 状态码和 `error_code`，不能只看错误码字符串。

> **注意**：Skill 列表接口的筛选参数 `type` 使用大写枚举 `OFFICIAL` / `CUSTOMER`（区分大小写），而响应中的 `source` 字段为小写 `official` / `customer`。两者不可混用，传小写 `type` 会返回 `400 INVALID_PARAMETER`。

## 错误处理

HTTP 状态码语义：`400` 参数缺失/格式错误/越界，`401` 身份无效，`500` 业务处理失败或服务内部错误（具体原因由 `error_code` 给出）。常见错误码：

| error_code | 典型场景 |
| --- | --- |
| WORKSPACE_ID_ILLEGAL | API Key 或工作空间信息缺失、无效 |
| INVALID_PARAMETER | 参数格式错误、`type` 取值非法、分页越界 |
| SKILL_ID_IS_NULL / SKILL_VERSION_IS_NULL | 路径参数为空白 |
| SKILL_FILE_IS_NULL | 未上传 `file` 或文件为空 |
| SKILL_NOT_EXIST / SKILL_VERSION_NOT_EXIST | 不存在、已删除或无权访问 |
| SKILL_UPDATE_SECURITY_ERROR | 扫描中，暂不能创建新版本 |
| SKILL_NAME_OFFICIAL_DUPLICATE / SKILL_NAME_CUSTOMER_DUPLICATE | `name` 重名 |
| SYSTEM_ERROR | 服务内部错误 |

完整清单与排查步骤见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。排查顺序建议：用 `request_id` 定位请求 → 核对 API Key、工作空间 ID 与 Endpoint → 校验 ZIP 包大小与 `SKILL.md` → 查询 Skill 状态确认是否存在扫描中或并发操作。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)



