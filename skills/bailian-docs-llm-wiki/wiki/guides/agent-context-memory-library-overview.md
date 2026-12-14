# agent context memory library overview

阿里云百炼记忆库（Memory Library）是为大模型提供跨会话[长期记忆](../concepts/long-term-memory.md)的 API 服务，通过自动从对话中提取关键信息并持久化存储，解决上下文窗口限制导致的记忆丢失问题。它支持事实记忆、用户画像和技能记忆三种类型，并在后续对话中基于语义检索相关记忆注入上下文，使智能体能够持续理解用户偏好和历史信息。

## 核心概念与记忆类型

记忆库将提取的信息分为三类，适用于不同的业务场景：

*   **事实记忆 (Fact Memory)**：从对话中自动提取的关键事件和信息片段（如“用户每天上午 9 点需要喝水提醒”），适用于动态变化的事件信息。
*   **用户画像 (User Profile)**：基于自定义模板提取的结构化属性（如年龄、职业、爱好），适用于固定且需持久化的用户属性。
*   **技能记忆 (Skill Memory)**：从可复用轨迹中归纳的任务方法，包含技能名称、描述和内容，适用于相似任务的复用。

记忆以**记忆实体**（通常由 `user_id` 标识）为隔离维度，不同用户的记忆互不干扰。一个账号下自带一个默认记忆库，也可创建多个记忆库以适配不同业务场景。详见 [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md)。

## 策略版本：Pro 与 Lite

Add 和 Search 调用区分 **Pro** 和 **Lite** 两个策略版本，主要区别在于检索时是否开启 Rerank（结果重排序）：

| 特性 | Pro 版本 | Lite 版本 |
| :--- | :--- | :--- |
| **Rerank** | 开启，使用重排序模型二次精排 | 关闭，跳过重排序步骤 |
| **检索质量** | 更高，相关性更强 | 标准 |
| **适用场景** | 对回答准确性要求高的场景 | 高频调用、成本敏感的场景 |
| **控制方式** | Add 由规则配置决定；Search 由请求参数 `plan_version` 独立控制（默认 Pro） | 同左 |

> **注意**：根据 [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 文档，记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式开始商业化计费。在此之前及之后，开发者需注意免费额度的有效期及计费策略的变化。

## 关键参数与配置

### 记忆规则配置
每个记忆库最多可配置 50 条事实记忆规则和 50 条用户画像规则。在控制台或 API 中配置时需关注以下参数：

*   **规则指令**：定义抽取策略，可选默认或自定义。
*   **记忆过期时间**：可选 7 天、30 天、180 天或永不过期。默认记忆库预置的规则有效期为 180 天。
*   **相似度阈值 (`min_score`)**：范围 `0.0~1.0`，用于过滤低相关性记忆。建议设置为 `0.5~0.7`。若召回结果为空，可适当调低此值。
*   **最大召回数量 (`top_k`)**：控制每次检索返回的记忆条数，范围 1~100。

### 时效性处理
每条记忆节点均带有 `timestamp` 字段（Unix 秒级时间戳）。对于临时状态类记忆（如伤病恢复期），建议在注入 Prompt 时格式化时间戳并添加时效性指令，让模型判断记忆是否过期。仅附加时间戳而不加指令可能导致模型忽略日期信息。详见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。

## 使用方式

### 1. API 直接集成
记忆库提供开放的 REST API，服务地址为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`。主要接口包括：

*   **写入记忆**：`POST /add` (同步) 或 `POST /add-async` (异步)。传入 `messages` 和 `user_id`，系统自动提取事实。若需提取画像，需传入 `profile_schema` ID。
*   **检索记忆**：`POST /memory_nodes/search`。传入查询消息，返回相关记忆节点。
*   **管理记忆**：支持 `GET /memory_nodes` (列表), `PATCH /memory_nodes/{id}` (更新), `DELETE /memory_nodes/{id}` (删除)。

Python SDK 示例需安装 `agentscope-runtime`，并注意依赖约束：`pip install agentscope-runtime "mcp<2"`，以避免 mcp 2.x 版本移除 `fastmcp` 模块导致的导入错误。详见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 2. Agent Harness 集成
在阿里云百炼智能体中直接配置记忆库，无需编写代码即可实现跨会话持久记忆。适用于快速接入百炼平台的场景。

### 3. 插件集成
为工作流应用添加记忆能力，或通过第三方框架（如 OpenClaw）的插件机制集成。OpenClaw 插件通过 `before_agent_start` 和 `agent_end` 钩子自动完成记忆的捕获与召回。详见 [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md)。

## 限制与注意事项

*   **限流策略**：API 限流为阿里云账号级别。全部接口总计不超过 3000 QPM，其中 `add` 接口 120 QPM，`search` 接口 300 QPM。超出限制返回 HTTP 429，建议实施退避重试策略。
*   **异步延迟**：记忆提取和用户画像生成是异步过程。调用 `AddMemory` 后，立即查询可能无法获取最新结果，建议等待几秒或采用轮询策略。
*   **数据不可逆**：删除记忆库或执行硬删除操作后，数据不可恢复。若需暂时隐藏记忆，建议使用“停用”功能（软删除），而非直接删除。
*   **多应用共享**：支持多个应用共享同一记忆库，但需注意 `user_id` 的命名空间隔离，避免不同业务线的用户数据混淆。

## 来源文档

- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


