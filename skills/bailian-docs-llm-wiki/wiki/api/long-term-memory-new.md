# long term memory new

长期记忆（记忆库）是百炼平台提供的记忆管理服务，支持将对话或自定义内容抽取为结构化记忆节点，并提供语义检索、用户画像提取等能力。API 通过业务空间专属域名访问，支持事实记忆（observation）、技能记忆（skill）和用户画像三种类型，适用于需要跨会话持久化用户信息的 Agent 应用场景。

---

## 服务地址与认证

所有接口使用统一的 Base URL：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

`{WorkspaceId}` 为业务空间 ID（格式 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」页面的 **API Host** 列获取。详见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)。

认证方式为 Bearer Token，请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。API Key 须属于同一业务空间，以 `sk-` 开头。详见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

Python SDK 使用时设置环境变量：

```bash
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

---

## 核心功能与接口一览

### 记忆管理

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| AddMemory | POST | `/add` | 同步写入记忆，响应直接返回抽取结果 |
| AddMemoryAsync | POST | `/add-async` | 异步提交抽取任务，返回 event_id |
| GetEvent | GET | `/events/{event_id}` | 查询异步任务状态与结果 |
| ListMemory | GET | `/memory_nodes` | 分页列出记忆节点 |
| SearchMemory | POST | `/memory_nodes/search` | 语义相似度检索 |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` | 获取单个节点详情 |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` | 导出技能记忆 |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` | 更新节点内容 |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` | 删除节点（不可逆） |

完整接口目录参见 [长期记忆 API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

### 用户画像

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateProfileSchema | POST | `/profile_schemas` | 创建画像模板 |
| ListProfileSchemas | GET | `/profile_schemas` | 列出全部模板 |
| GetProfileSchema | GET | `/profile_schemas/{id}` | 获取模板详情 |
| UpdateProfileSchema | PATCH | `/profile_schemas/{id}` | 更新模板 |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` | 获取用户画像属性值 |

---

## 关键参数说明

### 写入记忆（AddMemory / AddMemoryAsync）

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 子用户 ID，用于记忆隔离 |
| `messages` | 二选一 | 对话消息列表，支持多模态（text / image_url） |
| `custom_content` | 二选一 | 自定义文本，传入后直接保存不再抽取 |
| `memory_library_id` | 否 | 记忆库 ID，不传使用默认库 |
| `project_id` | 否 | 项目 ID，二级隔离；决定抽取 observation 还是 skill |
| `project_ids` | 否 | 多项目并行抽取（仅异步接口，最多 5 个，与 project_id 互斥） |
| `profile_schema` | 否 | 画像模板 ID，传入时额外抽取用户画像 |
| `extract_mode` | 否 | `profile_only` 表示仅抽取画像 |
| `meta_data` | 否 | 自定义元信息（object） |

> **注意**：同步接口（AddMemory）当前主推异步版本。同步接口在 `intelligent` 模式下可能超时，仅适合 `efficient` 模式下的实时场景。异步接口不支持 `custom_content` 与 `project_ids` 同时传入。

### 搜索记忆（SearchMemory）

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 子用户 ID |
| `messages` | 是 | 查询对话消息 |
| `top_k` | 否 | 最大召回数量，默认 10 |
| `min_score` | 否 | 最小分数阈值，默认 0.3，仅 pro 计划生效 |
| `memory_types` | 否 | 筛选类型，默认 `["observation"]`，可选 `skill` |
| `plan_version` | 否 | `pro`（默认）或 `lite`；pro 开启 Rerank，lite 不开启 |
| `project_id` / `project_ids` | 否 | 项目级过滤，二者互斥 |

### 画像模板（CreateProfileSchema）

| 参数 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 模板名称，最多 32 字符 |
| `attributes` | 是 | 属性定义数组，每项含 name 和 description |
| `extract_scene` | 否 | `efficient`（默认）或 `intelligent` |
| `plan_version` | 否 | `pro` 或 `lite` |

---

## 典型使用流程

### 1. 写入并检索记忆

```python
from agentscope_runtime.tools.modelstudio_memory import (
    AddMemory, AddMemoryInput, SearchMemory, SearchMemoryInput, Message,
)
import asyncio

async def main():
    # 写入
    add = AddMemory()
    await add.arun(AddMemoryInput(
        user_id="user_001",
        messages=[
            Message(role="user", content="我每天早上9点跑步"),
            Message(role="assistant", content="好的，已记录。"),
        ]
    ))
    await add.close()

    # 检索
    search = SearchMemory()
    result = await search.arun(SearchMemoryInput(
        user_id="user_001",
        messages=[Message(role="user", content="用户的运动习惯是什么？")],
        top_k=5,
    ))
    for node in result.memory_nodes:
        print(node.content)
    await search.close()

asyncio.run(main())
```

### 2. 异步写入 + 轮询事件

调用 `/add-async` 获取 `event_id`，然后轮询 `/events/{event_id}`，直到 `status` 为 `SUCCEEDED` 或 `FAILED`。状态为 `PENDING` / `RUNNING` 时需继续等待。

### 3. 用户画像提取

1. 调用 CreateProfileSchema 定义属性字段
2. 调用 AddMemory/AddMemoryAsync 时传入 `profile_schema` 参数
3. 调用 GetUserProfile 查询提取结果（异步过程，首次可能为空，需重试）

---

## 计费版本

> **注意**：记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。Add 和 Search 均区分 **Pro** 和 **Lite** 版本——Add 的版本对应不同质量的记忆抽取模型，Search 的 Pro 版本开启 Rerank 而 Lite 不开启。`min_score` 参数仅在 Pro 计划下生效。

---

## 限流与使用限制

| 范围 | 限制 |
|------|------|
| 全部接口合计 | ≤ 3000 QPM（阿里云账号级别） |
| Add 接口 | ≤ 120 QPM |
| Search 接口 | ≤ 300 QPM |

- 生成的记忆片段与用户画像暂无失效日期
- 扩容限流额度需提交工单申请
- 删除操作不可逆；节点软删除后 status 标记为 `delete`，历史仍可查询

---

## 错误处理

| HTTP 状态码 | 含义 | 建议 |
|-------------|------|------|
| 400 | 参数错误 | 校对请求体 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限/未开通 | 确认业务空间已开通记忆服务 |
| 429 | 限流 | 指数退避重试（1s → 2s → 4s） |
| 5xx | 服务错误 | 最多重试 3 次，持续失败联系支持 |

每个响应均包含 `request_id`，排障时提供该 ID 可快速定位。详见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)。

---

## 注意事项

- `messages` 中的工具消息（role=tool、tool_calls）仅用于 skill 类型抽取，其他类型会过滤
- 多模态内容（image_url）仅在支持多模态能力的项目中解析
- `custom_content` 传入后直接保存，不再基于 messages 做 LLM 抽取
- 画像提取为异步过程，AddMemory 返回成功不代表画像已就绪，需通过 GetUserProfile 轮询确认
- API Key 具有账号级权限，不要提交到代码仓库，建议按应用拆分并定期轮转

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)


