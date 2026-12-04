# skill api overview

Skill API 用于管理阿里云百炼平台上的 Skill（技能包），覆盖自定义 Skill 与官方 Skill 的创建、查询、删除，以及版本的上传、查询和下载。所有接口通过工作空间专属 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。本文汇总接口清单、关键参数、调用方式和使用限制，便于开发者快速接入。

## 功能范围

Skill API 分为两组能力：

- **Skill 管理**：创建自定义 Skill、查询单个 Skill、分页列出 Skill、删除自定义 Skill。详见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md)。
- **版本管理**：为自定义 Skill 上传新版本、分页列出版本、查询指定版本详情、获取版本 ZIP 包的临时下载地址。详见 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

Skill 分两类来源（`source`）：`customer`（主账号和工作空间下的自定义 Skill）和 `official`（官方 Skill）。官方 Skill 只读，不能创建版本或删除；只有状态为 `active` 的 Skill 才能挂载到智能体。

### 接口列表

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 创建 Skill | POST | `/api/v1/skills` | 上传 ZIP 包创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | GET | `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据 |
| 列出 Skill | GET | `/api/v1/skills` | 分页查询，支持按来源和关键词筛选 |
| 删除 Skill | DELETE | `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本 |
| 创建版本 | POST | `/api/v1/skills/{skill_id}/versions` | 上传新版本 ZIP 包 |
| 列出版本 | GET | `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET | `/api/v1/skills/{skill_id}/versions/{version}` | 查询指定版本 |
| 下载版本 ZIP | GET | `/api/v1/skills/{skill_id}/versions/{version}/content` | 获取 ZIP 包临时下载地址 |

完整定义见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

## 认证与 Endpoint

调用前需完成两件事：开通百炼并创建 API Key；在控制台右上角工作空间菜单中复制工作空间 ID。

Endpoint 格式：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

每个请求通过 HTTP Header 携带 API Key，建议先写入环境变量：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限方面：阿里云主账号可直接调用全部接口；RAM 子账号需要获得对应授权，API Key 的权限范围由控制台配置决定。身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。更多细节见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

> **注意**：API Key 具有访问百炼资源的权限，不要写入代码仓库或公开渠道。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

两个写接口均使用 `multipart/form-data`：

| 参数 | 位置 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | Form | 是 | `.zip` 包，不超过 50MB，解压后累计不超过 100MB |
| `display_name` | Form | 否 | 展示名称；不传或空白时取 SKILL.md 的 `name` |
| `display_description` | Form | 否 | 展示描述；不传或空白时取 SKILL.md 的 `description` |
| `skill_id` | Path | 创建版本时必填 | 目标自定义 Skill ID |

ZIP 包根目录必须包含 `SKILL.md`，其 Front Matter 必须包含 `name` 和 `description`。`name` 不能与官方 Skill 或当前工作空间的其他自定义 Skill 重名。文件名编码仅支持 UTF-8 或 GBK。具体要求见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) 和 [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)。

### 列表查询参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `type` | string | 无 | `OFFICIAL` 或 `CUSTOMER`，区分大小写；不传时同时返回两类 |
| `keywords` | string | 无 | 关键词，去除首尾空白后为空则忽略 |
| `pageNo` | integer | 1 | 页码，最小 1 |
| `pageSize` | integer | 20 | 单页条数，1–100 |

分页约束：`pageNo × pageSize` 不能超过 10000。响应返回 `total`、`page_no`、`page_size`，据此计算总页数。

### 版本号规则

版本号格式为 `major.minor`（如 `1.0`、`1.1`），由服务端在 `latest_version` 基础上自动递增，**不能指定**。查询和下载时版本号精确匹配，不会回退到最新版本。旧版本始终保留，上传新版本不影响已挂载旧版本的智能体。

## 响应结构与状态

成功和业务错误统一返回以下信封结构：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，排查问题时优先使用它定位请求。

### 状态枚举（status）

| 值 | 说明 |
| --- | --- |
| `checking` | 安全扫描中，暂不可用，不能创建新版本 |
| `active` | 可用，可挂载到智能体 |
| `rejected` | 未通过安全扫描，不可用，但可重新上传新版本 |
| `deleted` | 已删除，正常查询不返回 |

扫描未通过时，`SkillVersionDTO.additional_properties.error_info` 给出明细（键为文件路径，值为问题描述）。

### 可见性规则

按 `skill_id` 访问的接口先校验可见性，不可见时按不存在处理（返回 `SKILL_NOT_EXIST`）：

| 对象 | 自定义 Skill | 官方 Skill |
| --- | --- | --- |
| Skill | 主账号和工作空间下未删除的记录（含 `checking`、`rejected`） | 未删除且 `active` |
| 版本 | 未删除的全部状态 | 仅 `active` |

## 典型使用流程

1. **创建**：POST `/api/v1/skills` 上传 ZIP 包，得到 `skill_id`，初始版本 `1.0`，状态通常为 `checking`。
2. **轮询状态**：GET `/api/v1/skills/{skill_id}` 确认状态变为 `active` 后再挂载到智能体（Agent 的 `skills` 字段）。
3. **迭代**：POST `/api/v1/skills/{skill_id}/versions` 上传新包，版本号自动递增；`rejected` 状态可修复后重新上传。
4. **分发**：GET `.../versions/{version}/content` 获取预签名下载地址，有效期 2 小时，过期后重新调用获取。该接口返回 URL 而非 ZIP 二进制流，见 [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md)。
5. **下线**：DELETE `/api/v1/skills/{skill_id}` 删除自定义 Skill 及全部版本，不可恢复；已挂载旧版本的智能体不受影响。

## 限制与注意事项

- **包大小**：ZIP 上传不超过 50MB（HTTP 400），解压后累计不超过 100MB（HTTP 500），两处使用同一错误码 `SKILL_PACKAGE_TOO_LARGE`，需按 HTTP 状态码区分。
- **并发与扫描锁**：Skill 处于 `checking` 时创建新版本会返回 `SKILL_UPDATE_SECURITY_ERROR`；同一 Skill 的并发保存操作会返回 `SKILL_UPDATE_LOCK_ERROR`。
- **官方 Skill 只读**：删除官方 Skill 返回 `SKILL_DELETE_OFFICIAL_NOT_ALLOWED`；官方 Skill 的非 `active` 版本按不存在处理。
- **重复删除**：对已删除的 Skill 再次删除返回 `SKILL_NOT_EXIST`，客户端应做幂等处理。
- **列表最终一致**：列表数据异步更新，新建、删除或状态变化后可能短暂未反映最新状态。

> **注意**：[列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) 明确说明列表为异步更新，判断 Skill 最新状态应以 [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) 的实时结果为准，不要依赖列表接口做状态轮询。

> **注意**：错误码 `SKILL_FILE_FORMATER_ERROR` 在 HTTP 400（扩展名/文件头非 ZIP）和 HTTP 500（缺少 `SKILL.md` 或 Front Matter 字段）两种场景下复用，排查时需结合 HTTP 状态码和 `error_msg` 判断具体原因。完整错误码表见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 来源文档

- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)



