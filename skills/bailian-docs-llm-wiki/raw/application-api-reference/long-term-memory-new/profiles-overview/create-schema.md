---
source_url: https://help.aliyun.com/zh/model-studio/memory/create-schema
---

# 创建画像模板

创建用户画像模板，定义画像字段

创建用户画像模板，定义画像包含的字段及描述。

<a id="接口"></a>

## 接口

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas`

调用时请将 `{WorkspaceId}` 替换为真实的[业务空间 ID](../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="请求体"></a>

## 请求体

`name`string必填

画像模板名称，最多 32 个字符

位置：`Body`

`description`string可选

画像模板描述

位置：`Body`

`plan_version`string可选

收费计划：`pro` 或 `lite`

位置：`Body`

`extract_scene`string可选

画像模板的记忆抽取模式：

-   `efficient`（默认）：高效指令执行（Efficient Instruction Execution）。适合需要严格遵循抽取指令、降低响应延迟的场景。
-   `intelligent`：记忆智能抽取（Intelligent Memory Extraction）。适合需要主动从对话中提取用户信息、智能更新画像的场景。

这两个值用于画像模板的 `extract_scene`，不适用于[同步添加记忆](../fragments-overview/add-memory.md)的 `extract_mode`。后者用于指定本次请求的抽取范围，例如 `profile_only` 表示仅抽取画像。

位置：`Body`

`attributes`array必填

画像属性定义列表，不能为空数组

位置：`Body`

`attributes[].name`string必填

属性名称

位置：`Body`

`attributes[].description`string可选

属性描述

位置：`Body`

`memory_library_id`string可选

记忆库 ID，不传则使用默认记忆库

位置：`Body`

<a id="请求示例"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

cURL

<a id="code-code-group-curl"></a>

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
    "name": "用户基础画像",
    "description": "包含年龄和兴趣的用户信息",
    "extract_scene": "efficient",
    "attributes": [
      {"name": "年龄", "description": "用户年龄"},
      {"name": "爱好", "description": "用户的兴趣爱好"},
      {"name": "职业", "description": "用户职业"}
    ]
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from agentscope_runtime.tools.modelstudio_memory import (
    CreateProfileSchema, CreateProfileSchemaInput, ProfileAttribute,
)
import asyncio

async def main():
    create_schema = CreateProfileSchema()
    try:
        result = await create_schema.arun(CreateProfileSchemaInput(
            name="用户基础画像",
            description="包含年龄和兴趣的用户信息",
            attributes=[
                ProfileAttribute(name="年龄", description="用户年龄"),
                ProfileAttribute(name="爱好", description="用户的兴趣爱好"),
                ProfileAttribute(name="职业", description="用户职业"),
            ]
        ))
        print(f"Schema ID: {result.profile_schema_id}")
    finally:
        await create_schema.close()

asyncio.run(main())
```

<a id="响应示例"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "profile_schema_id": "50edf54eaa5842e891d959ae115205be",
  "request_id": "f190a540-814e-9c1c-873e-0661851c8fca"
}
```

> **重要**
>
> 创建后，使用 [AddMemory](../fragments-overview/add-memory.md) 传入 `profile_schema` 提取画像，再用 [GetUserProfile](get-user-profile.md) 获取。
