# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端托管会话状态、沙箱环境与工具执行，适合多步工具调用、代码执行、文件处理等长时运行任务。与无状态的「智能体应用」不同，它以会话级 SSE 事件流交互，事件历史在服务端持久化，支持中断与续接。本页汇总资源模型、模型与工具支持、关键参数、调用方式及各类配额限制。

## 核心概念与资源模型

| 资源 | 说明 | ID 前缀 |
| --- | --- | --- |
| Agent | 模型、系统提示词、工具、MCP、Skill 的组合配置，可复用、每次保存自动升版本 | `agent_` |
| Environment | 工具执行的沙箱容器模板（预装包、网络策略），独立于 Agent 管理 | `env_` |
| Session | Agent 在指定 Environment 中的一次运行实例，创建时快照 Agent 配置 | `session_` |
| Event | 会话内的消息、工具调用与状态变更 | — |
| Memory Store | 跨会话持久化的文件树 / 百炼记忆库 | `memstore_` / `mem_` |
| Deployment | 定时任务（控制台称「部署」），定时或手动触发运行 | `depl_` |
| Vault / Credential | 密钥库与其中的密钥，供 MCP、Skill 运行时引用 | — |
| Webhook Endpoint | 工作空间级事件推送端点 | `wep_` |

完整概念说明见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。

标准工作流：创建 Agent → 创建 Environment → 创建 Session（绑定二者、挂载资源）→ 发送事件并订阅 SSE → 必要时中断或审批 → 取回产物、归档。

## 支持的模型

- 文档示例中出现的模型 ID：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`（低成本档），以及 `auto`、`performance` 等档位别名。实际可选列表以控制台下拉为准。
- `model` 字段只需 `{ "id": "..." }`，能力与计费档位由 ID 决定。多智能体编队中各成员可按角色混用不同模型，实现「旗舰规划 + 廉价阅读」的成本分层，见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 多模态：图片必须以 `file_id` 形式传入 `content`，且文件状态需为 `available`。

> **注意**：[进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) 实测 `performance` 档不支持图片输入，`auto` / `qwen3.7-plus` / `qwen3.8-max` 可用；Base64 `image_data` 虽被接口接受但模型看不到图片，当前只能用 `file_id`。更换模型不会改变已有会话锁定的版本，需新建会话。

## 工具与扩展能力

### 内置工具（builtin_toolkit）

| 工具 | 作用 |
| --- | --- |
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 写入 / 读取 / 按字符串替换修改文件 |
| `glob` / `grep` | 按模式查找文件 / 文件内文本搜索 |
| `web_search` / `web_fetch` | 联网搜索 / 抓取网页正文 |
| `todo_write` | 维护结构化待办列表 |
| `mark_artifacts` | 标记产出文件并立即返回 `file_id` |
| `search_knowledgebases` | 知识检索，不在「工具」列表展示，通过「知识库-检索策略」配置 |

除 `search_knowledgebases` 调用平台服务外，其余工具均在会话绑定的运行环境中执行。详见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。

> **注意**：`web_search` 按次计费（0.03 元/次），`web_fetch` 限时免费；`download_file` 已下线，取产物请走 Files API。

> **注意**：关于 `default_config.enabled` 的语义，文档表述不一致。[入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) 称 `default_config.enabled: true` 会默认启用工具包下全部 10 个内置工具；而 [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) 称仅设 `default_config.enabled: true` 不会把工具发给模型，必须在 `configs[]` 中逐工具 `enabled: true`。**保守做法**：`default_config.enabled: false` + 在 `configs[]` 中显式列出需要的工具。

### MCP 服务

- **市场（`type: official`）**：百炼托管，开箱即用（如 `WebSearch`，工具名 `bailian_web_search`）。
- **自定义（`type: customer`）**：支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入方式。脚本部署中 `npx` / `uvx` 会真实部署到函数计算并计费，`http` 仅注册已有端点、不产生部署费用。
- 挂载后该服务下工具默认全部启用，可逐个关闭。API 中通过 `mcp_servers` 指定 `type` 与 `name`。
- MCP 工具名与内置工具名不同，system prompt 中引用的名称须与实际启用的一致。

### Skill

zip 包上传，根目录必须含 `SKILL.md`（YAML front matter + Markdown 正文）。`name` 仅小写字母/数字/连字符、≤64 字符；`description` ≤1024 字符且不含尖括号。上传后进入 `checking`，通过为 `active` 方可挂载，未通过为 `rejected`。包体 ≤10 MB。运行时目录为 `/root/workspace/skills/<name>/`，通过 `activate_skill` 加载。详见 [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md)。

### 多智能体（multiagent）

`multiagent.type` 当前仅支持 `coordinator`；`agents` 列表 1–20 项，条目 `type` 为 `agent`（需 `id`，可选 `version`，不传取最新）或 `self`（最多一个，不可传 `id`/`version`）。传 `"agents": []` 清空编队，回退单智能体。编排工具由平台自动注入（协调者获得 `create_agent` / `list_agents` / `wait_for_agents`，成员获得 `submit_result`），无需在 `tools` 中声明。见 [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md)。

### 动态工作流

用 JavaScript 编排多个 Agent 的顺序、并行与汇总。脚本首条语句必须是静态字面量 `export const meta`（`name` 必填，`description`、`phases` 可选）；正文通过只读的 `args` 读输入，支持顶层 `await` / `return`，返回值必须是 JSON 对象（不能直接返回数组、字符串或 `null`）。可在会话中由 Agent 生成，也可手动编写。见 [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md)。

## 关键参数

### 创建 Agent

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
        {"name": "write", "enabled": true},
        {"name": "mark_artifacts", "enabled": true}
      ]
    }]
  }'
```

必填 `name`（工作空间内唯一）与 `model`；可选 `system`、`tools`、`mcp_servers`、技能、`multiagent`、`metadata`。知识检索通过 `configs[].params.knowledge_application_id` 指定检索服务 ID（`aid-...`，不是知识库 ID），一个 Agent 最多配置一个。

### 创建 Environment

`name` 必填；`hosting type` 为 `cloud`（创建后不可变更）；`packages` 按 `apt` / `pip` / `npm` 声明预装包；`networking` 支持 `unrestricted`（仅 API）；`scope` 默认 `organization`（仅 API）；`metadata` 自定义键值对。配置预装包后需等待预热完成，准备中的环境无法创建会话。

> **注意**：沙箱持久化是**会话级**配置，环境本身不保留会话运行后的磁盘修改。详见 [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md)。

### 创建 Session

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "Q3 销售数据分析",
    "resources": [
      {"type": "file", "file_id": "file_xxx", "mount_path": "/workspace/data.csv"}
    ]
  }'
```

- 创建时服务端快照 Agent 配置（默认最新版，可显式锁定历史版本），之后编辑 Agent 不影响已有会话。
- 纯 LLM 场景（无工具调用）可不传 `environment_id`。
- 挂载 Git 仓库时必须同时传 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400–2592000 秒），API 不会自动补齐。

### 会话状态与 stop_reason

| `stop_reason`（仅 `idle` 时有意义） | 含义 | 可发普通消息 |
| --- | --- | --- |
| `null` | 刚创建，尚未处理 | 是 |
| `end_turn` | 模型主动结束本轮 | 是 |
| `retries_exhausted` | 重试耗尽，本轮失败结束 | 是 |
| `requires_action` | 存在待裁决的 `always_ask` 审批 | **否** |

`running` 时 `stop_reason` 为 `null`；`terminated` 为终态（归档、删除或不可恢复错误），不应解释其 `stop_reason`。

> **注意**：判断可交互性必须以 `stop_reason` 为准，而非仅看 `idle`。`requires_action` 下单独发送普通消息会返回 `pending_tool_approval_unresolved`，只能提交 `tool_approval_response` 或 `interrupt`；`retries_exhausted` 不是永久禁聊。见 [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)。

### 事件流

- 下行：`message`、`reasoning`、`tool_call` / `tool_call_output`、`mcp_call` / `mcp_call_output`、`tool_approval_request`、`tool_approval_response`、`session_status`（携带 `stop_reason` 与 `turn_usage`）、`error`。
- 上行（`POST /sessions/{id}/events`）：`message`、`tool_approval_response`（`allow` / `deny`，用 `batch_id` + `call_id` 引用）、`interrupt`。
- `error` 详情在 Message 顶层 `error.code` / `error.message`，不在 `content[].data`，也不是 POST 的同步 4xx 响应。
- 在 `requires_action` 下发送纯 `interrupt`，服务端会为批次内未执行的调用补发 `result=deny` 的下行事件。
- 开启 `event_deltas[]=message|reasoning` 后按 `event_start` → `event_delta` → 完整消息的顺序下发。

详见 [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md)。

## 使用方式

### 控制台四步

配置智能体（模型/提示词/工具）→ 配置运行环境（云端托管沙箱）→ 确认会话配置（绑定 Agent 与 Environment，可选上传文件）→ 预览调试或复制 curl 调用。见 [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md)。

### REST API

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
```

一把 DashScope API Key 覆盖工作空间内全部资源，鉴权用 `Authorization: Bearer $DASHSCOPE_API_KEY`，响应带 `x-request-id` 便于排查。提供 Python / Java SDK 等价写法。

**调用顺序不可颠倒**：先建立 SSE 订阅，确认流已建立后再 `POST` 事件。SSE 不重放历史事件，先发送再订阅可能错过快速回复或即时错误。断线恢复时按 `event.id` 去重，避免重复提交。参见 [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)。

### CLI 与 AI Native

```bash
npm install -g bailian-cli
bl auth login --console
bl managed-agent init      # 生成 agents.yaml
bl managed-agent validate  # 离线校验
bl managed-agent plan      # 预览变更
bl managed-agent apply     # 创建/更新
```

也可在 Claude Code、Qwen Code 等工具中安装 `alibabacloud-bailian-managed-agent` Skill，用自然语言操作 Managed Agents；变更云端资源前会先展示计划并要求确认。见 [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md)。

## 上下文资源与沙箱路径

| 资源 | 挂载时机 | 实际路径 | 隔离语义 |
| --- | --- | --- | --- |
| 文件 | 创建时或运行时（`POST /sessions/{id}/resources`） | 填写路径加 `/mnt/session/uploads` 前缀 | 内部拷贝，会话内修改不影响原文件与其他会话 |
| Git 仓库 | 仅创建时，不可改绑（令牌可通过 API 更新） | `/workspace/<路径>` | 每会话独立检出 |
| 记忆库 | 仅创建时，不可新增/卸载/修改 | 内置：`/mnt/memory/<名称>`；百炼记忆库无文件路径 | 读写挂载直接写回，跨会话共享 |

沙箱默认目录：`/mnt/session/uploads`（只读输入）、`/root/workspace`（可读写工作目录）、`/mnt/session/outputs`（交付目录，会话空闲时扫描同步）。

> **注意**：`metadata.user_id` 不会自动隔离记忆库内容，多会话共用同一记忆库即共享内容；需要隔离时业务侧分配独立记忆库并校验归属。

## 定时任务与 Webhook

**定时任务（Deployment）**：绑定 Agent（可锁 `version`）、可选 Environment、环境变量、Vault、文件；`initial_events` 为每次触发下发的初始消息（1–50 条）；`schedule` 支持 cron（标准五位）+ 时区，传 `null` 改回手动。每次触发创建一个 Session 并产生一条 Run 记录。见 [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md)。

> **注意**：Deployment **不支持 `environment_variables`**（传入被静默忽略），无人值守链路的凭证注入只能用 `vault_ids`。

**Webhook**：工作空间级资源，订阅具名事件（不支持 `*` 通配），事件体只含资源 id 与类型，需按 `data.id` 反查接口。Signing Secret 仅在创建/重置时返回一次。投递语义为「至少一次、不保证顺序」，按外层 `id` 幂等去重、按 `created_at` 排序；5 秒内返回 2xx 视为成功；408/425/429/5xx 与网络错误最多重试 3 次（10 秒、30 秒、1 分钟）；连续 20 个业务事件最终失败自动禁用，3xx 或 HTTPS 校验失败立即禁用；投递记录保留 7 天。

> **注意**：事件分类数量表述不一致——[Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) 称「六类资源共 32 个具名事件」，[进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) 列出 9 个分组（含 Session Thread、Deployment Run 等）同为 32 个。以 API 回调契约的完整列表为准。

## 密钥与安全

Vault 采用「密钥永不进沙箱，用时在网关替换」的占位符模型：沙箱内 `os.environ["MY_API_KEY"]` 得到 `BMA_SECRET_PLACEHOLDER_MY_API_KEY`，出网网关按请求 host 匹配 `allowed_hosts` 后在**请求头**中替换为真实值；请求体与查询参数中的占位符原样透出。

- 变量名须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可修改；变量值仅回显末 4 位。
- `allowed_hosts` 最多 10 个域名，支持 `*.example.com`；它只决定密钥替换范围，**不限制网络出站**。
- 同一 host 配多枚凭证时替换结果不确定，建议一个 host 一枚。
- 网关为透明 MITM，拦截全部会话（含未绑 Vault 的会话），沙箱已预置网关 CA。
- 唯一泄露风险是外部服务响应体回显请求头，平台不控制。
- Credential 类型：`ENV`（静态密钥）与 `ENV OAuth`（Token/OAuth，网关自动刷新）。控制台自定义 OAuth 仅支持托管已有 Token，浏览器授权需走 API。

详见 [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) 与 [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md)。

## 限制与配额

| 项目 | 限制 |
| --- | --- |
| 地域 | 当前仅 `cn-beijing` 单区域 |
| 单个文件 | ≤50 MB |
| 工作空间文件总量 | ≤100 GB |
| 文件保存时效 | 30 天，超期可能自动清理 |
| 产出物自动上传 | 单次扫描 `/mnt/session/outputs` 上限 200 个文件；超出建议压缩或用 `mark_artifacts` |
| Skill 包 | ≤10 MB；`name` ≤64 字符，`description` ≤1024 字符 |
| 多智能体编队 | 1–20 个条目，`self` 最多 1 个 |
| Git 仓库 | 单会话最多 10 个；仅 HTTPS，地址不得含密码/Token；同地址同检出目标不可重复 |
| 沙箱快照保留 | 86400–2592000 秒 |
| 内置记忆文件 | ≤102400 UTF-8 bytes；单条挂载说明 ≤4096 字符 |
| 记忆挂载 | 单会话最多 8 条，且必须同一 provider（内置与百炼记忆库不可混挂） |
| 定时任务 | 名称 ≤256 字符；初始消息 1–50 条 |
| Webhook | 每工作空间最多 20 个端点；32 个具名事件；投递记录保留 7 天 |

其他注意事项：

- 文件与 Skill 上传后需经安全审核（`checking` → `available` / `active`），被拒绝（`rejected` / `type_rejected`）不可挂载或发送。
- 环境预热未完成时无法创建会话。
- 沙箱默认在会话空闲后回收；跨运行保留文件与环境修改需在创建会话时开启沙箱持久化。
- 托管沙箱涉及基础云资源，须遵守《阿里云产品服务协议》第 6 条网络与数据安全约定，自行安装的软件及操作后果由使用者承担。
- 分支/提交格式合法但目标不存在时，会话可能创建成功而首次运行时准备失败。

## 来源文档

- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-ai-native)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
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
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)


