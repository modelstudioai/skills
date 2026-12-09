# skill api overview

Skill API 用于管理阿里云百炼上的 Skill（技能包），覆盖自定义 Skill 的创建、查询、删除，以及版本的上传、查询和下载。所有接口通过工作空间 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。Skill 状态为 `active` 时才能挂载到智能体使用。

## 功能与接口列表

Skill API 分为两组：[Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)（Skill 主记录）和[版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)（Skill 下的多个版本）。完整说明见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | POST `/api/v1/skills` | 上传 ZIP 包创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | GET `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据，不含版本列表 |
| 列出 Skill | GET `/api/v1/skills` | 分页查询自定义和官方 Skill，支持筛选 |
| 删除 Skill | DELETE `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本，不可恢复 |
| 创建版本 | POST `/api/v1/skills/{skill_id}/versions` | 上传新版本，版本号服务端递增 |
| 列出版本 | GET `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET `/api/v1/skills/{skill_id}/versions/{version}` | 精确匹配版本号，不回退到最新版本 |
| 下载版本 ZIP | GET `/api/v1/skills/{skill_id}/versions/{version}/content` | 返回预签名下载地址，非二进制流 |

Skill 分两类来源（`source`）：`customer`（当前主账号和工作空间下的自定义 Skill）和 `official`（官方 Skill）。官方 Skill 只读，不能创建版本或删除。

## 认证与 Endpoint

详见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

1. 在百炼控制台创建并复制 API Key，建议存入环境变量 `DASHSCOPE_API_KEY`，不要写入代码仓库。
2. 在控制台右上角工作空间菜单中复制工作空间 ID。
3. Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求携带 `Authorization: Bearer <API_KEY>` Header。主账号可调用全部接口；RAM 子账号需先获得对应权限授权。身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

使用 `multipart/form-data`：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `file` | 是 | `.zip` 包，不超过 50MB；根目录须含 `SKILL.md`，其 Front Matter 须含 `name` 和 `description` |
| `display_name` | 否 | 展示名称，为空时取 SKILL.md 的 `name` |
| `display_description` | 否 | 展示描述，为空时取 SKILL.md 的 `description` |

具体规则见[创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) 和[创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)。版本号格式为 `major.minor`（如 `1.0` → `1.1`），由服务端递增，不能指定。

### 列表与分页参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `type` | 不传 | 仅 Skill 列表可用：`OFFICIAL` 或 `CUSTOMER`，区分大小写；不传时两类混合返回 |
| `keywords` | — | 仅 Skill 列表可用，关键词搜索，首尾空白会被去除 |
| `pageNo` | 1 | 页码，最小 1 |
| `pageSize` | 20 | 单页条数，1–100 |

`pageNo × pageSize` 不能超过 10000。分页响应含 `items`、`total`、`page_no`、`page_size`。

### 状态枚举（status）

| 值 | 说明 |
| --- | --- |
| `checking` | 安全扫描中，暂不可用，且不能创建新版本 |
| `active` | 可用，可挂载到智能体 |
| `rejected` | 未通过安全扫描，不可用；可重新上传新版本 |
| `deleted` | 已删除，正常查询不返回 |

扫描未通过时，`SkillVersionDTO.additional_properties.error_info` 给出按文件路径组织的问题明细，参见[列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md)的响应示例。

## 使用方式

### 创建 Skill

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0"
```

创建成功后 `latest_version` 为 `1.0`，提交安全扫描后 `status` 为 `checking`。此接口只新增，不更新已有 Skill；更新请走创建版本接口。

### 上传新版本

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill-v2.zip"
```

成功后 Skill 的 `latest_version` 指向新版本，旧版本保留。已挂载旧版本的智能体不受影响——挂载时必须指定具体版本号。

### 下载版本包

[下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) 接口返回 `file_url`（预签名地址），有效期 2 小时，每次请求实时生成，过期后重新调用获取，再用该 URL 下载 ZIP 文件。

### 统一响应结构

成功和业务错误均返回：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，排查问题时以此定位请求。

## 限制和注意事项

- **包大小**：ZIP 上传不超过 50MB，解压后累计不超过 100MB；文件名编码仅支持 UTF-8 或 GBK。
- **命名唯一性**：SKILL.md 的 `name` 不能与官方 Skill 或当前工作空间的其他自定义 Skill 重名（`SKILL_NAME_OFFICIAL_DUPLICATE` / `SKILL_NAME_CUSTOMER_DUPLICATE`）。
- **并发与扫描锁**：Skill 处于 `checking` 时不能创建新版本（`SKILL_UPDATE_SECURITY_ERROR`）；同一 Skill 的并发保存会冲突（`SKILL_UPDATE_LOCK_ERROR`），需串行操作。
- **可见性规则**：自定义 Skill 及其版本对所属主账号和工作空间可见（含 `checking`、`rejected`）；官方 Skill 及版本仅 `active` 状态可见。不可见对象一律按不存在处理，返回 `SKILL_NOT_EXIST` / `SKILL_VERSION_NOT_EXIST`。
- **删除不可恢复**：删除自定义 Skill 会连带删除全部版本；重复删除返回 `SKILL_NOT_EXIST`；官方 Skill 不可删除。已挂载旧版本的智能体不受删除影响。
- **列表最终一致**：列表数据异步更新，新建、删除或状态变化后可能短暂滞后，以获取 Skill 接口的结果为准。

> **注意**：[列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) 明确说明列表数据异步更新、可能短暂不反映最新状态，而 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 未提及此行为。做状态轮询（如等待扫描完成）时请使用获取 Skill / 获取版本详情接口，不要依赖列表结果。

> **注意**：同一个 `error_code` 可能对应不同 HTTP 状态码。例如 `SKILL_FILE_FORMATER_ERROR` 和 `SKILL_PACKAGE_TOO_LARGE` 在文件基础校验失败时返回 400，在包内容校验失败（缺 SKILL.md、解压超限）时返回 500。客户端应同时判断 HTTP 状态码和 `error_code`，不要仅凭状态码归类错误。完整清单见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 来源文档

- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)


