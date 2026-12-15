# 长期记忆机制

长期记忆机制是百炼平台为 AI Agent 提供的跨会话持久化上下文能力，通过自动提取、存储和检索关键信息（如事实、用户画像、技能流程），解决大模型因上下文窗口限制导致的记忆丢失问题，从而实现个性化且连贯的交互体验。

## 应用场景与集成方式

在百炼平台中，长期记忆机制主要应用于以下场景，开发者可根据架构需求选择集成路径：

1.  **智能体原生集成 (Agent Harness)**
    *   **适用对象**：百炼平台托管的智能体应用。
    *   **使用方式**：无需编写代码，直接在控制台配置记忆库策略。智能体在对话过程中自动触发记忆的写入与召回，适合快速构建具备“记忆力”的原生 Agent。
2.  **API/SDK 编程集成**
    *   **适用对象**：自建应用、工作流或第三方框架（如 OpenClaw）。
    *   **使用方式**：通过 REST API 或 SDK（如 `agentscope-runtime`）显式调用记忆接口。开发者需手动管理对话上下文的传入、异步任务的轮询以及检索结果的注入。
3.  **文件型记忆存储 (Memory Store)**
    *   **适用对象**：需要结构化保存工作笔记、项目约定或决策记录的场景。
    *   **使用方式**：采用类似文件系统的层级结构（Path-based），支持版本管理和乐观锁并发控制。智能体通过挂载 Memory Store 并使用文件工具进行读写，适用于对数据一致性和版本回溯有严格要求的业务。

## 核心概念与资源模型

### 1. 记忆类型
系统主要管理三类记忆内容，开发者可组合使用：
*   **事实记忆 (`observation` / Fact Memory)**：从对话中提取的关键事件或动态信息（如“用户每天上午9点喝水提醒”）。
*   **用户画像 (`user_profile` / User Profile)**：基于预定义模板提取的结构化固定属性（如年龄、职业、偏好）。
*   **技能记忆 (`skill` / Skill Memory)**：从可复用轨迹中归纳的任务方法，包含技能名称、描述及执行步骤。

### 2. 隔离维度
*   **用户级隔离**：所有记忆操作必须指定 `user_id`，确保不同用户间数据互不干扰。
*   **业务级隔离**：可选传入 `memory_library_id` 和 `project_id` 实现更细粒度的二级隔离。

### 3. 策略版本 (Pro vs Lite)
在 Add（写入）和 Search（检索）接口中，区分两个版本策略：
*   **Pro 版**：开启 Rerank（重排序），检索质量更高，支持 `min_score` 过滤。适用于对准确性要求高的场景。
*   **Lite 版**：关闭 Rerank，成本更低，响应更快。适用于高频调用或对延迟敏感的场景。

## 关键参数与配置

### API 基础配置
*   **Endpoint**: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`
*   **鉴权**: Header 携带 `Authorization: Bearer $DASHSCOPE_API_KEY`

### 常用接口参数说明

| 接口 | 关键参数 | 说明 |
| :--- | :--- | :--- |
| **AddMemory** | `user_id` | **必填**。用户唯一标识。 |
| | `messages` | 对话列表，支持多模态图片解析。 |
| | `custom_content` | 直接保存自定义文本内容。 |
| | `plan_version` | `pro` 或 `lite`，决定抽取模型质量。 |
| **SearchMemory** | `top_k` | 返回的最大记忆节点数量。 |
| | `min_score` | 相似度阈值（仅 Pro 版生效），建议范围 0.5~0.7。 |
| | `memory_types` | 筛选特定类型的记忆（fact/profile/skill）。 |
| **Memory Store** | `path` | 记忆文件路径，必须以 `/` 开头（如 `/notes/project.md`）。 |
| | `content_sha256` | 更新时的乐观锁前置条件，防止并发覆盖。 |

### 限制与配额
*   **单文件大小**：Memory Store 中单个文件正文最大长度为 **102,400 bytes** (UTF-8)。
*   **规则上限**：每个记忆库最多支持配置 50 条事实记忆规则和 50 条用户画像规则。
*   **限流策略**：
    *   总 QPM：不超过 3000。
    *   Add 接口：120 QPM。
    *   Search 接口：300 QPM。
    *   *注：Legacy 组件管理接口建议两次请求间隔至少 1 秒。*

## 开发最佳实践

1.  **优先使用异步写入**
    同步 `AddMemory` 在复杂抽取模式下可能超时。建议使用 `AddAsync` 接口，立即获取 `event_id`，随后通过查询接口轮询结果，以提升高并发下的稳定性。
2.  **处理时效性记忆**
    对于临时状态（如伤病恢复期），建议在系统提示词中注入记忆的时间戳 (`timestamp`) 并添加时效性指令，防止模型将过期信息当作当前事实。
3.  **优化检索效果**
    *   **意图判别**：开启后可避免无关闲聊触发不必要的记忆检索。
    *   **改写与排序**：针对口语化提问开启“改写”，针对高相关性需求开启“排序”。
4.  **注意商业化时间点**
    长期记忆服务将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费，请提前关注控制台发布的最新计费政策。

## 关联主题页

- [managed agents api memory store api](../api/managed-agents-api-memory-store-api.md)
- [long term memory new](../api/long-term-memory-new.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [flow agent api](../api/flow-agent-api.md)


