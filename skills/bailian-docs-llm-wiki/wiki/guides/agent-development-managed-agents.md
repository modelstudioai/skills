# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，在服务端维护会话状态、沙箱环境和工具执行，适用于多步工具调用、代码执行、文件处理等长时运行任务。与无状态的智能体应用不同，Managed Agents 在独立云端容器中运行，事件历史持久化，支持中断与续接。本页汇总核心概念、配置参数、使用方式与开发限制，帮助开发者快速上手。

## 核心概念与架构

Managed Agents 围绕以下资源组织（详见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)）：

| 概念 | 说明 |
| --- | --- |
| **Agent（智能体）** | 模型、系统提示词、工具、MCP 服务和 Skill 的组合配置。创建后通过 ID 引用，可在多个会话中复用，每次保存自动产生新版本。 |
| **Environment（运行环境）** | 会话运行的沙箱配置，由百炼托管的云端容器，可被多个会话复用。 |
| **Session（会话）** | 智能体在指定环境中的一次运行实例。创建时快照当时的 Agent 配置，后续编辑 Agent 不影响已有会话。 |
| **Event（事件）** | 应用与智能体之间交换的消息，包括用户消息、工具调用结果和状态变更，通过 SSE 推送。 |
| **Memory Store（记忆库）** | 跨会话持久化的挂载资源，智能体通过文件工具读写，内容跨会话保留。 |
| **Deployment（定时任务）** | 绑定智能体并配置触发方式的资源，定时或手动触发运行。 |

### 工作流程

1. **创建 Agent** — 配置模型、系统提示词、工具和 MCP 服务
2. **配置 Environment** — 创建云端容器沙箱，按需配置预装包
3. **发起 Session** — 绑定 Agent 与 Environment，挂载文件等资源
4. **发送事件，接收响应** — 发送用户消息，通过 SSE 事件流接收结果
5. **干预或中断** — 在执行过程中发送新事件引导方向，或中断当前任务

## 支持的模型

模型通过 `model.id` 字段指定，当前可用的模型档位包括：

- `qwen3.8-max` — 旗舰模型，适合规划与综合
- `qwen3.7-max` — 高性能模型
- `qwen3.7-plus` — 性价比模型，适合分类、阅读等任务
- `qwen3.6-flash` — 更廉价的轻量档位
- `auto` — 自动选择

具体可用列表以控制台为准。多智能体场景下可按角色混用不同模型实现成本分层（详见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)）。

> **注意**：`performance` 档位不支持多模态输入（图片识别），需使用 `auto` 或明确支持图片的模型。图片输入当前仅支持 `file_id` 方式，不支持 Base64 `image_data`。

## 内置工具

在 Agent 编辑页的**工具**区按需勾选，勾选的工具对该 Agent 的全部会话生效（详见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)）：

| 工具 | 作用 |
| --- | --- |
| `bash` | 在沙箱中执行 shell 命令 |
| `write` | 写入文件 |
| `read` | 读取文件内容 |
| `edit` | 按字符串替换修改文件 |
| `glob` | 按模式查找文件 |
| `grep` | 在文件中搜索文本 |
| `web_search` | 搜索互联网信息（0.03 元/次） |
| `web_fetch` | 读取指定网页正文（限时免费） |
| `todo_write` | 维护结构化待办列表 |
| `mark_artifacts` | 标记产出文件，返回 `file_id` |
| `search_knowledgebases` | 检索知识库（通过知识库-检索策略配置，不在工具列表中展示） |

> **注意**：`default_config.enabled: true` 会默认启用该工具包下**全部**内置工具，而不是只启用 `configs` 中列出的工具。如果只想启用部分工具，必须将 `default_config.enabled` 设为 `false`，再在 `configs[]` 中逐个显式启用。这是最常见的配置误区。

## Agent 配置关键参数

通过 API 创建 Agent 时的核心字段（详见 [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md)）：

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.8-max"},
    "system": "你是数据分析专家。",
    "tools": [
      {
        "type": "builtin_toolkit",
        "default_config": {"enabled": false},
        "configs": [
          {"name": "bash", "enabled": true},
          {"name": "read", "enabled": true},
          {"name": "write", "enabled": true}
        ]
      }
    ]
  }'
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 工作空间内唯一标识 |
| `model.id` | 是 | 模型 ID |
| `system` | 否 | 系统提示词，定义角色与行为 |
| `tools` | 否 | 内置工具配置 |
| `mcp_servers` | 否 | 挂载 MCP 服务，指定 `type`（`official`/`customer`）和 `name` |
| `multiagent` | 否 | 多智能体编队配置，`type` 当前仅支持 `coordinator`，`agents` 列表 1-20 个 |
| `metadata` | 否 | 自定义键值对，不影响模型行为 |

### MCP 服务

支持两种来源：**市场**（百炼托管，开箱即用）和**自定义**（接入自有 MCP Server）。自定义支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种类型。挂载后该服务下的全部工具默认启用，可按需关闭单个工具。

### Skill（技能）

以 zip 包上传（≤10 MB），根目录须包含 `SKILL.md`（YAML front matter + Markdown 正文）。`name` 仅限小写字母、数字和连字符（≤64 字符），`description` ≤1024 字符。上传后经安全审查，通过后变为 `active` 方可挂载。挂载时必须指定版本号，后续新版本不影响已挂载的 Agent。

### 多智能体协作

通过 `multiagent` 字段配置 coordinator 编队，协调者编排多个成员智能体。平台自动注入编排工具（`create_agent` / `list_agents` / `wait_for_agents`），无需在 `tools` 中声明。

## 运行环境

环境定义工具调用的执行沙箱，当前仅支持**云端托管**类型（详见 [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md)）。

### 沙箱文件目录

| 路径 | 用途 |
| --- | --- |
| `/mnt/session/uploads` | 上传文件的只读输入目录 |
| `/root/workspace` | 可读写的工作目录 |
| `/mnt/session/outputs` | 交付目录，会话空闲时平台自动扫描（上限 200 个文件） |

### 预装包

通过 `packages` 字段按包管理器声明（`apt` / `pip` / `npm`），环境创建时自动安装。配置预装包后可能需要预热，准备中的环境无法创建会话。

### 沙箱持久化

沙箱默认在会话空闲后回收。如需跨运行保留工作文件和环境修改，创建会话时开启 `sandbox.enable_snapshot=true`。挂载 Git 仓库的会话**必须**开启沙箱持久化。

## 会话与事件流

### 会话状态机

会话状态及可执行操作（详见 [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)）：

| 状态 | `stop_reason` | 可执行操作 |
| --- | --- | --- |
| `idle` | `null` / `end_turn` / `retries_exhausted` | 发送消息、挂载文件、归档、删除 |
| `idle` | `requires_action` | 提交审批或中断；**不能**发送普通消息 |
| `running` | — | 中断 |
| `terminated` | — | 终态，不可恢复；查看历史或新建会话 |

> **注意**：判断可交互性时应以 `stop_reason` 而非仅 `idle` 为准。`retries_exhausted` 表示本轮失败但仍可发送新消息，不是永久禁聊。`requires_action` 下单独发送普通消息会返回 `pending_tool_approval_unresolved` 错误。

### SSE 事件流

**必须先建立 SSE 订阅，再发送消息**。SSE 不重放历史事件，顺序颠倒可能错过快速回复。

服务端推送的主要事件类型：`message`、`reasoning`、`tool_call` / `tool_call_output`、`mcp_call` / `mcp_call_output`、`tool_approval_request`、`session_status`、`error`。

客户端可发送的事件类型：`message`（触发处理）、`tool_approval_response`（审批裁决）、`interrupt`（中断）。

开启 `event_deltas[]=message` 和 `event_deltas[]=reasoning` 后可获得流式增量帧，客户端按 `event_start` → `event_delta` → 完整消息的顺序拼接。

## 上下文资源挂载

| 资源类型 | 挂载时机 | 路径 | 限制 |
| --- | --- | --- | --- |
| **文件** | 创建时或运行时追加 | `/mnt/session/uploads/<自定义路径>` | 单文件 ≤50 MB，工作空间总量 ≤100 GB，保存 30 天 |
| **Git 仓库** | 仅创建时 | `/workspace/<仓库名>` | 单会话最多 10 个，仅 HTTPS，必须开启沙箱持久化 |
| **记忆库** | 仅创建时 | `/mnt/memory/<名称>`（内置）| 单会话最多 8 条，单文件 ≤100 KB |

文件和记忆库生命周期与会话解耦；Git 仓库随会话存在，创建后不可改绑。文件挂载时做内部拷贝，会话内修改不影响原始文件；记忆库读写直接写回，跨会话共享。

## 密钥库（Vault）

密钥库采用占位符注入模型：密钥永不进沙箱，沙箱内环境变量为占位符，出网网关命中 `allowed_hosts` 白名单时替换为真实值。支持 ENV（静态密钥）和 ENV OAuth（自动刷新 Token）两种类型。

> **注意**：Deployment（定时任务）不支持 `environment_variables`（传了被静默忽略），无人值守链路的凭证注入只能通过 `vault_ids`。应用侧自建 Session 的场景优先用环境变量。

## CLI 与基础设施即代码

百炼 CLI 支持以声明式 YAML 管理 Agent 全生命周期（详见 [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md)）：

```bash
bl managed-agent init      # 生成配置模板
bl managed-agent validate   # 校验配置
bl managed-agent plan       # 预览变更
bl managed-agent apply      # 创建/更新资源
bl managed-agent destroy    # 销毁全部资源
```

> **注意**：Managed Agent 相关 CLI 能力目前仅对中国站（aliyun.com）账号开放。

## Webhook 通知

Webhook 是工作空间级资源（每工作空间最多 20 个），订阅具名事件后平台主动 POST 回调地址，替代轮询。共 32 个事件，覆盖 Session、Agent、Deployment、Environment、Vault、Credential 六类资源。

关键投递语义：至少一次投递（按 `event.id` 幂等去重）、不保证顺序、失败最多重试 3 次、连续 20 次失败自动禁用。Signing Secret 仅创建和重置时展示一次。

## 限制与注意事项汇总

- **地域**：当前仅 `cn-beijing` 单区域
- **API 鉴权**：`Authorization: Bearer $DASHSCOPE_API_KEY`，一把 Key 覆盖工作空间内全部资源
- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`
- **文件审核**：上传后进入 `checking` 状态，审核通过（`available`）后才可挂载或发送
- **产出物扫描**：单次自动上传上限 200 个文件，超出建议压缩或使用 `mark_artifacts`
- **版本锁定**：Session 创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话；换模型需新建会话
- **`download_file` 已下线**：取产物走 Files API，不要再配置该工具
- **纯 LLM 场景**：不需要 Environment，Session 不挂 `environment_id` 也能运行

## 来源文档

- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cli)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)


