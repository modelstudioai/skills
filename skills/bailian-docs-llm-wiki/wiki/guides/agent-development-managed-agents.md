# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端托管会话状态、沙箱环境和工具执行，适合多步工具调用、代码执行、文件处理等长时运行任务。与无状态的智能体应用不同，它以「Agent（可版本化配置）+ Environment（沙箱模板）+ Session（一次运行实例）」三资源模型组织，交互全部以事件形式持久化并通过 SSE 推送。本页汇总模型与工具支持、关键参数、调用方式及限制，细节以 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) 与各子文档为准。

## 核心概念

| 资源 | ID 前缀 | 说明 |
| --- | --- | --- |
| Agent | `agent_` | 模型、系统提示词、工具、MCP、Skill、multiagent 的组合配置；每次更新自动升 `version`，版本不可变 |
| Environment | `env_` | 云端托管沙箱模板，声明预装包与网络策略，可被多个会话复用 |
| Session | — | Agent 绑定 Environment 的一次运行实例；创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话 |
| Event | — | 用户消息、工具调用、状态变更等，服务端持久化 |
| Memory Store | `memstore_` / `mem_` | 跨会话持久化的文件树 |
| Vault / Credential | — | 外部服务鉴权信息的保险箱与具体密钥 |
| Deployment（定时任务） | `depl_` | 绑定 Agent + 触发方式，每次触发创建一个 Session 与一条 Run |
| Webhook Endpoint | `wep_` | 工作空间级事件推送端点 |

## 支持的模型

- 模型通过 `model: {"id": "..."}` 指定，能力与计费档位由 ID 决定。文档中出现的可用档位：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`，以及 `auto`、`performance` 等路由档位。**实际可选列表以控制台下拉为准。**
- 多智能体编队中每个成员都是完整 Agent，可按角色混用不同模型：旗舰做规划/综合，廉价档做 token 密集阅读，参见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 多模态图片输入需选择支持图片的模型；`performance` 实测不支持多模态。

## 工具与扩展能力

### 内置工具（`builtin_toolkit`）

`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`，共 10 个；另有不在工具列表展示的 `search_knowledgebases`（通过「知识库-检索策略」配置，一个 Agent 最多一个）。

- 除 `search_knowledgebases` 调用平台知识检索服务外，其余工具在会话绑定的运行环境中执行。
- `web_search` 按次计费（0.03 元/次），`web_fetch` 限时免费。
- `mark_artifacts` 用于手动登记产物并立即返回 `file_id`，产物超过 200 个时建议开启。
- `download_file` 已下线，取产物走 Files API。

详见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。

### MCP

- **市场（`type: official`）**：百炼托管，开箱即用，如 `WebSearch`（工具名 `bailian_web_search`）。
- **自定义（`type: customer`）**：支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入。脚本部署的安装方式 `npx`/`uvx` 会真实部署到函数计算并计费；`http` 仅注册已有端点，不产生部署费用。
- 挂载后该服务下工具默认启用，可逐个关闭。注意 MCP 工具名与内置工具名不同，system [prompt](prompt.md) 中引用的名称要与实际启用的一致。

### Skill

zip 包上传（≤10 MB），根目录必须含 `SKILL.md`：YAML front matter 声明 `name`（小写字母/数字/连字符，≤64 字符）与 `description`（≤1024 字符，不含尖括号），正文为触发后加载的执行指令。上传后进入 `checking`，通过为 `active` 方可挂载，未通过为 `rejected`。运行时目录为 `/root/workspace/skills/<name>/`，通过 `activate_skill` 加载。

### 多智能体与动态工作流

- `multiagent.type` 当前仅支持 `coordinator`；`agents` 列表 1–20 项，条目 `type` 为 `agent`（需 `id`，可选 `version`）或 `self`（最多一个）。传 `[]` 清空编队回退单智能体。编排工具由平台自动注入（协调者 `create_agent`/`list_agents`/`wait_for_agents`，worker `submit_result`），无需在 `tools` 声明。
- 动态工作流用 JavaScript 编排多个 Agent：首条语句必须是静态字面量 `export const meta`（`name` 必填，`phases` 标题不可重复），正文通过只读 `args` 读输入，支持顶层 `await`，`return` 必须返回 JSON 对象（不能直接返回数组/字符串/`null`）。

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
        {"name": "write", "enabled": true}
      ]
    }]
  }'
```

- 必填：`name`（工作空间内唯一）、`model`；可选：`system`、`tools`、`mcp_servers`、技能、`multiagent`、`metadata`。
- 知识检索：在 `configs[]` 中启用 `search_knowledgebases`，并设置 `params.knowledge_application_id`（形如 `aid-...`，是检索服务 ID，不是知识库 ID）。
- 更新用 `POST /agents/{id}`，即产生新版本；`GET /agents/{id}/versions` 列出历史版本。

### Environment

`name` 必填；`托管类型` 固定 `cloud` 且创建后不可变更；`packages` 按 `apt`/`pip`/`npm` 声明预装包；`networking` 策略 `unrestricted` 放行全部出站（仅 API）；`scope` 默认 `organization`（仅 API）。配置预装包后需等待预热完成，准备中的环境无法创建会话。

### Session

```json
{
  "agent": {"type": "agent", "id": "agent_xxx", "version": 3},
  "environment_id": "env_xxx",
  "title": "Q3 销售数据分析",
  "resources": [
    {"type": "file", "file_id": "file_xxx", "mount_path": "/workspace/data.csv"}
  ],
  "sandbox": {"enable_snapshot": true, "snapshot_persistent_seconds": 86400}
}
```

- `agent.version` 可显式锁定历史版本，不传取最新；纯 LLM（无工具）场景可不传 `environment_id`。
- 挂载 Git 仓库时**必须**同时传 `sandbox.enable_snapshot=true` 与整数 `snapshot_persistent_seconds`（86400–2592000 秒），API 不会自动补齐。
- 沙箱持久化是**会话级**配置，环境本身不保留会话运行后的磁盘修改。

## 使用方式

1. **控制台**：Managed Agents > 快速开始，4 步完成「配置智能体 → 配置运行环境 → 确认会话配置 → 预览调试」。「可调用 API」标签页给出可直接复制的 curl；「预览调试」可按 User/Agent/Tool/Tool_output/Error/Model/System 筛选事件。
2. **REST API**：Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，鉴权 `Authorization: Bearer $DASHSCOPE_API_KEY`（一把 Key 覆盖工作空间全部资源），响应带 `x-request-id`。全链路示例见 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)。
3. **CLI（IaC）**：`npm install -g bailian-cli` → `bl auth login --console` → `bl managed-agent init/validate/plan/apply`，用 `agents.yaml` 声明 Agent、Environment、Skill、Vault、Deployment。
4. **AI Native**：在 Claude Code / Qwen Code 中安装 `alibabacloud-bailian-managed-agent` Skill，用自然语言操作 Managed Agents；变更云端资源前会先展示变更计划并要求确认。详见 [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md)。

## 会话状态机与事件流

会话状态：`idle` / `running` / `terminated`。**判断可交互性必须看 `stop_reason`，不能只看 `idle`**：

| `stop_reason` | 含义 | 可发普通消息 |
| --- | --- | --- |
| `null` | 刚创建，尚未处理 | 允许 |
| `end_turn` | 本轮正常结束 | 允许 |
| `retries_exhausted` | 重试耗尽，本轮失败结束 | 允许（不是永久禁聊） |
| `requires_action` | 存在待裁决的 `always_ask` 审批 | **禁止**，单发返回 `pending_tool_approval_unresolved` |

`requires_action` 下只能提交 `tool_approval_response`（用 `batch_id` + `call_id` 引用，裁决 `allow`/`deny`）或发送 `interrupt`；纯 `interrupt` 会让服务端为批次内未执行调用补发 `deny` 的下行 `tool_approval_response` 及 `is_error=true` 的工具输出。

服务端事件类型：`message`、`reasoning`、`tool_call`/`tool_call_output`、`mcp_call`/`mcp_call_output`、`tool_approval_request`/`tool_approval_response`、`session_status`（携带 `stop_reason` 与 `turn_usage`）、`error`。客户端可发送 `message`、`tool_approval_response`、`interrupt`。

客户端工程要点（见 [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)）：

- **先建立 SSE 订阅，再 POST 输入**。SSE 不重放历史事件，顺序颠倒会漏掉快速回复或即时错误。
- 开启 `event_deltas[]=message`/`reasoning` 后按 `event_start` → `event_delta` → 完整消息拼接，按 `(event_id, delta.index)` 去重。
- 运行期错误在 Message 顶层 `error` 对象中（`error.code`/`error.message`），不是 POST 的同步 4xx，需通过事件流或 `GET /events?types=error` 获取。
- 一个回合可能包含多条有序助手消息，需分别保存并保持顺序；API Key 只留在业务后端。

## 上下文资源与沙箱路径

| 资源 | 挂载时机 | 路径 | 隔离语义 |
| --- | --- | --- | --- |
| 文件 | 创建时或运行时 `POST /sessions/{id}/resources`（可卸载） | 填写路径自动加 `/mnt/session/uploads` 前缀 | 内部拷贝，会话内修改不影响原文件 |
| Git 仓库 | 仅创建时，不可改绑/卸载（令牌可 API 更新） | 通常 `/workspace/<仓库名>`，以响应为准 | 每会话独立检出 |
| 记忆库 | 仅创建时，不可新增/卸载/修改 | 内置记忆 `/mnt/memory/<名称>`；百炼记忆库无文件路径 | 不拷贝，读写直接写回，跨会话共享 |

沙箱目录约定：`/mnt/session/uploads`（只读输入）、`/root/workspace`（工作目录）、`/mnt/session/outputs`（交付目录）。会话进入空闲时平台扫描 outputs，**单次自动上传上限 200 个文件**；大量产物建议先压缩为 ZIP，或启用 `mark_artifacts` 手动交付。

Git 仓库仅支持 HTTPS 克隆地址（不支持 HTTP/SSH/FTP），地址中不得含密码或 Token（用令牌时需带用户名），单会话最多 10 个，同一地址+同一检出目标不可重复挂载。分支/提交格式合法但不存在时，会话可能创建成功而首次运行准备失败。

记忆库两种提供方：内置记忆（`provider` 省略或 `default`，文件工具读写、支持版本与 Dreaming）与百炼记忆库（`provider=agentstudio_memory`，事实记忆/技能记忆/用户画像）。同一会话不能混用两种提供方。`metadata.user_id` **不会**自动隔离记忆内容，需业务侧分配独立记忆库。

## 定时任务与 Webhook

- **Deployment**：`schedule.type=cron`，标准五位表达式 + `timezone`；`initial_events` 为每次触发下发的初始消息（1–50 条）；`agent.version` 可锁版本；更新时 `schedule` 传 `null` 回到手动触发。控制台入口名为「部署」/「定时任务」，API/CLI 资源名仍为 Deployment。
- **Webhook**：工作空间级资源，最多 20 个端点，32 个具名事件，不支持 `*` 通配。Signing Secret 仅创建/重置时返回一次。投递语义为**至少一次、不保证顺序**：按外层 `id` 幂等去重，按 `created_at` 排序，事件体只含 `data.id`，需反查资源接口获取最新状态。5 秒内返回 2xx 视为成功；408/425/429/5xx 与网络错误最多重试 3 次（10s/30s/1min）；3xx 或 HTTPS 校验失败立即禁用；连续 20 个业务事件最终失败自动禁用。投递记录保留 7 天。

## 限制与配额速查

| 项 | 限制 |
| --- | --- |
| 地域 | 当前仅 `cn-beijing` |
| 单个文件 | ≤50 MB；工作空间文件总量 ≤100 GB；保存 30 天，超期可能自动清理 |
| 文件状态 | `checking` → `available` 才可挂载；`rejected`/`type_rejected` 不可用 |
| Skill 包 | ≤10 MB；`name` ≤64 字符，`description` ≤1024 字符 |
| 产物自动上传 | 单次扫描 ≤200 个文件 |
| Git 仓库 | 单会话 ≤10 个；快照保留 86400–2592000 秒 |
| 记忆 | 单会话 ≤8 条；单个内置记忆文件 ≤102400 UTF-8 bytes；单条挂载说明 ≤4096 字符 |
| 多智能体编队 | 1–20 个条目，`self` 最多 1 个 |
| Vault 域名白名单 | 最多 10 个，支持 `*.example.com` |
| Webhook | 每工作空间 ≤20 个端点，事件保留 7 天 |

## 注意事项与已知差异

> **注意**：关于 `default_config.enabled` 的语义，文档存在冲突。[入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) 称 `default_config.enabled: true` 会默认启用工具包下全部 10 个内置工具；而 [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) 称 `default_config.enabled: true` 不会把工具发给模型，必须在 `configs[]` 中逐工具显式 `enabled: true`。**保守做法：始终设 `default_config.enabled: false` 并在 `configs[]` 中逐项显式启用**，并以实际事件流中模型可见的工具为准验证。

> **注意**：定时任务的环境变量支持不一致。[定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) 的创建表单列出「环境变量（可选）注入会话运行时」，而 [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) 明确指出 Deployment 不支持 `environment_variables`（传入被静默忽略）。无人值守链路的凭证注入请走 `vault_ids`；需要环境变量时由应用侧自建 Session。

> **注意**：密钥替换位置描述不一致。[密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) 称替换位置「固定为 Authorization 请求头（Bearer）」，而 [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) 称「占位符放在哪个请求头就在哪个请求头替换」。两者共同点是：**请求体与查询参数中的占位符不会被替换**。

> **注意**：图片输入当前只支持 `file_id`，不支持 Base64 `image_data`（早期 Base64 请求会被接受但模型看不到图片）。图片必须先轮询到 `available` 再发送；`end_turn` 只表示回合正常结束，不代表识别成功，建议用已知答案的可控图片验证链路。换模型后需新建会话才生效。

**其他要点：**

- 密钥安全模型是「密钥永不进沙箱，用时在网关替换」：沙箱内 `os.environ` 拿到的是 `BMA_SECRET_PLACEHOLDER_<VAR>` 占位符，出网网关按请求 host 匹配 `allowed_hosts` 后替换。`allowed_hosts` **不限制网络出站**，非白名单 host 请求照常放行、只是保持占位符。同一 host 配多枚凭证时替换结果不确定，建议一 host 一凭证。网关为透明 MITM，覆盖全部会话（含未绑 Vault 的会话）。
- 变量名需满足 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可修改；变量值保存后仅回显末 4 位。
- 沙箱默认在会话空闲后回收；需跨运行保留工作文件与环境修改，必须在创建会话时开启沙箱持久化。
- 首次对话成功的判据是 `idle` 且 `stop_reason.type=end_turn`；`requires_action` 是等待审批而非成功，新建会话的 `idle` + 空 `stop_reason` 也不代表已完成。
- 托管沙箱涉及基础云资源，自行安装软件与操作的结果由使用者承担全部责任，需遵守《阿里云产品服务协议》第 6 条。

## 来源文档

- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-ai-native)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)


