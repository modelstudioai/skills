---
source_url: https://help.aliyun.com/zh/model-studio/memory/get-schema
---

# 获取画像模板

查看指定画像模板的字段定义与配置详情

获取指定画像模板的详情，包含字段定义和配置信息。

<a id="接口"></a>

## 接口

GET`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas/{profile_schema_id}`

调用时请将 `{WorkspaceId}` 替换为真实的[业务空间 ID](../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="路径参数"></a>

## 路径参数

`profile_schema_id`string必填

画像模板 ID

位置：`Path`

<a id="查询参数"></a>

## 查询参数

`memory_library_id`string可选

记忆库 ID

位置：`Query`

<a id="响应字段"></a>

## 响应字段

`request_id`string

请求 ID

`name`string

画像模板名称

`description`string

画像模板描述

`plan_version`string

收费计划

`extract_scene`string

画像模板的记忆抽取模式：`efficient` 表示高效指令执行，`intelligent` 表示记忆智能抽取。

`attributes`array

画像属性列表

`attributes[].attribute_id`string

属性 ID

`attributes[].name`string

属性名称

`attributes[].description`string

属性描述

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X GET "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas/{profile_schema_id}" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json"
```

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "attributes": [
    {"attribute_id": "04eb06f5f04a437b82d07ceb088103f9", "description": "用户的兴趣爱好", "name": "爱好"},
    {"attribute_id": "2eff4652a6bc47b0803635033b1e08dd", "description": "用户职业", "name": "职业"},
    {"attribute_id": "bb28e6cd522443fc9bf7e75b1377bf9d", "description": "用户年龄", "name": "年龄"}
  ],
  "description": "包含年龄和兴趣的用户信息",
  "extract_scene": "efficient",
  "name": "用户基础画像",
  "plan_version": "pro",
  "request_id": "5eb49009-6782-95f4-85da-c5f20d288d9a"
}
```

> **重要**
>
> 更新模板使用 [UpdateProfileSchema](update-schema.md)。
