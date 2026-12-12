# managed agents api skills api

Skills API 是百炼 Managed Agents 中用于管理「技能（Skill）」资源的接口集合。技能以 zip 包封装工具组合与说明文档，上传后经过安全扫描，扫描通过（`active`）后才能以**具体版本号**挂载到智能体。本文汇总 Skill 与 Skill Version 两类资源的接口、字段、分页方式与状态流转，供开发者集成时参考。

## 资源模型

- **Skill**：技能主体，ID 格式 `skill_xxx`，`type` 固定为 `skill`。名称与描述不由请求体传入，而是服务端从 zip 包根目录的 `SKILL.md` 解析得到。
- **Skill Version**：技能的版本，ID 格式 `skillver_xxx`，`type` 固定为 `skill_version`，版本号由服务端生成（如 `1.0`、`1.1`）。每个版本独立扫描、独立持有状态。

整体说明见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | `POST /skills` | 请求体仅含 `file_id` |
| 查询 Skill | `GET /skills/{skill_id}` | 返回元数据与 `latest_version` |
| 列出 Skill | `GET /skills` | cursor 分页，按 `created_at` 倒序 |
| 删除 Skill | `DELETE /skills/{skill_id}` | 删除技能及全部版本 |
| 上传新版本 | `POST /skills/{skill_id}/versions` | 请求体仅含 `file_id` |
| 列出版本 | `GET /skills/{skill_id}/versions` | 按版本号倒序 |
| 查询版本 | `GET /skills/{skill_id}/versions/{version}` | 返回该版本元数据与扫描状态 |
| 下载包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL |

所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

## 关键参数与字段

### Skill 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | `skill_xxx` |
| `type` | string | 固定 `skill` |
| `name` / `description` | string | 从 zip 内 `SKILL.md` 解析 |
| `source` | string | `customer`（自建）/ `official`（百炼官方） |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号，仅供参考，不可用于挂载 |
| `created_at` / `updated_at` | string | ISO 8601 |
| `request_id` | string | 请求唯一标识 |

字段定义与状态语义详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

### Skill Version 对象

在 Skill 字段基础上增加 `skill_id`（所属技能）、`version`（服务端生成的版本号），`type` 为 `skill_version`，`status` 取值仅 `checking` / `active` / `rejected`。

当 `status=rejected` 时额外返回 `additional_properties.error_info`，按 zip 包内文件路径列出安全审查问题，例如：

```json
"additional_properties": {
  "error_info": {
    "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
    "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
  }
}
```

排查被拒原因时，优先读取该字段，参见 [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md)。

### 分页与过滤

- `limit`：int，默认 20，最大 100。
- `page`：string，首次不传，后续传上一次响应的 `next_page`；无更多数据时 `next_page` 不返回或为 `null`。
- `source`：仅列出 Skill 时支持，**默认 `customer`**；需要查看官方技能必须显式传 `source=official`。
- 列出 Skill 按 `created_at` 倒序；列出版本按版本号倒序。

## 使用方式

### 典型流程

1. 通过 File API 上传 zip 包，获得 `file_id`（zip 根目录必须包含 `SKILL.md`）。
2. `POST /skills` 创建技能，此时 `status=checking`。
3. 轮询 `GET /skills/{skill_id}` 或 `GET /skills/{skill_id}/versions/{version}`，直到 `status=active`。
4. 将技能挂载到智能体，**指定具体版本号**（如 `1.1`），不能填 `latest`。
5. 迭代时 `POST /skills/{skill_id}/versions` 上传新版本，重复步骤 3；已挂载旧版本的智能体不受影响。

### 请求示例

创建技能：

```bash
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'
```

上传新版本并列出（Python）：

```python
sv = client.skills.versions.create("skill_xxx", file_id="file_xxx")
print(sv.version)

for v in client.skills.versions.list("skill_xxx", limit=20):
    print(v.version, v.status)
```

Java 列出自建技能：

```java
CursorPage<Skill> page = client.skills().list(SkillListParam.builder()
    .source("customer").limit(20).build());
for (Skill s : page.getData()) System.out.println(s.getId() + " " + s.getName());
```

### 下载技能包

`GET /skills/{skill_id}/versions/{version}/content` 返回 `skill_id`、`version`、`file_url`、`request_id`。`file_url` 为 OSS 预签名 URL，**有效期 2 小时**，直接 GET 即可拿到 zip 内容，无需再带鉴权头。详见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

### 删除

`DELETE /skills/{skill_id}` 返回 `{"id": "skill_xxx", "type": "skill_deleted", "request_id": "xxx"}`。删除会移除技能及其全部版本，之后不可挂载到新智能体；已挂载旧版本的智能体仍可正常使用，会话历史不受影响，参见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)。

## 限制与注意事项

- **挂载必须锁定具体版本号**：`latest_version` 只是元数据，挂载时不接受 `latest`。
- **仅 `active` 可挂载**：`checking`、`rejected`、`deleted` 均不可挂载。
- **名称与描述不可通过 API 指定**：修改需重新打包 `SKILL.md` 并上传新版本。
- **版本号不可自定义**：由服务端生成。
- 分页上限 100；`page` 为游标字符串，不要自行拼接偏移量。
- 下载 URL 2 小时后失效，需重新调用 content 接口获取。

> **注意**：Skill 的 `status` 包含 `deleted`，而 Skill Version 的 `status` 只有 `checking` / `active` / `rejected`，两者枚举不一致，做统一状态判断时需分别处理。

> **注意**：[创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 中「对应文件须为 `.zip` 且通过审核」与「新建技能进入 `checking`，扫描通过后变为 `active`」表述存在歧义：文件侧审核与技能侧安全扫描是两道流程，实际以创建后返回的 `status` 为准，不要假设创建成功即等于扫描通过。

> **注意**：文档示例之间存在数据不一致——[列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) 的示例中 `1.0` 为 `rejected`，而 [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) 的示例中同一 `1.0` 为 `active`。示例仅用于展示字段结构，不代表真实状态。

> **注意**：时间字段格式在示例中不统一（`2026-06-16T07:56:03Z` 与 `2026-06-16T07:56:03+00:00`），解析时请使用兼容时区偏移的 ISO 8601 解析器。另外，上传新版本的字段表列出了 `request_id`，但响应示例中未出现，客户端应容忍该字段缺失。

## 来源文档

- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)


