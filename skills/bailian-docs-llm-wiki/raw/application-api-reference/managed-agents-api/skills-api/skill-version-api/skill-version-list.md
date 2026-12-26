---
source_url: https://help.aliyun.com/zh/model-studio/skill-version-list
---

# 列出 Skill 版本

按版本号倒序返回技能的全部版本。status=rejected 的版本会附带 additional\_properties.error\_info，按文件路径列出安全审查问题。仅 active 可挂载。

<a id="前提"></a>

<a id="h-sklv-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-sklv-endpoint"></a>

## 接口

按版本号倒序返回。每项含 `version`、`status`、`created_at`。

GET`/skills/{skill_id}/versions`

<a id="路径参数"></a>

<a id="h-sklv-path"></a>

## 路径参数

`skill_id`string必填

Skill ID，格式 `skill_xxx`

<a id="查询参数"></a>

<a id="h-sklv-q"></a>

## 查询参数

`limit`int默认 20

每页数量，最大 100

`page`string默认 —

首次不传，后续传上一次响应的 `next_page`

<a id="请求示例"></a>

<a id="h-sklv-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for sv in client.skills.versions.list("skill_xxx", limit=20):
    print(sv.version, sv.created_at)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<SkillVersion> versions = client.skills().listVersions(
    "skill_xxx", SkillListParam.builder().limit(20).build());
for (SkillVersion sv : versions.getData()) System.out.println(sv.getVersion() + " " + sv.getCreatedAt());
```

<a id="响应示例"></a>

<a id="h-sklv-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "skillver_xxx",
      "skill_id": "skill_xxx",
      "type": "skill_version",
      "name": "pdf3.0",
      "description": "从 SKILL.md 解析的描述",
      "version": "1.1",
      "status": "active",
      "created_at": "2026-06-16T08:12:47+00:00",
      "updated_at": "2026-06-16T08:14:30+00:00"
    },
    {
      "id": "skillver_xxx",
      "skill_id": "skill_xxx",
      "type": "skill_version",
      "name": "pdf3.0",
      "description": "从 SKILL.md 解析的描述",
      "version": "1.0",
      "status": "rejected",
      "created_at": "2026-06-16T07:56:03+00:00",
      "updated_at": "2026-06-16T07:57:42+00:00",
      "additional_properties": {
        "error_info": {
          "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
          "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
        }
      }
    }
  ],
  "next_page": "xxx",
  "request_id": "xxx"
}
```

响应包含 `data`（Skill Version 对象数组）与 `next_page`。Skill Version 对象字段如下：

<a id="响应字段"></a>

<a id="h-sklv-resp-2"></a>

## 响应字段

`data`array<Skill Version>

Skill Version 对象数组

<a id="accordion-data-skill-version-对象字段"></a>

data\[\] Skill Version 对象字段

<a id="h-sklv-dto"></a>

`id`string

版本 ID，格式 `skillver_xxx`

`skill_id`string

所属技能 ID

`type`string

固定为 `skill_version`

`name`string

从 zip 包内 `SKILL.md` 解析得到

`description`string

从 zip 包内 `SKILL.md` 解析得到

`version`string

版本号，由服务端生成

`status`string

扫描状态：`checking` / `active` / `rejected`，仅 `active` 可挂载

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`additional_properties`object

仅 `status=rejected` 时返回，含 `error_info`：按 zip 包内文件路径列出的安全审查问题

`next_page`string / null

下一页游标；无更多数据时不返回或为 `null`

`request_id`string

本次请求的唯一标识
