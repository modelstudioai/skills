---
source_url: https://help.aliyun.com/zh/model-studio/skill-get
---

# 查询 Skill

返回技能元数据与最新版本号。响应结构与创建技能一致。仅 active 状态可挂载到智能体，挂载时不能锁定到 latest，必须指定具体版本号。

<a id="前提"></a>

<a id="h-skg-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-skg-endpoint"></a>

## 接口

GET`/skills/{skill_id}`

<a id="路径参数"></a>

<a id="h-skg-path"></a>

## 路径参数

`skill_id`string必填

Skill ID，格式 `skill_xxx`

<a id="响应字段"></a>

<a id="h-skg-dto"></a>

## 响应字段

`id`string

技能 ID，格式 `skill_xxx`

`type`string

固定为 `skill`

`name`string

从 zip 包内 `SKILL.md` 解析得到

`description`string

从 zip 包内 `SKILL.md` 解析得到

`source`string

来源：`customer`（自建） / `official`（阿里云百炼官方）

`status`string

扫描状态：`checking` / `active` / `rejected` / `deleted`，仅 `active` 可挂载

`latest_version`string

最新版本号，挂载到智能体时不能锁定到 `latest`，必须指定具体版本号

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-skg-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
skill = client.skills.retrieve("skill_xxx")
print(skill.name, skill.latest_version)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Skill s = client.skills().retrieve("skill_xxx");
System.out.println(s.getName() + " " + s.getLatestVersion());
```

<a id="响应示例"></a>

<a id="h-skg-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "skill_xxx",
  "type": "skill",
  "name": "pdf3.0",
  "description": "Use this skill whenever the user wants to do anything with PDF files...",
  "source": "customer",
  "status": "active",
  "latest_version": "1.1",
  "created_at": "2026-06-16T07:56:03Z",
  "updated_at": "2026-06-16T08:12:47Z",
  "request_id": "xxx"
}
```
