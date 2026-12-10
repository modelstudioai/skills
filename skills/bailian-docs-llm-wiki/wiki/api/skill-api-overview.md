# skill api overview

Skill API 用于管理阿里云百炼平台上的 Skill（技能包），覆盖自定义 Skill 与官方 Skill 的创建、查询、删除，以及版本的上传、查询和下载。所有接口通过工作空间专属 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数、调用方式与限制，便于开发者快速接入。

## 功能范围

Skill API 分为两组能力：

- **Skill 管理**：创建自定义 Skill、查询详情/列表、删除自定义 Skill。详见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)。
- **版本管理**：为自定义 Skill 上传新版本、分页查询版本、获取版本详情、获取 ZIP 包临时下载地址。详见 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

Skill 分两类来源（`source`）：

| source | 说明 |
| --- | --- |
| `customer` | 主账号和工作空间下的自定义 Skill，可增删改版本 |
| `official` | 官方 Skill，只读，不可删除或新增版本 |

只有状态为 `active` 的 Skill 才能挂载到智能体；挂载时必须指定具体版本号，后续上传新版本不影响已挂载的智能体。

## 前提条件与认证

1. 已开通百炼并创建 API Key。
2. 已获取工作空间 ID（控制台右上角工作空间菜单中复制）。

Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求通过 HTTP Header 携带 API Key：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限说明：主账号可调用全部接口；RAM 子账号需获得对应授权；API Key 权限范围由控制台配置决定。身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。完整流程见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

> **注意**：API Key 具有访问百炼资源的权限，请通过环境变量注入，不要写入代码仓库或公开渠道。

## 接口列表

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 创建 Skill | POST | `/api/v1/skills` | 上传 ZIP 包创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | GET | `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据 |
| 列出 Skill | GET | `/api/v1/skills` | 分页查询自定义和官方 Skill |
| 删除 Skill | DELETE | `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本 |
| 创建版本 | POST | `/api/v1/skills/{skill_id}/versions` | 上传新版本，版本号服务端递增 |
| 列出版本 | GET | `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET | `/api/v1/skills/{skill_id}/versions/{version}` | 查询指定版本 |
| 下载版本 ZIP | GET | `/api/v1/skills/{skill_id}/versions/{version}/content` | 获取 ZIP 包临时下载地址 |

完整字段定义与枚举见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

## 关键参数

### 上传类接口（创建 Skill / 创建版本）

使用 `multipart/form-data`：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | `.zip` 包，≤ 50MB，解压后累计 ≤ 100MB |
| `display_name` | string | 否 | 展示名称；为空时取 SKILL.md 的 `name` |
| `display_description` | string | 否 | 展示描述；为空时取 SKILL.md 的 `description` |

ZIP 包根目录必须包含 `SKILL.md`，其 Front Matter 必须含 `name` 和 `description`。`name` 不能与官方 Skill 或当前工作空间的其他自定义 Skill 重名。文件名编码仅支持 UTF-8 或 GBK。

创建 Skill 示例：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0" \
  -F "display_description=PDF 处理技能"
```

### 列表类接口（列出 Skill / 列出版本）

页码分页：

| 参数 | 类型 | 默认 | 约束 |
| --- | --- | --- | --- |
| `pageNo` | integer | 1 | ≥ 1 |
| `pageSize` | integer | 20 | 1 ~ 100 |

`pageNo × pageSize` 不能超过 10000。列出 Skill 额外支持：

- `type`：`OFFICIAL` 或 `CUSTOMER`（区分大小写），不传则同时返回两类，`total` 为合计。
- `keywords`：关键词，首尾空白会被去除，去空后为空则忽略。

### 路径参数

- `skill_id`：Skill 唯一标识（如 `skill_abc123`）。
- `version`：版本号，格式 `major.minor`（如 `1.0`、`1.1`），精确匹配，不回退到最新版本。

## 响应结构与数据结构

成功和业务错误统一返回：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，可用于问题定位。

主要数据结构：

- **SkillDTO**：`id`、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。自定义 Skill 的 `classification` 和 `meta_info` 固定为 `null`。
- **SkillVersionDTO**：`id`（`skillver_` 前缀）、`type`（固定 `skill_version`）、`skill_id`、`version`、`status`、`additional_properties` 等。安全扫描未通过时 `additional_properties.error_info` 为 `map<文件路径, 问题描述>`。
- **VersionDownloadResponse**：`skill_id`、`version`、`file_url`（预签名地址，有效期 2 小时）。
- **Page**：`items`、`total`、`page_no`、`page_size`。

### 状态枚举（status）

| 值 | 说明 |
| --- | --- |
| `checking` | 安全扫描中，暂不可用 |
| `active` | 可用，可挂载到智能体 |
| `rejected` | 未通过安全扫描，不可用 |
| `deleted` | 已删除，正常查询不返回 |

## 可见性规则

按 `skill_id` 访问的接口先校验可见性，不可见时按不存在处理（返回 `SKILL_NOT_EXIST`）：

| 对象 | 自定义 Skill | 官方 Skill |
| --- | --- | --- |
| Skill | 主账号和工作空间下未删除的记录（含 `checking`、`rejected`） | 未删除且 `active` |
| 版本 | 未删除的全部状态 | 仅 `active` |

## 使用方式与典型流程

1. **创建**：POST 上传 ZIP → 返回 `status=checking`（或未产生扫描任务时直接 `active`），`latest_version=1.0`。
2. **轮询状态**：GET 获取 Skill 或版本详情，等待 `checking` 变为 `active` 或 `rejected`。
3. **迭代版本**：POST 创建版本，版本号在 `latest_version` 基础上自动递增（`1.0` → `1.1`），不能指定；旧版本保留。
4. **下载**：GET `.../content` 获取 `file_url`，再用该地址下载 ZIP（接口本身不返回二进制流）。
5. **删除**：DELETE 删除自定义 Skill 及全部版本，不可恢复；已挂载旧版本的智能体不受影响。

> **注意**：列表数据异步更新，新建、删除或状态变化后列表可能短暂滞后，以 [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) 的实时结果为准。

## 限制与注意事项

- **包大小**：ZIP ≤ 50MB（超出返回 400 `SKILL_PACKAGE_TOO_LARGE`）；解压后累计 ≤ 100MB（超出返回 500 同名错误码）。
- **包结构**：根目录必须有 `SKILL.md`，Front Matter 必须含 `name`、`description`，否则返回 500 `SKILL_FILE_FORMATER_ERROR`。
- **命名唯一**：`name` 与官方或其他自定义 Skill 重名分别返回 `SKILL_NAME_OFFICIAL_DUPLICATE` / `SKILL_NAME_CUSTOMER_DUPLICATE`。
- **并发与扫描锁**：Skill 处于 `checking` 时不能创建新版本（`SKILL_UPDATE_SECURITY_ERROR`）；`rejected` 可重新上传。同一 Skill 并发保存冲突返回 `SKILL_UPDATE_LOCK_ERROR`。
- **官方 Skill 只读**：删除官方 Skill 返回 `SKILL_DELETE_OFFICIAL_NOT_ALLOWED`；官方非 `active` 版本按不存在处理。
- **下载地址时效**：`file_url` 有效期 2 小时，每次请求实时生成，过期需重新调用下载接口。
- **分页上限**：`pageNo × pageSize ≤ 10000`，越界返回 400 `INVALID_PARAMETER`。
- **重复删除**：对已删除 Skill 再次删除返回 `SKILL_NOT_EXIST`。

> **注意**：错误码 `SKILL_FILE_FORMATER_ERROR` 和 `SKILL_PACKAGE_TOO_LARGE` 在不同校验阶段会返回不同的 HTTP 状态码（400 表示上传前的格式/大小校验，500 表示解压后的内容校验），排查时需结合 `error_msg` 区分，不要仅凭 HTTP 状态码判断。

## 错误处理

HTTP 状态码：`400` 参数错误、`401` 身份无效、`500` 业务失败或内部错误（具体原因看 `error_code`）。排查建议：

1. 用 `request_id` 定位请求。
2. 核对 API Key、工作空间 ID 与 Endpoint。
3. 上传前确认 ZIP ≤ 50MB 且含 `SKILL.md`。
4. 查询 Skill 状态，确认无进行中的扫描或并发操作。

完整错误码清单与排查细节见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)


