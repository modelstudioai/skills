# skill api overview

Skill API 用于管理阿里云百炼平台上的 Skill（技能包），覆盖自定义 Skill 的创建、查询、删除，以及版本的上传、查询和下载。所有接口通过工作空间 Endpoint 访问，使用百炼 API Key 鉴权，返回统一的 JSON 响应结构。Skill 状态为 `active` 时可挂载到智能体使用。

## 认证与 Endpoint

调用前需完成两项准备：获取 API Key 和工作空间 ID。详细流程见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。

**Endpoint 格式：**

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

- `workspace_id`：在百炼控制台右上角工作空间菜单中复制。
- 每个请求通过 HTTP Header 携带 API Key：`Authorization: Bearer $DASHSCOPE_API_KEY`。

**权限说明：**

- 主账号可直接调用全部接口。
- RAM 子账号需获得对应权限授权。
- 身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。

## 接口列表

完整接口定义见 [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md)。

### Skill 管理

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 创建 Skill | POST | `/api/v1/skills` | 上传 ZIP 包创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | GET | `/api/v1/skills/{skill_id}` | 查询单个 Skill 元数据 |
| 列出 Skill | GET | `/api/v1/skills` | 分页查询，支持按来源和关键词筛选 |
| 删除 Skill | DELETE | `/api/v1/skills/{skill_id}` | 删除自定义 Skill 及全部版本，不可恢复 |

### 版本管理

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 创建版本 | POST | `/api/v1/skills/{skill_id}/versions` | 上传新版本 ZIP 包，版本号服务端递增 |
| 列出版本 | GET | `/api/v1/skills/{skill_id}/versions` | 分页查询版本，新版本在前 |
| 获取版本详情 | GET | `/api/v1/skills/{skill_id}/versions/{version}` | 查询指定版本元数据和扫描状态 |
| 下载版本 ZIP | GET | `/api/v1/skills/{skill_id}/versions/{version}/content` | 获取预签名下载地址，有效期 2 小时 |

> **注意**：创建 Skill 接口只新增 Skill，不更新已有 Skill。为已有 Skill 上传新版本须使用创建版本接口，详见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) 和 [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md)。

## 关键参数与数据结构

### 上传要求

创建 Skill 和创建版本均使用 `multipart/form-data` 上传 ZIP 包：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `file` | file | 是 | `.zip` 格式，不超过 50MB；解压后累计不超过 100MB |
| `display_name` | string | 否 | 展示名称；为空时取 SKILL.md 的 `name` |
| `display_description` | string | 否 | 展示描述；为空时取 SKILL.md 的 `description` |

ZIP 包根目录必须包含 `SKILL.md`，其 Front Matter 中必须包含 `name` 和 `description` 字段。文件名编码仅支持 UTF-8 或 GBK。

### 分页参数

Skill 列表和版本列表使用页码分页：

| 参数 | 默认值 | 取值范围 | 说明 |
|------|--------|----------|------|
| `pageNo` | 1 | ≥ 1 | 页码 |
| `pageSize` | 20 | 1–100 | 单页条数 |

`pageNo × pageSize` 不能超过 10000。

### 列出 Skill 的筛选参数

| 参数 | 说明 |
|------|------|
| `type` | `OFFICIAL` 或 `CUSTOMER`（区分大小写）；不传时同时返回两类 |
| `keywords` | 关键词搜索，首尾空白自动去除 |

### 核心数据结构

**SkillDTO**（创建/获取/列出 Skill 返回）：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | Skill 唯一标识，用作路径参数 `skill_id` |
| `display_name` | string | 展示名称 |
| `display_description` | string | 展示描述 |
| `source` | string | `customer`（自定义）或 `official`（官方） |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号，如 `1.0` |
| `classification` | string \| null | 分类；自定义 Skill 固定为 `null` |
| `meta_info` | object \| null | 元信息；自定义 Skill 固定为 `null` |
| `created_at` | string | ISO 8601 UTC |
| `updated_at` | string | ISO 8601 UTC |

**SkillVersionDTO**（版本相关接口返回）：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 版本记录标识，`skillver_` 前缀 |
| `skill_id` | string | 所属 Skill ID |
| `version` | string | 版本号，格式 `major.minor` |
| `status` | string | 版本状态 |
| `additional_properties` | object \| null | 扩展属性；扫描未通过时含 `error_info`（键为文件路径，值为问题描述） |

### 状态枚举

| status 值 | 含义 |
|-----------|------|
| `checking` | 安全扫描中，暂不可用，不能创建新版本 |
| `active` | 可用，可挂载到智能体 |
| `rejected` | 未通过安全扫描，不可用；可重新上传新版本 |
| `deleted` | 已删除，正常查询不返回 |

## 使用方式

### 典型流程

1. **创建 Skill**：上传 ZIP 包 → 获得 `skill_id`，初始版本 `1.0`，状态进入 `checking`。
2. **等待扫描**：轮询获取 Skill 或版本详情，确认状态变为 `active`。
3. **挂载到智能体**：通过 Agent API 的 `skills` 字段指定 `skill_id` 和具体版本号。
4. **迭代更新**：上传新版本 ZIP 包，版本号自动递增（如 `1.0` → `1.1`）。已挂载旧版本的智能体不受影响。
5. **下载检查**：通过下载接口获取预签名 URL，拉取 ZIP 包进行本地审查。

### 请求示例

```bash
# 创建 Skill
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./my-skill.zip" \
  -F "display_name=My Skill"

# 列出 Skill（仅自定义，按关键词搜索）
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?type=CUSTOMER&keywords=pdf&pageNo=1&pageSize=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 上传新版本
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./my-skill-v2.zip"

# 下载版本 ZIP
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 统一响应结构

所有接口成功和业务错误均返回以下结构，详见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)：

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {},
  "request_id": "15a89d4c-f142-4e00-a9f7-b088442417c9"
}
```

`request_id` 同时通过响应头 `X-Request-Id` 返回，可用于问题排查。

## 限制和注意事项

### 文件限制

- ZIP 包大小上限 **50MB**，解压后累计上限 **100MB**。
- 文件扩展名必须为 `.zip`，且文件头须为合法 ZIP 格式。
- ZIP 内文件名编码仅支持 UTF-8 或 GBK。
- 根目录必须包含 `SKILL.md`，Front Matter 必须有 `name` 和 `description`。

### 命名约束

- SKILL.md 中的 `name` 不能与官方 Skill 重名（`SKILL_NAME_OFFICIAL_DUPLICATE`）。
- `name` 不能与当前工作空间下其他自定义 Skill 重名（`SKILL_NAME_CUSTOMER_DUPLICATE`）。

### 版本规则

- 版本号格式 `major.minor`，由服务端递增，不能自行指定。
- Skill 处于 `checking` 状态时不能创建新版本，需等待扫描结束。
- `rejected` 状态可以重新上传新版本。
- 同一 Skill 的并发保存操作会触发 `SKILL_UPDATE_LOCK_ERROR`。

### 可见性规则

| 对象 | 自定义 Skill | 官方 Skill |
|------|-------------|-----------|
| Skill 记录 | 主账号+工作空间下未删除的记录（含 `checking`、`rejected`） | 未删除且 `active` |
| 版本记录 | 未删除的全部状态 | 仅 `active` |

不可见的对象按不存在处理，返回 `SKILL_NOT_EXIST` 或 `SKILL_VERSION_NOT_EXIST`。

### 删除行为

- 仅自定义 Skill 可删除，官方 Skill 不可删除（`SKILL_DELETE_OFFICIAL_NOT_ALLOWED`）。
- 删除后不可恢复，但已挂载旧版本的智能体不受影响。
- 重复删除返回 `SKILL_NOT_EXIST`。

### 列表一致性

> **注意**：Skill 列表数据异步更新，新建、删除或状态变化后列表可能短暂未反映最新状态。需要精确状态时以获取 Skill 接口的结果为准。

### 下载地址

- 下载接口返回预签名 URL，不直接返回二进制流。
- URL 有效期 **2 小时**，过期后需重新调用接口获取。

### 常见错误速查

| HTTP 状态码 | error_code | 场景 |
|------------|------------|------|
| 401 | `WORKSPACE_ID_ILLEGAL` | API Key 或工作空间 ID 无效 |
| 400 | `INVALID_PARAMETER` | 参数格式错误或分页越界 |
| 400 | `SKILL_PACKAGE_TOO_LARGE` | ZIP 包超过 50MB |
| 500 | `SKILL_FILE_FORMATER_ERROR` | 缺少 SKILL.md 或 Front Matter 不完整 |
| 500 | `SKILL_PACKAGE_TOO_LARGE` | 解压后超过 100MB |
| 500 | `SKILL_UPDATE_SECURITY_ERROR` | 扫描进行中，不能创建新版本 |
| 500 | `SKILL_NOT_EXIST` | Skill 不存在、已删除或无权访问 |

完整错误码列表和排查建议见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

## 来源文档

- [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/authentication)
- [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/errors)
- [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/overview)
- [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/create)
- [获取 Skill](../../raw/application-api-reference/overview/overview/get-9c06b4218676761a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/get)
- [Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/overview)
- [列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/list)
- [删除 Skill](../../raw/application-api-reference/overview/overview/delete-75ffff308650522a.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/skill/delete)
- [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/overview)
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)


