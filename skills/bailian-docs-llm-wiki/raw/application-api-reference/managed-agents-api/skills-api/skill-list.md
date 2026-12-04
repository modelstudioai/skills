---
source_url: https://help.aliyun.com/zh/model-studio/skill-list
---

# 列出 Skill

cursor 分页列出技能，按 created\_at 倒序。支持按来源过滤（自建或阿里云百炼官方）。仅 active 状态可挂载到智能体。

<a id="前提"></a>

<a id="h-skl-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-skl-endpoint"></a>

## 接口

GET`/skills`

<a id="查询参数"></a>

<a id="h-skl-q"></a>

## 查询参数

`limit`int默认 20

每页数量，最大 100

`page`string默认 —

首次不传，后续传上一次响应的 `next_page`

`source`string默认 `customer`

来源筛选：`customer`（自建）或 `official`（阿里云百炼官方）

<a id="请求示例"></a>

<a id="h-skl-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/skills?source=customer&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for skill in client.skills.list(source="customer", limit=20):
    print(skill.id, skill.name)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<Skill> page = client.skills().list(SkillListParam.builder()
    .source("customer").limit(20).build());
for (Skill s : page.getData()) System.out.println(s.getId() + " " + s.getName());
```

<a id="响应示例"></a>

<a id="h-skl-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "skill_xxx",
      "type": "skill",
      "name": "pdf3.0",
      "description": "Use this skill whenever the user wants to do anything with PDF files...",
      "source": "customer",
      "status": "active",
      "latest_version": "1.1",
      "created_at": "2026-06-16T07:56:03+00:00",
      "updated_at": "2026-06-16T08:12:47+00:00"
    }
  ],
  "next_page": "skill_xxx",
  "request_id": "xxx"
}
```

响应包含 `data`（Skill 对象数组）与 `next_page`。Skill 对象字段如下：

<a id="响应字段"></a>

<a id="h-skl-resp-2"></a>

## 响应字段

`data`array<Skill>

Skill 对象数组

<a id="accordion-data-skill-对象字段"></a>

data\[\] Skill 对象字段

<a id="h-skl-dto"></a>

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

`next_page`string / null

下一页游标；无更多数据时不返回或为 `null`

`request_id`string

本次请求的唯一标识
