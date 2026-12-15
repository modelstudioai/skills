# agent context memory library overview

百炼记忆库（Memory Library）是为大模型提供跨会话长期记忆的 API 服务，通过自动从对话中提取关键信息并持久化存储，解决上下文窗口限制导致的记忆丢失问题。它支持事实记忆、用户画像和技能记忆三种类型，允许智能体在后续对话中基于语义检索相关记忆并注入上下文，从而实现个性化的连贯交互体验。

## 核心功能与记忆类型

记忆库主要管理以下三类内容，开发者可根据业务场景组合使用：

*   **事实记忆 (Fact Memory)**：从对话中自动提取的关键事件和信息片段（如“用户每天上午 9 点需要喝水提醒”），适用于动态变化的信息记录。
*   **用户画像 (User Profile)**：基于自定义模板提取的结构化属性（如年龄、职业、爱好），适用于持久化存储固定的用户特征。
*   **技能记忆 (Skill Memory)**：从可复用轨迹中归纳的任务方法，包含技能名称、描述和内容，适用于相似任务的快速调用。

关于记忆类型的详细定义及工作原理，请参阅 [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md)。

## 策略版本：Pro 与 Lite

记忆库的 Add（写入）和 Search（检索）调用区分 **Pro** 和 **Lite** 两个策略版本，主要差异在于是否开启 Rerank（结果重排序）：

| 特性 | Pro 版本 | Lite 版本 |
| :--- | :--- | :--- |
| **Rerank** | 开启，对初步检索结果进行二次精排 | 关闭，跳过重排序步骤 |
| **检索质量** | 更高，相关性更强 | 标准 |
| **适用场景** | 对回答准确性要求高的场景 | 高频调用、成本敏感的场景 |
| **控制方式** | Add 由规则配置决定；Search 由请求参数 `plan_version` 独立控制（默认 Pro） | 同左 |

> **注意**：不同文档中对计费单价的描述可能存在细微差异或随时间调整，具体价格请以控制台最新发布的[计费说明](../../raw/agent-billing/billing-f23f20af1adb6c6b.md)为准。此外，记忆库将于 **2026 年 8 月 20 日 10:00** 正式开始商业化计费。

## 关键参数与 API 接口

所有接口通过业务空间专属域名提供服务，格式为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`。需使用属于同一业务空间的 `DASHSCOPE_API_KEY` 进行鉴权。

### 常用接口一览

*   **AddMemory** (`POST /add`)：添加记忆，自动提取关键信息。支持传入 `messages` 和 `user_id`。
*   **SearchMemory** (`POST /memory_nodes/search`)：相似度检索记忆节点。关键参数包括 `top_k`（最大召回数量）、`min_score`（最小分数阈值，Pro 版生效，默认 0.3）和 `plan_version`。
*   **ListMemory** (`GET /memory_nodes`)：分页列出指定用户的记忆节点。
*   **CreateProfileSchema** (`POST /profile_schemas`)：创建用户画像模板，定义需提取的结构化字段。

详细的接口参数说明和 Python/cURL 示例代码，请参考 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

### 检索优化建议

在调试检索效果时，建议关注以下参数：
*   **相似度阈值**：范围 `0.0~1.0`，建议设置在 `0.5~0.7` 之间以平衡召回率与准确率。
*   **意图判别召回**：开启后可避免无关对话触发不必要的记忆检索。
*   **改写与排序**：口语化提问时开启“改写”，高相关性需求时开启“排序”。

## 集成方式

记忆库提供两种主要的集成路径，开发者可根据应用架构选择：

1.  **Agent Harness**：直接在阿里云百炼智能体中配置，无需编写代码即可实现跨会话持久记忆，适合快速接入百炼原生 Agent。
2.  **插件/API 集成**：通过 REST API 或 SDK（如 `agentscope-runtime`）将记忆能力嵌入任意应用或工作流。例如，OpenClaw 可通过安装 `modelstudio-memory-for-openclaw` 插件实现自动记忆捕获与召回。

更多集成细节及最佳实践，可查看 [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md)。

## 限制与注意事项

*   **限流策略**：API 限流为阿里云账号级别。全部接口总计不超过 3000 QPM，其中 `add` 接口限制为 120 QPM，`search` 接口限制为 300 QPM。超出限制将返回 HTTP 429 错误，建议实施退避重试策略。详见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。
*   **异步处理**：记忆抽取和用户画像提取均为异步过程。调用 `AddMemory` 后，首次查询可能尚未返回结果，需等待片刻或按业务逻辑重试。
*   **时效性处理**：对于伤病恢复期等临时状态，建议在系统提示词中注入记忆的时间戳（`timestamp`）并添加时效性指令，防止模型将过期信息当作当前事实。具体做法参见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。
*   **数据隔离**：记忆以 `user_id` 为维度进行隔离，不同用户间互不干扰。每个记忆库最多支持配置 50 条事实记忆规则和 50 条用户画像规则。

## 来源文档

- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)


