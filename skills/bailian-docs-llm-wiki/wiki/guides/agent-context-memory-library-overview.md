# agent context memory library overview

百炼记忆库（Memory）是面向大模型的跨会话长期记忆 API 服务：自动从对话中提取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。它提供开放 REST API 与 Python SDK，可接入任意应用，也支持多应用共享同一记忆库；同时提供控制台 Playground、记忆观测与审计能力。本页汇总记忆类型、策略版本、核心接口与参数、集成路径及限制，便于开发者快速定位所需文档。

## 记忆类型与核心概念

| 类型 | 说明 | 适用场景 |
| --- | --- | --- |
| 事实记忆 | 从对话中自动提取的关键事件与信息片段 | 动态事件信息 |
| 用户画像 | 基于自定义模板（`profile_schema`）提取的结构化属性 | 固定用户属性 |
| 技能记忆 | 从可复用轨迹中归纳的任务方法（名称、描述、内容） | 相似任务复用 |

关键术语：**记忆库**（存储容器，可多应用共享）、**记忆实体**（隔离维度，通常为 `user_id`）、**记忆规则**（定义提取/存储/检索行为）、**Rerank**（对初步召回结果重排序）。完整定义见 [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md)。

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 只列出"事实记忆 + 用户画像"两种内容，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 与控制台记忆详情已包含第三种"技能记忆"（含 `GetSkillExport` 导出接口）。以功能页为准，概念页尚未同步。

### Pro / Lite 策略版本

Add 与 Search 调用区分两个策略版本，核心差异是检索是否开启 Rerank：

- **Pro**：开启 Rerank，检索质量更高，适合准确性优先场景。
- **Lite**：跳过重排序，成本更低，适合高频调用。
- Add 的版本由事实记忆规则的 `plan_version` 决定（创建规则时选择）；Search 的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。
- 规则创建后可在控制台编辑或通过 API 修改 `plan_version`；修改仅影响新写入的记忆。

## 使用方式

### 前提条件

1. 在百炼控制台记忆库页面点击**立即开通**。
2. 获取 `DASHSCOPE_API_KEY` 与业务空间 ID，API Key 须属于同一业务空间。
3. 服务地址：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`。
4. Python SDK：`pip install agentscope-runtime`，并设置 `MEMORY_SERVICE_ENDPOINT`（未设置时 SDK 不会自动推导地址）。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除。若环境为 mcp 2.x，需 `pip install agentscope-runtime "mcp<2"`，否则 import 报 `No module named 'mcp.server.fastmcp'`。详见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 三步跑通

写入 → 查看 → 检索，全程使用同一 `user_id`：

```bash
# 1. 写入记忆（自动抽取事实）
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"messages":[{"role":"user","content":"每天上午9点提醒我喝水"}],"user_id":"user_001"}'

# 2. 列出记忆
curl -X GET "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes?user_id=user_001&page_size=10&page_num=1" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 语义检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3}'
```

### 接口一览

| 分类 | 接口 | 方法与路径 |
| --- | --- | --- |
| 记忆管理 | AddMemory / AddMemoryAsync | POST `/add`、`/add-async` |
| | GetEvent | GET `/events/{event_id}` |
| | ListMemory / SearchMemory | GET `/memory_nodes`、POST `/memory_nodes/search` |
| | GetMemoryNode / UpdateMemory / DeleteMemory | GET / PATCH / DELETE `/memory_nodes/{memory_node_id}` |
| | GetSkillExport | GET `/skill/export/{memory_node_id}` |
| 用户画像 | CreateProfileSchema / ListProfileSchemas / GetProfileSchema / UpdateProfileSchema | `/profile_schemas` 系列 |
| | GetUserProfile | GET `/profile_schemas/{id}/user_profile` |

完整参数与返回结构见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。`SearchMemory` 默认仅检索事实记忆。

### 用户画像流程

`CreateProfileSchema`（定义 `attributes`：name/description）→ `AddMemory` 传入 `profile_schema` → `GetUserProfile` 读取属性。**不传 `profile_schema` 不会提取画像**；提取为异步过程，首次查询可能为空，需按重试策略再查。示例见 [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md)。

### 集成路径

| 方式 | 说明 |
| --- | --- |
| Agent Harness | 控制台配置即可，无需写代码，用于百炼智能体 |
| 插件 | 为百炼工作流应用赋予记忆读写能力 |
| 直接调用 API | 自行编排记忆注入链路，可精细控制时效性与提示词 |

第三方 Agent 接入示例：[为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md)，通过 `before_agent_start` / `agent_end` 钩子实现 `autoRecall` 与 `autoCapture`，必填 `apiKey`、`userId`，可选 `topK`（默认 5）、`minScore`、`profileSchema`、`memoryLibraryId`、`projectId`。该插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

## 关键参数

**记忆规则**（每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则）：

| 参数 | 取值 |
| --- | --- |
| 规则指令 | 默认规则指令（推荐）或自定义 |
| 自动更新 | 默认开启，模型自动更新已有记忆 |
| 记忆过期时间 | 7 天 / 30 天 / 180 天 / 永不过期 |
| 记忆抽取策略版本 | Pro / Lite，不传默认 Pro |

**检索参数**：

| 参数 | 说明 | 建议 |
| --- | --- | --- |
| `user_id` | 记忆实体 ID | 必填 |
| `top_k` | 最大召回数量，1~100 | 按需 |
| `min_score` | 相似度阈值 0.0~1.0，仅 Pro 生效，默认 0.3 | 调试建议 0.5~0.7 |
| `plan_version` | Pro / Lite | 不传默认 Pro |
| 意图判别召回 | 判断当前对话是否需要召回 | 开启 |
| 改写 | 优化口语化查询 | 口语化提问时开启 |
| 排序（Rerank） | 目前仅支持 `gte-rerank-v2` | 高相关性需求时开启 |

阈值过高会漏召，过低引入噪声；召回为空时先调低 `min_score` 排查。调参方法见 [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md)。

**时效性字段**：每条记忆返回 `timestamp`（消息发生时间，服务端记录，调用方不可指定）与 `created_at`（写入时间）。回填历史对话时可将原始日期写入记忆正文。推荐做法是把 `[记录于 YYYY-MM-DD]` 前缀 + 当前日期 + 时效性指令一并注入系统提示词——只加时间戳不加指令，多数模型仍会按当前事实作答。参见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。

## 观测与审计

- **记忆观测**：按会话对照原始消息与关联记忆变更，适合检查"这段对话抽出了什么"。
- **记忆审计**：按记忆库 / 实体 / 时间 / 记忆 ID 筛选变更记录，查看变更前后快照，覆盖自动抽取与手动操作。事件类型：新增、更新、软删除（关闭启用开关）、恢复、删除。

两者时间范围均支持最近 7 / 30 / 90 天；审计需先选定具体记忆库才能筛选实体。软删除可恢复，确认删除不可恢复。详见 [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md)。

## 限制与注意事项

**限流**（阿里云账号级别）：全部接口合计 ≤ 3000 QPM，`add` 120 QPM，`search` 300 QPM。超限返回 HTTP `429`，建议退避重试；扩容需提交工单。见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。

**其他约束**：

- 每个账号自带一个默认记忆库，不可删除；预置"默认项目"事实记忆规则，有效期 180 天，可编辑不可删除。
- 删除记忆库将清除全部记忆且不可恢复。
- 记忆按 `user_id` 隔离；跨业务场景可建多个记忆库。
- 记忆抽取与画像提取均为异步，对话结束后需等待再核对结果。
- 本服务与 Managed Agents 的 Memory Store 分开管理。
- 商业化计费自 **2026 年 8 月 20 日 10:00**（北京时间）起生效；Add/Search 免费额度自生效日起 3 个月有效，10,000 条免费存储长期有效。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称"事实记忆与用户画像暂无失效日期"，但默认规则实际带有 180 天有效期（见 [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md)）。请以规则上配置的过期时间为准。

> **注意**：`min_score` 量纲在不同文档中不一致——记忆库 API 为 `0.0~1.0`（默认 0.3），而 OpenClaw 插件配置项 `minScore` 标注为 `0–100`（默认 0）。对接插件时按其文档取值，不要直接套用 API 的小数阈值。

> **注意**：[配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) 中 Lite 单价按类型区分（事实记忆 ¥0.018/次、用户画像 ¥0.025/次，Pro 均为 ¥0.03/次），而 FAQ 仅笼统描述"Lite 更便宜"。计价请以计费说明与规则配置页为准。

## 来源文档

- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


