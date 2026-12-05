# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端维护会话状态、沙箱环境和工具执行，适用于多步工具调用、代码执行、文件处理等长时运行任务。与无状态的智能体应用不同，它以会话级 SSE 事件流推送结果并持久化事件历史，支持中断与续接。本页汇总模型与工具能力、关键参数、API/CLI 使用方式及限制事项，面向开发者集成参考。

## 核心概念与架构

| 概念 | 说明 |
| --- | --- |
| Agent（智能体） | 模型、系统提示词、工具、MCP 服务、Skill 的组合配置，创建后按 ID 复用，每次保存自动升版本 |
| Environment（运行环境） | 云端托管的沙箱容器模板，独立于 Agent 管理，可被多个会话复用 |
| Session（会话） | Agent 在指定环境中的一次运行实例，创建时快照当时的 Agent 配置 |
| Event（事件） | 用户消息、工具调用、状态变更等交互记录，服务端持久化 |
| Memory Store（记忆库） | 跨会话持久化的挂载资源，通过文件工具读写 |
| Deployment（定时任务） | 绑定 Agent 并按 cron 或手动触发运行，每次触发产生一条 Run |

完整概念说明见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。基本工作流程：创建 Agent → 配置 Environment → 发起 Session → 发送事件并通过 SSE 接收响应 → 必要时干预或中断。

## 支持的模型与功能

### 模型

- 文档示例中出现的模型 ID：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`（廉价档），以及 `auto`。实际可选列表以控制台下拉为准。
- 多智能体编队中各成员可按角色混用不同模型，实现成本分层（旗舰做规划综合、廉价模型承担 token 密集阅读），参见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 纯 LLM 分类类 Agent（无工具调用）可不绑定 Environment；需要 bash / 文件读写的 Agent 必须绑定沙箱。

> **注意**：`performance` 档不支持多模态输入（实测无法查看图片）。图片问答请使用 `auto` 或明确支持图片的模型；更换模型只影响新建会话，已有会话仍锁定旧版本快照。

### 内置工具

在 Agent 编辑页按需勾选，对该 Agent 全部会话生效：

| 工具 | 作用 |
| --- | --- |
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 写入、读取、按字符串替换修改文件 |
| `glob` / `grep` | 按模式查找文件、搜索文本 |
| `web_search` / `web_fetch` | 联网搜索与网页正文读取（单独计费：`web_search` 0.03 元/次；`web_fetch` 限时免费） |
| `todo_write` | 结构化待办列表，跟踪多步任务 |
| `mark_artifacts` | 标记产出文件并返回 `file_id`，平台运行时自动注入 |
| `search_knowledgebases` | 知识检索，不在工具列表展示，通过「知识库-检索策略」配置，`params.knowledge_application_id` 指定检索服务 ID（`aid-...`），一个 Agent 最多一个 |

详见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。

> **注意**：`download_file` 已下线，不要再配置；取回产物走 Files API。早期文档若仍列出该工具，以最新说明为准。

### MCP、Skill 与多智能体

- **MCP**：分市场（官方托管，`type: official`）与自定义（`type: customer`，支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入）。自定义脚本部署选 `http` 安装方式为纯注册，不产生部署费用；`npx`/`uvx` 会真正部署到函数计算并计费。
- **Skill**：zip 包上传（≤10 MB），根目录须含 `SKILL.md`（YAML front matter 声明 `name`/`description` + Markdown 执行指令）。上传后经审核（`checking` → `active`/`rejected`），挂载时必须锁定具体版本号。
- **多智能体**：`multiagent.type` 当前仅支持 `coordinator`，编队 1–20 个条目（`self` 最多一个）。编排工具（协调者的 `create_agent`/`list_agents`/`wait_for_agents`，worker 的 `submit_result`）由平台自动注入，无需声明。
- **动态工作流**：用 JavaScript 编排多个 Agent 的执行顺序与并行任务，脚本首条语句声明静态 `meta`，通过只读 `args` 读输入，`return` 必须返回 JSON 对象。

## 关键参数

### Agent 定义

必填 `name`（工作空间内唯一）与 `model`；可选 `system`（系统提示词）、`tools`、`mcp_servers`、技能、`multiagent`、`metadata`。字段详情见 [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md)。

```json
{
  "name": "data-analyst",
  "model": {"id": "qwen3.8-max"},
  "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
  "tools": [{
    "type": "builtin_toolkit",
    "configs": [
      {"name": "bash", "enabled": true},
      {"name": "read", "enabled": true},
      {"name": "write", "enabled": true}
    ]
  }]
}
```

> **注意**：最常见的配置错误——`default_config.enabled: true` **不会**把工具真的发给模型。必须在 `configs[]` 中逐个显式列出工具并置 `enabled: true`（`builtin_toolkit` 与 `mcp_toolkit` 均适用），否则 Agent 只能拿到平台自动注入的 `mark_artifacts`。一个 Agent 最多挂 1 个内置工具集。

### Environment

- `config.type`: `cloud`（创建后不可变更）
- `packages`: 按 `apt` / `pip` / `npm` 声明预装包，创建时自动安装；配置预装包后需等待预热完成才能创建会话
- `networking.type`: `unrestricted` 放行全部出站（仅 API 可设）
- 沙箱持久化在**会话级**配置，环境本身不保留会话运行后的磁盘修改

### Session 与状态机

创建时绑定 `agent`（可显式锁定版本）与 `environment_id`，可选 `resources`（文件/记忆库/Git 仓库）、`sandbox.enable_snapshot`、环境变量、`vault_ids`。

会话状态判断以 `stop_reason` 为准，而非仅看 `idle`：

| `stop_reason` | 含义 | 可发普通消息 |
| --- | --- | --- |
| `null` | 刚创建，尚未处理 | 允许 |
| `end_turn` | 本轮正常结束 | 允许 |
| `retries_exhausted` | 重试耗尽，本轮失败但可继续 | 允许 |
| `requires_action` | 存在待审批工具调用 | **禁止**，只能提交 `tool_approval_response` 或 `interrupt` |

`terminated` 为终态，不可恢复。完整状态机与审批语义见 [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)。

### 挂载资源路径约定

| 资源 | 实际路径 | 挂载时机 |
| --- | --- | --- |
| 文件 | `/mnt/session/uploads/<填写路径>` | 创建时或运行时追加/卸载 |
| 记忆库 | `/mnt/memory/<名称>`（内置记忆） | 仅创建时，之后不可增删改 |
| Git 仓库 | `/workspace/<路径>` | 仅创建时，不可改绑（令牌可通过 API 更新） |

系统提示词中应引用**实际路径**。文件挂载为副本，会话内修改不影响原始资源；记忆库读写直接写回，跨会话共享。

## 使用方式

### REST API

Base URL 为工作空间专属地址（当前仅 `cn-beijing`）：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
```

所有请求带 `Authorization: Bearer $DASHSCOPE_API_KEY`，一把 Key 覆盖工作空间内全部资源。典型链路（详见 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)）：

1. `POST /agents`、`POST /environments` 创建配置
2. `POST /files` 上传文件，轮询至 `available`
3. `POST /sessions` 创建会话并挂载资源
4. **先建立 SSE 订阅**（`GET /sessions/{id}/events/stream`），再 `POST /sessions/{id}/events` 发送 `message`
5. 按事件类型（`message`、`reasoning`、`tool_call`/`tool_call_output`、`mcp_call`、`tool_approval_request`、`session_status`、`error`）分发处理
6. 通过 `mark_artifacts` 返回的 `file_id` 走 Files API 取回产物，归档资源

客户端工程要点（[进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)）：

- SSE 不重放历史事件，**订阅必须先于提交**，否则可能错过快速回复
- 开启 `event_deltas[]=message`/`reasoning` 后按 `event_start` → `event_delta` → 完整消息拼接增量，按 `(event_id, delta.index)` 去重
- API Key 保留在业务后端；断线恢复时复用同一 Session，绝不重复提交
- 运行期错误（如 `pending_tool_approval_unresolved`）位于事件的顶层 `error` 对象，需通过事件流获取，不是 POST 的同步 4xx

### CLI（基础设施即代码）

`bl managed-agent init / validate / plan / apply / destroy` 管理 YAML 声明的 Agent、Environment、Skill、Vault、File、Deployment 资源；`state` 子命令管理本地状态；`project` 子命令支持目录式项目的构建、发布与版本管理；`playground` 启动浏览器调试。详见 [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md)。

> **注意**：Managed Agent 相关 CLI 能力目前仅对中国站（aliyun.com）账号开放。

### 定时任务与 Webhook

- Deployment 支持标准五位 cron（分时日月周）+ 时区，`initial_events` 为每次触发下发的固定初始消息（1–50 条），`agent.version` 可锁定版本。
- Webhook 为工作空间级资源（每工作区最多 20 个端点），覆盖 32 个具名事件；投递至少一次、不保证顺序，按 `event.id` 幂等去重，事件体只含资源 ID，需反查 GET 接口。Signing Secret 仅创建/重置时展示一次；5 秒内返回 2xx 视为成功，连续 20 次失败自动禁用。

### 密钥安全

Vault 采用占位符注入模型：沙箱内环境变量只见 `BMA_SECRET_PLACEHOLDER_<变量名>`，出网网关按请求 host 匹配 `allowed_hosts` 后在**请求头**中替换为真实值；请求体与查询参数中的占位符原样透出。非白名单 host 请求不被拦截，只是保持占位符。建议一个 host 只配一枚凭证。

> **注意**：Deployment **不支持** `environment_variables`（传入被静默忽略），无人值守链路的凭证注入只能走 `vault_ids`；应用侧自建 Session 优先用环境变量传非敏感配置。

## 限制与注意事项

**配额**

- 单个文件 ≤ 50 MB；工作空间文件总量 ≤ 100 GB；文件保存 30 天，超期可能被清理
- Skill zip ≤ 10 MB；`name` ≤ 64 字符（小写字母/数字/连字符），`description` ≤ 1024 字符且不含尖括号
- 单会话最多挂载 10 个 Git 仓库、8 条记忆；内置记忆单文件 ≤ 102400 UTF-8 bytes，挂载说明 ≤ 4096 字符
- 多智能体编队 1–20 个；同一会话的记忆挂载不能混用内置记忆与百炼记忆库两种 provider

**行为边界**

- Git 仓库仅支持 HTTPS 克隆地址（地址中不得含密码/Token），且必须同时设置 `sandbox.enable_snapshot=true` 与整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐
- 记忆库与 Git 仓库只能在创建会话时挂载，创建后不可新增、卸载或修改；仅文件支持运行时追加/卸载
- Session 创建时锁定 Agent 版本快照，后续编辑 Agent 不影响已有会话；回滚方式是发布等价新版本，新会话立即生效
- `metadata.user_id` 不会自动隔离记忆库内容，多租户隔离需业务侧分配独立记忆库

**多模态输入**

> **注意**：图片输入当前仅支持上传后的 `file_id`（`content` 中 `type: "image"`），**不支持 Base64 `image_data`**——早期 Base64 方式请求虽被接受但模型看不到图片。图片须先审核至 `available` 再发送；`end_turn` 不代表识别成功，建议用已知答案的可控图片验证链路。参见 [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md)。

**其他**

- 沙箱默认在会话空闲后回收，跨运行保留文件需开启沙箱持久化
- 沙箱使用需遵守阿里云产品服务协议中网络与数据安全条款，自行安装的软件及操作后果自负
- 首次对话成功的判定：`idle` 且 `stop_reason.type=end_turn`；`requires_action` 是等待审批而非成功，新建会话的空 `stop_reason` 也不代表任务完成

## 来源文档

- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [使用 CLI](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cli)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)


