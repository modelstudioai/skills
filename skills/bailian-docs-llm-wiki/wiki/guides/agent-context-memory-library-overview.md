# agent context memory library overview

记忆库（Memory）是百炼平台为大模型提供跨会话长期记忆的 API 服务：自动从对话中提取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。它支持事实记忆、用户画像和技能记忆三种内容类型，可通过 REST API、Python SDK、Agent Harness 或工作流插件接入，多个应用可共享同一记忆库。本页汇总核心概念、接口与参数、接入方式及限制，便于开发者快速定位所需文档。

## 记忆类型与策略版本

| 类型 | 说明 | 适用场景 |
| --- | --- | --- |
| 事实记忆 | 从对话自动提取的关键事件与信息片段 | 动态事件信息 |
| 用户画像 | 基于自定义模板提取的结构化属性（年龄、职业、爱好等） | 固定用户属性 |
| 技能记忆 | 从可复用轨迹归纳的任务方法（名称、描述、内容） | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 只描述了事实记忆与用户画像两种类型，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 已新增「技能记忆」及 `GetSkillExport` 导出接口。以功能页为准，概念页尚未同步更新。

Add / Search 调用区分 **Pro** 与 **Lite** 两个策略版本，差别在于检索是否开启 Rerank（当前仅支持 `gte-rerank-v2`）：

- Add 的版本由事实记忆规则的 `plan_version` 决定，创建规则时选择；
- Search 的版本由请求参数 `plan_version` 独立控制，不传默认 Pro；
- 规则创建后可在控制台或通过 API 修改 `plan_version`，仅影响新写入的记忆。

价格参考 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)：事实记忆 Pro ¥0.03/次、Lite ¥0.018/次；用户画像 Pro ¥0.03/次、Lite ¥0.025/次。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称「生成的事实记忆与用户画像暂无失效日期」，但默认记忆库预置的「默认项目」规则有效期为 180 天，且规则可配置 7/30/180 天或永不过期。实际过期行为取决于规则配置，不要依赖「永久保存」的假设。

## 关键参数

**记忆规则（控制台配置）**

| 参数 | 取值 |
| --- | --- |
| 规则指令 | 默认规则指令（推荐）或自定义 |
| 自动更新 | 默认开启，模型自动更新已有记忆 |
| 记忆过期时间 | 7 天 / 30 天 / 180 天 / 永不过期 |
| 记忆抽取策略版本 | Pro / Lite，默认 Pro |
| 规则数量上限 | 每记忆库最多 50 条事实记忆规则 + 50 条用户画像规则 |

**检索参数（SearchMemory）**

| 参数 | 说明 |
| --- | --- |
| `user_id` | 记忆实体 ID，记忆隔离维度 |
| `messages` | 用于语义检索的对话记录 |
| `top_k` | 最大召回数量，1~100 |
| `min_score` | 相似度阈值 0.0~1.0，Pro 版本生效，默认 0.3；调优建议 0.5~0.7 |
| `plan_version` | `pro` / `lite`，不传默认 Pro |

控制台检索调试还提供「意图判别召回」（判断本轮是否需要召回）、「改写」（优化口语化查询）、「排序」（Rerank）三个开关。阈值过高会漏召，过低引入噪声；召回为空时先调低 `min_score` 排查。

**其他常用字段**

- `profile_schema`：AddMemory 传入画像模板 ID 才会提取画像，否则只写事实记忆；
- `meta_data`：建议用于记忆分类，便于精确检索；
- `timestamp` / `created_at`：分别为消息发生时间与记忆写入时间（Unix 秒），由服务端记录，调用方不可指定。

## 使用方式

### 前提条件

1. 在百炼控制台记忆库页面点击**立即开通**；
2. 获取 `DASHSCOPE_API_KEY` 与业务空间 ID，API Key 须属于同一业务空间；
3. 服务地址：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`。

Python SDK 安装 `pip install agentscope-runtime`，并显式设置 `MEMORY_SERVICE_ENDPOINT`（未设置时 SDK 不会自动选择业务空间地址）。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除。若环境为 mcp 2.x，需 `pip install agentscope-runtime "mcp<2"`，否则 import 报 `No module named 'mcp.server.fastmcp'`。详见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 接口一览

服务地址与鉴权说明见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| AddMemory | POST | `/add` |
| AddMemoryAsync | POST | `/add-async` |
| GetEvent | GET | `/events/{event_id}` |
| ListMemory | GET | `/memory_nodes` |
| SearchMemory | POST | `/memory_nodes/search` |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` |
| CreateProfileSchema / List / Get / Update | POST / GET / GET / PATCH | `/profile_schemas[/{id}]` |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` |

SearchMemory 默认仅检索事实记忆。

### 最小示例

```bash
# 写入
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3,"plan_version":"pro"}'
```

画像流程为：CreateProfileSchema → AddMemory（传 `profile_schema`）→ GetUserProfile。抽取为异步过程，首次查询可能返回空值，需按业务重试策略再查（示例中等待约 3 秒）。

### 集成路径

- **Agent Harness**：在百炼智能体中直接配置记忆库，无需写代码；
- **工作流插件**：为工作流应用赋予自动读写记忆能力；
- **自建链路**：直接调用 REST API / SDK，自行编排记忆注入；
- **OpenClaw 插件**：`openclaw plugins install @modelstudio/modelstudio-memory-for-openclaw`，通过 `before_agent_start` / `agent_end` 钩子实现 autoRecall / autoCapture。必填 `apiKey`、`userId`，可选 `topK`（默认 5）、`minScore`、`profileSchema`、`memoryLibraryId`、`projectId`。

> **注意**：OpenClaw 插件的 `minScore` 取值范围为 **0–100**（默认 0），与 API 侧 `min_score` 的 **0.0~1.0** 量纲不同，迁移配置时勿直接照搬数值。另外该插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

## 观测与审计

- **记忆观测**：将原始会话消息与关联的记忆变更并列展示，用于核对某段对话抽取/更新了哪些记忆；
- **记忆审计**：按记忆库、实体、时间范围（最近 7/30/90 天）和记忆 ID 筛选变更记录，查看变更前后快照，并通过「触发原因」区分自动抽取与手动操作。

事件语义：新增、更新、**软删除**（关闭启用开关，可恢复）、**恢复**、**删除**（不可恢复）。观测中的历史内容与当前记忆状态可能不一致，当前内容以记忆详情为准。

## 限制与注意事项

**限流**（阿里云账号级别，见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)）

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| add | 120 QPM |
| search | 300 QPM |

超限返回 HTTP `429`，建议退避重试；扩容需提交工单。

**其他约束**

- 每个账号自带一个默认记忆库，不可删除，可编辑名称/描述与规则；删除自定义记忆库将清除全部内容且不可恢复。
- 记忆按 `user_id` 隔离；跨业务场景可拆分多个记忆库。
- 记忆抽取异步执行，对话结束后需等待抽取完成再查看观测/详情。
- 时效性记忆处理：将 `timestamp` 格式化为 `[记录于 YYYY-MM-DD]` 前缀，并在系统提示词中同时给出当前日期与时效判断指令——只加时间戳不加指令，多数模型仍会把过期状态当作当前事实。硬失效则依靠规则的记忆过期时间。该做法仅适用于自行编排注入链路的应用，Agent Harness / 工作流插件由平台完成注入。
- 回填历史对话时无法指定 `timestamp`，可将原始日期写入记忆正文作为替代。

**计费**

记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）开始商业化计费。Add / Search 免费额度自商业化生效日起 3 个月内有效，逾期作废；10,000 条免费存储长期有效。Playground 体验同样消耗额度或产生按量费用。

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


