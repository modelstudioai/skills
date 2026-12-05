# long term memory new

长期记忆（记忆库）是百炼平台提供的记忆存储与检索服务，可将对话内容自动抽取为结构化记忆节点，并支持用户画像提取。开发者通过 REST API 或 Python SDK（`agentscope-runtime`）以编程方式写入、检索和管理记忆，实现跨会话的上下文持久化。本文档汇总了新版长期记忆 API 的核心接口、关键参数和使用限制。

## 服务地址与认证

所有接口通过业务空间专属域名提供服务：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

`{WorkspaceId}` 格式为 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」页面的 **API Host** 列获取。认证方式为请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 须属于同一业务空间。详见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

协议约定：仅支持 HTTPS；请求体和响应体均为 JSON（UTF-8）；写入/检索用 POST，列表查询用 GET，更新用 PATCH，删除用 DELETE。

使用 Python SDK 时，设置环境变量：

```bash
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

## 核心功能与接口一览

### 记忆管理

记忆节点分为两种类型：**事实记忆**（`observation`）和**技能记忆**（`skill`），由 `project_id` 对应的记忆规则决定抽取类型。完整接口目录参见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| AddMemory | POST | `/add` | 同步添加记忆，直接返回抽取结果 |
| AddMemoryAsync | POST | `/add-async` | 异步提交抽取任务，返回事件 ID |
| GetEvent | GET | `/events/{event_id}` | 查询异步任务状态与结果 |
| ListMemory | GET | `/memory_nodes` | 分页列出记忆节点 |
| SearchMemory | POST | `/memory_nodes/search` | 语义相似度检索 |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` | 获取单个节点详情 |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` | 导出技能记忆（含名称、描述、标签） |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` | 更新节点内容 |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` | 删除节点（不可逆） |

### 用户画像

通过画像模板定义需要提取的用户属性字段，写入记忆时传入 `profile_schema` 即可触发画像抽取。

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateProfileSchema | POST | `/profile_schemas` | 创建画像模板 |
| ListProfileSchemas | GET | `/profile_schemas` | 分页列出模板 |
| GetProfileSchema | GET | `/profile_schemas/{id}` | 获取模板详情 |
| UpdateProfileSchema | PATCH | `/profile_schemas/{id}` | 更新模板（支持增删改属性） |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` | 获取用户已提取的画像属性值 |

## 关键参数说明

### 写入记忆（AddMemory / AddMemoryAsync）

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 子用户 ID，用于记忆隔离 |
| `messages` | 二选一 | 对话消息列表，支持 `user`/`assistant`/`tool` 角色，支持多模态内容 |
| `custom_content` | 二选一 | 自定义文本，传入后直接保存不再抽取 |
| `memory_library_id` | 否 | 记忆库 ID，不传使用默认库 |
| `project_id` | 否 | 项目 ID，用于二级隔离 |
| `project_ids` | 否 | 多项目并行抽取（仅异步接口，最多 5 个，与 `project_id` 互斥） |
| `profile_schema` | 否 | 画像模板 ID，传入后额外抽取用户画像 |
| `extract_mode` | 否 | 设为 `profile_only` 时仅抽取画像 |
| `meta_data` | 否 | 自定义元信息 |

> **注意**：同步接口 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 当前主推异步版本。同步接口适合 `efficient` 模式下对实时性要求较高的场景，在 `intelligent` 模式下可能超时。异步接口通过 [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) 轮询获取结果，事件状态包括 `PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNRECORDED`。

### 搜索记忆（SearchMemory）

| 参数 | 必填 | 说明 |
|------|------|------|
| `messages` | 是 | 查询对话消息 |
| `user_id` | 是 | 子用户 ID |
| `top_k` | 否 | 最大召回数量，默认 10 |
| `min_score` | 否 | 最小分数阈值，默认 0.3，仅 `pro` 计划生效 |
| `memory_types` | 否 | 筛选类型，默认 `["observation"]`，可选 `skill` |
| `plan_version` | 否 | `pro`（默认，开启 Rerank）或 `lite` |
| `project_id` / `project_ids` | 否 | 项目级过滤，二者互斥 |

### 画像模板（CreateProfileSchema）

| 参数 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 模板名称，最多 32 字符 |
| `attributes` | 是 | 属性定义列表（`name` + `description`），不能为空数组 |
| `extract_scene` | 否 | `efficient`（默认）或 `intelligent` |
| `plan_version` | 否 | `pro` 或 `lite` |

更新模板时通过 `attributes_operations` 数组执行 `add`/`update`/`delete` 操作，修改 `plan_version` 仅影响新写入的记忆。

## 使用方式示例

### cURL 写入记忆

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

### Python SDK 检索记忆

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
            messages=[Message(role="user", content="我有什么日程？")],
            top_k=10,
            min_score=0.6
        ))
        for node in result.memory_nodes:
            print(f"[{node.score:.2f}] {node.content}")
    finally:
        await search.close()

asyncio.run(main())
```

### 典型工作流

1. **创建画像模板** → 获取 `profile_schema_id`
2. **写入记忆**（传入 `profile_schema`）→ 自动抽取事实记忆 + 用户画像
3. **检索记忆** → 将相关记忆注入 Agent 上下文
4. **获取画像** → 读取结构化的用户属性用于个性化响应

## 限制与注意事项

### 限流（阿里云账号级别）

| 范围 | 限制 |
|------|------|
| 全部接口合计 | ≤ 3000 QPM |
| add 接口 | 120 QPM |
| search 接口 | 300 QPM |

如需扩容请提交工单申请。

### 错误处理

失败响应包含 `code`、`message` 和 `request_id`。建议重试策略：429 限流按 1s/2s/4s 指数退避；5xx 最多重试 3 次；其他 4xx 不重试。排查问题时提供 `request_id`。

### 其他注意事项

- 生成的记忆片段与用户画像**暂无失效日期**。
- 删除记忆操作**不可逆**，节点状态变为 `delete`（软删除标记，历史仍可查询）。
- 画像提取为异步过程，首次调用 [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) 时属性值可能为空，需按业务重试策略再次查询。
- `custom_content` 与 `project_ids` 不能同时传入（异步接口）。
- 工具消息（`role: tool`）仅用于 skill 抽取，其他抽取类型会过滤。
- 多模态图片解析仅在支持多模态能力的项目中生效。

> **注意**：记忆库将于 **2026 年 8 月 20 日**正式商业化计费。Add 和 Search 调用区分 **Pro** 和 **Lite** 两个策略版本——Add 的版本对应不同质量的记忆抽取模型，Search 的版本决定是否开启 Rerank。当前处于免费期，建议提前评估用量。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)



