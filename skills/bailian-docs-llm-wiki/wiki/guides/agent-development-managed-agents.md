# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，负责管理会话状态、沙箱环境及工具执行。它支持长时运行、有状态的多步任务，适用于代码执行、文件处理及复杂工作流编排，开发者只需关注 Agent 逻辑而无需维护底层基础设施。

## 核心概念与架构

Managed Agents 由以下核心资源组成，彼此解耦且可复用：

*   **Agent（智能体）**：模型、系统提示词、工具、MCP 服务和 Skill 的组合配置。创建后通过 ID 引用，每次保存自动产生新版本。
*   **Environment（运行环境）**：定义工具调用的执行沙箱（云端容器），包含预装包和网络策略配置。
*   **Session（会话）**：Agent 在指定 Environment 中的一次运行实例。创建时会快照当时的 Agent 配置，后续编辑不影响已有会话。
*   **Event（事件）**：应用与智能体之间交换的消息（如用户消息、工具调用结果、状态变更），通过 SSE 实时推送并在服务端持久化。

> **注意**：Managed Agents 与传统“智能体应用”不同，前者为服务端维护状态的独立沙箱模式，后者为无状态共享运行时。详见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。

## 支持的模型与功能

### 模型选择
当前主要支持通义千问系列模型，具体可用列表以控制台为准。常见组合包括：
*   **旗舰模型**：`qwen3.8-max`、`qwen3.7-max`，适合复杂规划、多智能体协调者角色。
*   **均衡/廉价模型**：`qwen3.7-plus`、`qwen3.6-flash`，适合 token 密集型的阅读、检索或子任务执行，用于成本分层优化。

### 内置工具集
Agent 可在沙箱中自主调用以下工具：
*   **命令执行**：`bash`（运行 shell 命令）。
*   **文件操作**：`read`, `write`, `edit`, `glob`, `grep`（读写、搜索、编辑沙箱内文件）。
*   **网络访问**：`web_search`（搜索互联网）、`web_fetch`（读取网页正文）。
*   **任务管理**：`todo_write`（维护待办列表）、`mark_artifacts`（标记最终交付物）。
*   **知识检索**：`search_knowledgebases`（需单独配置知识库服务 ID）。

> **注意**：`web_search` 按次计费，`web_fetch` 目前限时免费。若启用 `default_config.enabled: true`，将默认开启所有内置工具；若需精细控制，建议设为 `false` 并在 `configs` 中显式启用所需工具。详见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。

### 扩展能力
*   **MCP 服务**：支持接入官方市场 MCP 或自定义 MCP Server（插件、脚本部署、AI 网关等类型）。
*   **Skills**：上传 zip 包形式的技能集合，封装端到端任务流程。
*   **多智能体协作**：通过 `coordinator` 模式编排多个成员 Agent，实现并行研究与汇总。

## 关键参数与配置

### Agent 定义
创建 Agent 时需指定 `name`、`model` 和可选的 `system` 提示词。
```json
{
  "name": "data-analyst",
  "model": {"id": "qwen3.8-max"},
  "system": "你是数据分析专家...",
  "tools": [
    {
      "type": "builtin_toolkit",
      "default_config": {"enabled": false},
      "configs": [{"name": "bash", "enabled": true}]
    }
  ]
}
```

### Session 创建与会话状态
创建 Session 时需绑定 `agent` 和 `environment_id`。会话状态机包含 `idle`、`running` 和 `terminated`。
*   **中断与审批**：当工具需要人工确认时，会话进入 `idle` 且 `stop_reason=requires_action`。此时不能发送普通消息，必须提交 `tool_approval_response` 或发送 `interrupt`。
*   **沙箱持久化**：默认情况下，会话空闲后沙箱回收。若需跨运行保留文件和环境修改，需在创建 Session 时开启 `sandbox.enable_snapshot=true`。

### 上下文挂载资源
*   **文件**：单个最大 50 MB，挂载路径前缀为 `/mnt/session/uploads`。支持运行时动态追加或卸载。
*   **Git 仓库**：仅能在创建 Session 时挂载，最多 10 个。必须同时开启沙箱持久化。
*   **记忆库 (Memory Store)**：跨会话持久化的文件树，挂载路径为 `/mnt/memory/<名称>`。创建后不可新增或卸载。

> **注意**：Git 仓库和记忆库不支持运行时动态挂载或卸载，只有文件支持。详见 [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md)。

## 使用方式

### 1. 控制台快速开始
适合调试和原型验证。步骤如下：
1.  配置智能体（选择模型、勾选工具）。
2.  配置运行环境（选择云端托管，设置预装包）。
3.  发起会话并发送第一条消息。
4.  在预览界面查看 SSE 事件流和工具调用过程。

### 2. API 集成
生产环境推荐通过 REST API 驱动。
*   **鉴权**：使用 DashScope API Key (`Authorization: Bearer <key>`)。
*   **流程**：
    1.  `POST /agents` 创建智能体。
    2.  `POST /environments` 创建环境。
    3.  `POST /sessions` 创建会话。
    4.  `GET /sessions/{id}/events/stream` 订阅 SSE 事件流。
    5.  `POST /sessions/{id}/events` 发送用户消息或审批响应。

> **重要**：客户端应先建立 SSE 订阅连接，再发送消息，以避免错过即时响应或错误事件。详见 [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)。

### 3. AI Native 接入
*   **Skill 方式**：在 Claude Code、Qwen Code 等 AI 工具中安装 `alibabacloud-bailian-managed-agent` Skill，通过自然语言指令管理 Agent 资源。
*   **CLI 方式**：使用 `bailian-cli` (`bl`) 命令，通过 `agents.yaml` 以基础设施即代码（IaC）方式声明和管理 Agent、Environment 等资源。

## 限制与注意事项

1.  **地域限制**：当前 Managed Agents 仅支持 `cn-beijing` 区域。
2.  **文件配额**：单个工作空间文件总容量上限 100 GB，单个文件最大 50 MB，保存时效 30 天。
3.  **产出物同步**：平台自动扫描 `/mnt/session/outputs` 目录，单次上限 200 个文件。超过此数量建议使用 `mark_artifacts` 手动标记或打包压缩。
4.  **安全合规**：沙箱涉及基础云资源，严禁安装盗版软件或进行违规操作。密钥应通过 Vault 注入，避免明文出现在代码或日志中。
5.  **版本锁定**：Session 创建时会锁定 Agent 的版本快照。更新 Agent 不会改变已存在 Session 的行为，如需生效需新建 Session。

## 来源文档

- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-ai-native)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)


