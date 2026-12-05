# managed agents api skills api

Skills API 用于管理百炼 Managed Agents 的技能（Skill）资源。技能以 zip 包封装工具组合与文档，上传后经安全扫描方可挂载到智能体，挂载时锁定具体版本号。本文汇总技能的创建、查询、版本管理与下载等接口用法及关键约束，详见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 核心概念

- **技能（Skill）**：zip 包封装的工具组合与文档，根目录须包含 `SKILL.md`，声明技能名称与描述。`name` 与 `description` 由服务端从 `SKILL.md` 解析得到，请求体无需传入。
- **版本（Skill Version）**：每次上传生成一个版本，版本号由服务端生成。新版本独立扫描，已挂载旧版本的智能体不受影响。
- **来源（source）**：`customer`（自建）或 `official`（阿里云百炼官方）。
- **挂载**：在 Agent 的 `skills` 字段完成，必须指定具体 `version`，不支持 `latest`。

## 前提条件

已完成 Endpoint 与鉴权配置（参见 API 总览与认证）。创建技能或上传新版本前，需先通过 File API 上传 zip 包获得 `file_id`，且文件须为 `.zip` 并通过审核。

## 扫描状态

新建技能或上传新版本后进入安全扫描，`status` 流转如下：

| 状态 | 含义 |
| --- | --- |
| `checking` | 扫描中，暂不可挂载 |
| `active` | 扫描通过，可挂载到智能体 |
| `rejected` | 命中安全风险，不可挂载；`additional_properties.error_info` 按文件路径列出问题 |
| `deleted` | 技能已删除 |

> **注意**：技能级 `status` 含 `deleted`，而版本级 `status` 仅有 `checking` / `active` / `rejected`（无 `deleted`）。仅 `active` 可挂载。

## 接口一览

### 技能操作

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| 创建 Skill | `POST /skills` | 用已上传的 zip 包 `file_id` 创建技能 |
| 查询 Skill | `GET /skills/{skill_id}` | 获取元数据与最新版本号 |
| 列出 Skill | `GET /skills` | cursor 分页，按 `created_at` 倒序，支持 `source` 过滤 |
| 删除 Skill | `DELETE /skills/{skill_id}` | 删除技能及全部版本 |

### 版本操作

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| 上传新版本 | `POST /skills/{skill_id}/versions` | 用新 zip 包 `file_id` 上传，版本号服务端生成 |
| 列出版本 | `GET /skills/{skill_id}/versions` | 分页，按版本号倒序 |
| 查询版本 | `GET /skills/{skill_id}/versions/{version}` | 指定版本元数据与扫描状态 |
| 下载 Skill 包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL（2 小时有效） |

## 关键参数

### 创建 / 上传新版本

请求体仅含 `file_id`（对应已上传的 `.zip` 文件）。参见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 与 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'
```

```python
skill = client.skills.create(file_id="file_xxx")
sv = client.skills.versions.create("skill_xxx", file_id="file_xxx")
```

### 列表分页参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上次响应的 `next_page` |
| `source` | string | `customer` | 仅技能列表支持：`customer` / `official` |

响应含 `data`（对象数组）与 `next_page`（无更多数据时不返回或为 `null`）。

### 主要响应字段

**Skill 对象**：`id`（`skill_xxx`）、`type`（`skill`）、`name`、`description`、`source`、`status`、`latest_version`、`created_at`、`updated_at`、`request_id`。

**Skill Version 对象**：`id`（`skillver_xxx`）、`skill_id`、`type`（`skill_version`）、`name`、`description`、`version`、`status`、`created_at`、`updated_at`；`status=rejected` 时附带 `additional_properties.error_info`。

**下载响应**：`skill_id`、`version`、`file_url`（OSS 预签名 URL，有效期 2 小时）、`request_id`。直接 GET 该 URL 即可拿到 zip 包内容，参见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

**删除响应**：`id`、`type`（`skill_deleted`）、`request_id`。

## 使用方式

典型流程：

1. 通过 File API 上传 zip 包，获得 `file_id`。
2. `POST /skills` 创建技能，进入 `checking`。
3. 轮询 `GET /skills/{skill_id}` 或版本接口，等待 `status=active`。
4. 在 Agent 的 `skills` 字段挂载，指定具体 `version`。
5. 迭代时用 `POST /skills/{skill_id}/versions` 上传新版本；旧挂载不受影响。

`rejected` 时读取版本详情中的 `additional_properties.error_info` 定位问题文件，例如：

```json
"additional_properties": {
  "error_info": {
    "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
    "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
  }
}
```

## 限制与注意事项

- **版本锁定**：挂载必须指定具体 `version`，不支持 `latest`；上传新版本不影响已挂载的智能体。
- **删除影响**：删除技能会移除全部版本，不可再挂载到新智能体；但已挂载旧版本的智能体仍可正常使用，会话历史不受影响。
- **下载时效**：`file_url` 为 OSS 预签名 URL，有效期 2 小时，过期需重新请求下载接口。
- **分页上限**：`limit` 最大 100。
- **命名来源**：`name` / `description` 均由 `SKILL.md` 解析，无法在请求体覆盖。

> **注意**：各文档时间戳格式不完全一致——部分示例使用 `Z` 结尾（如 `2026-06-16T07:56:03Z`），部分使用 `+00:00` 偏移（如 `2026-06-16T08:12:47+00:00`），均为 ISO 8601，解析时需兼容两种写法。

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


