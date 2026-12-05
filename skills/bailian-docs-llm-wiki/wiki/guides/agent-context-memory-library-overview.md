# agent context memory library overview

记忆库（Memory Library）是阿里云百炼为大模型提供跨会话长期记忆的 API 服务。它自动从对话中提取关键信息并持久化存储，在后续会话中基于语义检索相关记忆并注入上下文，解决大模型受上下文窗口限制、跨会话无法保留信息的问题。本页汇总记忆类型、核心参数、API 使用方式与限制，供开发者快速接入参考。

## 核心概念与记忆类型

记忆库以**记忆实体**（通常为 `user_id`）为隔离维度，不同用户的记忆互不干扰；一个记忆库可被多个应用共享。支持三种记忆内容：

| 类型 | 说明 | 适用场景 |
| --- | --- | --- |
| **事实记忆** | 从对话中自动提取的关键事件和信息片段 | 动态事件信息 |
| **用户画像** | 基于自定义模板提取的结构化属性（年龄、职业、爱好等） | 固定用户属性 |
| **技能记忆** | 从可复用轨迹中归纳的任务方法，含名称、描述和内容 | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 仅介绍事实记忆和用户画像两种类型，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 及观测/审计文档已包含技能记忆。以较新的三类划分为准。

### Pro 与 Lite 策略版本

Add 和 Search 调用区分两个策略版本，核心区别是检索时是否开启 Rerank（重排序，目前仅支持 `gte-rerank-v2` 模型）：

- **Pro**：开启 Rerank，检索质量更高，适合对准确性要求高的场景。
- **Lite**：关闭 Rerank，成本更低，适合高频调用、成本敏感的场景。
- Add 调用的版本由记忆规则的 `plan_version` 决定；Search 调用的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。规则创建后可修改策略版本，新写入的记忆遵循新版本，已有记忆不受影响。

## 关键参数

### 记忆规则配置

每个记忆库最多可配置 **50 条事实记忆规则**和 **50 条用户画像规则**。事实记忆规则的主要参数：

| 参数 | 说明 |
| --- | --- |
| 规则指令 | 定义抽取策略，可选默认或自定义 |
| 自动更新 | 模型自动更新记忆内容，默认开启 |
| 记忆过期时间 | 7 天 / 30 天 / 180 天 / 永不过期 |
| 记忆抽取策略版本 | Pro 或 Lite，不传默认 Pro |

用户画像规则需逐个定义字段的名称、描述、初始值和策略版本。详见[配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)。

### 检索参数（SearchMemory）

| 参数 | 说明 | 建议值 |
| --- | --- | --- |
| `user_id` | 记忆实体 ID | — |
| `messages` | 用于检索的对话记录 | — |
| `top_k` | 最大召回数量（1~100） | 按需设置 |
| `min_score` | 相似度阈值（0.0~1.0），仅 Pro 版本生效，默认 0.3 | 0.5~0.7 |
| `plan_version` | 策略版本，不传默认 Pro | — |

控制台调试还支持**意图判别召回**（判断是否需要召回）、**改写**（优化口语化查询）和**排序**开关。阈值过高可能漏召，过低会引入噪声；召回为空时可先调低 `min_score` 排查。

> **注意**：OpenClaw 插件配置中的 `minScore` 取值范围为 **0–100**（默认 0），与 API 的 `min_score`（0.0~1.0）量纲不同，接入时勿混用。

## 使用方式

### 前提条件

1. 在百炼控制台记忆库页面开通服务。
2. 获取 `DASHSCOPE_API_KEY` 和业务空间 ID（`WorkspaceId`），API Key 须属于同一业务空间。
3. Python SDK：`pip install agentscope-runtime`，并设置 `MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"`。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除。若环境中 mcp 为 2.x，需执行 `pip install agentscope-runtime "mcp<2"`，否则 import 报错。

### API 概览

服务地址：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，Bearer Token 鉴权。主要接口：

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| AddMemory | POST | `/add` | 写入对话，自动提取记忆 |
| AddMemoryAsync | POST | `/add-async` | 异步提交抽取任务 |
| GetEvent | GET | `/events/{event_id}` | 查询异步任务详情 |
| ListMemory | GET | `/memory_nodes` | 分页列出记忆 |
| SearchMemory | POST | `/memory_nodes/search` | 语义检索，默认仅检索事实记忆 |
| GetMemoryNode | GET | `/memory_nodes/{id}` | 获取单条记忆 |
| UpdateMemory | PATCH | `/memory_nodes/{id}` | 更新记忆内容 |
| DeleteMemory | DELETE | `/memory_nodes/{id}` | 删除记忆 |
| CreateProfileSchema | POST | `/profile_schemas` | 创建画像模板 |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` | 获取用户画像 |

完整接口列表见[长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

最小写入示例：

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
    "messages": [
      {"role": "user", "content": "每天上午9点提醒我喝水"},
      {"role": "assistant", "content": "好的，已记录"}
    ],
    "user_id": "user_001"
  }'
```

### 用户画像流程

创建画像模板（CreateProfileSchema）→ 调用 AddMemory 时传入 `profile_schema`（模板 ID）→ GetUserProfile 获取结构化属性。**不传 `profile_schema` 不会提取画像**；画像提取为异步过程，首次查询可能未返回属性值，需按重试策略再次查询。

### 集成路径

- **Agent Harness**：在百炼智能体控制台直接配置记忆库，无需写代码。
- **工作流插件**：为百炼工作流应用添加记忆读写能力。
- **第三方插件**：如 OpenClaw 记忆插件，通过 `before_agent_start` / `agent_end` 钩子实现自动召回（autoRecall）与自动捕获（autoCapture），配置项含 `apiKey`、`userId`（必填）及 `topK`、`memoryLibraryId`、`projectId` 等可选项。注意插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

### 观测与审计

- **记忆观测**：对照会话消息与关联的记忆变更，检查抽取结果。
- **记忆审计**：按记忆库、实体、时间和记忆 ID 筛选变更记录（新增/更新/软删除/恢复/删除），查看前后快照，区分自动抽取与手动操作。

## 限制和注意事项

- **限流**（阿里云账号级别）：全部接口总计 ≤ 3000 QPM；add 接口 120 QPM；search 接口 300 QPM。超限返回 HTTP 429，建议退避重试；扩容需提交工单。
- **默认记忆库**：每账号自带一个，不可删除但可编辑；预置一条"默认项目"事实记忆规则，默认有效期 180 天。
- **删除不可恢复**：删除记忆库或记忆后内容无法恢复。仅需暂时停用记忆时，使用启用开关（软删除），可随时恢复。
- **时效性记忆**：每条记忆带有服务端记录的 `timestamp`（Unix 秒级，调用方不能指定）。临时状态类记忆建议将时间戳格式化为 `[记录于 YYYY-MM-DD]` 前缀，并在系统提示词中同时给出当前日期和时效性判断指令——只加时间戳不加指令时多数模型会忽略日期。硬失效可配合记忆过期时间使用。此方式仅适用于自行编排注入链路的 API 应用。
- **计费**：记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）开始商业化计费。Add/Search 免费额度自商业化生效日起 3 个月内有效；10,000 条免费存储长期有效。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称"事实记忆与用户画像暂无失效日期"，但记忆规则支持配置过期时间（7/30/180 天），且默认规则预置 180 天有效期。实际行为以规则配置为准，接入时请显式确认过期策略。

## 来源文档

- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


