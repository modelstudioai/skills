# managed agents api skills api

Skills API 用于管理百炼 Managed Agents 的技能包。技能以 zip 包封装工具组合与文档，上传后需通过安全扫描才能挂载到智能体，且挂载时必须锁定具体版本号。本文汇总技能与版本的全部端点、关键字段和使用约束。

## 核心概念

- **Skill**：技能实体，ID 格式 `skill_xxx`，`type` 固定为 `skill`。
- **Skill Version**：技能的某个版本，ID 格式 `skillver_xxx`，`type` 固定为 `skill_version`，版本号由服务端生成（如 `1.0`、`1.1`）。
- **来源 `source`**：`customer`（自建）/ `official`（阿里云百炼官方）。
- **zip 包要求**：根目录必须包含 `SKILL.md`，声明技能名称与描述；`name` 和 `description` 由服务端从该文件解析，请求体中不接受这两个字段。

详见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 前提条件

1. 已完成 Endpoint 与鉴权配置（`AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`）。
2. 创建技能或上传新版本前，先通过 File API 上传 `.zip` 包获得 `file_id`，且文件须通过审核。

## 扫描状态

新建技能或上传新版本后进入安全扫描，`status` 流转如下：

| 状态 | 含义 |
| --- | --- |
| `checking` | 扫描中，暂不可挂载 |
| `active` | 扫描通过，可挂载到智能体 |
| `rejected` | 命中安全风险，不可挂载 |
| `deleted` | 技能已删除 |

`rejected` 时，版本对象的 `additional_properties.error_info` 按 zip 包内文件路径列出问题，例如：

```json
"additional_properties": {
  "error_info": {
    "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
    "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
  }
}
```

> **注意**：技能级 `status` 有 `deleted`，而版本级 `status` 仅有 `checking` / `active` / `rejected`（见 [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md)），判断可挂载性时请以版本状态为准。

## 端点一览

### 技能操作

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /skills` | 请求体仅含 `file_id` |
| 查询 | `GET /skills/{skill_id}` | 返回元数据与 `latest_version` |
| 列出 | `GET /skills` | cursor 分页，按 `created_at` 倒序，支持 `source` 过滤 |
| 删除 | `DELETE /skills/{skill_id}` | 删除技能及全部版本 |

### 版本操作

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 上传新版本 | `POST /skills/{skill_id}/versions` | 请求体仅含 `file_id`，版本号服务端生成 |
| 列出版本 | `GET /skills/{skill_id}/versions` | 按版本号倒序分页 |
| 查询版本 | `GET /skills/{skill_id}/versions/{version}` | 返回该版本元数据与扫描状态 |
| 下载包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL |

## 关键参数

**路径参数**

- `skill_id`（必填）：格式 `skill_xxx`
- `version`（版本类接口必填）：具体版本号，不支持 `latest`

**查询参数（列表接口）**

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上次响应的 `next_page` |
| `source` | string | `customer` | 仅 `GET /skills` 支持，取值 `customer` / `official` |

**响应公共字段**

- Skill：`id`、`type`、`name`、`description`、`source`、`status`、`latest_version`、`created_at`、`updated_at`、`request_id`
- Skill Version：`id`、`skill_id`、`type`、`name`、`description`、`version`、`status`、`created_at`、`updated_at`，`rejected` 时附 `additional_properties`
- 列表：`data` 数组 + `next_page`（无更多数据时不返回或为 `null`）+ `request_id`
- 删除：`id`、`type`（固定 `skill_deleted`）、`request_id`
- 下载：`skill_id`、`version`、`file_url`、`request_id`

时间字段均为 ISO 8601。

> **注意**：不同文档的时间示例格式不一致，[创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 使用 `2026-06-16T07:56:03Z`，而列表与版本接口使用 `+00:00` 偏移写法。解析时请兼容两种 ISO 8601 表示。

## 使用方式

典型流程：上传 zip → 创建技能 → 轮询扫描状态 → 在 Agent 的 `skills` 字段挂载指定版本。

```bash
# 1. 创建技能（file_id 来自 File API）
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'

# 2. 查询状态，等待 active
curl "$AGENTSTUDIO_URL/skills/skill_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 上传新版本
curl -X POST "$AGENTSTUDIO_URL/skills/skill_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_yyy"}'

# 4. 下载指定版本的 zip 包
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Python SDK：

```python
skill = client.skills.create(file_id="file_xxx")
skill = client.skills.retrieve(skill.id)          # 检查 status / latest_version

for s in client.skills.list(source="customer", limit=20):
    print(s.id, s.name)

sv = client.skills.versions.create("skill_xxx", file_id="file_yyy")
sv = client.skills.versions.retrieve("skill_xxx", "1.0")
url = client.skills.versions.download("skill_xxx", "1.0")["file_url"]

client.skills.delete("skill_xxx")
```

Java SDK 对应 `client.skills().create(...)`、`retrieve(...)`、`list(SkillListParam...)`、`createVersion(...)`、`listVersions(...)`、`retrieveVersion(...)`、`downloadVersion(...)`、`delete(...)`，分页返回 `CursorPage<T>`。

## 限制与注意事项

- **仅 `active` 可挂载**：`checking` / `rejected` / `deleted` 状态均不可挂载到智能体。
- **必须锁定具体版本**：挂载时不支持 `latest`，需传入明确的 `version`；`latest_version` 仅作元数据参考。
- **版本隔离**：上传新版本不影响已挂载旧版本的智能体；删除技能后，已挂载旧版本的智能体仍可正常使用，会话历史不受影响，但不能再挂载到新智能体。参见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)。
- **下载链接时效**：`file_url` 为 OSS 预签名 URL，有效期 2 小时，直接 GET 即可获取 zip 内容，不要长期缓存该 URL。
- **分页上限**：`limit` 最大 100；游标式分页需依赖 `next_page`，不要自行拼接页码。
- **默认只列自建技能**：`GET /skills` 的 `source` 默认为 `customer`，需要官方技能时显式传 `source=official`。
- **安全审查失败排查**：读取版本详情中的 `additional_properties.error_info`，按文件路径与行号定位问题后重新打包上传新版本。

## 来源文档

- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)


