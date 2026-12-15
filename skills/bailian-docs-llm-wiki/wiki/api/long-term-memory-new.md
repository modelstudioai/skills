# long term memory new

百炼平台长期记忆（记忆库）API 提供了一套完整的接口，用于以编程方式管理 AI Agent 的持久化上下文。开发者可以通过该服务同步或异步写入对话与自定义内容，自动提取事实记忆、技能记忆及用户画像，并支持基于语义相似度的检索与分页查询。

## 核心功能与模型支持

长期记忆系统主要包含**记忆管理**和**用户画像**两大模块。在调用 Add 和 Search 接口时，需区分 **Pro** 和 **Lite** 两个版本策略：
*   **Add 接口**：版本对应不同质量的记忆抽取模型。
*   **Search 接口**：版本决定是否开启 Rerank（重排序）。`pro` 计划支持按 `min_score` 过滤结果，而 `lite` 计划不使用该参数。

记忆节点类型分为：
1.  **事实记忆 (`observation`)**：从对话中提取的关键信息。
2.  **技能记忆 (`skill`)**：通过工具调用消息提取的技能流程，需配合 `skill_name`、`skill_description` 等参数使用。
3.  **用户画像 (`user_profile`)**：基于预定义的模板 ID (`profile_schema`) 提取的结构化属性。

详细的功能介绍和使用指南参见 [长期记忆 API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

## 关键参数说明

### 公共请求信息
所有接口均通过业务空间专属域名提供服务，基础 URL 格式为：
`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`

认证方式统一采用 Header 携带 API Key：
`Authorization: Bearer $DASHSCOPE_API_KEY`

更多协议约定、通用响应格式及分页参数详见 [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)。

### 写入记忆 (Add / AddAsync)
*   **隔离维度**：必须传入 `user_id` 进行子用户隔离；可选传入 `memory_library_id` 和 `project_id` 实现二级隔离。
*   **内容来源**：支持 `messages`（对话列表，含多模态图片解析）或 `custom_content`（直接保存自定义文本）。
*   **异步任务**：[异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) 接口立即返回 `event_id`，支持多项目并行抽取，适合高并发场景。同步接口在 `intelligent` 模式下可能超时，建议优先使用异步接口并通过 [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) 获取结果。

### 检索记忆 (Search)
*   **查询输入**：通过 `messages` 传入当前对话上下文，系统基于语义相似度召回历史记忆。
*   **过滤条件**：可通过 `top_k` 控制返回数量，`min_score` 设置分数阈值（仅 Pro 版生效），以及 `memory_types` 筛选特定类型的记忆。

## 使用方式示例

以下示例展示如何使用 Python SDK (`agentscope-runtime`) 进行记忆的写入与检索。

**1. 异步写入记忆**
```python
from agentscope_runtime.tools.modelstudio_memory import AddMemoryAsync, Message
import asyncio

async def main():
    add_memory = AddMemoryAsync()
    try:
        # 提交异步任务，返回 event_id
        result = await add_memory.arun(
            user_id="user_001",
            messages=[Message(role="user", content="我喜欢喝美式咖啡")]
        )
        print(f"Event ID: {result.event_id}")
    finally:
        await add_memory.close()

asyncio.run(main())
```

**2. 检索相关记忆**
```python
from agentscope_runtime.tools.modelstudio_memory import SearchMemory, Message
import asyncio

async def search_main():
    search_memory = SearchMemory()
    try:
        result = await search_memory.arun(
            user_id="user_001",
            messages=[Message(role="user", content="我想喝点什么？")],
            top_k=5,
            plan_version="pro"
        )
        for node in result.memory_nodes:
            print(f"Content: {node.content}, Score: {node.score}")
    finally:
        await search_memory.close()

asyncio.run(search_main())
```

## 限制与注意事项

> **注意**：
> 根据 [长期记忆 API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) 中的重要提示，记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。在此之前，请关注控制台发布的最新计费政策，以免因策略变更影响业务连续性。

**限流规则（阿里云账号级别）：**
*   全部接口总计不超过 **3000 QPM**。
*   `add` 接口限流 **120 QPM**。
*   `search` 接口限流 **300 QPM**。
如需扩容，请提交工单申请。

**其他约束：**
*   **数据有效期**：生成的记忆片段与用户画像暂无失效日期，需开发者自行管理生命周期或通过 API 删除。
*   **错误处理**：遇到 `429` 限流错误时，建议采用指数退避策略重试；遇到 `4xx` 非限流错误通常无需重试，应检查参数合法性。具体错误码含义参见 [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)。
*   **权限隔离**：API Key 具有账号级权限，且业务空间专属域名仅支持该业务空间所属的 API Key 调用，请勿混用不同空间的凭证。

## 来源文档

- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)


