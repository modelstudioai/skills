# skill api overview

Skill API 用于管理阿里云百炼上的 Skill（技能包），覆盖自定义 Skill 的创建、查询、删除，官方 Skill 的查询，以及版本的上传、查询与下载。所有接口通过工作空间专属 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数、数据结构与调用约束，细节以各接口原文为准。

## 前提条件与认证

1. 已开通百炼并创建 API Key。
2. 已获取工作空间 ID（百炼控制台右上角工作空间菜单中复制）。

Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求通过 Header 携带 API Key，详见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限：主账号可调用全部接口；RAM 子账号需授权；API Key 权限范围由控制台配置决定。身份缺失或无效返回 `401 WORKSPACE_ID_ILLEGAL`。

## 接口清单

完整清单与语义见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

### Skill 管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | POST `/api/v1/skills` | 上传 ZIP 创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | GET `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据与最新版本号 |
| 列出 Skill | GET `/api/v1/skills` | 分页查询自定义 + 官方 Skill |
| 删除 Skill | DELETE `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本 |

### 版本管理

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建版本 | POST `/api/v1/skills/{skill_id}/versions` | 上传新版本 ZIP，版本号服务端递增 |
| 列出版本 | GET `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET `/api/v1/skills/{skill_id}/versions/{version}` | 版本号精确匹配，不回退到最新版本 |
| 下载版本 ZIP | GET `/api/v1/skills/{skill_id}/versions/{version}/content` | 返回预签名下载地址，不返回二进制流 |

分组说明另见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) 与 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

`multipart/form-data`：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| file | file | 是 | `.zip` 包，≤ 50MB；根目录须含 `SKILL.md`，Front Matter 须含 `name` 和 `description` |
| display_name | string | 否 | 展示名称；空白时取 `SKILL.md` 的 `name` |
| display_description | string | 否 | 展示描述；空白时取 `SKILL.md` 的 `description` |

创建版本时 `skill_id` 必须是当前主账号与工作空间下的自定义 Skill；`display_name` / `display_description` 会同时更新 Skill 主记录的展示信息。参见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) 与 [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)。

### 列表与分页参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| type | string | 不传 | `OFFICIAL` 或 `CUSTOMER`，**区分大小写**；不传时两类混合返回，`total` 为合计 |
| keywords | string | — | 关键词，去首尾空白后为空则忽略（仅 Skill 列表） |
| pageNo | integer | 1 | 最小 1 |
| pageSize | integer | 20 | 取值 1–100 |

约束：`pageNo × pageSize ≤ 10000`，超出返回 `400 INVALID_PARAMETER`。响应返回 `total`、`page_no`、`page_size`，据此计算总页数。

### 路径参数

- `skill_id`：Skill 唯一标识（`skill_` 前缀），空白返回 `400 SKILL_ID_IS_NULL`。
- `version`：`major.minor` 格式（如 `1.0`），空白返回 `400 SKILL_VERSION_IS_NULL`。

## 响应结构与数据结构

统一响应包络：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，用于问题定位。

主要数据结构：

- **SkillDTO**：`id`、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。自定义 Skill 的 `classification` 与 `meta_info` 固定为 `null`。
- **SkillVersionDTO**：`id`（`skillver_` 前缀）、`type=skill_version`、`skill_id`、`display_name`、`display_description`、`version`、`status`、时间字段、`additional_properties`。扫描未通过时 `additional_properties.error_info` 为 `map<文件路径, 问题描述>`。
- **SkillDeletedResponse**：`id`、`type=skill_deleted`。
- **VersionDownloadResponse**：`skill_id`、`version`、`file_url`（预签名地址，有效期 2 小时）。
- **Page**：`items`、`total`、`page_no`、`page_size`。

时间字段均为 ISO 8601 UTC。

### 枚举

| status | 含义 |
| --- | --- |
| checking | 安全扫描中，暂不可用 |
| active | 可用 |
| rejected | 未通过安全扫描，不可用 |
| deleted | 已删除，正常查询不返回 |

| source | 含义 |
| --- | --- |
| customer | 当前主账号 + 工作空间下的自定义 Skill |
| official | 官方 Skill |

## 典型使用流程

```bash
# 1. 创建 Skill（初始版本 1.0，进入安全扫描）
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0" \
  -F "display_description=PDF 处理技能"

# 2. 轮询状态，等待 checking -> active
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 上传新版本（版本号自动递增为 1.1）
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill-v2.zip"

# 4. 获取版本 ZIP 的临时下载地址
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

只有 `status=active` 的 Skill 才能挂载到智能体；挂载时必须指定具体版本号，后续上传新版本不影响已挂载的智能体。

## 可见性规则

按 `skill_id` 访问的接口先校验可见性，不可见时按“不存在”处理（返回 `SKILL_NOT_EXIST` / `SKILL_VERSION_NOT_EXIST`）。

| 对象 | 自定义 Skill | 官方 Skill |
| --- | --- | --- |
| Skill | 当前主账号 + 工作空间下未删除的记录（含 `checking`、`rejected`） | 未删除且 `active` |
| 版本 | 未删除的全部状态（含 `checking`、`rejected`） | 仅 `active` |

## 限制与注意事项

- **包体积**：上传 ZIP ≤ 50MB；解压后累计大小 ≤ 100MB。文件名编码仅支持 UTF-8 或 GBK，否则报 `SKILL_EXTRA_ZIP_ERROR`。
- **包结构**：根目录必须有 `SKILL.md`，Front Matter 必须含 `name` 与 `description`。
- **命名唯一性**：`SKILL.md` 的 `name` 不能与官方 Skill 或当前工作空间内其他自定义 Skill 重名。
- **版本号不可指定**：由服务端在 `latest_version` 基础上递增（`1.0` → `1.1`），旧版本保留。
- **扫描期间禁止发版**：Skill 处于 `checking` 时创建版本返回 `SKILL_UPDATE_SECURITY_ERROR`；`rejected` 可重新上传。同一 Skill 并发保存会触发 `SKILL_UPDATE_LOCK_ERROR`，需串行化上传。
- **删除不可恢复**：仅自定义 Skill 可删除，删除官方 Skill 返回 `SKILL_DELETE_OFFICIAL_NOT_ALLOWED`；重复删除返回 `SKILL_NOT_EXIST`。已挂载旧版本的智能体不受影响。
- **下载地址时效**：`file_url` 每次请求实时生成，有效期 2 小时，过期需重新调用下载接口，不要缓存长期复用。
- **列表最终一致**：列表数据异步更新，新建/删除/状态变更后可能短暂滞后，以单条查询结果为准（见 [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md)）。

> **注意**：`SKILL_FILE_FORMATER_ERROR` 与 `SKILL_PACKAGE_TOO_LARGE` 在不同校验阶段返回不同 HTTP 状态码——扩展名/文件头不合法、ZIP 超过 50MB 为 `400`；缺少 `SKILL.md`、Front Matter 字段缺失、解压后超过 100MB 为 `500`。客户端不要仅按 HTTP 状态码分支，应以 `error_code` 为准，参见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

> **注意**：[Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 将 `data` 描述为 `object / array / null`，而错误码文档描述为 `object / null`。实际列表接口的 `data` 为分页对象（`items` 为数组），并非顶层数组，按分页对象解析即可。

> **注意**：创建 Skill 的 `status` 并非恒为 `checking`——未产生安全扫描任务时直接为 `active`（见创建 Skill 原文）。轮询逻辑需同时处理这两种初始状态。

## 错误处理

HTTP 状态码：`400` 参数问题、`401` 身份问题、`500` 业务或服务内部错误（具体原因看 `error_code`）。

高频错误码：

| error_code | 典型原因 |
| --- | --- |
| WORKSPACE_ID_ILLEGAL | API Key / 工作空间 ID / Endpoint 不匹配或无效 |
| INVALID_PARAMETER | `type` 大小写错误、分页非整数或越界、multipart 格式错误 |
| SKILL_FILE_IS_NULL | 未上传 `file` 或文件为空 |
| SKILL_NOT_EXIST | Skill 不存在、已删除、无权访问或官方 Skill 未上架 |
| SKILL_VERSION_NOT_EXIST | 版本不存在、已删除、官方非 `active` 版本 |
| SKILL_UPDATE_SECURITY_ERROR | 扫描中，暂不能创建新版本 |
| SKILL_NAME_*_DUPLICATE | `name` 与官方或本空间自定义 Skill 重名 |
| SYSTEM_ERROR | 服务内部错误或下载地址生成失败 |

排查顺序：记录 `request_id` → 核对 API Key / 工作空间 ID / Endpoint → 校验 ZIP 大小与 `SKILL.md` → 查询 Skill 状态确认无进行中的扫描或并发操作。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)


