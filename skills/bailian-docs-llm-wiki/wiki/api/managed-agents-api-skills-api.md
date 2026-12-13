# managed agents api skills api

Skills API 是百炼 Managed Agents 下用于管理「技能包」的一组 REST 接口。技能以 zip 包形式封装工具组合与说明文档（根目录必须包含 `SKILL.md`），上传后经平台安全扫描，通过后才能挂载到智能体。接口分为两层资源：Skill（技能元数据）与 Skill Version（具体版本），挂载时必须锁定到具体版本号。

## 资源模型与前提

- **Skill**：ID 格式 `skill_xxx`，`type=skill`，`name` / `description` 由服务端从 zip 包内 `SKILL.md` 解析，不由请求方传入。
- **Skill Version**：ID 格式 `skillver_xxx`，`type=skill_version`，`version` 由服务端生成（如 `1.0`、`1.1`）。
- 调用前需完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`）。
- 创建技能 / 上传新版本前，必须先通过 File API 上传 `.zip` 得到 `file_id`，请求体仅含该字段。

完整接口清单见 [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md)。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Skill | `POST /skills` | 请求体 `{"file_id": "file_xxx"}` |
| 查询 Skill | `GET /skills/{skill_id}` | 返回元数据与 `latest_version` |
| 列出 Skill | `GET /skills` | cursor 分页，按 `created_at` 倒序 |
| 删除 Skill | `DELETE /skills/{skill_id}` | 删除技能及全部版本 |
| 上传新版本 | `POST /skills/{skill_id}/versions` | 请求体 `{"file_id": "file_xxx"}` |
| 列出版本 | `GET /skills/{skill_id}/versions` | 按版本号倒序 |
| 查询版本 | `GET /skills/{skill_id}/versions/{version}` | 返回该版本元数据与扫描状态 |
| 下载包 | `GET /skills/{skill_id}/versions/{version}/content` | 返回 OSS 预签名 URL |

## 关键参数

### 查询参数（列表接口）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上一次响应的 `next_page` |
| `source` | string | `customer` | 仅 `GET /skills` 支持；`customer`（自建）/ `official`（百炼官方） |

分页响应统一返回 `data` 数组与 `next_page`（无更多数据时不返回或为 `null`）。

### Skill 对象字段

`id`、`type`（固定 `skill`）、`name`、`description`、`source`（`customer` / `official`）、`status`（`checking` / `active` / `rejected` / `deleted`）、`latest_version`、`created_at`、`updated_at`（ISO 8601）、`request_id`。

### Skill Version 对象字段

`id`、`skill_id`、`type`（固定 `skill_version`）、`name`、`description`、`version`、`status`（`checking` / `active` / `rejected`）、`created_at`、`updated_at`，以及仅在 `status=rejected` 时返回的 `additional_properties.error_info`——按 zip 包内文件路径列出安全审查问题，例如：

```json
"additional_properties": {
  "error_info": {
    "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
    "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
  }
}
```

### 下载响应字段

`skill_id`、`version`、`file_url`（OSS 预签名 URL，**有效期 2 小时**）、`request_id`。直接 GET 该 URL 即可获取 zip 内容，无需再带鉴权头。详见 [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md)。

## 使用方式

### 典型流程

1. File API 上传 zip → 得到 `file_id`。
2. `POST /skills` 创建技能，初始 `status=checking`。
3. 轮询 `GET /skills/{skill_id}` 或 `GET /skills/{skill_id}/versions/{version}`，等待 `status=active`。
4. 将 `skill_id` + **具体版本号**挂载到智能体。
5. 迭代时 `POST /skills/{skill_id}/versions` 上传新版本，重新扫描后再切换挂载版本。

### 创建技能

参见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/skills" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file_xxx"}'
```

```python
skill = client.skills.create(file_id="file_xxx")
print(skill.id, skill.status, skill.latest_version)
```

```java
Skill skill = client.skills().create(SkillCreateParam.builder()
    .fileId("file_xxx").build());
```

### 列出版本并定位被拒原因

参见 [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md)。

```python
for sv in client.skills.versions.list("skill_xxx", limit=20):
    print(sv.version, sv.status)
```

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 下载与删除

```python
content = client.skills.versions.download("skill_xxx", "1.0")
print(content["file_url"])   # 2 小时内有效

client.skills.delete("skill_xxx")   # 返回 type=skill_deleted
```

删除语义见 [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md)：技能及全部版本被删除后不可再挂载到新智能体，但**已挂载旧版本的智能体仍可正常运行，会话历史不受影响**。

## 状态机与安全扫描

```
checking ──扫描通过──> active ──删除──> deleted
    └────命中风险────> rejected
```

- 新建技能与上传新版本都会进入 `checking`。
- 只有 `active` 可挂载；`rejected` 不可挂载，通过版本对象的 `additional_properties.error_info` 查看具体文件与行号。
- 上传新版本不影响已挂载旧版本的智能体，版本切换是显式操作。

## 限制与注意事项

- **不能锁定 `latest`**：`latest_version` 只是元数据字段，挂载时必须写具体版本号（如 `1.1`）。这一点在 [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) 中明确说明。
- **zip 结构约束**：根目录必须有 `SKILL.md`；`name` / `description` 无法通过 API 覆盖，只能改包内文件后上传新版本。
- **版本号不可自定义**：由服务端生成，客户端不要假设递增规则可用于业务逻辑。
- **列表默认只返回自建技能**：`source` 默认 `customer`，需要官方技能时显式传 `source=official`。
- **分页上限 100**，`page` 是游标字符串而非页码，不要自行拼接。
- **预签名 URL 时效 2 小时**，不要缓存或落库长期复用，过期后重新调用 content 接口。

> **注意**：Skill 的 `status` 枚举包含 `deleted`，而 Skill Version 的 `status` 枚举只有 `checking` / `active` / `rejected`。删除技能后请依据 Skill 层状态或 `skill_deleted` 响应判断，不要期望版本对象返回 `deleted`。

> **注意**：各文档的时间戳示例格式不一致——[创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 使用 `2026-06-16T07:56:03Z`，而列表/版本类接口使用 `2026-06-16T07:56:03+00:00`（版本创建示例还带毫秒）。字段说明统一为 ISO 8601，解析时请使用兼容偏移量与毫秒的 ISO 8601 解析器，不要按固定格式字符串硬解析。

> **注意**：`request_id` 在字段表中被描述为「本次请求的唯一标识」，但部分响应示例（如列出 Skill 的 `data[]` 元素、上传新版本的响应体）未包含该字段。它属于响应外层字段而非资源对象字段，SDK 中不应假定每个数组元素都带 `request_id`。

> **注意**：[列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) 正文称「每项含 `version`、`status`、`created_at`」，但示例返回的是完整 Skill Version 对象。以字段表为准；另外该接口按**版本号**倒序而非创建时间倒序，版本号为字符串，跨多位数版本（如 `1.10` 与 `1.9`）时排序结果可能与时间顺序不一致，需要时间序请自行按 `created_at` 排序。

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


