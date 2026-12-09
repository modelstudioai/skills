# long term memory new

长期记忆（记忆库）是百炼平台提供的用户级持久化记忆服务，支持从对话中自动抽取事实记忆（observation）、技能记忆（skill）和用户画像，并通过语义相似度检索召回。全部接口通过业务空间专属域名以 HTTPS + JSON 方式提供，可用 cURL 直接调用，也可使用 Python SDK `agentscope-runtime`。本文汇总接入方式、接口清单、关键参数与限制，细节以各原始接口文档为准。

## 功能概览

| 能力 | 说明 |
| --- | --- |
| 记忆写入 | 传入 `messages` 由模型抽取记忆；传入 `custom_content` 则直接保存原文，不再抽取 |
| 记忆类型 | `observation`（事实记忆）、`skill`（技能记忆）。抽取哪一类由 `project_id` 对应的记忆规则决定 |
| 用户画像 | 写入时传入 `profile_schema` 额外抽取结构化画像属性，通过画像接口读取 |
| 记忆检索 | 基于对话消息做相似度检索，默认仅检索 `observation` |
| 多模态 | `content` 可传 `text` / `image_url` 数组，**仅支持多模态能力的项目会解析图片** |
| 隔离维度 | `user_id`（必填，子用户隔离）→ `memory_library_id`（记忆库）→ `project_id`（二级隔离） |

完整接口目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

## 接入准备

### 服务地址

```text
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

`{WorkspaceId}` 形如 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」页复制 **API Host** 列内容获取。该域名**仅支持所属业务空间的 API Key** 调用。各接口路径直接拼在服务地址之后，例如 `/add`。协议约定与通用响应格式见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)。

### 鉴权

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"  # SDK 用，末尾不带 /
```

每个请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`；含请求体的接口需 `Content-Type: application/json`。主账号可直接调用，RAM 子账号需授权。详见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

### 协议约定

- 仅 HTTPS，不支持 HTTP；请求/响应均为 UTF-8 JSON
- 写入与检索 `POST`，列表查询 `GET`，更新 `PATCH`，删除 `DELETE`
- 成功响应公共字段只有 `request_id`；失败响应含 `code`、`message`、`request_id`
- 列表分页参数：`page_num`（从 1 开始）、`page_size`（默认 10）

## 接口清单

### 记忆管理

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| AddMemory | POST | `/add` |
| AddMemoryAsync | POST | `/add-async` |
| GetEvent | GET | `/events/{event_id}` |
| ListMemory | GET | `/memory_nodes` |
| SearchMemory | POST | `/memory_nodes/search` |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` |

### 用户画像

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| CreateProfileSchema | POST | `/profile_schemas` |
| ListProfileSchemas | GET | `/profile_schemas` |
| GetProfileSchema | GET | `/profile_schemas/{profile_schema_id}` |
| UpdateProfileSchema | PATCH | `/profile_schemas/{profile_schema_id}` |
| GetUserProfile | GET | `/profile_schemas/{profile_schema_id}/user_profile` |

## 关键参数

### 写入（AddMemory / AddMemoryAsync）

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `user_id` | 是 | 子用户 ID，记忆隔离主键 |
| `messages` / `custom_content` | 二选一 | 至少传一个；传 `custom_content` 时直接保存，不基于 `messages` 抽取 |
| `memory_library_id` | 否 | 不传使用默认记忆库 |
| `project_id` | 否 | 二级隔离；异步接口中与 `project_ids` 互斥 |
| `project_ids` | 否 | 仅异步接口，最多 5 个，不能与 `custom_content` 同传 |
| `profile_schema` | 否 | 画像模板 ID，传入才触发画像抽取 |
| `extract_mode` | 否 | `profile_only` 表示仅抽画像，同步接口下须同时传 `profile_schema` 和 `messages` |
| `skill_name` / `skill_description` / `skill_tags` | 条件 | skill 项目 + `custom_content` 时三者必须同时传入 |
| `meta_data` | 否 | 自定义元信息 |

`messages[].role` 支持 `user`、`assistant`、`tool`；`tool_calls` 采用 OpenAI 格式，`function.arguments` 必须是 **JSON 字符串而非对象**。工具消息仅用于 skill 抽取，其他抽取类型会过滤。参数全量说明见 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 与 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)。

> **注意**：官方当前主推异步接口。[添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 明确说明同步 `/add` 仅适合 `efficient` 模式下实时性要求高的场景，`intelligent` 模式下可能超时；对延迟不敏感的写入请改用 `/add-async` + `GetEvent` 轮询。

### 检索（SearchMemory）

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `messages` | 必填 | 查询用对话消息 |
| `user_id` | 必填 | 子用户 ID |
| `top_k` | `10` | 最大召回数量 |
| `min_score` | `0.3` | 分数阈值，**仅 `plan_version=pro` 生效** |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill` |
| `plan_version` | `pro` | `pro` / `lite`，不区分大小写，传其他值报错 |
| `project_id` / `project_ids` | — | 互斥 |

要检索技能记忆必须显式传 `memory_types: ["skill"]`，否则默认只返回事实记忆。详见 [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)。

### 画像模板（CreateProfileSchema / UpdateProfileSchema）

- `name` 必填，最多 32 字符；`attributes` 必填且不能为空数组，每项含 `name`（必填）、`description`
- `extract_scene`：`efficient`（默认）或 `intelligent`
- `plan_version`：`pro` 或 `lite`
- 更新时请求体至少包含 `name`、`description`、`plan_version`、`extract_scene`、`attributes_operations` 之一
- `attributes_operations[].op` 为 `add` / `update` / `delete`：`add` 需 `name`；`update`、`delete` 需 `attribute_id`

修改 `plan_version` 后仅影响新写入的记忆，已写入记忆不变。参见 [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md)。

## 使用方式

### 典型流程

1. `CreateProfileSchema` 定义画像字段（可选）
2. `AddMemoryAsync` 提交对话 → 拿到 `event_id`
3. `GetEvent` 轮询直到 `status=SUCCEEDED`，读取 `result` 中的 `ADD` / `UPDATE` / `DELETE` 变更
4. `SearchMemory` 在推理前召回相关记忆注入上下文
5. `GetUserProfile` 读取画像属性

### cURL 写入

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "每天上午11点提醒我点外卖。"},
      {"role": "assistant", "content": "没问题。"}
    ],
    "meta_data": {"location_name": "北京"}
  }'
```

响应返回发生变更的节点：

```json
{
  "request_id": "048983ff-ed50-96e0-b0a6-482cce26cbe3",
  "memory_nodes": [
    {"memory_node_id": "42dfc089...", "content": "用户需要每天上午11点被提醒点外卖", "event": "ADD"}
  ]
}
```

### Python SDK

```python
from agentscope_runtime.tools.modelstudio_memory import (
    SearchMemory, SearchMemoryInput, Message,
)
import asyncio

async def main():
    search_memory = SearchMemory()
    try:
        result = await search_memory.arun(SearchMemoryInput(
            user_id="user_001",
            messages=[Message(role="user", content="我需要做什么？")],
            top_k=10,
            min_score=0.6,
        ))
        for node in result.memory_nodes:
            print(node.content)
    finally:
        await search_memory.close()

asyncio.run(main())
```

SDK 工具类与接口一一对应（`AddMemory`、`ListMemory`、`UpdateMemory`、`DeleteMemory`、`CreateProfileSchema`、`GetUserProfile` 等），均为异步 `arun()`，用完记得 `close()`。

### 异步事件状态

`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNRECORDED`。前两种表示任务仍在后台执行，需稍后重查；`resource_type` 可为 `observation`、`skill`、`user_profile`、`custom_observation`、`custom_skill`。字段含义见 [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md)。

## 限制与注意事项

### 限流（阿里云账号级别）

| 范围 | 额度 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/search` | 300 QPM |

需扩容请提交工单。生成的记忆片段与用户画像**暂无失效日期**。

### 错误处理

| 状态码 | 含义 | 重试 |
| --- | --- | --- |
| 400 | 参数错误 | 否 |
| 401 | 鉴权失败 | 否，检查 API Key |
| 403 | 无权限/服务未开通 | 否，检查业务空间是否开通记忆服务 |
| 404 | 资源不存在 | 否，校对 ID |
| 429 | 限流 | 是，1s/2s/4s 指数退避 |
| 5xx | 服务内部错误 | 是，1s/2s/4s，最多 3 次 |

排障时提供响应中的 `request_id`。详见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)。

### 其他要点

- **画像抽取是异步的**：`AddMemory` 返回成功后首次 `GetUserProfile` 可能属性值为空，需按退避策略重查；若始终为空，确认写入时传了相同的 `profile_schema`（见 [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md)）。
- **更新记忆**：`UpdateMemory` 的 `meta_data` 为增量更新，未指定的键保持不变；skill 节点更新时必须同时传 `skill_name`、`skill_description`、`skill_tags`。
- **计费**：记忆库将于 **2026 年 8 月 20 日**正式商业化计费，Add 与 Search 均区分 Pro / Lite——Add 的版本对应不同质量的抽取模型，Search 的版本决定是否开启 Rerank。

> **注意**：关于删除语义，[删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) 声明"删除操作不可逆"，而 [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) 中 `status` 存在 `delete` 值并注明"软删除标记，历史仍可查询"。二者描述不一致，业务上请按**不可恢复**处理，不要依赖删除后仍能读回内容。

> **注意**：`min_score` 在 `lite` 计划下不生效，但参数默认值仍为 `0.3`；从 `pro` 切到 `lite` 时召回结果数量可能变化，需重新调参 `top_k`。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)


