# managed agents api skills api

Skills API 用于管理百炼 Managed Agents 中的技能（Skill）资源。技能以 zip 包封装工具组合与文档，上传后经安全扫描方可挂载到智能体，挂载时必须锁定具体版本号。API 提供技能的创建、查询、列出、删除，以及版本上传、版本查询、版本列出和包下载共 8 个接口。

## 核心概念

- **Skill**：技能实体，ID 格式 `skill_xxx`，包含名称、描述、来源、状态和最新版本号。
- **Skill Version**：技能的某个版本，ID 格式 `skillver_xxx`，版本号由服务端生成。每次上传新 zip 包即产生新版本。
- **SKILL.md**：zip 包根目录必须包含的声明文件，服务端从中解析 `name` 和 `description`。
- **安全扫描**：新建技能或上传新版本后进入 `checking` 状态，通过后变为 `active`，命中风险变为 `rejected`。仅 `active` 状态的版本可挂载到智能体。

详见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) 总览。

## 接口一览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 Skill | POST | `/skills` |
| 查询 Skill | GET | `/skills/{skill_id}` |
| 列出 Skill | GET | `/skills` |
| 删除 Skill | DELETE | `/skills/{skill_id}` |
| 上传新版本 | POST | `/skills/{skill_id}/versions` |
| 查询版本 | GET | `/skills/{skill_id}/versions/{version}` |
| 列出版本 | GET | `/skills/{skill_id}/versions` |
| 下载 Skill 包 | GET | `/skills/{skill_id}/versions/{version}/content` |

所有接口需完成 Endpoint 与鉴权配置（Bearer Token），请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 关键参数

### 创建 / 上传新版本

请求体仅含 `file_id`（string），对应通过 File API 上传的 `.zip` 文件。`name`、`description` 由服务端从包内 `SKILL.md` 自动解析，无需手动传入。

```bash
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'
```

Python SDK：`client.skills.create(file_id="file_xxx")`
Java SDK：`client.skills().create(SkillCreateParam.builder().fileId("file_xxx").build())`

参考 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

### 列出 Skill

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标分页，首次不传，后续传 `next_page` |
| `source` | string | `customer` | 来源筛选：`customer`（自建）/ `official`（官方） |

按 `created_at` 倒序返回。

### 列出版本

同样支持 `limit` + `page` 游标分页，按版本号倒序返回。`status=rejected` 的版本会附带 `additional_properties.error_info`，按文件路径列出安全审查问题。

### 下载 Skill 包

返回 OSS 预签名 URL（`file_url`），有效期 **2 小时**，可直接 GET 该 URL 获取 zip 包内容。

参考 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

## 响应结构

### Skill 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | `skill_xxx` |
| `type` | string | 固定 `skill` |
| `name` | string | 从 SKILL.md 解析 |
| `description` | string | 从 SKILL.md 解析 |
| `source` | string | `customer` / `official` |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号 |
| `created_at` | string | ISO 8601 |
| `updated_at` | string | ISO 8601 |

### Skill Version 对象

在 Skill 对象基础上增加 `skill_id`、`version`（服务端生成的版本号），`type` 为 `skill_version`。当 `status=rejected` 时额外返回 `additional_properties.error_info`。

### 删除响应

`type` 为 `skill_deleted`，仅含 `id` 和 `request_id`。

## 使用流程

1. **上传 zip 包**：通过 File API 上传 `.zip` 文件，获得 `file_id`。zip 根目录须包含 `SKILL.md`。
2. **创建技能**：POST `/skills`，传入 `file_id`，等待安全扫描完成（`checking` → `active`）。
3. **挂载到智能体**：将 `active` 状态的技能以具体版本号挂载。
4. **迭代更新**：POST `/skills/{skill_id}/versions` 上传新版本，已挂载旧版本的智能体不受影响。
5. **查询与管理**：通过 GET 接口查询元数据、扫描状态；通过下载接口获取包内容。

参考 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md)。

## 限制和注意事项

> **注意**：挂载到智能体时**不能**锁定到 `latest`，必须指定具体版本号（如 `"1.1"`）。`latest_version` 字段仅供参考。

- 仅 `active` 状态的技能/版本可挂载；`checking`、`rejected`、`deleted` 均不可挂载。
- 删除技能后，已挂载旧版本的智能体仍可正常使用，会话历史不受影响，但不可再挂载到新智能体。
- 上传新版本不影响已挂载旧版本的智能体运行。
- 下载 URL 有效期 2 小时，过期需重新调用下载接口获取。
- 分页采用 cursor 模式（`next_page`），非 offset 模式；无更多数据时 `next_page` 为 `null` 或不返回。
- `rejected` 版本可通过 `additional_properties.error_info` 查看具体安全问题，按文件路径和行号定位。

## 来源文档

- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)


