# 长期记忆

长期记忆（Long Term Memory）是百炼平台提供的结构化、可检索、跨会话持久化的记忆存储服务，用于沉淀用户事实、技能知识与结构化画像，支撑 Agent 的个性化、上下文感知与持续学习能力。它独立于单次对话生命周期，通过统一 API 接口实现写入、检索、更新与管理。

## 在百炼平台的不同场景中，这个概念如何使用

- **Agent 对话增强**：在 `agent context` 中，通过 `context.memory.session_id` 指定会话 ID，自动注入该会话关联的长期记忆（如用户偏好、历史决策、任务状态），供模型推理时参考；注意：`context.memory` 仅支持**读取**，写入需调用独立的 Memory API。
- **结构化知识沉淀**：作为 Agent 行为闭环的关键环节，将模型输出中的关键事实（`observation`）、可复用流程（`skill`）或用户属性（`user_profile`）通过 `AddMemory` 或 `AddMemoryAsync` 写入，形成可被后续请求复用的记忆资产。
- **个性化建模底座**：结合 `CreateProfileSchema` 定义画像模板后，通过带 `profile_schema` 参数的 `AddMemory` 触发异步画像抽取，构建动态更新的用户画像，用于精准推荐、意图预判等高级场景。
- **多项目协同记忆隔离**：利用 `project_id` 或 `project_ids` 实现业务维度的二级隔离（例如按产品线、客户群、渠道划分），确保不同项目间记忆互不可见，满足企业级多租户治理需求。

## 关键参数和配置

| 参数 | 说明 | 开发建议 |
|------|------|----------|
| `user_id` | 必填，子用户唯一标识，是记忆隔离的第一层维度 | 建议与业务系统用户 ID 对齐，避免使用临时 token |
| `project_id` / `project_ids` | 可选，最多 5 个；用于业务线/场景级隔离，与 `memory_library_id` 协同控制可见范围 | 多项目联合处理优先用 `project_ids`；单项目场景推荐 `project_id` 提升可读性 |
| `memory_library_id` | 可选，指定专属记忆库；不传则使用工作空间默认库 | 高敏感数据（如金融、医疗）建议显式创建并绑定专用 memory library |
| `profile_schema` | 可选，画像模板 ID；传入即触发画像抽取（需配合 `messages` 字段） | 首次调用后需轮询 `GetUserProfile`，建议设置 1–3 秒重试间隔，最多 5 次 |
| `extract_mode` | 可选，设为 `"profile_only"` 时仅执行画像抽取（跳过 observation/skill） | 适用于纯用户建模场景，降低冗余计算开销 |
| `plan_version` | 可选，`"pro"` 启用 Rerank 和 `min_score` 过滤；`"lite"` 仅基础向量检索 | 对结果质量敏感的生产环境务必设为 `"pro"` |
| `top_k` / `min_score` | `SearchMemory` 专用：`top_k` 默认 10；`min_score` 仅 `plan_version="pro"` 时生效，默认 0.3 | 生产调用建议显式设置 `min_score=0.5` 避免低置信度噪声干扰 |

> ⚠️ 注意事项：  
> - `AddMemory` 在 `intelligent` 模式下可能超时，高吞吐场景请优先使用 `AddMemoryAsync`；  
> - 所有写入接口均受账号级限流约束（`add` ≤ 120 QPM，`search` ≤ 300 QPM），需实现指数退避重试（429 错误）；  
> - 删除为软删除（`status=deleted`），仍占用配额，需定期调用 `PurgeDeletedMemory` 清理。

## 关联主题页

- [long term memory new](../api/long-term-memory-new.md)
- [agent context](../guides/agent-context.md)
- [agent development](../guides/agent-development.md)
- [application support](../guides/application-support.md)


