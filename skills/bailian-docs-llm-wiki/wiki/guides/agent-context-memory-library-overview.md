# agent context memory library overview

百炼记忆库（Memory）是为大模型提供跨会话长期记忆的 API 服务：自动从对话中提取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。它提供完整的开放 REST API（写入、检索、更新、删除、画像模板管理），可接入任意应用，也支持多应用共享同一记忆库。本页汇总记忆类型、关键参数、调用方式与限流约束，面向自行编排记忆链路的开发者。

## 功能与记忆类型

记忆库以**记忆库（容器）→ 记忆规则 → 记忆实体（`user_id`）** 三层组织数据，记忆的存储与检索按记忆实体隔离。

| 记忆类型 | 说明 | 适用场景 |
| --- | --- | --- |
| 事实记忆 | 从对话中自动提取的关键事件与信息片段 | 动态事件，如"每天上午 9 点提醒喝水" |
| 用户画像 | 按自定义模板（`profile_schema`）提取的结构化属性 | 固定属性，如年龄、职业、爱好 |
| 技能记忆 | 从可复用轨迹中归纳的任务方法（名称、描述、内容） | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 只描述了事实记忆与用户画像两种类型，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 与观测/审计页面已包含**技能记忆**（对应 `GetSkillExport` 接口）。以较新的三类型描述为准。

**Pro / Lite 策略版本**：核心差异是检索时是否开启 Rerank（重排序模型仅支持 `gte-rerank-v2`）。

- Add 调用的版本由记忆规则的 `plan_version` 决定（创建/编辑规则时选择）。
- Search 调用的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。
- 规则创建后可修改策略版本，仅影响新写入的记忆。

## 关键参数

### 记忆规则配置（控制台）

| 参数 | 取值 / 说明 |
| --- | --- |
| 规则指令 | 默认规则指令（推荐）或自定义规则指令 |
| 自动更新 | 开启后模型自动更新已有记忆内容，默认开启 |
| 记忆过期时间 | 7 天 / 30 天 / 180 天 / 永不过期；默认规则预置 180 天 |
| 记忆抽取策略版本 | Pro（开启 Rerank）/ Lite（关闭 Rerank），不传默认 Pro |
| 画像字段 | 字段名称、描述（引导抽取）、初始值、策略版本 |

每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则。账号自带一个默认记忆库，不可删除，预置一条不可删除但可编辑的"默认项目"事实记忆规则。详见 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)。

### 检索参数（SearchMemory / 控制台记忆检索）

| 参数 | 说明 | 建议 |
| --- | --- | --- |
| `user_id` | 记忆实体 ID，隔离维度 | 必填 |
| `messages` | 用于检索的对话记录 | — |
| `top_k` | 最大召回数量，1~100 | 按需 |
| `min_score` | 相似度阈值，`0.0~1.0`，**仅 Pro 生效**，默认 `0.3` | 0.5~0.7 |
| `plan_version` | `Pro` / `Lite`，默认 Pro | 成本敏感用 Lite |
| 意图判别召回 | 判断当前对话是否需要召回，避免无关检索 | 开启 |
| 改写 | 对查询做语义改写 | 口语化提问时开启 |
| 排序（Rerank） | 对结果重排 | 高相关性要求时开启 |

> **注意**：阈值口径在不同文档中不一致。API 侧 `min_score` 为 `0.0~1.0`（默认 0.3，仅 Pro 生效），而 [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) 中插件的 `minScore` 默认 `0`、范围标注为 0–100。接入插件时按其自身口径配置，不要直接套用 API 的 0.5~0.7。

> **注意**：`plan_version` 在概念文档中写作 `Pro`/`Lite`，而 [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) 的示例使用小写 `"pro"`。以 API 参考中的枚举定义为准，避免大小写混用。

### 时间戳字段

每条记忆节点返回 `timestamp`（消息发生时间，服务端接收该轮对话的时间，Unix 秒）与 `created_at`（记忆写入时间）。`timestamp` 由服务端记录，调用方不可指定；回填历史对话时可将原始日期写入记忆正文替代。

## 使用方式

### 服务地址与鉴权

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
Authorization: Bearer $DASHSCOPE_API_KEY
```

`{WorkspaceId}` 替换为业务空间 ID，API Key 须属于同一业务空间。首次使用需在控制台记忆库页面点击**立即开通**。

### 接口一览

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| AddMemory | POST | `/add` |
| AddMemoryAsync | POST | `/add-async` |
| GetEvent | GET | `/events/{event_id}` |
| ListMemory | GET | `/memory_nodes` |
| SearchMemory | POST | `/memory_nodes/search`（默认仅检索事实记忆） |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` |
| CreateProfileSchema / ListProfileSchemas / GetProfileSchema / UpdateProfileSchema | POST / GET / GET / PATCH | `/profile_schemas[/{id}]` |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` |

完整参数见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

### 最小调用示例

```bash
# 写入：自动提取事实记忆
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3}'
```

### Python SDK

```bash
pip install agentscope-runtime "mcp<2"
export DASHSCOPE_API_KEY="sk-xxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"
```

`agentscope_runtime.tools.modelstudio_memory` 提供 `AddMemory` / `ListMemory` / `SearchMemory` / `CreateProfileSchema` / `GetUserProfile` 等工具类，均为 `await tool.arun(...)` 异步调用，用完需 `await tool.close()`。未设置 `MEMORY_SERVICE_ENDPOINT` 时 SDK 不会自动推断业务空间地址。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除。若环境为 mcp 2.x，必须约束 `"mcp<2"`，否则 import 报 `No module named 'mcp.server.fastmcp'`。参见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 用户画像流程

创建画像模板（`CreateProfileSchema`，定义 `attributes`）→ `AddMemory` 时传入 `profile_schema`（**不传则不会提取画像**）→ `GetUserProfile` 获取属性。画像提取为异步过程，首次查询可能为空，需按重试策略再查。

### 集成路径

| 方式 | 说明 |
| --- | --- |
| Agent Harness | 在百炼智能体控制台配置记忆库，无需写代码 |
| 工作流插件 | 为百炼工作流应用自动读写记忆 |
| REST API / MCP Server / CLI / Agent Skill | 控制台"服务渠道"页查看接入方式 |
| OpenClaw 插件 | `openclaw plugins install @modelstudio/modelstudio-memory-for-openclaw`，通过 `before_agent_start` / `agent_end` 钩子自动召回与捕获 |

OpenClaw 插件关键配置：`apiKey`、`userId`（必填），`autoCapture`/`autoRecall`（默认 true）、`topK`（默认 5）、`minScore`、`profileSchema`、`memoryLibraryId`、`projectId`（不传则用默认记忆库与默认片段规则）。注册 `slots.memory` 会自动禁用内置 `memory-core` 与 `memory-lancedb`；插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

## 观测与审计

- **记忆观测**：按会话对照原始消息与该会话关联的记忆变更（新增/更新），支持最近 7/30/90 天。会话关联的变更历史**不包含**该实体的全部手动操作。
- **记忆审计**：按记忆库、实体、时间、记忆 ID 查询全部变更（新增、更新、软删除、恢复、删除），可查看变更前后快照与触发原因（自动抽取 vs 用户操作）。需先选择具体记忆库才能筛选实体。

"关闭启用开关"= 软删除（可恢复）；"删除"= 不可恢复。详见 [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md)。

## 限制与注意事项

**限流**（阿里云账号级别）：

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/memory_nodes/search` | 300 QPM |

超限返回 HTTP `429`，使用退避重试；扩容需提交工单。见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。

**其他约束与坑点**：

- 记忆抽取与画像提取均为**异步**，对话结束后需等待再查询记忆详情/观测记录。
- 删除记忆库会清除全部记忆且不可恢复；默认记忆库不可删除。
- 记忆过期时间负责"硬失效"（到期不再参与检索），时间戳注入负责模型层面的时效判断，两者可叠加。
- 时效性处理：仅注入 `[记录于 YYYY-MM-DD]` 前缀而不加时效指令时，多数模型仍按当前事实作答；必须同时给出当前日期与显式时效判断指令。该做法仅适用于自行编排注入链路的场景，Agent Harness / 工作流插件由平台完成注入，不适用。参见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。
- 检索召回为空时，先调低 `min_score`（Pro 默认 0.3）排查，再检查 `user_id`、规则选择与业务空间是否一致。
- 建议用 `meta_data` 对记忆分类，便于后续精确检索与管理。

**计费**：记忆库将于 **2026 年 8 月 20 日 10:00（北京时间）** 开始商业化计费，Add / Search 按 Pro / Lite 分别计价。Add 与 Search 的免费额度自商业化生效日起 3 个月有效，10,000 条免费存储长期有效。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/integration-overview/faq.md) 中"记忆内容暂无失效日期"的表述与默认规则预置 180 天有效期存在歧义——实际是否过期取决于规则上的**记忆过期时间**配置，默认项目规则为 180 天。另 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) 中 Lite 单价在事实记忆（¥0.018/次）与用户画像（¥0.025/次）处不同，且 FAQ 提到修改策略版本的接口写作"UpdateProfileSchema / UpdateProfileSchema"（疑似笔误），实际单价与接口以计费说明和 API 参考为准。

## 来源文档

- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


