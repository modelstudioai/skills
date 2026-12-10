# skill api overview

Skill API 是百炼提供的 Skill 资源管理接口，用于创建、查询、删除自定义 Skill，以及上传、查询和下载 Skill 版本。它只负责 Skill 包的生命周期管理，不负责 Skill 的执行；Skill 需通过 Agent 的 `skills` 字段挂载后才会被智能体调用。所有接口使用百炼 API Key 鉴权，走工作空间维度的 Endpoint，返回统一的 JSON 响应结构。

## 功能范围

接口分为两组，详见 [Skill 管理](../../raw/application-api-reference/overview/overview-9d8edaa0d219d019.md) 与 [版本管理](../../raw/application-api-reference/overview/overview-1dac56b965dd0271.md)。

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | `POST /api/v1/skills` | 上传 ZIP 创建自定义 Skill，初始版本 `1.0` |
| 获取 Skill | `GET /api/v1/skills/{skill_id}` | 查询单个 Skill 元数据，不含版本列表 |
| 列出 Skill | `GET /api/v1/skills` | 分页查询，可按来源和关键词筛选 |
| 删除 Skill | `DELETE /api/v1/skills/{skill_id}` | 删除自定义 Skill 及其全部版本 |
| 创建版本 | `POST /api/v1/skills/{skill_id}/versions` | 上传新版本 ZIP，版本号服务端递增 |
| 列出版本 | `GET /api/v1/skills/{skill_id}/versions` | 分页查询，新版本在前 |
| 获取版本详情 | `GET /api/v1/skills/{skill_id}/versions/{version}` | 版本号精确匹配 |
| 下载版本 ZIP | `GET /api/v1/skills/{skill_id}/versions/{version}/content` | 返回预签名下载地址，非二进制流 |

写操作（创建、创建版本、删除）仅对 `source=customer` 的自定义 Skill 开放；官方 Skill 只读。

## 认证与 Endpoint

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills
```

- `workspace_id`：工作空间 ID，在百炼控制台右上角工作空间菜单中复制。
- 鉴权：每个请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- 主账号可调用全部接口；RAM 子账号需单独授权，API Key 权限范围由控制台配置决定。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

完整说明见 [Skill API 认证](../../raw/application-api-reference/overview/authentication-26822a11844efd00.md)。身份信息缺失或无效时返回 `401 WORKSPACE_ID_ILLEGAL`。

## 关键参数

### 上传参数（创建 Skill / 创建版本）

请求体为 `multipart/form-data`：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | `.zip` 包，≤ 50MB，根目录须含 `SKILL.md` |
| `display_name` | string | 否 | 空白时取 `SKILL.md` Front Matter 的 `name` |
| `display_description` | string | 否 | 空白时取 `SKILL.md` Front Matter 的 `description` |

`SKILL.md` 的 Front Matter 必须同时包含 `name` 和 `description`，且 `name` 不能与官方 Skill 或当前工作空间内其他自定义 Skill 重名。参数细节见 [创建 Skill](../../raw/application-api-reference/overview/overview/create-44cf2cde0a7d9a72.md)。

### 查询参数

| 参数 | 适用接口 | 默认 | 约束 |
| --- | --- | --- | --- |
| `type` | 列出 Skill | 不传（两类混合） | `OFFICIAL` / `CUSTOMER`，**区分大小写** |
| `keywords` | 列出 Skill | — | 去首尾空白后为空则忽略 |
| `pageNo` | 列表类接口 | 1 | 最小 1 |
| `pageSize` | 列表类接口 | 20 | 1–100 |

`pageNo × pageSize` 不得超过 10000，超出返回 `400 INVALID_PARAMETER`。分页响应含 `items`、`total`、`page_no`、`page_size`。

### 状态与来源枚举

- `status`：`checking`（安全扫描中，不可用）、`active`（可用）、`rejected`（扫描未通过）、`deleted`（已删除，正常查询不返回）。
- `source`：`customer`（主账号 + 工作空间下的自定义 Skill）、`official`（官方 Skill）。

### 主要数据结构

- **SkillDTO**：`id`、`display_name`、`display_description`、`source`、`status`、`latest_version`、`classification`、`meta_info`、`created_at`、`updated_at`。自定义 Skill 的 `classification` 与 `meta_info` 恒为 `null`。
- **SkillVersionDTO**：`id`（`skillver_` 前缀）、`type=skill_version`、`skill_id`、`version`、`status`、展示字段、时间戳，以及 `additional_properties.error_info`——扫描未通过时为 `map<文件路径, 问题描述>`。
- **VersionDownloadResponse**：`skill_id`、`version`、`file_url`（有效期 2 小时）。
- **SkillDeletedResponse**：`id`、`type=skill_deleted`。

时间字段均为 ISO 8601 UTC。

## 使用方式

典型流程：打包 ZIP → 创建 Skill → 轮询状态至 `active` → 挂载到 Agent → 迭代时创建新版本。

```bash
# 1. 创建 Skill（初始版本 1.0）
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill.zip" \
  -F "display_name=pdf3.0"

# 2. 查询扫描状态
curl ".../api/v1/skills/skill_abc123" -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 上传新版本（1.0 → 1.1，版本号不可指定）
curl -X POST ".../api/v1/skills/skill_abc123/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./pdf-skill-v2.zip"

# 4. 获取下载地址（2 小时有效）
curl ".../api/v1/skills/skill_abc123/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

挂载到智能体时必须指定具体版本号；后续上传新版本不会改变已挂载智能体的行为。只有 `active` 状态的 Skill 可挂载。

## 限制与注意事项

**包与内容限制**

- ZIP 上传体积 ≤ 50MB；解压后累计大小 ≤ 100MB。
- ZIP 文件名编码仅支持 UTF-8 或 GBK，否则报 `SKILL_EXTRA_ZIP_ERROR`。
- 根目录缺少 `SKILL.md` 或 Front Matter 缺字段会被拒绝。

**并发与状态机**

- Skill 处于 `checking` 时不能创建新版本（`SKILL_UPDATE_SECURITY_ERROR`）；`rejected` 可重新上传。
- 同一 Skill 的并发写操作会触发 `SKILL_UPDATE_LOCK_ERROR`，客户端应串行化并做退避重试。

**可见性规则**（不可见一律按“不存在”处理）

| 对象 | 自定义 Skill | 官方 Skill |
| --- | --- | --- |
| Skill | 本账号 + 工作空间下未删除记录（含 `checking`/`rejected`） | 未删除且 `active` |
| 版本 | 未删除的全部状态 | 仅 `active` |

**其他**

- 删除不可恢复，且会连带删除全部版本；已挂载旧版本的智能体不受影响。重复删除返回 `SKILL_NOT_EXIST`。
- 版本号格式 `major.minor`，由服务端在 `latest_version` 基础上递增，旧版本保留。
- 版本查询与下载均为精确匹配，不会回退到最新版本。
- `file_url` 每次请求实时生成，过期后需重新调用下载接口，不要缓存长期复用，参见 [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md)。

> **注意**：列表数据为异步更新。新建、删除或状态变更后，[列出 Skill](../../raw/application-api-reference/overview/overview/list-b23c792b7a3bf72b.md) 可能短暂返回旧结果；判断状态请以获取 Skill / 获取版本详情的实时结果为准，不要用列表接口做扫描完成的轮询判据。

## 错误处理

统一响应结构：`success`、`error_code`、`error_msg`、`data`、`request_id`（同时通过响应头 `X-Request-Id` 返回）。HTTP 状态码只有 400（参数问题）、401（身份问题）、500（业务或内部错误），具体原因看 `error_code`。

常用排查码：`SKILL_FILE_IS_NULL`、`SKILL_FILE_FORMATER_ERROR`、`SKILL_PACKAGE_TOO_LARGE`、`SKILL_NAME_*_DUPLICATE`、`SKILL_NOT_EXIST`、`SKILL_VERSION_NOT_EXIST`、`SKILL_UPDATE_SECURITY_ERROR`。完整清单见 [Skill API 错误码](../../raw/application-api-reference/overview/errors-9f5f81ed72f2a1c6.md)。

> **注意**：`SKILL_FILE_FORMATER_ERROR` 与 `SKILL_PACKAGE_TOO_LARGE` 在不同校验阶段返回不同 HTTP 状态码——扩展名/文件头不合法、ZIP 超 50MB 返回 400；缺少 `SKILL.md`、解压后超 100MB 返回 500。客户端不要仅按 HTTP 状态码分类，应以 `error_code` 为准。

> **注意**：`SKILL_VERSION_NOT_EXIST` 在“创建版本”接口中的语义特殊，表示保存成功但读取新版本记录失败，而非版本不存在；此时不要直接重试上传，先查询版本列表确认是否已写入。

> **注意**：[Skill API 概览](../../raw/application-api-reference/overview-1efecd5ed9835b67.md) 将 `data` 描述为 `object / array / null`，而错误码文档写为 `object / null`。实际列表接口的 `data` 是分页对象（数组在 `data.items` 中），解析时按对象处理即可。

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
- [创建版本](../../raw/application-api-reference/overview/overview/create-66b335d7c24c1f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/create)
- [列出版本](../../raw/application-api-reference/overview/overview/list-ee346a0747aae1d4.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/list)
- [获取版本详情](../../raw/application-api-reference/overview/overview/get-2856ed31dd1c9b3d.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/get)
- [下载版本 ZIP](../../raw/application-api-reference/overview/overview/download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-api/version/download)


