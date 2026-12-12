# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端托管会话状态、沙箱环境和工具执行，适合多步工具调用、代码执行、文件处理等长时运行任务。与无状态的智能体应用不同，它以「Agent（配置）+ Environment（沙箱）+ Session（运行实例）」三层资源模型工作，全部交互以事件形式持久化并通过 SSE 推送。本页汇总模型与工具支持、关键参数、调用方式与限制。

## 核心概念与资源模型

| 资源 | 说明 |
| --- | --- |
| Agent | 模型、系统提示词、工具、MCP、Skill、multiagent 的组合配置；每次保存自动升 `version`，通过 ID 复用 |
| Environment | 云端托管沙箱容器模板，声明预装包与网络策略，可被多个会话复用 |
| Session | Agent 绑定 Environment 的一次运行实例；创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话 |
| Event | 用户消息、工具调用与结果、状态变更；服务端持久化 |
| Memory Store / Git 仓库 / 文件 | 会话挂载资源，扩展可访问数据 |
| Deployment（定时任务） | 绑定 Agent，cron 或手动触发，每次触发产生一条 Run |

详见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。

## 支持的模型与能力

### 模型

模型通过 `model.id` 指定，能力与价格档位由 ID 决定。文档中出现的可用档位：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`，以及 `auto`、`performance`。实际列表以控制台为准。

- 多智能体编队中每个成员都是完整 Agent，**可按角色混用不同模型**：旗舰做规划与综合，廉价档位承担 token 密集的阅读执行，参见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 纯 LLM 任务（无工具调用）的 Session 可以不绑定 `environment_id`；只有需要 bash / 文件读写时才需要沙箱。

### 内置工具

| 工具 | 作用 |
| --- | --- |
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 写入、读取、按字符串替换修改文件 |
| `glob` / `grep` | 按模式查找文件、在文件中搜索文本 |
| `web_search` / `web_fetch` | 联网搜索、抓取网页正文 |
| `todo_write` | 维护结构化待办列表 |
| `mark_artifacts` | 标记产出文件并立即返回 `file_id` |
| `search_knowledgebases` | 知识检索，不在工具勾选列表中，通过「知识库-检索策略」配置 |

除 `search_knowledgebases` 调用平台服务外，其余工具均在会话绑定的运行环境中执行。完整说明见 [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md)。

### 扩展能力

- **MCP**：市场服务（`type: official`）与自定义服务（`type: customer`，支持插件 / 脚本部署 / AI 网关 / 阿里云 OpenAPI）。已有 MCP Server 选「脚本部署 + 安装方式 `http`」为纯注册，不产生部署费用；`npx` / `uvx` 会真实部署到函数计算并计费。
- **Skill**：zip 包（≤10 MB），根目录须含 `SKILL.md`（YAML front matter + Markdown 正文）。`name` 仅小写字母/数字/连字符、≤64 字符；`description` ≤1024 字符且不含尖括号。上传后经审核 `checking → active` 才可挂载。
- **多智能体**：`multiagent.type` 当前仅 `coordinator`，`agents` 1–20 条，条目 `type` 为 `agent`（引用其他 Agent，可锁 `version`）或 `self`（最多一个）。编排工具由平台自动注入（协调者 `create_agent` / `list_agents` / `wait_for_agents`，worker `submit_result`），无需在 `tools` 声明。传 `"agents": []` 清空编队回退单智能体。
- **动态工作流**：JavaScript 编排多个 Agent。首条语句必须是静态字面量 `export const meta`（`name` 必填），正文通过只读 `args` 取输入，支持顶层 `await`/`return`，返回值必须是 JSON 对象（数组需 `return { items }` 包装）。

## 关键参数

### Agent

| 字段 | 说明 |
| --- | --- |
| `name` | 必填，工作空间内唯一 |
| `model.id` | 必填 |
| `system` | 系统提示词（SDK 中为 `system_prompt`） |
| `tools[]` | `builtin_toolkit` / `mcp_toolkit`，含 `default_config.enabled` 与 `configs[]` |
| `mcp_servers[]` | `{type, name}`，挂载后该服务下工具默认启用，可逐个关闭 |
| `multiagent` | 编队配置 |
| `metadata` | 业务键值对，不影响模型行为 |

知识检索通过 `builtin_toolkit.configs[]` 启用 `search_knowledgebases`，并在 `params.knowledge_application_id` 填**知识检索服务 ID**（`aid-...`，不是单个知识库 ID），一个 Agent 最多一个。

> **注意**：关于 `default_config.enabled: true` 的语义，文档间存在冲突。[入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) 称其会默认启用工具包下全部 10 个内置工具；而 [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) 称其不会把工具发给模型，必须在 `configs[]` 中逐工具 `enabled: true`。**稳妥做法**：只启用部分工具时设 `default_config.enabled: false`，并在 `configs[]` 中逐项显式 `enabled: true`。

### Environment

`name`（必填）、`hosting type=cloud`（创建后不可变更）、`packages`（`apt` / `pip` / `npm`）、`networking=unrestricted`（仅 API）、`scope=organization`（默认，仅 API）、`metadata`。配置预装包后需等待预热完成，准备中的环境无法创建会话。

### Session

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

- `agent.version` 可显式锁定历史版本，不传取最新。
- `sandbox.enable_snapshot` / `snapshot_persistent_seconds`：沙箱持久化，**会话级配置，不在环境级**。挂载 Git 仓库时两者必须同时显式传入（`86400`～`2592000` 秒），API 不会自动补齐。
- `resources[]`：文件 / Git 仓库 / 记忆库。
- `environment_variables`：非敏感配置注入；`vault_ids`：密钥库绑定。

### 沙箱路径约定

| 路径 | 用途 |
| --- | --- |
| `/mnt/session/uploads` | 上传文件输入目录（只读使用；填写的 `mount_path` 会被加上此前缀） |
| `/root/workspace` | 可读写工作目录，中间文件默认不出现在产出列表 |
| `/root/workspace/skills/<name>/` | Skill 运行时目录，通过 `activate_skill` 加载 |
| `/mnt/session/outputs` | 交付目录，会话空闲时扫描上传 |
| `/mnt/memory/<名称>` | 内置记忆库挂载路径（服务端生成） |
| `/workspace/<路径>` | Git 仓库检出路径，以响应为准 |

## 使用方式

### 接入渠道

1. **控制台快速开始**：4 步完成 Agent → Environment → Session → 预览调试，见 [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md)。
2. **REST / SDK**：Base URL `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，鉴权 `Authorization: Bearer $DASHSCOPE_API_KEY`（一把 Key 覆盖工作空间全部资源），响应含 `x-request-id`。提供 Python / Java SDK。
3. **CLI（IaC）**：`npm install -g bailian-cli` → `bl auth login --console` → `bl managed-agent init / validate / plan / apply`，用 `agents.yaml` 声明 Agent、Environment、Skill、Vault、Deployment。
4. **AI Native**：在 Claude Code、Qwen Code 中安装 `alibabacloud-bailian-managed-agent` Skill，用自然语言操作 Managed Agents 本身（与挂载到 Agent 上的 Skill 是两回事）。

### 事件流：先订阅，再提交

发送事件与订阅事件流是两个独立接口。**必须先建立 SSE 订阅，再 POST 输入**——SSE 不重放历史事件，顺序颠倒会错过快速回复或即时错误。

```bash
curl -N --no-buffer --get "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --data-urlencode 'event_deltas[]=message' \
  --data-urlencode 'event_deltas[]=reasoning'
```

服务端事件：`message`、`reasoning`、`tool_call` / `tool_call_output`、`mcp_call` / `mcp_call_output`、`tool_approval_request` / `tool_approval_response`、`session_status`、`error`。客户端可发送：`message`、`tool_approval_response`、`interrupt`。

开启 `event_deltas[]` 后按 `event_start` → 多个 `event_delta` → 聚合完整消息的顺序下发，客户端按 `(event_id, delta.index)` 拼接去重。运行期错误在 Message 顶层 `error` 对象中（`error.code` / `error.message`），不是 POST 的同步 4xx，需从事件流或 `GET /events?types=error` 获取。

### 状态机与审批

判断可交互性**以 `stop_reason` 为准，而非仅看 `idle`**：

| `stop_reason` | 含义 | 普通消息 |
| --- | --- | --- |
| `null` | 刚创建，尚未处理 | 允许 |
| `end_turn` | 模型主动结束本轮 | 允许 |
| `retries_exhausted` | 重试耗尽，本轮失败结束 | 允许（勿当作永久禁聊） |
| `requires_action` | 存在待裁决审批 | **禁止**，返回 `pending_tool_approval_unresolved` |

`requires_action` 下只能提交 `tool_approval_response`（`batch_id` + `call_id` + `allow`/`deny`）或 `interrupt`；纯 `interrupt` 会让服务端为批次内未执行调用补发 `deny` 下行事件。`terminated` 为终态，需新建会话继续。详见 [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)。

### 无人值守与通知

- **Deployment**：cron 五位表达式 + 时区，`initial_events` 为每次触发的初始消息（1–50 条），`agent.version` 锁版本；更新时 `schedule: null` 改回手动。
- **Webhook**：工作空间级资源（`wep_`，每工作区最多 20 个），32 个具名事件、不支持 `*` 通配。Signing Secret 仅创建/重置时返回一次。验签用 `webhook-id` / `webhook-timestamp` / `webhook-signature` 对**原始请求体**计算；按外层 `id` 幂等去重；5 秒内返回 2xx；408/425/429/5xx 与网络错误重试 3 次（10s / 30s / 1min）；连续 20 个业务事件最终失败自动禁用，3xx 或 HTTPS 校验失败立即禁用；投递记录保留 7 天。事件正文只含资源 id，需反查 GET 接口。

### 密钥注入

Vault → Credential 两级结构。变量名须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可改；值仅回显末 4 位。安全模型为「密钥永不进沙箱，用时在网关替换」：沙箱读到 `BMA_SECRET_PLACEHOLDER_<NAME>`，出网网关按请求 host 匹配 `allowed_hosts`（最多 10 个域名，支持 `*.example.com`）后替换。

- 只替换**请求头**中的占位符；请求体与查询参数原样透出。
- 按 host 匹配而非变量名；**同一 host 建议只配一枚凭证**，多枚时替换结果不确定。
- 非白名单 host 请求**不被拦截**，只是保持占位符——`allowed_hosts` 不限制出站网络。
- 网关为透明 MITM，沙箱已预置 CA，拦截范围覆盖全部会话。
- 类型 `ENV`（静态密钥）与 `ENV OAuth`（钉钉 DWS 或自定义 OAuth，自动刷新）。控制台自定义 OAuth 仅支持托管已有 Token。

## 限制与注意事项

### 配额

| 项 | 限制 |
| --- | --- |
| 单个上传文件 | 50 MB |
| 工作空间文件总容量 | 100 GB |
| 文件保存时效 | 30 天，超期可能自动清理 |
| 产出物单次自动扫描上传 | 200 个文件 |
| Skill zip 包 | 10 MB |
| 单会话 Git 仓库 | 10 个 |
| 单会话记忆挂载 | 8 条 |
| 单个内置记忆文件 | 102400 UTF-8 bytes |
| 内置记忆单条挂载说明 | 4096 字符 |
| multiagent 编队条目 | 1–20 |
| Webhook endpoint | 20 个/工作空间 |
| 地域 | 仅 `cn-beijing` |

### 挂载与生命周期

- **仅文件支持运行时追加与卸载**（`POST /sessions/{id}/resources`，实时生效）；Git 仓库与记忆库只能在创建会话时挂载，创建后不可新增、卸载或修改挂载配置（Git 访问令牌可通过 API 更新）。
- 文件挂载为内部拷贝，会话内修改不影响原始资源与其他会话；**记忆库不做拷贝**，读写挂载直接写回并跨会话共享。
- 同一会话的记忆挂载必须使用同一 provider（`default` 内置记忆 / `agentstudio_memory` 百炼记忆库），不可混挂。
- `metadata.user_id` **不会**自动隔离记忆库内容，需业务侧分配独立记忆库。
- Git 仓库仅支持 HTTPS 克隆地址，不支持 HTTP/SSH/FTP；地址中不能含密码或 Token（用令牌时地址需带用户名）；分支名不允许连续 `..`、不能以 `/` 开头结尾；同地址同检出目标不可重复挂载。分支/提交格式合法但不存在时，会话可能创建成功而首次运行准备失败。

### 计费与已下线能力

- `web_search` 按次计费 0.03 元/次；`web_fetch` 限时免费，后续以控制台为准。
- 自定义 MCP 的 `npx` / `uvx` 安装方式会部署到函数计算并按时长与次数计费，`http` 为纯注册不计费。

> **注意**：`download_file` 工具已下线，不要再配置，取产物统一走 Files API。

> **注意**：**Deployment 不支持 `environment_variables`**（传入被静默忽略，触发的 Session 中无此变量）。无人值守链路的凭证注入只能用 `vault_ids`；应用侧自建 Session 才优先用环境变量。

> **注意**：多模态输入当前只支持上传后的 `file_id`（`{"type":"image","file_id":"..."}`），**不支持 Base64 `image_data`**——早期 Base64 请求虽被接受且历史事件保留图片块，但模型看不到图片。`performance` 档不支持多模态输入，改用 `auto` 或明确支持图片的模型。图片须先轮询到 `available` 再发送；`end_turn` 只说明回合正常结束，不代表识别成功，建议用已知答案的可控图片验证链路。换模型后需新建会话才生效（已有会话锁定旧版本快照）。

### 其他工程要点

- 产出物超过 200 个时，先在工作目录压缩为 ZIP 写入交付目录，或启用 `mark_artifacts` 手动交付（立即返回 `file_id`，无需等扫描）。
- 沙箱默认在会话空闲后回收；跨运行保留工作文件与环境修改须在创建会话时开启沙箱持久化。
- 客户端应在 UI 与 Managed Agents 之间加一层业务后端保管 API Key，持久化业务对话与 `session_id` 映射；一个回合可能包含**多条有序助手消息**，需分别保存。关闭代理响应缓冲，分别设置连接/首事件/空闲/整轮超时，保活注释不代表业务进展。
- 沙箱使用需遵守《阿里云产品服务协议》第 6 条网络与数据安全约定，自行安装软件与操作的结果由使用者承担。

## 延伸阅读

实战教程合集见 [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md)，覆盖 API 全链路入门、生产化定时任务、提示词版本管理与回滚、多智能体编排、成本分层、Webhook 接收端工程、自定义 MCP 与 Skills、密钥安全、跨会话记忆交接、多模态输入与对话客户端集成。

## 来源文档

- [Managed Agent](../../raw/application-user-guide/agent-development/managed-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents)
- [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-introduction)
- [开始使用](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-start-using)
- [快速开始](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quick-start)
- [构建 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent)
- [AI Native 接入](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-ai-native.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-ai-native)
- [定义 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-agent-definition.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition)
- [Agent MCP](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-mcp)
- [Agent 工具配置](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools)
- [动态工作流](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow)
- [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-skill)
- [多智能体协作](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent)
- [云端托管环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cloud-hosting)
- [委派任务给 Agent](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session)
- [配置 Agent 环境](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-environment)
- [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-operations)
- [会话事件流（SSE）](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-event-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-event-stream)
- [发起会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-event.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-session-event)
- [密钥库认证](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential)
- [定时任务](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-deployment)
- [Webhook 通知](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-webhook.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook)
- [文件上传与挂载](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-file.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-file)
- [Agent 上下文管理](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-context)
- [挂载 Git 仓库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-git-repository.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-git-repository)
- [记忆库](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-store)
- [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-best-practices)
- [进阶：生产化定时晨报机器人](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-production.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-production)
- [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-data-analysis)
- [进阶：提示词版本管理与回滚](../../raw/_short/managed-agents-prompt-versioning-b2a756840e400199.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-prompt-versioning)
- [进阶：多智能体定制复杂提案](../../raw/_short/managed-agents-multiagent-proposal-c42cf9fd6aca491d.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multiagent-proposal)
- [进阶：Webhook 事件通知](../../raw/_short/managed-agents-webhook-notifications-508b7232092b6608.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-webhook-notifications)
- [进阶：自定义 MCP 与 Skills](../../raw/_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills)
- [进阶：密钥库安全注入与出网网关](../../raw/_short/managed-agents-credential-security-b5df5e4f8be278e5.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-credential-security)
- [进阶：跨会话工作记忆交接](../../raw/_short/managed-agents-memory-handoff-090f3657c5cd11c0.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-memory-handoff)
- [进阶：多模态输入与图片问答](../../raw/_short/managed-agents-multimodal-image-f8a5567fd5beea47.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-multimodal-image)
- [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-client-streaming)
- [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-cost-tiering)


