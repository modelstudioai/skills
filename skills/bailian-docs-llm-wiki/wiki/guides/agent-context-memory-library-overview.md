# agent context memory library overview

百炼记忆库（Memory）是为大模型提供跨会话长期记忆的 API 服务：自动从对话中提取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。它提供开放的 REST API 与 Python SDK，可接入任意应用，也支持多应用共享同一记忆库。本页汇总记忆类型、接口、关键参数、接入方式与限制，便于开发者快速集成。

## 记忆类型与策略版本

记忆库支持三类记忆内容（详见 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md)）：

| 类型 | 说明 | 适用场景 |
| --- | --- | --- |
| 事实记忆 | 从对话自动提取的关键事件与信息片段 | 动态事件，如"每天 9 点提醒喝水" |
| 用户画像 | 按自定义模板提取的结构化属性（年龄、职业、爱好等） | 固定用户属性 |
| 技能记忆 | 从可复用轨迹归纳的任务方法（名称、描述、内容） | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 与 [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 仅描述"事实记忆 + 用户画像"两类，未覆盖技能记忆；技能记忆及其规则、`GetSkillExport` 接口以 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 和 API 文档为准。

**Pro / Lite 策略版本**：核心差异是检索时是否开启 Rerank（重排序模型仅支持 `gte-rerank-v2`）。

- Add 调用的版本由记忆规则的 `plan_version` 决定（创建/编辑规则时选择）。
- Search 调用的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。
- 规则创建后可修改策略版本，新写入记忆遵循新版本，已写入记忆不受影响。

## 服务地址与鉴权

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

- `{WorkspaceId}` 替换为业务空间 ID；`DASHSCOPE_API_KEY` 必须属于同一业务空间。
- 鉴权方式：`Authorization: Bearer $DASHSCOPE_API_KEY`。
- 首次使用需在百炼控制台记忆库页面点击**立即开通**。
- Python SDK：`pip install agentscope-runtime`，并设置 `MEMORY_SERVICE_ENDPOINT` 为上述地址（未设置时 SDK 不会自动选择业务空间地址）。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 已移除。若环境为 mcp 2.x，需 `pip install agentscope-runtime "mcp<2"`，否则 import 报 `No module named 'mcp.server.fastmcp'`。

## API 一览

完整接口见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

**记忆管理**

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

**用户画像**

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| CreateProfileSchema | POST | `/profile_schemas` |
| ListProfileSchemas | GET | `/profile_schemas` |
| GetProfileSchema | GET | `/profile_schemas/{profile_schema_id}` |
| UpdateProfileSchema | PATCH | `/profile_schemas/{profile_schema_id}` |
| GetUserProfile | GET | `/profile_schemas/{profile_schema_id}/user_profile` |

## 关键参数

**写入（AddMemory）**

| 参数 | 说明 |
| --- | --- |
| `messages` | 对话消息数组（`role` / `content`），系统据此抽取记忆 |
| `user_id` | 记忆实体 ID，记忆存储与检索的隔离维度 |
| `profile_schema` | 画像模板 ID；**不传则不会提取用户画像** |
| `meta_data` | 建议用于记忆分类，便于后续精确检索 |

**检索（SearchMemory）**

| 参数 | 说明 | 建议 |
| --- | --- | --- |
| `messages` | 当前对话，作为检索查询 | — |
| `top_k` | 最大召回数量，1~100 | 按需 |
| `min_score` | 最小分数阈值，仅 Pro 生效，默认 `0.3` | 控制台相似度阈值建议 `0.5~0.7` |
| `plan_version` | `Pro` / `Lite`，默认 Pro | 成本敏感场景用 Lite |

控制台**记忆检索**页还可开关：意图判别召回（建议开启，避免无关检索）、改写（口语化提问时开启）、排序（Rerank）。

**记忆规则（控制台配置）**

- 事实记忆规则：规则名称、规则指令（默认/自定义）、自动更新（默认开启）、记忆过期时间（7 / 30 / 180 天 / 永不过期）、抽取策略版本。
- 用户画像规则：字段名称、描述、初始值、抽取策略版本。
- 每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则。
- 默认记忆库预置一条"默认项目"事实记忆规则，有效期 180 天，不可删除但可编辑。

**记忆节点时间字段**：`timestamp` 为消息发生时间（服务端记录，调用方不可指定），`created_at` 为写入时间；回填历史对话时可将原始日期写进记忆正文替代。

> **注意**：阈值口径在不同文档中不一致——API 侧 `min_score` 默认 0.3（0~1），控制台建议 0.5~0.7，而 OpenClaw 插件的 `minScore` 取值范围为 0–100 且默认 0，接入时勿混用。另 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) 中 Lite 单价事实记忆为 ¥0.018/次、用户画像为 ¥0.025/次，与"Lite 统一 cheaper"的直觉不同，计费以计费说明为准。

## 使用方式

### 最小调用链路

```bash
# 写入
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 列出
curl -X GET "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes?user_id=user_001&page_size=10&page_num=1" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY"

# 检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3}'
```

Python SDK 对应 `AddMemory` / `ListMemory` / `SearchMemory` 等工具类，均为异步 `arun(...)`，用完需 `await xxx.close()`。三步上手流程见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

> **注意**：部分示例中 `plan_version` 写作小写 `"pro"`，而概念文档定义取值为 `Pro` / `Lite`；建议按 API 参考的枚举值传参。

### 用户画像流程

`CreateProfileSchema`（定义 `attributes`：name/description，可选 `extract_scene`）→ `AddMemory` 传入 `profile_schema` → `GetUserProfile`。画像提取为**异步**过程，首次查询可能无属性值，需按重试策略再查（示例中等待约 3 秒）。详见 [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md)。

### 集成路径

| 方式 | 说明 |
| --- | --- |
| Agent Harness | 在百炼智能体控制台配置记忆库，无需写代码 |
| 工作流插件 | 为百炼工作流应用自动读写记忆 |
| REST API / MCP Server / CLI / Agent Skill | 控制台"服务渠道"查看接入方式 |
| OpenClaw 插件 | `openclaw plugins install @modelstudio/modelstudio-memory-for-openclaw`，通过 `before_agent_start` / `agent_end` 钩子自动召回与捕获 |

OpenClaw 插件必填 `apiKey`、`userId`；可选 `autoCapture`/`autoRecall`（默认 true）、`topK`（默认 5）、`minScore`、`profileSchema`、`memoryLibraryId`、`projectId`（后三者不传时使用默认记忆库与默认片段规则）。插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

### 观测与审计

- **记忆观测**：按会话对照原始消息与关联的记忆变更，适合检查"这段对话抽取了什么"。
- **记忆审计**：按记忆库/实体/记忆 ID/时间（7、30、90 天）筛选变更事件（新增、更新、软删除、恢复、删除），查看变更前后快照与触发原因（自动抽取 vs 用户操作）。
- 关闭启用开关 = 软删除（可恢复）；点击删除并确认 = 不可恢复。

### 时效性记忆处理

自行编排注入链路时，建议将 `timestamp` 格式化为 `[记录于 YYYY-MM-DD]` 前缀，**同时**在系统提示词中给出当前日期与时效性判断指令——只加时间戳不加指令，多数模型仍会把过期状态当作当前事实。需要硬失效时叠加规则的记忆过期时间。该做法不适用于 Agent Harness / 工作流插件（注入由平台完成），参见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。

## 限制与注意事项

**限流**（阿里云账号级别，见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)）

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/memory_nodes/search` | 300 QPM |

超限返回 HTTP `429`，使用退避重试；扩容需提交工单。

**其他约束**

- 每个账号自带一个默认记忆库，不可删除；删除自定义记忆库会清除全部记忆且不可恢复。
- 记忆按记忆实体（`user_id`）隔离；跨业务场景可建多个记忆库。
- 记忆抽取与画像提取均为异步，写入后立即查询可能查不到，需重试。
- SearchMemory 默认仅检索事实记忆。
- 独立 Memory 服务与 Managed Agents 的 Memory Store 分开管理，勿混淆。
- 商业化计费自 **2026-08-20 10:00**（北京时间）起生效；Add/Search 免费额度自生效日起 3 个月有效，10,000 条免费存储长期有效。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称"事实记忆与用户画像暂无失效日期"，但默认规则有效期为 180 天且规则可配置过期时间；实际以记忆规则配置为准。该文档中"通过 UpdateProfileSchema / UpdateProfileSchema 修改 `plan_version`"疑为笔误（事实记忆规则与画像规则的更新入口不同），修改策略版本请以控制台规则编辑与 API 参考为准。

## 来源文档

- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


