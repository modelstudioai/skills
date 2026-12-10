# agent context memory library overview

记忆库（Memory）是阿里云百炼为大模型提供的跨会话长期记忆 API 服务：自动从对话中提取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。它支持事实记忆、用户画像和技能记忆三种内容类型，提供开放 REST API，可接入任意应用，也允许多个应用共享同一记忆库。本页汇总核心概念、接口与参数、集成方式及使用限制，便于开发者快速定位所需文档。

## 记忆类型与策略版本

| 类型 | 说明 | 适用场景 |
| --- | --- | --- |
| 事实记忆 | 从对话自动提取的关键事件与信息片段 | 动态事件信息 |
| 用户画像 | 基于自定义模板提取的结构化属性（年龄、职业、爱好等） | 固定用户属性 |
| 技能记忆 | 从可复用轨迹归纳的任务方法（名称、描述、内容） | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 只列出"两种记忆内容"（事实记忆、用户画像），而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 与控制台统计已包含技能记忆。以三类为准，核心概念页尚未同步更新。

Add / Search 调用区分 **Pro** 与 **Lite** 策略版本，差别在于检索是否开启 Rerank（当前仅支持 `gte-rerank-v2`）：

- Add 的版本由事实记忆规则的 `plan_version` 决定；Search 的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。
- 规则创建后可在控制台或通过 API 修改 `plan_version`，仅影响新写入的记忆。
- 定价参考 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)：事实记忆 Pro ¥0.03/次、Lite ¥0.018/次；用户画像 Pro ¥0.03/次、Lite ¥0.025/次。

## 关键参数

**记忆规则（控制台配置）**

- 每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则。
- 事实记忆规则：规则指令（默认/自定义）、自动更新（默认开启）、记忆过期时间（7 / 30 / 180 天 / 永不过期）、策略版本。
- 用户画像字段：名称、描述、初始值、策略版本。
- 默认记忆库预置一条"默认项目"事实记忆规则，有效期 180 天，不可删除但可编辑。

**检索参数（SearchMemory）**

| 参数 | 说明 | 建议 |
| --- | --- | --- |
| `user_id` | 记忆实体 ID，隔离维度 | 必填 |
| `messages` | 用于检索的对话记录 | — |
| `top_k` | 最大召回数量，1~100 | 按需 |
| `min_score` | 相似度阈值 0.0~1.0，仅 Pro 生效，默认 0.3 | 0.5~0.7 |
| `plan_version` | `pro` / `lite`，默认 pro | 成本敏感用 lite |

控制台还可开启意图判别召回（避免无关检索）、查询改写（口语化提问时）和排序。默认仅检索事实记忆。

> **注意**：OpenClaw 插件的 `minScore` 取值范围为 **0–100**（默认 0），与 API 的 `min_score`（0.0~1.0）量纲不同，迁移配置时需换算。

## 使用方式

### REST API

服务地址：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，`{WorkspaceId}` 为业务空间 ID，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权，API Key 须属于同一业务空间。完整接口见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| AddMemory / AddMemoryAsync | POST | `/add`、`/add-async` |
| GetEvent | GET | `/events/{event_id}` |
| ListMemory | GET | `/memory_nodes` |
| SearchMemory | POST | `/memory_nodes/search` |
| GetMemoryNode / UpdateMemory / DeleteMemory | GET / PATCH / DELETE | `/memory_nodes/{memory_node_id}` |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` |
| CreateProfileSchema / ListProfileSchemas / GetProfileSchema / UpdateProfileSchema | POST / GET / GET / PATCH | `/profile_schemas[/{id}]` |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` |

最小示例：

```bash
# 写入
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.6}'
```

用户画像流程：`CreateProfileSchema` → `AddMemory`（必须传 `profile_schema`，否则不提取画像）→ `GetUserProfile`。抽取为异步过程，首次查询可能为空，需重试。详见 [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md)。

### Python SDK

```bash
pip install agentscope-runtime "mcp<2"
export DASHSCOPE_API_KEY="sk-xxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除，必须约束 `mcp<2`，否则 import 报 `No module named 'mcp.server.fastmcp'`。未设置 `MEMORY_SERVICE_ENDPOINT` 时 SDK 不会自动选择业务空间地址。

工具类位于 `agentscope_runtime.tools.modelstudio_memory`（`AddMemory`、`ListMemory`、`SearchMemory`、`CreateProfileSchema`、`GetUserProfile` 等），均为异步 `arun()` 调用，用完需 `close()`。上手步骤见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 平台集成

- **Agent Harness**：在百炼智能体中直接配置记忆库，无需写代码。
- **工作流插件**：为百炼工作流应用添加记忆读写能力。
- **OpenClaw 插件**：`openclaw plugins install @modelstudio/modelstudio-memory-for-openclaw`，在 `~/.openclaw/openclaw.json` 的 `plugins.slots.memory` 注册后配置 `apiKey`、`userId`（必填）及 `autoCapture`、`autoRecall`、`topK`、`memoryLibraryId`、`projectId` 等，重启 Gateway 生效。参见 [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md)。插件为全局统一配置，所有 Agent 共享记忆，暂不支持按 Agent 独立配置。

### 观测与审计

- **记忆观测**：按会话对照消息与关联的记忆变更，适合检查抽取结果。
- **记忆审计**：按记忆库/实体/时间/记忆 ID 筛选变更记录（新增、更新、软删除、恢复、删除），查看前后快照与触发原因。时间范围支持最近 7/30/90 天。

关闭启用开关为"软删除"，可恢复；点击删除并确认后不可恢复。

## 限制与注意事项

- **限流**（阿里云账号级）：全部接口合计 ≤ 3000 QPM，`add` 120 QPM，`search` 300 QPM；超限返回 HTTP 429，建议退避重试，扩容需提交工单。见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。
- **计费**：2026 年 8 月 20 日 10:00（北京时间）起商业化计费。Add/Search 免费额度自生效日起 3 个月有效，10,000 条免费存储长期有效。
- **开通**：首次使用需在控制台记忆库页面点击"立即开通"；默认记忆库不可删除，删除自建记忆库将清空全部记忆且不可恢复。
- **隔离**：以 `user_id` 为维度隔离；多业务场景可创建多个记忆库。
- **时效性**：每条记忆带 `timestamp`（消息发生时间，服务端记录，不可指定）与 `created_at`。自行编排注入链路时，建议将时间戳格式化为 `[记录于 YYYY-MM-DD]` 前缀，并在系统提示词中给出当前日期与时效判断指令——只加时间戳不加指令，多数模型仍会当作当前事实。回填历史对话可将日期写入正文。参见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。硬失效则通过规则的记忆过期时间实现。
- **服务边界**：独立 Memory 服务与 Managed Agents 的 Memory Store 分开管理，不要混用。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称"事实记忆与用户画像暂无失效日期"，但默认规则实际带有 180 天有效期，且规则可配置过期时间。以规则配置为准。

## 来源文档

- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)


