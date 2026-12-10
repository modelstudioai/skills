# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，负责会话状态持久化、独立沙箱环境和工具执行编排。开发者只需定义 Agent 配置（模型、提示词、工具），通过 API 或控制台创建会话并发送消息，即可驱动多步工具调用、代码执行和文件处理等长时运行任务。本文汇总 Managed Agents 的核心能力、关键参数与使用约束，面向需要集成或运维的开发者。

## 核心架构与资源模型

Managed Agents 围绕三个核心资源运作：

| 资源 | 说明 |
|------|------|
| **Agent** | 模型 + 系统提示词 + 工具 + MCP + Skill 的组合配置，每次保存自动产生新版本，通过 ID 在多个会话中复用 |
| **Environment** | 云端托管的沙箱容器模板，声明预装包（apt/pip/npm）和网络策略，可被多个会话复用 |
| **Session** | Agent 绑定 Environment 的一次运行实例，创建时快照 Agent 配置，事件历史在服务端持久化 |

与传统智能体应用的关键区别在于：服务端维护会话状态（支持中断与续接）、独立沙箱执行环境、会话级 SSE 事件流而非响应级流式输出。详见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。

辅助资源包括：**记忆库**（跨会话持久化文件树）、**Git 仓库**（创建会话时检出）、**密钥库 Vault**（安全注入外部凭证）、**定时任务 Deployment**（cron 触发无人值守运行）、**Webhook**（资源状态变更推送）。

## 支持的模型

当前可用模型档位（以控制台下拉列表为准）：

- `qwen3.8-max` — 旗舰档，适合规划与综合
- `qwen3.7-max` / `qwen3.7-plus` — 中间档，适合分类、阅读执行
- `qwen3.6-flash` — 廉价档，适合 token 密集的机械处理
- `auto` — 平台自动选择
- `performance` — 性能优先档

> **注意**：`performance` 不支持多模态输入（图片识别）。多智能体场景可按角色混用不同模型实现成本分层——旗舰协调者做规划，廉价 worker 做阅读执行。参见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。

## 内置工具

| 工具名 | 作用 |
|--------|------|
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 文件写入、读取、按字符串替换修改 |
| `glob` / `grep` | 按模式查找文件、文本搜索 |
| `web_search` | 联网搜索（0.03 元/次） |
| `web_fetch` | 读取网页正文（限时免费） |
| `todo_write` | 结构化待办列表 |
| `mark_artifacts` | 标记产出文件并返回 file_id |
| `search_knowledgebases` | 知识检索（通过知识库-检索策略配置，不在工具列表中展示） |

> **注意**：`default_config.enabled: true` 会启用该工具包下全部内置工具，而非仅 `configs[]` 中列出的。如果只想启用部分工具，必须设 `default_config.enabled: false` 并在 `configs[]` 中逐个显式 `enabled: true`。这是最常见的配置误区，详见 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)。

## 关键参数与配置

### Agent 创建（API）

```json
{
  "name": "data-analyst",
  "model": {"id": "qwen3.8-max"},
  "system": "你是数据分析专家...",
  "tools": [{
    "type": "builtin_toolkit",
    "default_config": {"enabled": false},
    "configs": [
      {"name": "bash", "enabled": true},
      {"name": "read", "enabled": true}
    ]
  }],
  "mcp_servers": [{"type": "official", "name": "web_search"}],
  "multiagent": {
    "type": "coordinator",
    "agents": [
      {"type": "self"},
      {"type": "agent", "id": "agent_xxx", "version": 3}
    ]
  }
}
```

- **Base URL**: `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`
- **鉴权**: `Authorization: Bearer $DASHSCOPE_API_KEY`
- **区域限制**: 当前仅 `cn-beijing`

### Session 创建

需绑定 `agent`（含 id）和 `environment_id`。可选挂载 `resources`（文件、记忆库、Git 仓库）。挂载 Git 仓库时必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`（86400～2592000 秒）。

### 会话状态机

| 状态 | stop_reason | 可执行操作 |
|------|-------------|-----------|
| `idle` | `null` / `end_turn` / `retries_exhausted` | 发送消息、挂载文件、归档 |
| `idle` | `requires_action` | 仅提交审批或 interrupt，禁止普通消息 |
| `running` | — | 中断 |
| `terminated` | — | 终态，不可恢复 |

判断可交互性以 `stop_reason` 是否为 `requires_action` 为准，不能仅看 `idle`。

## 使用方式

### 控制台快速开始

4 步完成：配置智能体 → 配置运行环境 → 确认会话配置 → 预览调试对话。详见 [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md)。

### REST API

典型流程：创建 Agent → 创建 Environment → 创建 Session → **先建立 SSE 订阅再 POST 消息**（顺序不可颠倒，SSE 不重放历史）→ 接收事件流 → 归档资源。

### CLI（基础设施即代码）

```bash
bl managed-agent init      # 生成 YAML 配置模板
bl managed-agent validate  # 校验
bl managed-agent plan      # 预览变更
bl managed-agent apply     # 创建/更新资源
bl managed-agent destroy   # 销毁全部资源
```

> **注意**：CLI 能力目前仅对中国站（aliyun.com）账号开放。

### 定时任务（Deployment）

绑定 Agent + cron 表达式，每次触发创建新会话并发送固定初始消息。Deployment **不支持 `environment_variables`**（传了被静默忽略），无人值守链路的凭证注入只能通过 `vault_ids`。

## 上下文与挂载资源

| 资源类型 | 挂载时机 | 路径约定 | 隔离方式 |
|----------|----------|----------|----------|
| 文件 | 创建时或运行时追加 | `/mnt/session/uploads/<自定义路径>` | 内部拷贝，会话修改不影响原始文件 |
| Git 仓库 | 仅创建时 | `/workspace/<仓库名>` | 独立检出，创建后不可改绑 |
| 记忆库（内置） | 仅创建时 | `/mnt/memory/<名称>` | 读写直接写回，跨会话共享 |

沙箱工作目录为 `/root/workspace`，最终交付物写入 `/mnt/session/outputs`（平台单次自动扫描上限 200 个文件）。

## 限制与注意事项

- **单文件上传上限** 50 MB，工作空间总容量 100 GB，文件保存时效 30 天
- **Skill zip 包** 不超过 10 MB，根目录须含 `SKILL.md`（YAML front matter + Markdown 正文）
- **多智能体编队** 最多 20 个成员，当前仅支持 `coordinator` 拓扑
- **记忆库** 单会话最多挂载 8 条，同一会话不能混用内置记忆和百炼记忆库
- **Git 仓库** 单会话最多 10 个，仅支持 HTTPS 协议
- **Webhook** 每工作空间最多 20 个端点，Signing Secret 仅创建/重置时展示一次；投递至少一次、不保证顺序，连续 20 次失败自动禁用
- **图片输入** 必须通过 `file_id` 链路（上传 → 审核通过 → 发送），Base64 `image_data` 当前不被模型识别
- **密钥库** 采用占位符注入模型：沙箱内只见占位符，出网网关按 `allowed_hosts` 白名单匹配后替换为真实值；请求体和查询参数中的占位符不会被替换
- **版本锁定**：Session 创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话；换模型需新建会话

## 来源文档

- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cli)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)


