# long term memory new

长期记忆（记忆库）API 提供对话记忆的写入、检索、管理与用户画像抽取能力，帮助应用在多轮会话中持久化用户事实与技能信息。全部接口通过业务空间专属域名以 HTTPS + JSON 方式调用，支持同步/异步写入、语义检索及画像模板管理。本文汇总接入方式、核心接口参数与使用限制，完整接口目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

## 功能概览

记忆节点分为两类：

- **事实记忆（observation）**：从对话中抽取的用户事实，如日程、偏好。
- **技能记忆（skill）**：从工具调用消息中抽取的执行流程，含名称、描述、标签。

写入时抽取哪一类由 `project_id` 对应的记忆规则决定；传入 `profile_schema` 时额外抽取**用户画像**，画像通过独立接口读取。

| 分类 | 接口 | 方法与路径 |
| --- | --- | --- |
| 记忆管理 | AddMemory | POST `/add` |
| | AddMemoryAsync | POST `/add-async` |
| | GetEvent | GET `/events/{event_id}` |
| | ListMemory | GET `/memory_nodes` |
| | SearchMemory | POST `/memory_nodes/search` |
| | GetMemoryNode | GET `/memory_nodes/{memory_node_id}` |
| | GetSkillExport | GET `/skill/export/{memory_node_id}` |
| | UpdateMemory | PATCH `/memory_nodes/{memory_node_id}` |
| | DeleteMemory | DELETE `/memory_nodes/{memory_node_id}` |
| 用户画像 | CreateProfileSchema | POST `/profile_schemas` |
| | ListProfileSchemas | GET `/profile_schemas` |
| | GetProfileSchema | GET `/profile_schemas/{profile_schema_id}` |
| | UpdateProfileSchema | PATCH `/profile_schemas/{profile_schema_id}` |
| | GetUserProfile | GET `/profile_schemas/{profile_schema_id}/user_profile` |

## 接入与鉴权

服务地址（详见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)）：

```text
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

- `{WorkspaceId}` 为业务空间 ID（形如 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」页复制 API Host 获取。域名仅接受该业务空间所属的 API Key。
- 请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`；含请求体的接口需设置 `Content-Type: application/json`。
- 仅支持 HTTPS；RAM 子账号需授权后调用。API Key 建议存环境变量、按应用拆分并定期轮转，参见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

Python SDK 使用 `agentscope-runtime` 包，通过环境变量指定服务地址（末尾不带 `/`）：

```bash
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

## 写入记忆

### 同步 vs 异步

- **AddMemory（`/add`）**：同步返回抽取结果（`memory_nodes`，含 `event`：ADD/UPDATE/DELETE）。适合 `efficient` 模式下实时性要求高的场景。
- **AddMemoryAsync（`/add-async`）**：立即返回 `event_id`，通过 GetEvent 轮询状态（`PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`UNRECORDED`）。支持多项目并行抽取（`project_ids` 最多 5 个）、技能与画像抽取。**当前主推异步接口**。

> **注意**：[添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 明确指出同步接口在 `intelligent` 模式下可能超时，对实时性无强需求时应优先使用 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `messages` / `custom_content` | 二选一，至少传一个。`custom_content` 直接保存原文，不再抽取 |
| `messages[].role` | `user` / `assistant` / `tool`；工具消息仅用于 skill 抽取，其他类型会过滤 |
| `messages[].content` | 文本字符串或多模态数组（`text` / `image_url`），仅多模态项目解析图片 |
| `messages[].tool_calls` | OpenAI 格式；`function.arguments` 必须是 JSON 字符串而非对象 |
| `user_id` | 必填，记忆隔离维度 |
| `memory_library_id` | 可选，不传使用默认记忆库 |
| `project_id` / `project_ids` | 二级隔离；两者互斥，`project_ids` 不能与 `custom_content` 同传（仅异步接口支持 `project_ids`） |
| `profile_schema` | 画像模板 ID，传入才触发画像抽取 |
| `extract_mode` | `profile_only` 表示仅抽画像，须同时传 `profile_schema` 和 `messages` |
| `skill_name` / `skill_description` / `skill_tags` | skill 项目 + `custom_content` 时三者必须同时传入（异步接口） |
| `meta_data` | 自定义元信息 |

示例（cURL）：

```bash
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "每天上午11点提醒我点外卖。"},
      {"role": "assistant", "content": "没问题。"}
    ]
  }'
```

## 检索与管理

**SearchMemory（`/memory_nodes/search`）** 基于对话消息做语义相似度检索，参数详见 [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `messages`、`user_id` | — | 必填 |
| `top_k` | 10 | 最大召回数量 |
| `min_score` | 0.3 | 分数阈值，**仅 `plan_version=pro` 时生效** |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill`；默认不检索技能记忆 |
| `plan_version` | `pro` | `pro` / `lite`，不区分大小写，其他值报错 |
| `project_id` / `project_ids` | — | 互斥 |

其余管理接口：

- **ListMemory**：按 `user_id`（必填）分页列出节点，可按 `memory_library_id`、`project_id` 筛选；`page_num` 从 1 起，`page_size` 默认 10。
- **GetMemoryNode**：查询单节点详情。`status` 为 `valid` 或 `delete`（软删除标记，历史仍可查询）。
- **GetSkillExport**：导出 skill 节点，额外返回 `skill_name`、`skill_description`、`skill_tags`。
- **UpdateMemory**：PATCH 更新 `custom_content`；`meta_data` 增量更新；skill 节点须同时传三个 skill 字段。
- **DeleteMemory**：删除节点，操作不可逆。

> **注意**：[删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) 声明"删除后不可恢复"，而 [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) 中 `status=delete` 被描述为"软删除标记，历史仍可查询"。两处表述存在差异，建议按不可恢复处理，删除前谨慎确认。

## 用户画像

典型流程：CreateProfileSchema 定义字段 → AddMemory/AddMemoryAsync 传入 `profile_schema` 触发抽取 → GetUserProfile 读取属性值。

- **创建模板**：`name`（≤32 字符）与 `attributes`（非空数组，每项含 `name`、可选 `description`）必填；`extract_scene` 可选 `efficient`（默认）/ `intelligent`；`plan_version` 可选 `pro` / `lite`。
- **更新模板**：请求体至少含 `name`、`description`、`plan_version`、`extract_scene`、`attributes_operations` 之一。属性操作 `op` 支持 `add`（须传 `name`）、`update` / `delete`（须传 `attribute_id`）。修改 `plan_version` 只影响新写入的记忆。
- **获取画像**：`user_id` 必填。画像提取是异步过程，首次查询可能为空，需按重试策略再次查询；若始终为空，确认写入时传入了相同的 `profile_schema`。

## 计费版本（Pro / Lite）

记忆库将于 **2026 年 8 月 20 日 10:00（北京时间）** 正式商业化计费。Add 与 Search 均区分版本：

- **Add**：版本对应不同质量的记忆抽取模型。
- **Search**：`pro` 开启 Rerank 并支持 `min_score` 过滤；`lite` 不使用 `min_score`。

> **注意**：AddMemory / AddMemoryAsync 的请求参数表中未列出 `plan_version` 字段，写入侧的版本控制方式请以计费说明与控制台配置为准；Search 与画像模板接口则显式支持该参数。

## 错误处理与限流

失败响应包含 `code`、`message`、`request_id`，排障时请提供 `request_id`。重试策略（详见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)）：

| 状态码 | 含义 | 处理 |
| --- | --- | --- |
| 400 / 401 / 403 / 404 | 参数 / 鉴权 / 权限 / 资源错误 | 不重试，校对请求 |
| 429 | 限流 | 1s/2s/4s 指数退避重试 |
| 5xx | 服务内部错误 | 指数退避，最多 3 次 |

限流为阿里云账号级别：

| 范围 | 限额 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| add 接口 | 120 QPM |
| search 接口 | 300 QPM |

如需扩容，提交工单申请。

## 限制与注意事项

- 生成的记忆片段与用户画像**暂无失效日期**，需自行管理生命周期。
- 多模态图片仅在支持多模态能力的项目中被解析，其他项目忽略图片内容。
- 工具消息（`role=tool` 及 `tool_calls`）仅参与 skill 抽取。
- `custom_content` 与 `messages` 抽取互斥：传入 `custom_content` 后不再基于对话抽取。
- 业务空间专属域名与 API Key 必须属于同一业务空间，否则返回 403。

## 来源文档

- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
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


