# managed agents api skills api

Skills API 用于管理百炼 Managed Agents 中的技能（Skill）资源。技能以 zip 包封装工具组合与文档，上传后经安全扫描方可挂载到智能体。本文档汇总技能的创建、查询、版本管理及下载等操作的接口规范与使用要点。

## 核心概念

- **Skill**：以 `.zip` 包形式上传的工具组合，根目录须包含 `SKILL.md` 声明名称与描述。
- **Skill Version**：每次上传生成一个版本，版本号由服务端自动生成。挂载到智能体时必须指定具体版本号，不能使用 `latest`。
- **来源（source）**：`customer`（用户自建）或 `official`（阿里云百炼官方提供）。
- **扫描状态（status）**：`checking` → `active` / `rejected`；删除后为 `deleted`。仅 `active` 状态的版本可挂载。

## 前提条件

所有接口均需完成 Endpoint 与鉴权配置（Bearer Token 方式，使用 `DASHSCOPE_API_KEY`）。创建技能或上传新版本前，需先通过 Files API 上传 zip 包获得 `file_id`。

## 接口总览

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 创建 Skill | POST | `/skills` | 从已上传 zip 创建技能 |
| 查询 Skill | GET | `/skills/{skill_id}` | 返回技能元数据 |
| 列出 Skill | GET | `/skills` | cursor 分页，按创建时间倒序 |
| 删除 Skill | DELETE | `/skills/{skill_id}` | 删除技能及全部版本 |
| 上传新版本 | POST | `/skills/{skill_id}/versions` | 为已有技能追加版本 |
| 列出版本 | GET | `/skills/{skill_id}/versions` | 按版本号倒序分页 |
| 查询版本 | GET | `/skills/{skill_id}/versions/{version}` | 返回指定版本元数据 |
| 下载 Skill 包 | GET | `/skills/{skill_id}/versions/{version}/content` | 返回预签名下载 URL |

详细接口定义参见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 关键参数与响应字段

### Skill 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 格式 `skill_xxx` |
| `type` | string | 固定 `skill` |
| `name` | string | 从 SKILL.md 解析 |
| `description` | string | 从 SKILL.md 解析 |
| `source` | string | `customer` / `official` |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号 |
| `created_at` | string | ISO 8601 |
| `updated_at` | string | ISO 8601 |

### Skill Version 对象

在 Skill 对象基础上增加 `skill_id`、`version` 字段，`type` 为 `skill_version`，`id` 格式为 `skillver_xxx`。当 `status=rejected` 时附带 `additional_properties.error_info`，按文件路径列出安全审查问题。

### 列表分页参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传 `next_page` 值 |
| `source` | string | `customer` | 仅列出 Skill 时可用，筛选来源 |

## 使用方式

### 创建技能

请求体仅含 `file_id`，`name` 和 `description` 由服务端从 zip 内 SKILL.md 自动解析。新建技能初始状态为 `checking`，扫描通过后变为 `active`。详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'
```

```python
skill = client.skills.create(file_id="file_xxx")
```

### 上传新版本

为已有技能追加版本，已挂载旧版本的智能体不受影响。详见 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/skills/skill_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_yyy"}'
```

### 下载技能包

返回 OSS 预签名 URL，有效期 **2 小时**，可直接 GET 获取 zip 内容。详见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

```python
content = client.skills.versions.download("skill_xxx", "1.0")
print(content["file_url"])
```

### 删除技能

删除后技能及全部版本不可再挂载到新智能体，但已挂载旧版本的智能体仍可正常使用，会话历史不受影响。

```python
client.skills.delete("skill_xxx")
```

## 限制与注意事项

1. **挂载必须锁定具体版本号**：不能使用 `latest`，必须传入如 `"1.0"`、`"1.1"` 的具体版本字符串。
2. **安全扫描**：新建技能或新版本均进入 `checking` 状态，命中安全风险则变为 `rejected`，可通过版本详情中的 `additional_properties.error_info` 查看具体问题文件与行号。
3. **zip 包要求**：根目录必须包含 `SKILL.md`；文件须先通过 Files API 上传并审核通过。
4. **分页上限**：`limit` 最大 100，超出无效。
5. **下载链接时效**：预签名 URL 有效期 2 小时，过期需重新请求。

> **注意**：删除技能后，已挂载该技能旧版本的智能体仍可正常运行（参见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)），但该技能无法再被新智能体引用。如需彻底停用，应先在智能体侧解除挂载。

## 来源文档

- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)


