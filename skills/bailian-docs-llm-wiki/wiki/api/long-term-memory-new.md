# long term memory new

长期记忆（记忆库）是百炼平台提供的记忆存储与检索服务，通过 API 将对话或自定义内容抽取为结构化记忆节点，并支持基于语义的相似度检索和用户画像提取。本文档汇总了新版长期记忆 API 的核心接口、关键参数、使用方式及限制，供开发者快速集成参考。

---

## 功能概览

长期记忆 API 分为两大模块：

- **记忆管理**：写入、检索、更新、删除记忆节点，支持事实记忆（`observation`）和技能记忆（`skill`）两种类型。
- **用户画像**：定义画像模板（Schema），从对话中异步提取用户属性（如年龄、职业、偏好）。

完整接口目录见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

### 记忆类型

| 类型 | `memory_type` 值 | 说明 |
|------|------------------|------|
| 事实记忆 | `observation` | 从对话中提取的用户事实信息 |
| 技能记忆 | `skill` | 从工具调用消息中提取的可复用执行流程 |

写入时抽取哪一类由 `project_id` 对应的记忆规则决定；传入 `profile_schema` 时额外触发用户画像抽取。

---

## 接入准备

### 服务地址与认证

所有接口使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

- `{WorkspaceId}` 格式为 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」页面的 **API Host** 列获取。
- 认证方式：请求 Header 添加 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- API Key 须属于同一业务空间，以 `sk-` 开头。

详细鉴权流程见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

### Python SDK

使用 `agentscope-runtime` 包，设置环境变量即可：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

---

## 核心接口

### 写入记忆

| 接口 | 方法 | 路径 | 适用场景 |
|------|------|------|----------|
| AddMemory | POST | `/add` | 同步写入，响应直接返回抽取结果 |
| AddMemoryAsync | POST | `/add-async` | 异步写入，返回 `event_id`，通过 GetEvent 轮询结果 |

> **注意**：当前主推异步接口。同步接口在 `intelligent` 模式下可能超时，仅建议在 `efficient` 模式且对实时性要求高时使用。详见 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 和 [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)。

#### 关键请求参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 子用户 ID，用于记忆隔离 |
| `messages` | 二选一 | 对话消息列表，支持 `user`/`assistant`/`tool` 角色 |
| `custom_content` | 二选一 | 自定义文本，传入后直接保存不再抽取 |
| `memory_library_id` | 否 | 记忆库 ID，不传使用默认库 |
| `project_id` | 否 | 项目 ID，二级隔离 |
| `project_ids` | 否 | 多项目并行抽取（仅异步），最多 5 个，与 `project_id` 互斥 |
| `profile_schema` | 否 | 画像模板 ID，传入后触发画像抽取 |
| `extract_mode` | 否 | `profile_only` 表示仅抽取画像 |
| `meta_data` | 否 | 自定义元信息（object） |

`messages` 支持多模态内容数组（`text` + `image_url`），但仅支持多模态能力的项目会解析图片。工具消息（`role: tool`）仅用于 skill 抽取。

#### 异步任务状态

通过 `GET /events/{event_id}` 查询，状态流转：

```
PENDING → RUNNING → SUCCEEDED / FAILED
```

`UNRECORDED` 表示未记录。任务成功后 `result` 数组包含抽取的记忆节点变更（ADD/UPDATE/DELETE）。

### 检索记忆

**POST** `/memory_nodes/search`

基于语义相似度检索，返回与查询最相关的记忆节点。

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `messages` | — | 必填，查询对话 |
| `user_id` | — | 必填 |
| `top_k` | 10 | 最大召回数量 |
| `min_score` | 0.3 | 最小分数阈值，仅 `pro` 计划生效 |
| `memory_types` | `["observation"]` | 可选 `observation`、`skill` |
| `plan_version` | `pro` | `pro` 开启 Rerank；`lite` 不开启 |
| `project_id` / `project_ids` | — | 项目级过滤，二者互斥 |

响应中每个节点附带 `score` 字段表示相关性分数。

### 管理记忆

| 操作 | 方法 | 路径 |
|------|------|------|
| 列出记忆 | GET | `/memory_nodes?user_id=...&page_num=1&page_size=10` |
| 查询节点 | GET | `/memory_nodes/{memory_node_id}` |
| 更新节点 | PATCH | `/memory_nodes/{memory_node_id}` |
| 删除节点 | DELETE | `/memory_nodes/{memory_node_id}` |
| 导出技能 | GET | `/skill/export/{memory_node_id}` |

- 更新时 `meta_data` 为增量合并，未指定的键保持不变。
- 删除操作不可逆（软删除标记 `status: delete`，历史仍可查询）。
- skill 类型节点更新时必须同时传入 `skill_name`、`skill_description`、`skill_tags`。

### 用户画像

完整流程：创建模板 → 写入对话时传入 `profile_schema` → 查询画像。

| 接口 | 方法 | 路径 |
|------|------|------|
| CreateProfileSchema | POST | `/profile_schemas` |
| ListProfileSchemas | GET | `/profile_schemas` |
| GetProfileSchema | GET | `/profile_schemas/{id}` |
| UpdateProfileSchema | PATCH | `/profile_schemas/{id}` |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile?user_id=...` |

创建模板时定义 `attributes` 数组（name + description），支持 `extract_scene` 选择 `efficient`（默认）或 `intelligent`。

> **注意**：画像提取为异步过程，首次调用 GetUserProfile 可能返回空值，需按重试策略再次查询。若始终为空，请确认 AddMemory 时已传入相同的 `profile_schema`。

---

## 计费版本（Pro / Lite）

> **注意**：记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。

| 维度 | Pro | Lite |
|------|-----|------|
| Add 抽取模型 | 高质量模型 | 轻量模型 |
| Search Rerank | 开启 | 不开启 |
| `min_score` 过滤 | 生效 | 不生效 |

`plan_version` 不区分大小写，传入非法值会报错。画像模板也支持独立设置 `plan_version`，修改后仅影响新写入的记忆。

---

## 使用限制

| 维度 | 限制 |
|------|------|
| 全部接口总限流 | 3000 QPM（阿里云账号级） |
| Add 接口 | 120 QPM |
| Search 接口 | 300 QPM |
| 异步 `project_ids` | 最多 5 个 |
| 画像模板名称 | 最多 32 字符 |
| 记忆失效 | 暂无自动过期机制 |

如需扩容限流额度，请提交工单申请。

---

## 错误处理

| HTTP 状态码 | 含义 | 建议 |
|-------------|------|------|
| 400 | 参数错误 | 校对请求体 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 确认业务空间已开通记忆服务 |
| 429 | 限流 | 指数退避重试（1s/2s/4s） |
| 5xx | 服务错误 | 最多重试 3 次 |

每个响应均携带 `request_id`，排障时提供给技术支持可快速定位。详见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)。

---

## 快速示例

### 同步写入 + 检索（cURL）

```bash
# 写入
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "我每天早上9点需要喝水提醒"},
      {"role": "assistant", "content": "好的，已记录"}
    ]
  }'

# 检索
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user_001",
    "messages": [{"role": "user", "content": "我有什么日常提醒？"}],
    "top_k": 5,
    "plan_version": "pro"
  }'
```

### Python SDK 异步写入

```python
from agentscope_runtime.tools.modelstudio_memory import (
    AddMemory, AddMemoryInput, Message,
)
import asyncio

async def main():
    add = AddMemory()
    try:
        await add.arun(AddMemoryInput(
            user_id="user_001",
            messages=[
                Message(role="user", content="我喜欢简洁的技术文档"),
                Message(role="assistant", content="收到"),
            ]
        ))
    finally:
        await add.close()

asyncio.run(main())
```

---

## 注意事项

1. **协议**：仅支持 HTTPS，不支持 HTTP。
2. **互斥参数**：`custom_content` 不能与 `project_ids` 同时传入；`project_id` 与 `project_ids` 互斥。
3. **多模态**：图片解析仅在支持多模态能力的项目中生效，其他项目会忽略图片内容。
4. **API Key 安全**：不要提交到代码仓库，建议按应用拆分并定期轮转。
5. **分页**：列表接口 `page_num` 从 1 开始，默认 `page_size` 为 10。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)



