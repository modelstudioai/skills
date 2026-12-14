# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，负责管理会话状态、沙箱环境及工具执行。它支持长时运行、有状态的多步任务，适用于代码执行、文件处理及复杂工作流编排，开发者只需关注 Agent 逻辑而无需维护底层基础设施。

## 核心概念与架构

Managed Agents 由三个核心资源组成，彼此解耦且可复用：

*   **Agent（智能体）**：包含模型、系统提示词、工具配置及 MCP/Skill 挂载的可版本化配置。创建后通过 ID 引用，每次更新自动产生新版本 [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md)。
*   **Environment（运行环境）**：云端托管的沙箱容器，定义工具执行的隔离环境。支持预装包（apt/pip/npm）和网络策略配置。
*   **Session（会话）**：Agent 在指定 Environment 中的一次运行实例。服务端持久化事件历史，支持中断、续接和状态查询。

### 适用场景
相比传统的无状态智能体应用，Managed Agents 更适合：
1.  **长时运行任务**：多步工具调用可持续数分钟至数小时，保持上下文和文件系统状态。
2.  **代码与文件处理**：在独立沙箱中运行脚本、安装依赖、读写文件。
3.  **低运维开销**：平台托管沙箱编排、代理循环和工具执行基础设施。

## 关键功能与配置

### 1. 内置工具集
Agent 通过内置工具与沙箱交互，主要包括：
*   **命令执行**：`bash`（运行 shell 命令）。
*   **文件操作**：`read`, `write`, `edit`, `glob`, `grep`。
*   **网络访问**：`web_search`（搜索互联网），`web_fetch`（读取网页正文）。注意这两者单独计费 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。
*   **任务管理**：`todo_write`（维护待办列表），`mark_artifacts`（标记产出物）。
*   **知识检索**：`search_knowledgebases`（需通过知识库检索策略配置，非直接勾选）。

> **注意**：配置工具时，若使用 `builtin_toolkit`，必须显式在 `configs` 列表中启用所需工具。设置 `default_config.enabled: true` 会默认启用该工具包下**全部**内置工具，而非仅启用列出的部分，这可能导致意外的高成本或安全风险 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)。

### 2. 扩展能力
*   **MCP 服务**：支持接入阿里云百炼市场官方 MCP 或自定义 MCP Server（插件、脚本部署、AI 网关等）。挂载后其下工具默认启用，可按需关闭单个工具 [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md)。
*   **Skills（技能）**：打包的端到端任务流程（zip 格式，含 `SKILL.md`）。上传后需通过内容审查才能挂载到 Agent。
*   **多智能体协作**：通过 `multiagent` 字段配置 Coordinator 编队，允许一个协调者 Agent 编排多个成员 Agent 并行或串行执行任务。

### 3. 上下文管理
会话可通过 `resources` 挂载外部数据：
*   **文件**：上传至平台的文件，挂载到 `/mnt/session/uploads`。单个文件最大 50 MB，总容量上限 100 GB。
*   **Git 仓库**：创建会话时检出代码到 `/workspace/<路径>`。**必须开启沙箱持久化** (`sandbox.enable_snapshot=true`) 才能挂载 Git 仓库 [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md)。
*   **记忆库 (Memory Store)**：跨会话持久化的文件树，挂载到 `/mnt/memory/<名称>`。支持内置记忆和百炼记忆库两种提供方。

## 使用方式

### API 快速开始
典型的工作流包括以下步骤：
1.  **创建 Agent**：指定模型（如 `qwen3.8-max`）、System Prompt 和 Tools。
2.  **创建 Environment**：指定沙箱类型（cloud）和预装包。
3.  **创建 Session**：绑定 Agent 和 Environment，可选挂载文件或 Git 仓库。
4.  **发送事件**：通过 `POST /sessions/{id}/events` 发送用户消息。
5.  **订阅 SSE**：通过 `GET /sessions/{id}/events/stream` 接收实时事件流（包括 `message`, `tool_call`, `session_status` 等）。

```bash
# 示例：创建 Agent
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-agent",
    "model": {"id": "qwen3.8-max"},
    "system": "你是一个助手...",
    "tools": [...]
  }'
```

### AI Native 接入
除了 REST API，还支持通过 **Skill** 在 Claude Code/Qwen Code 等 AI 工具中自然语言操作 Managed Agents，或使用 **百炼 CLI** (`bl managed-agent`) 以基础设施即代码（IaC）方式管理资源 [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md)。

## 限制与注意事项

1.  **地域限制**：当前 Managed Agents 仅支持 `cn-beijing` 区域。
2.  **沙箱生命周期**：
    *   默认情况下，沙箱在会话空闲后回收。
    *   如需保留工作文件和环境修改，必须在创建会话时开启**沙箱持久化**。
    *   挂载 Git 仓库强制要求开启沙箱持久化。
3.  **文件产出限制**：平台单次自动扫描 `/mnt/session/outputs` 的上限为 **200 个文件**。超过此数量建议先压缩再写入，或手动调用 `mark_artifacts` 进行交付。
4.  **安全合规**：
    *   密钥应存入 **Vault（密钥库）**，通过占位符注入机制在出网网关替换真实值，避免明文出现在代码、日志或模型上下文中 [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md)。
    *   遵守《阿里云产品服务协议》，不得利用沙箱从事违法活动。
5.  **状态机判断**：客户端应根据 `stop_reason` 判断会话是否可交互。`idle` 状态下，只有 `requires_action` 表示等待审批，其他情况（`end_turn`, `retries_exhausted`）均可发送新消息。切勿将 `retries_exhausted` 误判为永久禁聊。

## 来源文档

- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-ai-native)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)


