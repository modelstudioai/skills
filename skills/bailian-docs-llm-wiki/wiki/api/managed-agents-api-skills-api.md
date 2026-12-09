# managed agents api skills api

Skills API 用于管理百炼 Managed Agents 中的技能（Skill）资源。技能以 zip 包封装工具组合与文档，上传后经安全扫描方可挂载到智能体，挂载时锁定具体版本号。API 提供技能的创建、查询、列出、删除，以及版本上传、版本列表、版本查询和包下载共 8 个端点。

## 核心概念

- **Skill**：一个技能实体，包含元数据（`name`、`description`、`source`、`status`）和多个版本。
- **Skill Version**：技能的具体版本，每个版本对应一个 zip 包，拥有独立的扫描状态。
- **SKILL.md**：zip 包根目录必须包含的声明文件，服务端从中解析 `name` 和 `description`。
- **挂载**：在 Agent 的 `skills` 字段中指定 `skill_id` + 具体 `version`，不支持 `latest`。

详见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) 总览。

## 扫描状态流转

新建技能或上传新版本后进入安全扫描，`status` 流转如下：

| 状态 | 含义 |
|---|---|
| `checking` | 扫描中，暂不可挂载 |
| `active` | 扫描通过，可挂载到智能体 |
| `rejected` | 命中安全风险，不可挂载；`additional_properties.error_info` 按文件路径列出问题 |
| `deleted` | 技能已删除（仅 Skill 级别） |

> **注意**：Skill Version 的 `status` 只有 `checking` / `active` / `rejected` 三种，不含 `deleted`；`deleted` 仅出现在 Skill 对象上。

## API 端点一览

### 技能操作

| 操作 | 方法 & 端点 | 说明 |
|---|---|---|
| 创建 Skill | `POST /skills` | 请求体仅含 `file_id`，需先通过 File API 上传 zip 包 |
| 查询 Skill | `GET /skills/{skill_id}` | 返回元数据与最新版本号 |
| 列出 Skill | `GET /skills` | cursor 分页，支持 `source` 过滤 |
| 删除 Skill | `DELETE /skills/{skill_id}` | 删除技能及全部版本 |

### 版本操作

| 操作 | 方法 & 端点 | 说明 |
|---|---|---|
| 上传新版本 | `POST /skills/{skill_id}/versions` | 请求体仅含 `file_id`，版本号由服务端生成 |
| 列出版本 | `GET /skills/{skill_id}/versions` | 按版本号倒序，cursor 分页 |
| 查询版本 | `GET /skills/{skill_id}/versions/{version}` | 返回指定版本的元数据与扫描状态 |
| 下载包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL，有效期 2 小时 |

## 关键参数

### 创建 / 上传新版本请求体

```json
{ "file_id": "file_xxx" }
```

- `file_id`（必填）：通过 File API 上传的 `.zip` 文件 ID。zip 包根目录须包含 `SKILL.md`。
- `name` 和 `description` 不由客户端传入，服务端从 `SKILL.md` 自动解析。

### 列出 Skill 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上一次响应的 `next_page` |
| `source` | string | `customer` | `customer`（自建）或 `official`（官方） |

### 列出版本查询参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | cursor 分页游标 |

## Skill 响应字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 格式 `skill_xxx` |
| `type` | string | 固定 `skill`（删除时为 `skill_deleted`） |
| `name` | string | 从 SKILL.md 解析 |
| `description` | string | 从 SKILL.md 解析 |
| `source` | string | `customer` / `official` |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号 |
| `created_at` | string | ISO 8601 |
| `updated_at` | string | ISO 8601 |

## Skill Version 响应字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 格式 `skillver_xxx` |
| `skill_id` | string | 所属技能 ID |
| `type` | string | 固定 `skill_version` |
| `name` | string | 从 SKILL.md 解析 |
| `description` | string | 从 SKILL.md 解析 |
| `version` | string | 服务端生成的版本号 |
| `status` | string | `checking` / `active` / `rejected` |
| `created_at` | string | ISO 8601 |
| `updated_at` | string | ISO 8601 |
| `additional_properties` | object | 仅 `rejected` 时返回，含 `error_info` |

## 使用示例

### 创建技能并等待扫描通过

```bash
# 1. 先通过 File API 上传 zip 包获得 file_id（略）

# 2. 创建技能
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'

# 3. 轮询查询直到 status=active
curl "$AGENTSTUDIO_URL/skills/skill_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Python SDK：

```python
skill = client.skills.create(file_id="file_xxx")
# 轮询 skill.status 直到 active
skill = client.skills.retrieve(skill.id)
```

详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

### 上传新版本

```python
sv = client.skills.versions.create("skill_xxx", file_id="file_yyy")
print(sv.version, sv.status)  # e.g. "1.1", "checking"
```

详见 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md)。

### 下载技能包

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
# 响应中 file_url 为 OSS 预签名 URL，直接 GET 即可下载 zip
```

详见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

### 查看被拒绝版本的安全问题

当版本 `status=rejected` 时，响应中 `additional_properties.error_info` 按文件路径列出具体问题：

```json
{
  "additional_properties": {
    "error_info": {
      "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
      "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
    }
  }
}
```

## 限制与注意事项

1. **挂载必须指定具体版本号**：不支持 `latest`，后续上传新版本不影响已挂载的智能体。
2. **删除不影响已挂载实例**：删除技能后，已挂载旧版本的智能体仍可正常使用，会话历史不受影响。但不可再挂载到新智能体。
3. **zip 包要求**：根目录必须包含 `SKILL.md`，文件须为 `.zip` 格式且通过 File API 审核。
4. **下载 URL 有效期**：OSS 预签名 URL 有效期为 2 小时，过期需重新调用下载接口获取。
5. **分页机制**：列出技能和列出版本均使用 cursor 分页（`page` + `next_page`），按 `created_at` 或版本号倒序排列。
6. **鉴权**：所有接口使用 `Authorization: Bearer $DASHSCOPE_API_KEY`，Endpoint 配置参见 API 总览与认证文档。

## 来源文档

- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)


