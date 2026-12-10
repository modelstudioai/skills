# long term memory new

长期记忆（记忆库）API 提供对对话内容的自动抽取、语义检索、记忆节点管理和用户画像提取能力。开发者可通过 REST API 或 Python SDK（`agentscope-runtime`）将用户交互中的关键信息持久化为结构化记忆，并在后续对话中召回，实现跨会话的个性化上下文。本文档汇总了接口总览、核心参数、调用方式及使用限制。

---

## 功能概览

记忆库支持两大类功能：

- **记忆管理**：写入对话或自定义内容，系统自动抽取为事实记忆（`observation`）或技能记忆（`skill`），并支持增删改查和语义检索。
- **用户画像**：定义画像模板（schema），在写入记忆时同步提取用户属性（如年龄、职业、偏好），通过独立接口读取。

完整接口目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

### 记忆类型

| 类型 | `memory_type` 值 | 说明 |
|------|------------------|------|
| 事实记忆 | `observation` | 从对话中提取的用户事实、偏好、日程等 |
| 技能记忆 | `skill` | 从工具调用链中提取的可复用执行流程 |

写入时抽取哪一类由 `project_id` 对应的记忆规则决定；传入 `profile_schema` 时额外触发用户画像抽取。

---

## 服务地址与认证

### Base URL

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

`{WorkspaceId}` 为业务空间 ID（格式 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」页面的 **API Host** 列获取。详见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)。

### 认证

所有请求通过 Header 携带 API Key：

```
Authorization: Bearer $DASHSCOPE_API_KEY
```

API Key 以 `sk-` 开头，须属于同一业务空间。建议通过环境变量存储，不要提交到代码仓库。详见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

### Python SDK 配置

```bash
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

SDK 包名为 `agentscope-runtime`，各接口对应独立的 Tool 类（如 `AddMemory`、`SearchMemory`）。

---

## 核心接口

### 写入记忆

| 接口 | 方法 | 路径 | 适用场景 |
|------|------|------|----------|
| AddMemory | POST | `/add` | 同步写入，响应直接返回抽取结果 |
| AddMemoryAsync | POST | `/add-async` | 异步写入，返回 `event_id`，通过 GetEvent 轮询结果 |

> **注意**：当前主推异步接口。同步接口在 `intelligent` 模式下可能超时，仅适合 `efficient` 模式下对实时性要求较高的场景。

#### 关键请求参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 子用户 ID，用于记忆隔离 |
| `messages` | 二选一 | 对话消息列表，支持 `user`/`assistant`/`tool` 角色 |
| `custom_content` | 二选一 | 自定义文本，传入后直接保存，不再基于 messages 抽取 |
| `memory_library_id` | 否 | 记忆库 ID，不传使用默认库 |
| `project_id` | 否 | 项目 ID，二级隔离 |
| `project_ids` | 否 | 多项目并行抽取（仅异步），最多 5 个，与 `project_id` 互斥 |
| `profile_schema` | 否 | 画像模板 ID，传入后触发画像提取 |
| `extract_mode` | 否 | `profile_only` 表示仅抽取画像 |
| `meta_data` | 否 | 自定义元信息（object） |

`messages` 支持多模态内容数组（`text` + `image_url`），但仅支持多模态能力的项目会解析图片。工具消息（`role: tool`）仅用于 skill 抽取，其他类型会过滤。

详细参数与示例见 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 和 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)。

#### 同步写入示例

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "每天上午11点提醒我点外卖。"},
      {"role": "assistant", "content": "没问题。"}
    ]
  }'
```

响应中 `memory_nodes[].event` 标识变更类型：`ADD`、`UPDATE` 或 `DELETE`。

### 检索记忆

| 接口 | 方法 | 路径 |
|------|------|------|
| SearchMemory | POST | `/memory_nodes/search` |

#### 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `messages` | — | 查询对话（必填） |
| `user_id` | — | 子用户 ID（必填） |
| `top_k` | 10 | 最大召回数量 |
| `min_score` | 0.3 | 最小分数阈值，仅 `pro` 计划生效 |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill` |
| `plan_version` | `pro` | `pro` 开启 Rerank；`lite` 不开启 |
| `project_id` / `project_ids` | — | 项目级筛选，二者互斥 |

> **注意**：`min_score` 参数仅在 `plan_version=pro` 时生效，`lite` 计划忽略该参数。默认搜索仅检索事实记忆，如需检索技能记忆须显式传入 `memory_types: ["skill"]` 或 `["observation", "skill"]`。

### 其他记忆操作

| 操作 | 方法 | 路径 |
|------|------|------|
| 列出记忆 | GET | `/memory_nodes?user_id=...` |
| 查询节点 | GET | `/memory_nodes/{memory_node_id}` |
| 更新节点 | PATCH | `/memory_nodes/{memory_node_id}` |
| 删除节点 | DELETE | `/memory_nodes/{memory_node_id}` |
| 导出技能 | GET | `/skill/export/{memory_node_id}` |
| 查询事件 | GET | `/events/{event_id}` |

- **更新**：`meta_data` 为增量更新，未指定的键保持不变。skill 类型节点更新时必须同时传入 `skill_name`、`skill_description`、`skill_tags`。
- **删除**：操作不可逆。节点状态变为 `delete`（软删除标记），历史仍可查询。
- **异步事件状态**：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` / `UNRECORDED`。

---

## 用户画像

画像流程：创建模板 → 写入记忆时传入 `profile_schema` → 查询画像结果。

### 画像模板管理

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建模板 | POST | `/profile_schemas` |
| 列出模板 | GET | `/profile_schemas` |
| 获取模板 | GET | `/profile_schemas/{profile_schema_id}` |
| 更新模板 | PATCH | `/profile_schemas/{profile_schema_id}` |
| 获取用户画像 | GET | `/profile_schemas/{profile_schema_id}/user_profile?user_id=...` |

创建模板时核心参数：

- `name`（必填，≤32 字符）
- `attributes`（必填，非空数组）：每项含 `name` 和可选 `description`
- `extract_scene`：`efficient`（默认）或 `intelligent`
- `plan_version`：`pro` 或 `lite`

更新模板支持 `attributes_operations` 数组，操作类型为 `add`/`update`/`delete`。修改 `plan_version` 后仅影响新写入的记忆，已有记忆不受影响。

> **注意**：画像提取为异步过程。调用 AddMemory 后首次查询 GetUserProfile 可能返回空值，需按业务重试策略再次查询。若始终为空，请确认写入时传入了相同的 `profile_schema`。

---

## 计费版本（Pro / Lite）

记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。

| 维度 | Pro | Lite |
|------|-----|------|
| Add（写入） | 高质量记忆抽取模型 | 轻量抽取模型 |
| Search（检索） | 开启 Rerank，支持 `min_score` 过滤 | 不开启 Rerank，忽略 `min_score` |

`plan_version` 不区分大小写，传入其他值会报错。

---

## 使用限制

### 限流（阿里云账号级别）

| 范围 | 限额 |
|------|------|
| 全部接口合计 | 3000 QPM |
| `/add` 接口 | 120 QPM |
| `/memory_nodes/search` 接口 | 300 QPM |

如需扩容，提交工单申请。

### 其他约束

- 生成的记忆片段与用户画像**暂无失效日期**。
- `project_ids` 最多 5 个，且不能与 `custom_content` 同时传入。
- `custom_content` 与 `messages` 至少传入一个；传入 `custom_content` 后不再基于 messages 抽取。
- 业务空间专属域名仅支持该空间所属的 API Key 调用。
- 全部接口仅支持 HTTPS，不支持 HTTP。

---

## 错误处理

| HTTP 状态码 | 含义 | 建议 |
|-------------|------|------|
| 400 | 参数错误 | 校对请求体 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 确认业务空间已开通记忆服务 |
| 404 | 资源不存在 | 校对 ID |
| 429 | 限流 | 指数退避重试（1s/2s/4s） |
| 500 | 内部错误 | 最多重试 3 次，持续失败联系支持 |

每个响应均包含 `request_id`，排障时请附上该 ID。

---

## 典型调用流程

```
1. 获取 API Key + WorkspaceId
2. （可选）CreateProfileSchema 创建画像模板
3. AddMemoryAsync 写入对话 → 获得 event_id
4. GetEvent 轮询至 SUCCEEDED → 获取抽取结果
5. SearchMemory 语义检索相关记忆
6. （可选）GetUserProfile 读取画像属性
7. UpdateMemory / DeleteMemory 维护记忆
```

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
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)


