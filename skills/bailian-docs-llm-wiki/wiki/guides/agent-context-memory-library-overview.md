# agent context memory library overview

百炼记忆库（Memory）是为大模型提供跨会话长期记忆的 API 服务：自动从对话中抽取关键信息并持久化，在后续会话中按语义检索相关记忆并注入上下文。服务通过业务空间专属域名提供 REST API，可接入任意应用，也支持多应用共享同一记忆库；控制台侧提供记忆库管理、检索调试、观测与审计能力。本页汇总记忆类型、关键参数、调用方式与限制，详细接口定义见长期记忆 API 参考。

## 记忆类型与功能

| 类型 | 来源 | 说明 | 适用场景 |
| --- | --- | --- | --- |
| 事实记忆 | 对话 | 自动抽取的关键事件与信息片段，如"每天上午 9 点提醒喝水" | 动态事件信息 |
| 用户画像 | 对话 + 自定义模板 | 结构化属性（年龄、职业、爱好等），按模板字段抽取 | 固定用户属性 |
| 技能记忆 | 可复用轨迹 | 归纳任务方法，含技能名称、描述、内容 | 相似任务复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 仅描述"事实记忆 + 用户画像"两种类型，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 与 [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) 已包含**技能记忆**（控制台统计、审计事件、`GetSkillExport` 接口均已支持）。以三类型为准，核心概念页尚未同步。

其他能力：

- **记忆实体隔离**：以 `user_id` 为隔离维度，不同实体记忆互不干扰；也可用多个记忆库区分业务。
- **默认记忆库**：账号自带，不可删除，可改名/改描述/加规则；预置一条"默认项目"事实记忆规则，有效期 180 天（可编辑，不可删除）。
- **规则容量**：每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则。
- **观测与审计**：观测按会话对照消息与记忆变更；审计按记忆库/实体/记忆 ID/时间查询新增、更新、软删除、恢复、删除，并查看前后快照。

## 策略版本 Pro / Lite

Add 与 Search 调用区分策略版本，核心差异是检索是否开启 Rerank（当前排序模型仅支持 `gte-rerank-v2`）。

| 版本 | Rerank | 适用场景 |
| --- | --- | --- |
| Pro | 开启，二次精排 | 准确性优先 |
| Lite | 关闭 | 高频调用、成本敏感 |

- **Add 的版本**由记忆规则的 `plan_version` 决定（创建/编辑规则时选择）。
- **Search 的版本**由请求参数 `plan_version` 独立控制，不传默认 Pro。
- 规则创建后可修改版本；新写入记忆遵循新版本，已写入记忆不受影响。
- 参考单价（见 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)）：事实记忆 Pro ¥0.03/次、Lite ¥0.018/次；用户画像 Pro ¥0.03/次、Lite ¥0.025/次。

> **注意**：文档中 `plan_version` 取值大小写不一致——概念页写作 `Pro`/`Lite`，[管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) 的 cURL 示例使用 `"plan_version": "pro"`。以 API 参考中的枚举为准，调用前确认大小写。

## 关键参数

### 记忆规则（控制台）

事实记忆规则：规则名称、规则指令（默认/自定义）、自动更新（默认开启）、记忆过期时间（7/30/180 天/永不过期）、抽取策略版本。
用户画像规则：规则名称 + 逐字段定义（字段名称、描述、初始值、策略版本）。

### 检索参数（SearchMemory / 控制台"记忆检索"）

| 参数 | 说明 | 建议 |
| --- | --- | --- |
| `user_id` | 记忆实体 ID | 与写入时一致 |
| `messages` | 用于检索的对话记录 | — |
| `top_k` | 最大召回数量，1~100 | 按需 |
| `min_score` | 最小分数阈值，**仅 Pro 生效**，默认 0.3 | 调试期 0.5~0.7 |
| `plan_version` | Pro / Lite，不传默认 Pro | — |
| 意图判别召回 | 判断当前对话是否需要召回 | 开启 |
| 改写 | 查询改写，提升语义匹配 | 口语化提问时开启 |
| 排序 | 结果重排 | 高相关性要求时开启 |

阈值过高会漏召，过低引入噪声；召回为空时先调低 `min_score` 排查。

### 其他字段

- `meta_data`：建议用于记忆分类，便于精确检索。
- `profile_schema`：AddMemory 传入画像模板 ID，**不传则不抽取画像**。
- `timestamp` / `created_at`：分别为消息发生时间（服务端记录，调用方不可指定）与记忆写入时间，Unix 秒级。

## 使用方式

### 服务地址与鉴权

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
Authorization: Bearer $DASHSCOPE_API_KEY
```

`{WorkspaceId}` 为业务空间 ID，API Key 须属于同一业务空间。首次使用需在控制台记忆库页面点击**立即开通**。

### 接口一览

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| AddMemory | POST | `/add` |
| AddMemoryAsync | POST | `/add-async` |
| GetEvent | GET | `/events/{event_id}` |
| ListMemory | GET | `/memory_nodes` |
| SearchMemory | POST | `/memory_nodes/search`（默认仅检索事实记忆） |
| GetMemoryNode | GET | `/memory_nodes/{memory_node_id}` |
| UpdateMemory | PATCH | `/memory_nodes/{memory_node_id}` |
| DeleteMemory | DELETE | `/memory_nodes/{memory_node_id}` |
| GetSkillExport | GET | `/skill/export/{memory_node_id}` |
| CreateProfileSchema / List / Get / Update | POST/GET/GET/PATCH | `/profile_schemas[/{id}]` |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` |

完整清单与最小示例见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

### 三步跑通（写入 → 查看 → 检索）

```bash
# 1. 写入
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 2. 列出
curl -X GET "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes?user_id=user_001&page_size=10&page_num=1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3}'
```

Python SDK：`pip install agentscope-runtime`，并设置 `MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"`（未设置时 SDK 不会自动选择服务地址）。工具类位于 `agentscope_runtime.tools.modelstudio_memory`（`AddMemory` / `ListMemory` / `SearchMemory` / `CreateProfileSchema` / `GetUserProfile`），均为异步 `arun()`，用完 `close()`。

> **注意**：`agentscope-runtime` 依赖 `mcp.server.fastmcp`，该模块在 mcp 2.x 中已移除。若环境为 mcp 2.x，需 `pip install agentscope-runtime "mcp<2"`，否则 import 报 `No module named 'mcp.server.fastmcp'`。详见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

### 用户画像流程

创建模板（`CreateProfileSchema`，定义 `attributes`）→ `AddMemory` 传入 `profile_schema` → `GetUserProfile` 获取属性。抽取为**异步**过程，示例中等待约 3 秒；首次查询可能无值，需按业务重试策略再查。完整 cURL/Python 见 [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md)。

### 集成路径

| 方式 | 说明 |
| --- | --- |
| Agent Harness | 控制台配置，百炼智能体直接获得跨会话记忆，无需写代码 |
| 工作流插件 | 百炼工作流应用执行时自动读写记忆 |
| 自行编排 API | 自定义召回与注入链路（可做时效性处理） |
| MCP Server / CLI / Agent Skill | 控制台"服务渠道"页查看接入方式 |

第三方示例：[为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md)，通过 `before_agent_start` / `agent_end` 钩子实现 autoRecall / autoCapture，配置项含 `apiKey`、`userId`（必填）、`topK`（默认 5）、`minScore`（默认 0）、`profileSchema`、`memoryLibraryId`、`projectId`。

> **注意**：OpenClaw 插件的 `minScore` 取值范围为 **0–100**，与 API 侧 `min_score` 的 **0.0~1.0** 量纲不同，迁移配置时不要直接复用数值。该插件为统一配置，所有 Agent 共享同一记忆，暂不支持按 Agent 独立配置。

## 限制与注意事项

**限流**（阿里云账号级别，见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)）：

| 范围 | 限流 |
| --- | --- |
| 全部接口合计 | 3000 QPM |
| `/add` | 120 QPM |
| `/memory_nodes/search` | 300 QPM |

超限返回 HTTP `429`，使用退避重试；扩容需提交工单。

**数据与生命周期**：

- 删除记忆库会清除其中全部记忆且**不可恢复**；默认记忆库不可删除。
- 记忆"停用"（软删除，可恢复）与"删除"（不可恢复）是不同操作，审计中分别记录为软删除/恢复与删除。
- 记忆抽取与画像抽取均为异步，对话结束后需等待抽取完成再查看观测/详情。

**计费**：记忆库将于 **2026 年 8 月 20 日 10:00（北京时间）** 开始商业化计费；Add/Search 免费额度自商业化生效日起 3 个月有效，10,000 条免费存储长期有效。Playground 体验同样消耗额度。

> **注意**：[常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) 称"事实记忆与用户画像暂无失效日期"，但默认记忆库预置规则的记忆过期时间为 **180 天**。实际有效期以所用记忆规则的配置为准。同一 FAQ 中"通过 UpdateProfileSchema / UpdateProfileSchema 修改 `plan_version`"存在重复笔误，事实记忆规则的版本应在控制台规则编辑页或对应规则更新接口修改。

**时效性记忆**：仅注入记忆正文时，模型会把过期状态当作当前事实。推荐做法（见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)）：读取 `timestamp` 格式化为 `[记录于 YYYY-MM-DD]` 前缀，**同时**在系统提示词中给出当前日期并显式要求判断时效性——只加时间戳不加指令，多数模型会忽略日期。回填历史对话时无法指定 `timestamp`，可将原始日期写入记忆正文替代。该方式仅适用于自行编排注入链路的应用；规则的"记忆过期时间"负责硬失效，两者可叠加。

**其他**：本记忆库服务与 Managed Agents 的 Memory Store 分开管理，不要混用配置。

## 来源文档

- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)


