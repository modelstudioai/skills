---
source_url: https://help.aliyun.com/zh/model-studio/memory/update-schema
---

# 更新画像模板

更新画像模板的名称、描述或策略版本

更新画像模板。修改 `plan_version` 后，新写入的记忆遵循新策略版本规则，已写入的记忆不受影响。

请求体必须至少包含 `name`、`description`、`plan_version`、`extract_scene` 或 `attributes_operations` 中的一项。

<a id="接口"></a>

## 接口

PATCH`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas/{profile_schema_id}`

调用时请将 `{WorkspaceId}` 替换为真实的[业务空间 ID](../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="路径参数"></a>

## 路径参数

`profile_schema_id`string必填

画像模板 ID

位置：`Path`

<a id="请求体"></a>

## 请求体

`name`string可选

更新后的模板名称，最多 32 个字符

位置：`Body`

`description`string可选

更新后的模板描述

位置：`Body`

`plan_version`string可选

收费计划：`pro` 或 `lite`

位置：`Body`

`extract_scene`string可选

画像模板的记忆抽取模式：

-   `efficient`：高效指令执行，适合需要严格遵循抽取指令、降低响应延迟的场景。
-   `intelligent`：记忆智能抽取，适合需要主动从对话中提取用户信息、智能更新画像的场景。

位置：`Body`

`attributes_operations`array可选

属性变更操作列表

位置：`Body`

`attributes_operations[].op`string必填

操作类型：`add`、`update` 或 `delete`

位置：`Body`

`attributes_operations[].name`string条件必填

属性名称；`op=add` 时必填，`op=update` 时可选

位置：`Body`

`attributes_operations[].description`string可选

属性描述；适用于 `add` 和 `update`

位置：`Body`

`attributes_operations[].default_value`string可选

属性默认值；`op=update` 时可更新

位置：`Body`

`attributes_operations[].attribute_id`string条件必填

属性 ID；`op=update` 或 `op=delete` 时必填

位置：`Body`

`memory_library_id`string可选

记忆库 ID

位置：`Body`

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X PATCH "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/profile_schemas/{profile_schema_id}" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
    "name": "更新后的用户基础画像",
    "description": "包含用户的稳定属性和偏好信息",
    "plan_version": "lite",
    "extract_scene": "intelligent",
    "attributes_operations": [
      {"op": "add", "name": "喜欢的音乐", "description": "用户喜欢的音乐类型"},
      {"op": "update", "attribute_id": "attr_002", "name": "常用运动", "default_value": "跑步"},
      {"op": "delete", "attribute_id": "attr_003"}
    ]
  }'
```

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "request_id": "813e8d62-062c-97d5-877b-e10f356ca7d4"
}
```
