# long term memory new

[长期记忆](../concepts/long-term-memory.md)（Long Term Memory）是百炼平台提供的结构化记忆存储与检索服务，支持事实记忆（observation）、技能记忆（skill）和用户画像（user profile）三类核心能力。所有接口通过业务空间专属域名提供 HTTPS 服务，采用 API Key 鉴权，适用于 Agent 场景下的上下文持久化、个性化建模与行为沉淀。

## 支持的模型/功能

- **记忆类型**：支持 `observation`（事实记忆，如用户偏好、日程提醒）、`skill`（技能记忆，如会议纪要整理流程）和 `user_profile`（结构化用户画像）三类记忆节点，类型由 `project_id` 对应的记忆规则或 `profile_schema` 显式指定 [原文标题](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。
- **抽取模式**：同步写入（`AddMemory`）支持 `efficient`（低延迟）与 `intelligent`（高精度）两种抽取场景；异步写入（`AddMemoryAsync`）支持多项目并行、技能抽取及画像联合提取 [原文标题](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md)。
- **用户画像**：需先创建画像模板（`CreateProfileSchema`），再在 `AddMemory` 中传入 `profile_schema` 触发抽取；画像提取为异步过程，首次查询可能为空，需按业务逻辑重试 [原文标题](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md)。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `user_id` | 必填，子用户 ID，用于跨用户记忆隔离 | `"user_001"` |
| `project_id` / `project_ids` | 可选，用于二级隔离；`project_ids` 最多 5 个，与 `project_id` 互斥 | `["project_001"]` |
| `memory_library_id` | 可选，指定记忆库；不传则使用默认库 | `"memory_library_001"` |
| `profile_schema` | 可选，画像模板 ID；传入后触发画像抽取（需配合 `messages`） | `"50edf54eaa5842e891d959ae115205be"` |
| `plan_version` | 可选，计费策略：`pro`（支持 Rerank、`min_score` 过滤）或 `lite`（基础检索）；不区分大小写，非法值报错 | `"pro"` |
| `extract_mode` | 可选，`profile_only` 表示仅抽取画像（此时必须同时传 `profile_schema` 和 `messages`） | `"profile_only"` |
| `top_k` / `min_score` | `SearchMemory` 专用：`top_k` 默认 10；`min_score` 仅 `plan_version=pro` 时生效，默认 0.3 | `10`, `0.6` |

> **注意**：文档 1 和文档 2 均提及商业化计费时间点，但存在细微差异——文档 1 写为“2026 年 8 月 20 日”，文档 2 写为“2026 年 8 月 20 日 10:00（北京时间）”。以文档 2 的精确时间戳为准。

## 使用方式

1. **准备凭证**：  
   - 获取 `DASHSCOPE_API_KEY`（控制台 → API Key 管理）  
   - 获取 `WorkspaceId`（控制台 → 业务空间管理 → API Host 列）  
   - 设置环境变量：`export DASHSCOPE_API_KEY="sk-..."` 和 `export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"`  

2. **写入记忆**：  
   - 实时性要求高 → 用 `AddMemory`（同步，响应含抽取结果）  
   - 需多项目/技能/画像联合处理 → 用 `AddMemoryAsync`（异步，返回 `event_id`，再调 `GetEvent` 查询状态）  

3. **检索与管理**：  
   - 按语义搜索 → `SearchMemory`（支持 `memory_types=["observation","skill"]`、`top_k`、`min_score`）  
   - 查看全部记忆 → `ListMemory`（分页，支持 `user_id` + `project_id` 筛选）  
   - 查单个节点 → `GetMemoryNode`（通用）或 `GetSkillExport`（专用于 skill 类型，返回 `skill_name/description/tags`）  

4. **用户画像工作流**：  
   ```mermaid
   graph LR
   A[CreateProfileSchema] --> B[AddMemory with profile_schema]
   B --> C[GetUserProfile after delay]
   ```

## 限制和注意事项

- **限流**：阿里云账号级别总计 ≤ 3000 QPM；其中 `add` 接口 ≤ 120 QPM，`search` 接口 ≤ 300 QPM [原文标题](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。  
- **超时与重试**：`AddMemory` 在 `intelligent` 模式下可能超时，建议优先使用 `AddMemoryAsync`；错误码 `429`（限流）需指数退避重试（1s/2s/4s），`5xx` 错误最多重试 3 次 [原文标题](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)。  
- **删除与更新**：`DeleteMemory` 为软删除（`status=delete`），历史仍可查；`UpdateMemory` 仅更新内容与元信息，`skill` 类型需同时传 `skill_name`/`skill_description`/`skill_tags`。  
- **安全**：API Key 具有账号级权限，严禁硬编码或提交至仓库；建议按应用拆分 Key 并定期轮转 [原文标题](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。  
- **多模态**：`messages` 中 `image_url` 仅被支持多模态能力的项目解析，其他项目会忽略图片字段。

## 来源文档

- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md)


