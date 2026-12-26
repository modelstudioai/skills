---
source_url: https://help.aliyun.com/zh/model-studio/skill-version-get
---

# 查询 Skill 版本

返回指定版本的元数据与扫描状态。仅 active 可挂载。

<a id="前提"></a>

<a id="h-skgv-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-skgv-endpoint"></a>

## 接口

GET`/skills/{skill_id}/versions/{version}`

<a id="路径参数"></a>

<a id="h-skgv-path"></a>

## 路径参数

`skill_id`string必填

Skill ID，格式 `skill_xxx`

`version`string必填

版本号

<a id="响应字段"></a>

<a id="h-skgv-dto"></a>

## 响应字段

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

<a id="请求示例"></a>

<a id="h-skgv-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions/1.0" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
sv = client.skills.versions.retrieve("skill_xxx", "1.0")
print(sv.version, sv.status)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
SkillVersion v = client.skills().retrieveVersion("skill_xxx", "1.0");
System.out.println(v.getVersion() + " " + v.getStatus());
```

<a id="响应示例"></a>

<a id="h-skgv-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "skillver_xxx",
  "skill_id": "skill_xxx",
  "type": "skill_version",
  "name": "pdf3.0",
  "description": "从 SKILL.md 解析的描述",
  "version": "1.0",
  "status": "active",
  "created_at": "2026-06-16T07:56:03+00:00",
  "updated_at": "2026-06-16T07:57:42+00:00"
}
```
