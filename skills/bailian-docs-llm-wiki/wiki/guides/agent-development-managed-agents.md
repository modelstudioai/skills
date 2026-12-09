# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端维护会话状态、沙箱环境和工具执行，适合多步工具调用、代码执行、文件处理等长时运行任务。与无状态的智能体应用不同，它以会话级 SSE 事件流推送结果并持久化事件历史，支持中断与续接。本页汇总核心概念、模型与工具配置、关键参数、使用方式及限制，面向通过控制台、API 或 CLI 集成的开发者。

## 核心概念与架构

整体资源模型见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)：

| 概念 | 说明 |
| --- | --- |
| Agent（智能体） | 模型、系统提示词、工具、MCP 服务和 Skill 的组合配置，创建后通过 ID 引用，可跨会话复用，每次保存自动产生新版本 |
| Environment（运行环境） | 云端托管的沙箱容器配置，独立于 Agent 管理，可被多个会话复用 |
| Session（会话） | Agent 在指定环境中的一次运行实例；创建时快照当时的 Agent 配置，后续编辑 Agent 不影响已有会话 |
| Event（事件） | 用户消息、工具调用结果和状态变更，服务端持久化 |
| Memory Store（记忆库） | 跨会话持久化的挂载资源，内容跨会话保留 |
| Deployment（定时任务） | 绑定 Agent 并按 cron 或手动触发，每次触发创建一个会话和一条运行记录（Run） |

标准工作流程：创建 Agent → 配置 Environment → 创建 Session（绑定两者并挂载资源）→ 发送事件、订阅 SSE 接收响应 → 必要时干预或中断。

## 支持的模型与工具

### 模型

- 文档示例中出现的模型 ID：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`（廉价档），实际可选列表以控制台下拉为准。
- 多智能体编队中每个成员是完整 Agent，可按角色混用不同模型档位实现成本分层：旗舰模型做规划与综合，廉价模型承担 token 密集的阅读执行，详见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 纯 LLM 分类类 Agent（无工具调用）可不绑定 Environment；需要 bash / 文件读写才需要沙箱。

### 内置工具

在 Agent 编辑页按需勾选，对该 Agent 的全部会话生效：

| 工具 | 作用 |
| --- | --- |
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 写入、读取、按字符串替换修改文件 |
| `glob` / `grep` | 按模式查找文件、在文件中搜索文本 |
| `web_search` / `web_fetch` | 联网搜索与网页正文抓取（单独计费：`web_search` 0.03 元/次，`web_fetch` 限时免费） |
| `todo_write` | 维护结构化待办列表 |
| `mark_artifacts` | 标记产出文件并立即返回 `file_id`，用于手动交付 |
| `search_knowledgebases` | 知识检索，不在工具列表展示，通过「知识库-检索策略」配置，`params.knowledge_application_id` 指定检索服务 ID（`aid-...`），一个 Agent 最多一个 |

> **注意**：`default_config.enabled: true` 会默认启用工具包下全部内置工具，而非仅 `configs` 中列出的工具；只启用部分工具时应设 `default_config.enabled: false` 并在 `configs[]` 中逐工具显式 `enabled: true`。另外 `download_file` 已下线，取产物走 Files API，不要再配置。

### MCP 与 Skill

- **MCP**：分市场（官方托管，`type: official`）与自定义（`type: customer`，支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入）。挂载后服务下工具默认全部启用，可逐个关闭。自定义脚本部署中选 `http` 安装方式为纯注册现成端点，不产生部署费用；`npx`/`uvx` 会真正部署到函数计算并计费。
- **Skill**：zip 包上传（≤10 MB），根目录须含 `SKILL.md`（YAML front matter 声明 `name`、`description` + Markdown 正文指令）。`name` 仅限小写字母、数字、连字符且 ≤64 字符；`description` ≤1024 字符、不能含尖括号。上传后经审核（`checking` → `active`/`rejected`），挂载时必须锁定具体版本号。
- **多智能体**：`multiagent.type` 当前仅支持 `coordinator`，编队 1–20 个条目（`agent` 引用或 `self`），传空数组回退单智能体。编排工具（协调者的 `create_agent`/`list_agents`/`wait_for_agents`，worker 的 `submit_result`）由平台自动注入，无需在 `tools` 中声明。
- **动态工作流**：用 JavaScript 编排多个 Agent 的执行顺序与并行任务，可在会话中生成或手动编写；脚本首条语句声明静态 `meta`，通过只读 `args` 读输入，`return` 必须返回 JSON 对象。

## 关键参数与配置

### Agent 定义

必填 `name`（工作空间内唯一）与 `model`；可选 `system`（系统提示词）、`tools`、`mcp_servers`、技能、`multiagent`、`metadata`。字段详情见 [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.8-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": [{
      "type": "builtin_toolkit",
      "default_config": {"enabled": false},
      "configs": [
        {"name": "bash", "enabled": true},
        {"name": "read", "enabled": true},
        {"name": "write", "enabled": true}
      ]
    }]
  }'
```

### Environment 与沙箱路径

- 托管类型 `cloud`，创建后不可变更；预装包按 `apt`/`pip`/`npm` 声明，创建时自动安装，配置预装包后需等待预热完成才能创建会话。
- `networking`（如 `unrestricted`）与作用域 `organization` 仅 API 可设置。
- 沙箱目录约定：`/mnt/session/uploads`（只读输入）、`/root/workspace`（读写工作目录）、`/mnt/session/outputs`（交付目录，会话空闲时扫描同步，单次自动上传上限 200 个文件；超量建议压缩为 ZIP 或用 `mark_artifacts` 手动交付）。
- 沙箱持久化在**会话级**配置（`sandbox.enable_snapshot`），环境本身不保留会话运行后的磁盘修改。

### Session 与事件

创建会话时绑定 `agent` 与 `environment_id`，可通过 `resources` 挂载文件、Git 仓库、记忆库。客户端通过 `POST /sessions/{id}/events` 发送 `message`、`tool_approval_response`、`interrupt`；服务端 SSE 推送 `message`、`reasoning`、`tool_call`/`tool_call_output`、`mcp_call`/`mcp_call_output`、`tool_approval_request`、`session_status`、`error` 等，详见 [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md)。

状态机要点（[管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)）：

- `idle` 时以 `stop_reason` 判断可交互性：`null`/`end_turn`/`retries_exhausted` 均可发送新消息；`requires_action` 表示等待工具审批，**禁止普通消息**（会得到 `pending_tool_approval_unresolved`），只能提交审批或 `interrupt`。
- `running` 中可中断；`terminated` 为终态，不可恢复，需新建会话。

> **注意**：不要把 `retries_exhausted` 当作永久禁聊——它仍是可交互 `idle`；也不要仅凭 `idle` 判断可发消息，必须以 `stop_reason` 是否为 `requires_action` 为准。

## 使用方式

### 控制台快速开始

四步完成：配置智能体（模型、提示词、工具）→ 配置云端托管环境 → 确认会话绑定（可选上传文件）→ 在「预览调试」对话或复制「可调用 API」的 curl 命令。首次对话看到 `idle` 且 `stop_reason.type=end_turn` 即成功。

### API

Base URL 为工作空间专属地址，鉴权用 DashScope API Key（一把 Key 覆盖工作空间内全部资源）：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
```

全链路示例（Agent → Environment → 文件上传挂载 → Session → 事件流 → 取产物 → 归档）见 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)。客户端集成时**先建立 SSE 订阅再 POST 输入**（SSE 不重放历史事件，顺序颠倒可能错过快速回复），开启 `event_deltas[]=message`/`reasoning` 获得增量帧，按 `event.id` + `delta.index` 拼接去重，参见 [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)。

### CLI（基础设施即代码）

`bl managed-agent init` 生成 YAML 模板 → `validate` 校验 → `plan` 预览变更 → `apply --yes` 创建/更新资源；另有 `state`（本地状态）、`project`（目录式项目与版本）、`playground`（浏览器调试）、`destroy`（销毁全部跟踪资源）等子命令，详见 [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md)。

> **注意**：Managed Agent 相关 CLI 能力目前仅对中国站（aliyun.com）账号开放。

### 上下文挂载

| 资源 | 挂载时机 | 路径 | 隔离语义 |
| --- | --- | --- | --- |
| 文件 | 创建时或运行时追加（`POST /sessions/{id}/resources`） | `/mnt/session/uploads/<填写路径>` | 内部拷贝，会话内修改不影响原文件 |
| Git 仓库 | 仅创建时，不可改绑（令牌可 API 更新） | `/workspace/<路径>` | 每会话独立检出，单会话最多 10 个仓库 |
| 记忆库 | 仅创建时，不可新增/卸载/修改 | `/mnt/memory/<名称>`（内置记忆） | 读写挂载直接写回，跨会话共享 |

记忆库支持内置文件记忆（`provider=default`）与百炼记忆库（`provider=agentstudio_memory`）两种提供方，同一会话不能混用；单会话最多挂载 8 条记忆，单个内置记忆文件 ≤102400 UTF-8 bytes。跨会话交接实践见 [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md)。

### 定时任务与 Webhook

- **Deployment**：cron 五位表达式 + 时区，`initial_events` 为每次触发下发的固定初始消息（1–50 条），`agent.version` 可锁定版本；`schedule` 传 `null` 改回手动触发。
- **Webhook**：工作空间级资源（每工作空间最多 20 个），订阅 32 个具名事件（不支持通配）；Signing Secret 仅创建/重置时展示一次；投递至少一次、不保证顺序，按 `event.id` 幂等去重，5 秒内返回 2xx；失败最多重试 3 次（10s/30s/1min），连续 20 个业务事件失败自动禁用，3xx 或 HTTPS 校验失败立即禁用；事件仅含资源 ID，需反查 GET 接口获取最新状态。

### 密钥库（Vault）

两级结构 Vault → Credential（ENV / ENV OAuth）。安全模型为占位符注入：沙箱内环境变量只见 `BMA_SECRET_PLACEHOLDER_<变量名>`，出网网关按请求 host 匹配 `allowed_hosts`（最多 10 个域名，支持通配子域）后在**请求头**中替换真实值；请求体与查询参数中的占位符不替换，非白名单 host 请求不被拦截但保持占位符。建议一个 host 只配一枚凭证。变量名须满足 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可修改。

> **注意**：Deployment **不支持 `environment_variables`**（传入被静默忽略），无人值守链路的凭证注入只能走 `vault_ids`；应用侧自建 Session 的非敏感配置优先用会话环境变量。

## 限制与注意事项

- **地域**：当前仅 `cn-beijing` 单区域。
- **文件配额**：单文件 ≤50 MB，工作空间总量 ≤100 GB，保存时效 30 天（超期可能被清理）；上传后需审核至 `available` 才可挂载。
- **Git 仓库**：仅 HTTPS 克隆地址（不支持 SSH/HTTP），地址中不能含密码或 Token；API 创建带 Git 仓库的会话必须同时显式传 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐。
- **产出物**：自动扫描单次上限 200 个文件，超量用 ZIP 或 `mark_artifacts`。
- **多模态**：图片输入当前仅支持 `file_id` 链路（先上传审核至 `available` 再发送 `type: image` 内容块），不支持 Base64 `image_data`；`performance` 档不支持多模态输入。换模型后需新建会话才生效（已有会话锁定创建时的版本快照）。
- **版本语义**：更新 Agent 自动升 version 且不可变；Session 创建时锁定快照（默认最新，可显式指定历史版本），回滚等价于发布一个与旧版本等价的新版本。
- **合规**：沙箱内自行安装的软件与操作后果由使用者承担，须遵守阿里云产品服务协议中网络与数据安全条款。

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
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)


