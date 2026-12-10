# long term memory new

长期记忆（记忆库）是百炼平台提供的记忆存储与检索服务，可将对话或自定义内容抽取为结构化的记忆节点（事实记忆 `observation`、技能记忆 `skill`），并按用户画像模板抽取用户属性。全部接口通过业务空间专属域名以 HTTPS + JSON 方式提供，支持 cURL 直调和 Python SDK（`agentscope-runtime`）。本页汇总接口目录、关键参数、调用流程与限制，细节以各接口原文为准。

## 功能与接口总览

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
| GetSkillExport | GET | `/skill/export/{memory_node_id}` | 导出 skill 节点（名称/描述/标签） |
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

记忆节点抽取为 `observation` 还是 `skill`，由 `project_id` 对应的记忆规则决定；传入 `profile_schema` 时额外抽取画像，画像只能通过画像接口读取。

## 接入准备

协议与服务地址见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)，鉴权见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

- **Base URL**：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，`{WorkspaceId}` 形如 `llm-xxxxxxxxxxxx`，在业务空间管理页复制 **API Host** 获取。域名仅接受该业务空间所属的 API Key。
- **鉴权**：Header `Authorization: Bearer $DASHSCOPE_API_KEY`（`sk-` 开头）。主账号可直接调用，RAM 子账号需授权。
- **Content-Type**：含请求体的接口必填 `application/json`；仅 HTTPS，UTF-8。
- **SDK**：设置环境变量 `MEMORY_SERVICE_ENDPOINT` 为服务地址（末尾不带 `/`）。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

成功响应的公共字段只有 `request_id`；失败响应包含 `code`、`message`、`request_id`。排障时请提供 `request_id`。

## 关键参数

### 写入（AddMemory / AddMemoryAsync）

| 参数 | 必填性 | 说明 |
| --- | --- | --- |
| `user_id` | 必填 | 子用户 ID，记忆隔离维度 |
| `messages` / `custom_content` | 二选一 | 至少传一个；传 `custom_content` 时直接保存，不再基于 `messages` 抽取 |
| `memory_library_id` | 可选 | 不传使用默认记忆库 |
| `project_id` | 可选 | 二级隔离；决定抽取 observation 还是 skill |
| `project_ids` | 可选（仅异步） | 多项目并行抽取，最多 5 个，与 `project_id` 互斥，且不能与 `custom_content` 同传 |
| `profile_schema` | 可选 | 画像模板 ID，传入才触发画像抽取 |
| `extract_mode` | 可选 | `profile_only` 表示仅抽取画像 |
| `skill_name` / `skill_description` / `skill_tags` | 条件必填（仅异步） | skill 项目 + `custom_content` 时三者必须同时传入 |
| `meta_data` | 可选 | 自定义元信息 |

`messages[].role` 支持 `user`、`assistant`、`tool`；`content` 可为字符串或多模态数组（`type` 为 `text` / `image_url`），**仅支持多模态能力的项目会解析图片**。`tool_calls` 采用 OpenAI 格式，`function.arguments` 必须是 JSON 字符串；工具消息仅用于 skill 抽取，其他抽取类型会过滤。

### 检索（SearchMemory）

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `messages` | 必填 | 查询用对话消息 |
| `user_id` | 必填 | 隔离维度 |
| `project_id` / `project_ids` | — | 互斥 |
| `top_k` | `10` | 最大召回数量 |
| `min_score` | `0.3` | 分数阈值，**仅 `plan_version=pro` 生效** |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill` |
| `plan_version` | `pro` | `pro` / `lite`，不区分大小写，传其他值报错 |

响应中每个节点带 `score`、`memory_type`、`status`、`timestamp`、`meta_data` 等字段，详见 [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)。

### 画像模板（CreateProfileSchema / UpdateProfileSchema）

- `name` 必填，最多 32 字符；`attributes` 必填且不能为空数组，元素含 `name`（必填）、`description`。
- `extract_scene`：`efficient`（默认）或 `intelligent`。
- `plan_version`：`pro` 或 `lite`。
- 更新时请求体至少包含 `name`、`description`、`plan_version`、`extract_scene`、`attributes_operations` 之一；`attributes_operations[].op` 为 `add`（需 `name`）、`update`（需 `attribute_id`）、`delete`（需 `attribute_id`）。

## 使用方式

### 1. 写入记忆

推荐异步写入，见 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)：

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

响应返回 `event_id` 与 `events` 列表（首次 `result` 为空）。随后轮询 `GET /events/{event_id}`：

- `status`：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNRECORDED`；前两者需稍后重查。
- `resource_type`：`observation`、`skill`、`user_profile`、`custom_observation`、`custom_skill`。
- `result[].event`：`ADD` / `UPDATE` / `DELETE`；`UPDATE` 时附 `old_content`；`user_profile` 结果不返回 `memory_node_id`，但返回属性 `name`。

同步写入 `POST /add` 直接在 `memory_nodes` 中返回变更节点（含 `event`、`old_content`），适合 `efficient` 模式下实时性要求高的场景。

### 2. 检索与管理

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "user_id": "user_001",
    "project_ids": ["project_001"],
    "messages": [{"role": "user", "content": "明天上午十一点我有什么日程安排？"}],
    "top_k": 10,
    "min_score": 0.3,
    "memory_types": ["observation"],
    "plan_version": "pro"
  }'
```

- 列举：`GET /memory_nodes?user_id=...&page_num=1&page_size=10`，可按 `memory_library_id`、`project_id` 过滤，返回 `total`。
- 更新：`PATCH /memory_nodes/{id}`，`custom_content` 必填；`meta_data` 为增量更新，未指定的键保持不变；skill 节点必须同时传 `skill_name`、`skill_description`、`skill_tags`。
- 删除：`DELETE /memory_nodes/{id}?memory_library_id=...`。
- skill 导出：`GET /skill/export/{id}`，返回技能执行流程（`content`）与名称、描述、标签。

Python SDK 统一采用 `await tool.arun(Input(...))` 形式，用完在 `finally` 中 `await tool.close()`：

```python
from agentscope_runtime.tools.modelstudio_memory import SearchMemory, SearchMemoryInput, Message
import asyncio

async def main():
    search_memory = SearchMemory()
    try:
        result = await search_memory.arun(SearchMemoryInput(
            user_id="user_001",
            messages=[Message(role="user", content="我需要做什么？")],
            top_k=10,
        ))
        for node in result.memory_nodes:
            print(node.content)
    finally:
        await search_memory.close()

asyncio.run(main())
```

### 3. 用户画像流程

1. `POST /profile_schemas` 创建模板，拿到 `profile_schema_id`。
2. 调用 AddMemory / AddMemoryAsync 时传入相同的 `profile_schema`（否则不触发画像抽取）。
3. `GET /profile_schemas/{id}/user_profile?user_id=...` 读取属性值。画像抽取为异步过程，首次查询可能为空，需按重试策略再查，详见 [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md)。

## 限制与注意事项

**限流（阿里云账号级别）**

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/memory_nodes/search` | 300 QPM |

需扩容请提交工单。生成的记忆片段与用户画像暂无失效日期。

**错误与重试**（见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)）

| 状态码 | 含义 | 处理 |
| --- | --- | --- |
| 400 | 参数错误 | 校对参数，不重试 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 检查 API Key 所属业务空间是否开通记忆服务及账号权限 |
| 404 | 资源不存在 | 校对 ID |
| 429 | 限流 | 1s/2s/4s 指数退避 |
| 500 | 内部错误 | 1s/2s/4s，最多 3 次 |

**其他约束**

- `project_id` 与 `project_ids` 互斥；`project_ids` 最多 5 个且不能与 `custom_content` 同传。
- `extract_mode=profile_only` 时必须同时传 `profile_schema` 和 `messages`。
- 多模态图片仅在支持多模态能力的项目中被解析，其他项目忽略图片。
- 修改画像模板的 `plan_version` 只影响新写入的记忆，已写入记忆不受影响。
- API Key 为账号级凭证，使用环境变量存储、按应用拆分并定期轮转，不要提交到代码仓库。

> **注意**：[添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 明确「当前主推异步添加记忆」，同步 `/add` 在 `intelligent` 模式下可能超时。新集成请优先使用 `/add-async` + `GetEvent`，仅在 `efficient` 模式且强实时需求下使用同步接口。

> **注意**：关于删除语义存在表述差异——DeleteMemory 文档警告「删除操作不可逆」，而 GetMemoryNode 文档说明 `status=delete` 为软删除标记且「历史仍可查询」。业务上应按不可恢复处理，不要依赖删除后仍能读取节点。

> **注意**：UpdateMemory / DeleteMemory 的 HTTP 参数表中未列出 `user_id`，但对应 Python SDK 示例传入了 `user_id`。以 HTTP 参数表为准构造 REST 请求，SDK 侧参数请对照所用 `agentscope-runtime` 版本。

> **注意**：记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。Add 与 Search 区分 **Pro** / **Lite**：Add 的版本对应不同质量的记忆抽取模型，Search 的版本决定是否开启 Rerank（`min_score` 仅 Pro 生效）。SearchMemory 的 `plan_version` 默认为 `pro`，成本敏感的调用需显式传 `lite`。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)


