# long term memory new

长期记忆（记忆库）是百炼提供的记忆托管服务：把对话消息或自定义内容写入记忆库后，由服务端自动抽取为**事实记忆（observation）**、**技能记忆（skill）**和**用户画像（user_profile）**，再通过语义检索按 `user_id` 召回，供 Agent 跨会话使用。全部能力通过业务空间专属域名的 HTTP API 暴露，也可用 Python SDK `agentscope-runtime` 调用。本文汇总接口目录、关键参数、调用方式与限制。

## 功能与接口一览

接口目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)，分为「记忆管理」与「用户画像」两组。

**记忆管理**

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| AddMemory | POST | `/add` | 同步写入，响应直接返回抽取结果 |
| AddMemoryAsync | POST | `/add-async` | 异步提交抽取任务，返回 `event_id` |
| GetEvent | GET | `/events/{event_id}` | 查询异步任务状态与结果 |
| ListMemory | GET | `/memory_nodes` | 分页列出记忆节点 |
| SearchMemory | POST | `/memory_nodes/search` | 语义检索，默认仅检索 `observation` |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` | 单节点详情 |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` | 导出 skill 节点（含名称/描述/标签） |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` | 更新节点内容 |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` | 删除节点 |

**用户画像**

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| CreateProfileSchema | POST | `/profile_schemas` |
| ListProfileSchemas | GET | `/profile_schemas` |
| GetProfileSchema | GET | `/profile_schemas/{profile_schema_id}` |
| UpdateProfileSchema | PATCH | `/profile_schemas/{profile_schema_id}` |
| GetUserProfile | GET | `/profile_schemas/{profile_schema_id}/user_profile` |

记忆节点类型由 `project_id` 对应的记忆规则决定：写入时抽取 observation 还是 skill 取决于项目配置；额外传入 `profile_schema` 才会抽取画像，画像结果只能通过 GetUserProfile 读取，不会出现在 `memory_nodes` 中。

## 接入准备

协议约定与通用响应格式见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)。

- **Base URL**：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，`{WorkspaceId}` 形如 `llm-xxxxxxxxxxxx`，可在控制台「业务空间管理」的 **API Host** 列复制。
- **鉴权**：Header `Authorization: Bearer $DASHSCOPE_API_KEY`（`sk-` 开头）。API Key 必须属于该业务空间；专属域名仅接受本业务空间的 Key。RAM 子账号需先授权。
- **协议**：仅 HTTPS，请求/响应均为 UTF-8 JSON；含请求体的接口需 `Content-Type: application/json`。
- **通用响应**：成功仅保证公共字段 `request_id`；失败返回 `code`、`message`、`request_id`。排障时请提供 `request_id`。
- **分页**：列表接口用 `page_num`（从 1 开始）+ `page_size`（默认 10）。

SDK 方式需设置服务地址环境变量（末尾不带 `/`）：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

## 写入记忆

推荐优先使用异步接口 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)；同步接口 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 适合 `efficient` 模式下对实时性要求高的场景。

### 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `user_id` | 必填 | 子用户 ID，记忆隔离的一级维度 |
| `messages` / `custom_content` | 二选一 | 至少传一个；传 `custom_content` 时直接保存，不再基于 `messages` 抽取 |
| `memory_library_id` | 可选 | 不传使用默认记忆库 |
| `project_id` | 可选 | 二级隔离；与 `project_ids` 互斥 |
| `project_ids` | 仅 add-async / search | 多项目并行抽取，最多 5 个；不能与 `custom_content` 同时传入 |
| `profile_schema` | 可选 | 画像模板 ID，传入才触发画像抽取 |
| `extract_mode` | 可选 | `profile_only` 表示仅抽画像；同步接口下须同时传 `profile_schema` 和 `messages` |
| `skill_name` / `skill_description` / `skill_tags` | 条件必填 | skill 项目 + `custom_content` 时三者必须同时传入 |
| `meta_data` | 可选 | 自定义元信息，检索结果原样返回 |

`messages[]` 支持 `user`、`assistant`、`tool` 三种角色：

- `content` 可为字符串，或 `[{type: "text", text}, {type: "image_url", image_url: {url}}]` 的多模态数组；**只有具备多模态能力的项目才会解析图片**。
- `tool_calls` 采用 OpenAI 格式，`function.arguments` 必须是 **JSON 字符串**而非对象；`role=tool` 时须传 `tool_call_id`。工具消息**仅用于 skill 抽取**，其他抽取类型会过滤。

### 同步 vs 异步

同步 `/add` 返回 `memory_nodes[]`，每项含 `memory_node_id`、`content`、`event`（`ADD`/`UPDATE`/`DELETE`），`UPDATE` 时附带 `old_content`。

异步 `/add-async` 立即返回 `event_id` 与 `events[]`（首次 `result` 为空），随后轮询 GetEvent：

- `status`：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNRECORDED`；前两者需稍后重查。
- `resource_type`：`observation`、`skill`、`user_profile`、`custom_observation`、`custom_skill`。
- `result[].memory_type` 为 `user_profile` 时不返回 `memory_node_id`，而是返回属性 `name`；`DELETE` 事件的 `content` 为旧内容。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add-async' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "memory_library_id": "memory_library_001",
    "project_ids": ["project_001"],
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "每天上午11点提醒我点外卖。"},
      {"role": "assistant", "content": "没问题。"}
    ],
    "meta_data": {"location_name": "北京"}
  }'
```

> **注意**：[添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 用 `efficient` / `intelligent` 描述抽取模式，但 Add/AddAsync 请求体中并无该参数；这两个值实际是画像模板的 `extract_scene` 字段（见 CreateProfileSchema / UpdateProfileSchema）。同步接口在 `intelligent` 场景下可能超时，请改用异步。

## 检索与管理记忆

### SearchMemory

参数细节见 [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)。

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `messages` | 必填 | 作为查询的对话消息，支持多模态数组 |
| `user_id` | 必填 | 记忆隔离 |
| `memory_library_id` / `project_id` / `project_ids` | 可选 | 范围过滤，`project_id` 与 `project_ids` 互斥 |
| `top_k` | `10` | 最大召回数量 |
| `min_score` | `0.3` | 分数阈值，**仅 `plan_version=pro` 生效** |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill`；需要技能记忆必须显式传入 |
| `plan_version` | `pro` | `pro` / `lite`，不区分大小写，传其他值报错 |

响应返回生效的 `plan_version` 及 `memory_nodes[]`，节点含 `content`、`score`、`timestamp`、`created_at`/`updated_at`、`meta_data`、`memory_type`、`status`、`project_id`，多模态场景另有 `media_desc`、`multimodal_medias`。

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

### 列出 / 查询 / 更新 / 删除

- **ListMemory**：Query 参数 `user_id`（必填）、`memory_library_id`、`project_id`、`page_num`、`page_size`；响应含 `total`。
- **GetMemoryNode**：返回 `memory_node` 对象，`status` 为 `valid` 或 `delete`。
- **GetSkillExport**：仅适用于 skill 节点，额外返回 `skill_name`、`skill_description`、`skill_tags`，`content` 为技能执行流程。
- **UpdateMemory**：Body 必填 `custom_content`；`meta_data` 为**增量更新**（未指定的键保持不变）；节点为 skill 时必须同时传 `skill_name`、`skill_description`、`skill_tags`。
- **DeleteMemory**：`memory_library_id` 走 Query，不传按默认记忆库解析。

> **注意**：[删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) 声明「删除后不可恢复」，而 [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) 将 `status=delete` 描述为软删除标记且「历史仍可查询」。业务上请按不可恢复处理，不要依赖删除后仍能读到节点。

> **注意**：UpdateMemory 的请求体定义中没有 `user_id`，但同页 Python SDK 示例传入了 `user_id`；HTTP 直调时以请求体表格为准，SDK 参数以 SDK 定义为准。

## 用户画像

流程：CreateProfileSchema 定义字段 → Add/AddAsync 传 `profile_schema` 触发抽取 → GetUserProfile 读取。

- **CreateProfileSchema**：`name`（≤32 字符）、`attributes`（必填、不可为空数组，每项 `name` 必填、`description` 可选）、可选 `description`、`plan_version`（`pro`/`lite`）、`extract_scene`（`efficient`/`intelligent`，默认 `efficient`）、`memory_library_id`。返回 `profile_schema_id`。
- **GetProfileSchema / ListProfileSchemas**：返回模板配置与 `attributes[].attribute_id`，`attribute_id` 是后续更新/删除属性的依据。系统会自动创建一个「默认画像」模板。
- **UpdateProfileSchema**：请求体至少包含 `name`、`description`、`plan_version`、`extract_scene`、`attributes_operations` 之一。属性操作用 `op` = `add`（需 `name`）/ `update`（需 `attribute_id`，可改 `name`、`description`、`default_value`）/ `delete`（需 `attribute_id`）。修改 `plan_version` 只影响此后新写入的记忆。
- **GetUserProfile**：Query 必填 `user_id`，返回 `profile.attributes[].{id,name,value}`。

> **注意**：画像抽取是异步过程，写入后首次查询可能所有 `value` 为空，需按重试策略再查；若持续为空，确认写入时传入的 `profile_schema` 与查询的 `profile_schema_id` 一致——未传该参数不会触发画像抽取。

## 限制与计费

限流为**阿里云账号级别**：

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/memory_nodes/search` | 300 QPM |

- 生成的记忆片段与用户画像**暂无失效日期**。
- 需要更高额度请提交工单申请扩容。
- `project_ids` 最多 5 个；画像模板名称最多 32 字符。
- 记忆库将于 **2026 年 8 月 20 日 10:00（北京时间）** 商业化计费。Add 与 Search 均区分 **Pro / Lite**：Add 的版本对应不同质量的记忆抽取模型，Search 的版本决定是否开启 Rerank（因此 `min_score` 仅在 Pro 下生效）。

> **注意**：[概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) 只写了商业化日期「2026 年 8 月 20 日」，未给出时刻；以 API 参考中的 10:00（北京时间）为准。

## 错误码与重试

| HTTP | 含义 | 处理 |
| --- | --- | --- |
| 400 | 参数错误 | 校对参数，不重试 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 确认 Key 所属业务空间已开通记忆服务且账号有权限 |
| 404 | 资源不存在 | 校对 ID |
| 429 | 限流 | 1s/2s/4s 指数退避重试 |
| 500 | 服务内部错误 | 1s/2s/4s 重试，最多 3 次 |

除 429 外的 4xx 不要重试。联系技术支持时附上响应中的 `request_id`。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)


