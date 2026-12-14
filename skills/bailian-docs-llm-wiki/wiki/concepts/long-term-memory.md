# 长期记忆

长期记忆是百炼平台为智能体提供跨会话持久化上下文能力的核心机制，通过自动抽取对话中的关键信息（如事实、技能、用户画像）或允许开发者直接管理结构化数据，解决大模型上下文窗口限制导致的记忆丢失问题，使应用能够持续理解用户偏好并复用历史知识。

## 应用场景与集成方式

在百炼平台中，长期记忆主要通过以下三种形态服务于不同开发场景：

### 1. 智能体记忆库 (Memory Library)
适用于需要**自动从非结构化对话中提取语义记忆**的场景。系统基于 LLM 能力自动识别对话中的事实、技能和用户属性，并通过语义检索召回相关上下文注入 Prompt。
*   **适用对象**：构建具备个性化服务能力的聊天机器人、个人助理。
*   **核心特性**：支持 `observation`（事实）、`skill`（技能流程）、`user_profile`（结构化画像）三种数据类型；支持多模态输入（文本+图片）。
*   **集成方式**：
    *   **API 直连**：调用 REST API 进行异步/同步写入和语义搜索。
    *   **Agent Harness**：在百炼控制台配置，无需代码即可启用。
    *   **插件集成**：通过 OpenClaw 等框架的钩子机制自动捕获与召回。

### 2. Managed Agents Memory Store
适用于需要**精确控制文件级知识存储**的场景。其内部结构为带路径的文件树，智能体通过文件工具读写特定内容，适合存储工作笔记、项目约定、决策记录等确定性数据。
*   **适用对象**：复杂任务型 Agent、需要版本控制和审计的企业级应用。
*   **核心特性**：两级资源模型（Store -> Memory File）；支持乐观锁并发控制；所有写操作生成版本记录，支持历史追溯和敏感信息擦除。
*   **集成方式**：通过 Managed Agents API 创建 Store 并管理其中的文件节点。

### 3. Flow Agent Legacy Memory (旧版)
适用于早期接入百炼应用的存量场景。采用“记忆体 (Memory) - 记忆片段 (MemoryNode)”的结构，需手动创建记忆体和节点，并在应用调用时传入 `memoryId` 引用。
*   **注意**：新开发者建议优先使用上述两种新版方案，旧版接口鉴权方式不同（需 AccessKey 签名而非 Bearer Token），且功能扩展性受限。

## 关键参数与配置

### 通用认证与基础配置
*   **Base URL**: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/` (记忆库) 或对应 Managed Agents 端点。
*   **鉴权 Header**: `Authorization: Bearer $DASHSCOPE_API_KEY`。
*   **隔离维度**: 必须指定 `user_id` 以隔离不同用户的记忆数据；可选 `project_id` 进行二级业务隔离。

### 记忆库 (Memory Library) 核心参数
| 参数 | 说明 | 备注 |
| :--- | :--- | :--- |
| `plan_version` | 策略版本 (`pro` / `lite`) | **Pro**: 开启 Rerank 重排序，支持 `min_score` 过滤，质量更高。<br>**Lite**: 基础抽取，无重排序，成本更低。默认 Pro。 |
| `top_k` | 最大召回数量 | 默认 10，范围 1~100。控制每次检索返回的记忆条数。 |
| `min_score` | 相似度阈值 | 默认 0.3，范围 0.0~1.0。**仅 Pro 版本生效**。建议设为 0.5~0.7 以平衡精度与召回率。 |
| `extract_mode` | 抽取模式 | 设为 `profile_only` 时仅提取用户画像，需配合 `profile_schema` 使用。 |
| `custom_content` | 自定义内容 | 传入后直接保存，跳过 LLM 抽取过程。不能与 `project_ids` 同时使用。 |

### Managed Agents Memory Store 核心参数
| 参数 | 说明 | 备注 |
| :--- | :--- | :--- |
| `path` | 文件绝对路径 | 必须以 `/` 开头，遵循 Unix 风格。例如 `/notes/project.md`。 |
| `content` | 文件正文 | UTF-8 编码，单文件最大 **102400 bytes**。 |
| `precondition` | 乐观锁校验 | 包含 `content_sha256`。若服务端哈希值不匹配，更新失败返回 `409 Conflict`，防止并发覆盖。 |
| `depth` | 列举深度 | `0` 递归所有子文件；`1` 仅列举当前层目录。 |

## 最佳实践与注意事项

1.  **异步写入优先**：对于记忆库，推荐使用 `POST /add-async` 接口。同步接口在复杂抽取场景下易超时，异步接口立即返回 `event_id`，后续轮询获取结果更稳定。
2.  **时效性处理**：记忆节点包含 `timestamp`。对于临时状态（如“用户正在休假”），建议在注入 Prompt 时格式化时间戳并添加指令，让模型判断记忆是否过期，避免陈旧信息干扰。
3.  **限流与重试**：
    *   记忆库 API 账号级总限流 3000 QPM，其中 `add` 接口 120 QPM，`search` 接口 300 QPM。
    *   触发 HTTP 429 时，请实施指数退避重试策略。
4.  **数据安全与删除**：
    *   记忆库删除操作不可逆。若需暂时隐藏，建议使用“停用”功能（软删除）。
    *   Managed Agents 支持对特定版本执行 `redact` 操作永久擦除敏感正文，但保留元数据用于审计。
5.  **计费提示**：长期记忆服务将于 **2026 年 8 月 20 日** 正式商业化计费。开发者应关注免费额度有效期及 Pro/Lite 版本的成本差异，根据业务对回答准确性的要求选择合适的策略版本。

## 关联主题页

- [long term memory new](../api/long-term-memory-new.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [managed agents api memory store api](../api/managed-agents-api-memory-store-api.md)
- [flow agent api](../api/flow-agent-api.md)


