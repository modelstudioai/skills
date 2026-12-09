# agent context memory library overview

记忆库（Memory Library）是百炼平台为大模型提供跨会话长期记忆的 API 服务。它自动从对话中提取关键信息并持久化存储，在后续对话中基于语义检索相关记忆注入上下文，使智能体能够持续理解用户偏好和历史信息。本文汇总记忆库的核心概念、API 接口、配置方式与使用限制，帮助开发者快速完成集成。

## 核心概念与记忆类型

记忆库支持三种记忆内容：

| 类型 | 说明 | 适用场景 |
|------|------|----------|
| **事实记忆** | 从对话中自动提取的关键事件和信息片段 | 动态事件，如"用户每天上午 9 点需要喝水提醒" |
| **用户画像** | 基于自定义模板提取的结构化属性 | 固定属性，如年龄、职业、爱好 |
| **技能记忆** | 从可复用轨迹中归纳的任务方法 | 相似任务的复用 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) 页面仅列出事实记忆和用户画像两种类型，而 [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) 页面已新增技能记忆。以记忆库主页面为准，技能记忆为后续扩展能力。

记忆的隔离维度为**记忆实体**，通常用 `user_id` 标识，不同用户的记忆互不干扰。每个账号自带一个默认记忆库（不可删除），也可创建多个记忆库用于不同业务场景。

### Pro 与 Lite 策略版本

Add 和 Search 调用区分两个策略版本，核心区别在于检索时是否开启 Rerank（重排序）：

- **Pro**：开启 Rerank，检索质量更高，适合对准确性要求高的场景。
- **Lite**：关闭 Rerank，成本更低，适合高频调用、成本敏感的场景。

Add 调用的版本由事实记忆规则的 `plan_version` 决定；Search 调用的版本由请求参数 `plan_version` 独立控制，不传时默认 Pro。排序目前仅支持 `gte-rerank-v2` 模型。

## API 接口与服务地址

所有接口通过业务空间专属域名提供服务，基础地址为：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/
```

鉴权方式为 `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 须属于同一业务空间。详细接口列表参见 [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md)。

### 主要接口

**记忆管理：**

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| AddMemory | POST | `/add` | 写入对话，自动提取记忆 |
| AddMemoryAsync | POST | `/add-async` | 异步提交记忆抽取任务 |
| ListMemory | GET | `/memory_nodes` | 分页列出记忆节点 |
| SearchMemory | POST | `/memory_nodes/search` | 语义检索记忆，默认仅检索事实记忆 |
| UpdateMemory | PATCH | `/memory_nodes/{id}` | 更新记忆内容 |
| DeleteMemory | DELETE | `/memory_nodes/{id}` | 删除记忆节点 |

**用户画像：**

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateProfileSchema | POST | `/profile_schemas` | 创建画像模板 |
| GetUserProfile | GET | `/profile_schemas/{id}/user_profile` | 获取用户画像 |

### 最小调用示例

写入记忆：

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

检索记忆：

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
    "user_id": "user_001",
    "messages": [{"role": "user", "content": "我需要做什么？"}],
    "top_k": 10,
    "min_score": 0.3
  }'
```

Python SDK 安装：`pip install agentscope-runtime`。若环境中 mcp 为 2.x 版本，需约束 `pip install agentscope-runtime "mcp<2"`，否则会报 `No module named 'mcp.server.fastmcp'`。使用前须设置环境变量 `MEMORY_SERVICE_ENDPOINT`。完整上手流程参见 [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md)。

## 关键参数

### 检索参数

| 参数 | 说明 | 建议值 |
|------|------|--------|
| `top_k` | 最大召回数量（1~100） | 按需设置 |
| `min_score` | 相似度阈值（0.0~1.0），Pro 版本生效，默认 0.3 | 0.5~0.7 |
| `plan_version` | 策略版本，`pro` 或 `lite` | 默认 pro |
| 意图判别召回 | 判断当前对话是否需要召回记忆 | 开启 |
| 改写 | 对查询优化改写，提升语义检索准确率 | 口语化提问时开启 |

> **注意**：OpenClaw 插件中 `minScore` 的取值范围为 0–100（整数），与 API 接口的 0.0–1.0（浮点数）不同，集成时需注意单位换算。

### 记忆规则配置

每个记忆库最多可配置 50 条事实记忆规则和 50 条用户画像规则。事实记忆规则的关键参数包括：

- **规则指令**：定义记忆抽取策略，可选默认或自定义。
- **自动更新**：开启后模型自动更新已有记忆内容，默认开启。
- **记忆过期时间**：7 天 / 30 天 / 180 天 / 永不过期。默认规则预置 180 天。
- **记忆抽取策略版本**：Pro 或 Lite，创建后可修改，修改仅影响新写入的记忆。

详细配置步骤参见 [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md)。

## 集成方式

记忆库提供两种平台内集成路径（详见 [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md)）：

| 方式 | 说明 | 适用场景 |
|------|------|----------|
| **Agent Harness** | 在百炼智能体控制台直接配置，无需写代码 | 快速接入百炼智能体 |
| **工作流插件** | 为百炼工作流应用添加记忆能力 | 工作流应用 |

对于外部 Agent 框架，可通过 REST API 自行编排记忆读写链路。例如 OpenClaw 提供了专用记忆插件 `@modelstudio/modelstudio-memory-for-openclaw`，通过 `before_agent_start` 和 `agent_end` 两个生命周期钩子自动完成记忆召回与捕获。

### 时效性记忆处理

通过 API 自行编排时，建议利用记忆节点的 `timestamp` 字段（Unix 秒级时间戳）处理时效性问题：将时间戳格式化为 `[记录于 YYYY-MM-DD]` 前缀注入上下文，并在系统指令中给出当前日期和时效判断要求。仅附加时间戳而不加时效指令时，多数模型会忽略日期。此方式不适用于 Agent Harness 或工作流插件接入（记忆注入由平台完成）。详见 [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md)。

## 观测与审计

- **记忆观测**：将会话消息与关联的记忆变更放在同一视图中，便于对照原始对话检查抽取结果。
- **记忆审计**：按记忆库、实体、时间和记忆 ID 查询变更记录，支持查看变更前后快照，覆盖新增、更新、软删除、恢复和删除事件。

两者均支持最近 7 天 / 30 天 / 90 天的时间范围筛选。记忆抽取为异步过程，对话结束后需等待抽取完成再查看。

## 限制与注意事项

### 限流

| 范围 | 限制 |
|------|------|
| 全部接口总计 | 3000 QPM（阿里云账号级别） |
| add 接口 | 120 QPM |
| search 接口 | 300 QPM |

超出限流返回 HTTP `429`，建议使用退避重试策略。如需扩容可提交工单申请。详见 [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。

### 其他注意事项

- **商业化计费**：记忆库将于 2026 年 8 月 20 日 10:00（北京时间）正式开始商业化计费。Add 和 Search 的免费额度自商业化生效日起 3 个月内有效，10,000 条免费存储无有效期限制。
- **默认记忆库不可删除**，但可编辑名称、描述和记忆规则。删除自定义记忆库后所有记忆内容不可恢复。
- **画像提取是异步过程**，调用 AddMemory 传入 `profile_schema` 后，首次查询 GetUserProfile 可能尚未返回属性值，需按业务重试策略再次查询。
- **记忆停用与删除是不同操作**：关闭启用开关为软删除，可恢复；确认删除后不可恢复。
- **记忆库与 Managed Agents 的 Memory Store 分开管理**，本页所述为独立 Memory 服务。

## 来源文档

- [记忆库概览](../../raw/application-user-guide/agent-context/memory-library-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/overview)
- [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library-overview)
- [快速开始](../../raw/application-user-guide/agent-context/memory-library-overview/overview/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/memory-library-overview/overview/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/concepts)
- [记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/memory-library.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-library)
- [长期记忆 API](../../raw/application-user-guide/agent-context/memory-library-overview/long-term-memory-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-2-0)
- [创建与删除记忆库](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-memory)
- [配置记忆规则](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/configure-rules.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/configure-rules)
- [使用用户画像](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/user-profile)
- [管理记忆](../../raw/application-user-guide/agent-context/memory-library-overview/create-memory/manage-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/manage-memory)
- [观测与审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observability)
- [记忆观测](../../raw/application-user-guide/agent-context/memory-library-overview/observability/observation.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/observation)
- [记忆审计](../../raw/application-user-guide/agent-context/memory-library-overview/observability/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/audit)
- [常见问题](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/faq)
- [最佳实践](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/best-practices)
- [为 OpenClaw 配置长期记忆插件](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/modelstudio-memory-for-openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/modelstudio-memory-for-openclaw)
- [集成方式概览](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/integration-overview)
- [处理时效性记忆](../../raw/application-user-guide/agent-context/memory-library-overview/best-practices/time-sensitive-memories.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/time-sensitive-memories)
- [限流说明](../../raw/application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/limits)


