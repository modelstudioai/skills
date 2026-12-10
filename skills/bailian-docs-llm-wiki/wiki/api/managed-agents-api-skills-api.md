# managed agents api skills api

Skills API 是百炼 Managed Agents API 中用于管理「技能」资源的一组接口。技能以 zip 包形式封装工具组合与说明文档，上传后需经过安全扫描，扫描通过（`active`）后才能按**具体版本号**挂载到智能体。接口覆盖技能本身的增删查列，以及技能版本的上传、查询、列举与下载，详见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 接口清单

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | `POST /skills` | 由已上传的 zip 包创建技能 |
| 查询 Skill | `GET /skills/{skill_id}` | 返回元数据与最新版本号 |
| 列出 Skill | `GET /skills` | cursor 分页，按 `created_at` 倒序 |
| 删除 Skill | `DELETE /skills/{skill_id}` | 删除技能及其全部版本 |
| 上传新版本 | `POST /skills/{skill_id}/versions` | 版本号由服务端生成 |
| 列出 Skill 版本 | `GET /skills/{skill_id}/versions` | 按版本号倒序 |
| 查询 Skill 版本 | `GET /skills/{skill_id}/versions/{version}` | 返回指定版本元数据与扫描状态 |
| 下载 Skill 包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL |

所有接口共用同一套 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

## 资源模型与状态

### Skill 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 技能 ID，格式 `skill_xxx` |
| `type` | string | 固定 `skill`（删除响应为 `skill_deleted`） |
| `name` / `description` | string | 服务端从 zip 包根目录的 `SKILL.md` 解析，**不可通过请求体指定** |
| `source` | string | `customer`（自建）/ `official`（百炼官方） |
| `status` | string | `checking` / `active` / `rejected` / `deleted` |
| `latest_version` | string | 最新版本号，仅作参考 |
| `created_at` / `updated_at` | string | ISO 8601 |
| `request_id` | string | 请求唯一标识 |

### Skill Version 对象

在 Skill 字段基础上增加 `skill_id`（所属技能）、`version`（服务端生成的版本号），`id` 格式为 `skillver_xxx`，`type` 固定 `skill_version`；`status` 取值为 `checking` / `active` / `rejected`。当 `status=rejected` 时额外返回 `additional_properties.error_info`，按 zip 包内文件路径列出安全审查问题，例如：

```json
"additional_properties": {
  "error_info": {
    "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
    "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
  }
}
```

### 状态流转

- 创建技能或上传新版本 → `checking`
- 扫描通过 → `active`（**唯一可挂载状态**）
- 命中安全风险 → `rejected`，通过版本接口读取 `error_info` 定位问题文件与行号
- 删除技能 → `deleted`

详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 与 [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md)。

## 关键参数

**创建 / 上传新版本**：请求体仅含 `file_id`（来自 File API 上传的 `.zip` 文件）。不接受 `name`、`description`、`version` 等字段。

**列表类接口**（`GET /skills`、`GET /skills/{skill_id}/versions`）：

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上一次响应的 `next_page` |
| `source` | string | `customer` | 仅 `GET /skills` 支持，可取 `customer` / `official` |

响应结构为 `{ "data": [...], "next_page": "...", "request_id": "..." }`；`next_page` 为 `null` 或不返回表示无更多数据。

**下载接口**：返回 `skill_id`、`version`、`file_url`、`request_id`。`file_url` 为 OSS 预签名地址，**有效期 2 小时**，直接 GET 即可获取 zip 内容，无需再带鉴权头，参见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

## 使用方式

典型流程：上传 zip → 创建技能 → 轮询扫描状态 → 挂载具体版本。

```bash
# 1. 通过 File API 上传 zip，得到 file_xxx
# 2. 创建技能
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'

# 3. 轮询状态，等待 checking -> active
curl "$AGENTSTUDIO_URL/skills/skill_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 4. 上传新版本（已挂载旧版本的智能体不受影响）
curl -X POST "$AGENTSTUDIO_URL/skills/skill_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_yyy"}'
```

Python SDK：

```python
skill = client.skills.create(file_id="file_xxx")
skill = client.skills.retrieve(skill.id)          # 检查 status 是否 active

for s in client.skills.list(source="customer", limit=20):
    print(s.id, s.name, s.latest_version)

sv = client.skills.versions.create("skill_xxx", file_id="file_yyy")
sv = client.skills.versions.retrieve("skill_xxx", sv.version)
url = client.skills.versions.download("skill_xxx", "1.0")["file_url"]
client.skills.delete("skill_xxx")
```

Java SDK：

```java
Skill skill = client.skills().create(SkillCreateParam.builder().fileId("file_xxx").build());
CursorPage<Skill> page = client.skills().list(
    SkillListParam.builder().source("customer").limit(20).build());
SkillVersion sv = client.skills().createVersion("skill_xxx",
    SkillCreateParam.builder().fileId("file_yyy").build());
JsonObject content = client.skills().downloadVersion("skill_xxx", "1.0");
client.skills().delete("skill_xxx");
```

## 限制与注意事项

- **zip 包结构**：根目录必须包含 `SKILL.md`，用于声明技能名称与描述；缺失将导致解析失败。
- **挂载必须锁定具体版本号**：不能使用 `latest` 或 `latest_version` 字段值作为挂载目标，需显式指定如 `1.0`、`1.1`。
- **仅 `active` 可挂载**：`checking`、`rejected`、`deleted` 状态均不可挂载。
- **版本升级不影响存量智能体**：上传新版本后，已挂载旧版本的智能体继续按原版本运行，需显式更新挂载才会切换。
- **删除语义**：删除会移除技能及全部版本，不可再挂载到新智能体；已挂载的智能体仍可正常使用，会话历史不受影响，参见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)。
- **列表默认只看自建技能**：`source` 默认 `customer`，需要官方技能时显式传 `source=official`。
- **下载链接时效**：`file_url` 2 小时后失效，不要持久化缓存，需要时重新调用下载接口。

> **注意**：[创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 的接口说明称 `file_id` 对应文件「须为 `.zip` 且通过审核」，但同文档又说明新建技能进入 `checking`、扫描通过后才变为 `active`。实际语义应理解为：文件本身需先通过 File API 的文件审核，技能包的安全扫描在创建后异步进行，调用方仍需轮询 `status`。

> **注意**：Skill 对象的 `status` 枚举包含 `deleted`，而 Skill Version 对象仅为 `checking` / `active` / `rejected`；编写状态判断逻辑时不要复用同一套枚举。另外，各文档示例中的时间戳格式不统一（`2026-06-16T07:56:03Z` 与 `2026-06-16T07:56:03+00:00`），解析时请使用兼容多种 ISO 8601 偏移写法的时间库。

## 来源文档

- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)


