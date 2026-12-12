# long term memory new

长期记忆（记忆库）API 提供以编程方式写入、检索和管理用户记忆的能力：从对话中自动抽取事实记忆（`observation`）、技能记忆（`skill`），并可基于画像模板抽取结构化的用户画像。全部接口通过业务空间专属域名以 HTTPS + JSON 提供，按 `user_id` 隔离记忆，按 `project_id` 做二级隔离。本文汇总服务地址、接口目录、关键参数、典型调用流程与限制。

## 服务地址与鉴权

```text
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

- `{WorkspaceId}` 为业务空间 ID（形如 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」页复制 **API Host** 列获得。专属域名仅接受该业务空间所属的 API Key。
- 请求头：`Authorization: Bearer $DASHSCOPE_API_KEY`（`sk-` 开头）；含请求体的接口需 `Content-Type: application/json`。
- 方法约定：写入/检索 `POST`，列表 `GET`，更新 `PATCH`，删除 `DELETE`。不支持 HTTP。
- 成功响应的唯一公共字段是 `request_id`；失败响应包含 `code`、`message`、`request_id`。排障时请提供 `request_id`。

详见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) 与 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。RAM 子账号需先获得授权；建议 API Key 存环境变量、按应用拆分并定期轮转。

使用 Python SDK（`agentscope-runtime`）时设置服务地址环境变量（末尾不带 `/`）：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

## 接口目录

记忆管理（完整目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)）：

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

用户画像：

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| CreateProfileSchema | POST | `/profile_schemas` |
| ListProfileSchemas | GET | `/profile_schemas` |
| GetProfileSchema | GET | `/profile_schemas/{profile_schema_id}` |
| UpdateProfileSchema | PATCH | `/profile_schemas/{profile_schema_id}` |
| GetUserProfile | GET | `/profile_schemas/{profile_schema_id}/user_profile` |

## 记忆类型与抽取能力

- `memory_type` 取值 `observation`（事实记忆）或 `skill`（技能记忆）。写入时抽取哪一类由 `project_id` 对应的记忆规则决定。
- 传入 `profile_schema` 时额外抽取用户画像，画像结果通过 GetUserProfile 读取，不出现在记忆节点列表中。
- 多模态：`messages[].content` 可为字符串或数组（`type` 为 `text` / `image_url`）。**仅支持多模态能力的项目会解析图片**，其他项目忽略图片。
- 工具消息：`messages[].tool_calls`（OpenAI 格式，`function.arguments` 必须是 JSON 字符串）与 `role=tool` + `tool_call_id` **仅用于 skill 抽取**，其他抽取类型会过滤工具消息。

## 关键参数

### 写入（AddMemory / AddMemoryAsync）

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `user_id` | 是 | 子用户 ID，记忆隔离维度 |
| `messages` / `custom_content` | 二选一 | 至少传一个；传 `custom_content` 时直接保存，不再基于 `messages` 抽取 |
| `memory_library_id` | 否 | 不传使用默认记忆库 |
| `project_id` | 否 | 二级隔离；异步接口中与 `project_ids` 互斥 |
| `project_ids` | 否 | 仅异步接口，最多 5 个，并行抽取；不能与 `custom_content` 同传 |
| `profile_schema` | 否 | 画像模板 ID，需要抽画像时传入 |
| `extract_mode` | 否 | `profile_only` 仅抽画像；同步接口下必须同时传 `profile_schema` 和 `messages` |
| `skill_name` / `skill_description` / `skill_tags` | 条件 | 异步接口中，项目为 skill 且传 `custom_content` 时三者必须同时传入 |
| `meta_data` | 否 | 自定义元信息 |

同步接口响应返回 `memory_nodes[]`，含 `memory_node_id`、`content`、`event`（`ADD`/`UPDATE`/`DELETE`）、`old_content`（仅 `UPDATE`）。异步接口返回 `event_id` 与 `events[]`，首次响应 `result` 为空。

> **注意**：[添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 的正文提到 `efficient` / `intelligent` 模式（`intelligent` 下同步接口可能超时），但其请求体参数表中并无 `extract_scene` 字段；`extract_scene` 实际定义在画像模板的创建/更新接口上。若需控制抽取场景，请通过画像模板配置，或改用异步接口。

### 检索（SearchMemory）

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `messages` | 必填 | 查询用对话消息 |
| `user_id` | 必填 | 记忆隔离维度 |
| `project_id` / `project_ids` | — | 互斥 |
| `top_k` | `10` | 最大召回数量 |
| `min_score` | `0.3` | 分数阈值，**仅 `plan_version=pro` 生效** |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill` |
| `plan_version` | `pro` | `pro` / `lite`，不区分大小写，传其他值报错 |

响应中每个节点带 `score`，并回显本次生效的 `plan_version`。检索 skill 记忆需显式传 `memory_types: ["skill"]`。

### 异步事件（GetEvent）

`events[].status`：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNRECORDED`；`resource_type`：`observation`、`skill`、`user_profile`、`custom_observation`、`custom_skill`。`result[]` 中 `content` 在 `ADD`/`UPDATE` 时为新内容、`DELETE` 时为旧内容；`user_profile` 结果不返回 `memory_node_id`，但返回属性 `name`。状态为 `PENDING`/`RUNNING` 时需轮询重查，参见 [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md)。

### 画像模板

- 创建：`name`（≤32 字符）、`attributes`（非空数组，元素含 `name`、可选 `description`）必填；`plan_version`（`pro`/`lite`）、`extract_scene`（`efficient`/`intelligent`，默认 `efficient`）可选。
- 更新：请求体至少包含 `name`、`description`、`plan_version`、`extract_scene`、`attributes_operations` 之一。属性变更用 `attributes_operations`：`op=add` 需 `name`；`op=update`/`delete` 需 `attribute_id`；`default_value` 仅 `update` 可改。修改 `plan_version` 只影响新写入的记忆。
- 读取画像：GetUserProfile 需 `profile_schema_id`（Path）+ `user_id`（Query）。

> **注意**：画像抽取是异步过程，AddMemory 返回成功后首次 GetUserProfile 可能属性值为空，需按重试策略再查；若持续为空，确认写入时传入了**相同的** `profile_schema`（未传则不触发抽取）。另外 GetProfileSchema 返回属性字段名为 `attribute_id`，而 GetUserProfile 返回的是 `id`，解析时勿混用。

## 使用方式

### 典型流程

1. 获取 API Key 与业务空间专属域名。
2. （可选）CreateProfileSchema 定义画像字段，拿到 `profile_schema_id`。
3. 写入：优先 AddMemoryAsync（支持多项目并行、skill 与画像抽取）→ 轮询 GetEvent 直到 `SUCCEEDED`。
4. 检索：SearchMemory 按 `user_id` + `project_id` 召回，注入到 Agent 上下文。
5. 维护：ListMemory / GetMemoryNode 查看，UpdateMemory 修正，DeleteMemory 清理。
6. 画像：GetUserProfile 读取结构化属性。

### 同步写入示例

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

### 异步写入 + 轮询

```bash
curl --location '.../api/v2/apps/memory/add-async' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "memory_library_id": "memory_library_001",
    "project_ids": ["project_001"],
    "user_id": "user_001",
    "messages": [{"role": "user", "content": "每天上午11点提醒我点外卖。"}]
  }'
# 取响应中的 event_id
curl '.../api/v2/apps/memory/events/{event_id}' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### Python SDK

```python
from agentscope_runtime.tools.modelstudio_memory import (
    SearchMemory, SearchMemoryInput, Message,
)
import asyncio

async def main():
    search = SearchMemory()
    try:
        result = await search.arun(SearchMemoryInput(
            user_id="user_001",
            messages=[Message(role="user", content="我需要做什么？")],
            top_k=10,
            min_score=0.6,
        ))
        for node in result.memory_nodes:
            print(node.content)
    finally:
        await search.close()

asyncio.run(main())
```

SDK 工具类与接口一一对应（`AddMemory`、`ListMemory`、`UpdateMemory`、`DeleteMemory`、`CreateProfileSchema`、`GetUserProfile` 等），使用后务必 `await close()` 释放连接。

> **注意**：[更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) 的 Python 示例传入了 `user_id`，但 HTTP 请求体参数表中并无该字段；以 HTTP 参数表为准，`custom_content` 为唯一必填项，skill 节点还需同时传 `skill_name`、`skill_description`、`skill_tags`。

## 分页、错误与重试

- 列表接口统一使用 `page_num`（从 1 开始，默认 1）、`page_size`（默认 10），响应回显 `total`。
- 错误码与建议（详见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)）：

| 状态码 | 含义 | 处理 |
| --- | --- | --- |
| 400 | 参数错误 | 校对参数，不重试 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 确认 API Key 所属业务空间已开通记忆服务且账号有权限 |
| 404 | 资源不存在 | 校对 ID |
| 429 | 限流 | 1s/2s/4s 指数退避重试 |
| 500 | 服务内部错误 | 1s/2s/4s 重试，最多 3 次 |

## 限制与注意事项

- **限流（阿里云账号级）**：全部接口合计 ≤ 3000 QPM；`add` 120 QPM；`search` 300 QPM。扩容需提交工单。
- **计费**：记忆库将于 **2026 年 8 月 20 日 10:00（北京时间）** 商业化计费。Add 与 Search 区分 **Pro / Lite**：Add 的版本对应不同质量的抽取模型，Search 的版本决定是否开启 Rerank。

> **注意**：[概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) 只给出不含具体时刻的商业化日期，且 AddMemory/AddMemoryAsync 的请求参数表未列出 `plan_version`（仅 SearchMemory 与画像模板接口显式支持）。Add 侧如何指定 Pro/Lite 需以计费说明与控制台配置为准。

- 生成的记忆片段与用户画像**暂无失效日期**，需自行通过 Update/Delete 治理。
- `custom_content` 与抽取互斥：传入后直接保存原文，不再从 `messages` 抽取；异步接口下不能与 `project_ids` 同传。
- `project_id` 与 `project_ids` 互斥；`project_ids` 最多 5 个。
- 同步 AddMemory 在 `intelligent` 场景下可能超时，官方主推异步接口。
- UpdateMemory 的 `meta_data` 为**增量更新**，未指定的键保持不变。

> **注意**：删除语义在文档间不一致——[删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) 声明「删除后不可恢复、操作不可逆」，而 [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) 将 `status=delete` 描述为软删除标记且「历史仍可查询」。生产环境请按不可恢复处理，不要依赖删除后仍能读取节点。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)


