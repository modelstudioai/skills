# agent development managed agents

Managed Agents 是阿里云百炼提供的智能体托管运行时，由服务端维护会话状态、沙箱环境和工具执行，适合多步工具调用、代码执行、文件处理等长时运行任务。开发者只需定义 Agent（模型 + 提示词 + 工具）、Environment（沙箱）和 Session（运行实例），通过 REST API 或 CLI 驱动，事件历史在服务端持久化并以 SSE 推送。整体概念与工作流程见 [概述](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-start-using/managed-agents-introduction.md)。

## 核心资源模型

| 资源 | ID 前缀 | 说明 |
| --- | --- | --- |
| Agent | `agent_` | 模型、系统提示词、工具、MCP、Skill 的组合配置；每次更新自动升版本，可跨会话复用 |
| Environment | `env_` | 云端托管沙箱模板，声明预装包与网络策略，独立于 Agent 管理 |
| Session | `sesn_` | Agent 绑定 Environment 的一次运行实例；创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话 |
| File | `file_` | 上传后挂载到沙箱的文件资源，生命周期与会话解耦 |
| Memory Store | `memstore_` | 跨会话持久化的记忆文件树 |
| Deployment | `depl_` | 定时任务（控制台称"部署"），cron 或手动触发 |
| Vault / Credential | — | 密钥库与密钥，供 MCP 服务和 Skill 运行时引用 |
| Webhook Endpoint | `wep_` | 工作空间级事件推送端点 |

与无状态的"智能体应用"不同，Managed Agents 是**有状态会话 + 独立沙箱 + 会话级事件流**，支持中断与续接。

## 支持的模型

- 常用模型 ID：`qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`（廉价档），具体列表以控制台下拉为准。
- 模型能力与计费档位由 `model.id` 决定，多智能体编队中可按角色混用不同模型实现成本分层（旗舰做规划综合、廉价模型做 token 密集阅读），参见 [进阶：联网研究与模型成本分层](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices/managed-agents-cost-tiering.md)。
- 纯 LLM 分类类 Agent（无工具调用）可以不绑定 Environment；需要 bash / 文件读写才必须挂沙箱。

> **注意**：多模态图片输入需选择支持视觉的模型（如 `qwen3.8-max`、`auto`）；`performance` 档实测不支持图片。图片必须以 `file_id` 形式传入 `content`，Base64 `image_data` 当前不被模型识别（请求会被接受但模型看不到图）。换模型只影响新建会话，已有会话锁定旧版本快照。

## 内置工具与扩展能力

### 内置工具（builtin_toolkit）

| 工具 | 作用 |
| --- | --- |
| `bash` | 沙箱内执行 shell 命令 |
| `write` / `read` / `edit` | 写入 / 读取 / 按字符串替换修改文件 |
| `glob` / `grep` | 按模式查找文件 / 文件内文本搜索 |
| `web_search` / `web_fetch` | 联网搜索（0.03 元/次）/ 网页正文抓取（限时免费） |
| `todo_write` | 结构化待办列表，跟踪多步任务 |
| `mark_artifacts` | 标记产出文件并返回 `file_id`，由平台自动注入，无需声明 |
| `search_knowledgebases` | 知识检索，不在工具列表展示，通过"知识库-检索策略"配置，`params.knowledge_application_id` 指定检索服务 ID（`aid-...`），一个 Agent 最多一个 |

> **注意**：最常见的配置错误——`default_config.enabled: true` **不会**把工具真正发给模型。必须在 `configs[]` 中逐个显式列出工具并置 `enabled: true`，否则 Agent 只能拿到平台自动注入的 `mark_artifacts`。此规则对 `builtin_toolkit` 和 `mcp_toolkit` 均适用，详见 [入门：搭一个数据分析 Agent](../../raw/_short/managed-agents-data-analysis-2249e7a887786f0b.md)。另外 `download_file` 已下线，取产物走 Files API。

### MCP 服务

- **市场**（`type: official`）：百炼托管，开箱即用（如 `WebSearch`，工具名 `bailian_web_search`）。
- **自定义**（`type: customer`）：支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入类型。已有 MCP Server 选"脚本部署 → HTTP 部署"仅做注册，不产生部署费用；`npx` / `uvx` 会真正部署到函数计算并按量计费。
- 挂载后服务下全部工具默认启用，可单独关闭。注意 MCP 工具名与内置工具名不同，system prompt 引用需与实际启用一致。

### Skill（技能）

zip 包上传（≤10 MB），根目录必须含 `SKILL.md`（YAML front matter + Markdown 正文）。`name` 仅限小写字母/数字/连字符且 ≤64 字符；`description` ≤1024 字符、不含尖括号，直接影响触发准确率。上传后经审核（`checking` → `active` / `rejected`）才可挂载；挂载时必须锁定版本号，新版本不影响已挂载 Agent。规范见 [Agent Skills](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-skill.md)。

### 多智能体协作

`multiagent` 字段配置 coordinator 编队，当前仅支持 `type: coordinator`，成员 1–20 个（`type: agent` 引用其他 Agent，可锁版本；`type: self` 最多一个）。编排工具由平台自动注入：协调者获得 `create_agent` / `list_agents` / `wait_for_agents`，worker 获得 `submit_result`，无需在 `tools` 中声明。传 `"agents": []` 清空编队回退单智能体。

### 动态工作流

用 JavaScript 编排多个 Agent 的执行顺序、并行与汇总。脚本首条语句必须是静态字面量的 `export const meta`；正文通过只读的 `args` 读输入，支持顶层 `await`，最终必须 `return` JSON 对象（不能直接返回数组/字符串/null）。可在会话中由 Agent 生成，也可手动编写。

## 关键参数与使用方式

### API 基础

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
```

所有请求带 `Authorization: Bearer $DASHSCOPE_API_KEY`，一把 Key 覆盖工作空间内全部资源；响应带 `x-request-id` 便于排查。当前仅 `cn-beijing` 单区域。

### 典型链路（四步）

1. **创建 Agent**：`POST /agents`，必填 `name` 与 `model.id`，可选 `system`、`tools`、`mcp_servers`、`multiagent`、`metadata`。
2. **创建 Environment**：`POST /environments`，`config.type=cloud`，`packages` 按 `apt` / `pip` / `npm` 声明预装包，`networking.type=unrestricted` 放行出站（仅 API 可设）。配置预装包后需等待预热完成才能创建会话。
3. **创建 Session**：`POST /sessions`，绑定 `agent` 与 `environment_id`，可在 `resources` 中挂载文件 / Git 仓库 / 记忆库。
4. **驱动会话**：先建立 SSE 订阅（`GET /sessions/{id}/events/stream`），再 `POST /sessions/{id}/events` 发送 `message`。

> **注意**：订阅与提交是两个独立接口，**顺序不可颠倒**——SSE 不重放历史事件，先发送再订阅可能错过快速回复或即时错误。开启 `event_deltas[]=message` / `reasoning` 可获得 `event_start` → `event_delta` → 完整消息的增量流。客户端工程细节见 [进阶：构建对话客户端](../../raw/_short/managed-agents-client-streaming-8369920f0c45ea8c.md)。

### 会话状态机与审批

判断可交互性以 `stop_reason` 为准，而非仅看 `idle`：

| `stop_reason` | 含义 | 可发普通消息 |
| --- | --- | --- |
| `null` | 刚创建，尚未处理 | 允许 |
| `end_turn` | 本轮正常结束 | 允许 |
| `retries_exhausted` | 重试耗尽，本轮失败结束 | 允许（勿当永久禁聊） |
| `requires_action` | 存在待裁决的 `always_ask` 审批 | **禁止**，只能提交 `tool_approval_response`（allow/deny）或 `interrupt` |

`running` 中可发送 `interrupt` 中断；`terminated` 为终态不可恢复。在 `requires_action` 下发送纯 `interrupt`，服务端会为批次内未执行调用补发 `deny` 下行事件。运行期错误（如 `pending_tool_approval_unresolved`）通过事件流的 `error` 事件获取，位于 Message 顶层 `error` 对象，不是 POST 的同步 4xx。完整状态机见 [管理会话](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)。

### 上下文挂载

| 资源 | 挂载时机 | 实际路径 | 隔离行为 |
| --- | --- | --- | --- |
| 文件 | 创建时或运行时追加/卸载 | `/mnt/session/uploads/<填写路径>` | 内部拷贝，会话内修改不影响原文件 |
| Git 仓库 | 仅创建时，不可改绑（令牌可 API 更新） | `/workspace/<路径>` | 每会话独立检出，最多 10 个 |
| 记忆库 | 仅创建时，不可增删改 | `/mnt/memory/<名称>`（内置记忆） | 读写挂载直接写回，跨会话共享 |

- 文件：单个 ≤50 MB，工作空间总量 ≤100 GB，保存 30 天超期可能清理；上传后需审核至 `available` 才可挂载。
- Git：仅 HTTPS 地址，URL 中不能含密码/Token；带用户名格式如 `https://username@gitlab.com/group/project.git`。**API 创建带 Git 的会话必须同时显式传 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐**（控制台会自动开启并锁定）。
- 记忆库：单会话最多挂 8 条；内置记忆单文件 ≤102400 UTF-8 bytes；同一会话不能混用内置记忆（`provider=default`）与百炼记忆库（`provider=agentstudio_memory`）。`metadata.user_id` 不会自动隔离内容，需业务侧分配独立记忆库。

沙箱默认在会话空闲后回收；跨运行保留文件与环境修改需在创建会话时开启沙箱持久化（会话级配置，不在环境级）。

### 密钥库（Vault）安全模型

密钥采用"**占位符注入，网关替换**"模型：沙箱内 `os.environ` 读到的是 `BMA_SECRET_PLACEHOLDER_<变量名>`，出网网关按请求 host 匹配 `allowed_hosts`（最多 10 个域名，支持通配子域）后仅在**请求头**中替换为真实值；请求体与查询参数中的占位符原样透出。非白名单 host 请求不被拦截，只是保持占位符。建议一个 host 只配一枚凭证（多枚时替换结果不确定）。变量名须满足 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可改；明文保存后仅回显末 4 位。类型分 ENV（静态密钥）与 ENV OAuth（钉钉 DWS 预置或自定义 OAuth，自动刷新）。

> **注意**：Deployment **不支持 `environment_variables`**（传入被静默忽略），无人值守定时链路的凭证注入只能走 `vault_ids`；应用侧自建 Session 优先用会话环境变量传非敏感配置。

### 定时任务与 Webhook

- Deployment：cron 五位表达式 + 时区，`initial_events` 1–50 条固定初始消息，每次触发创建一个会话与一条 Run 记录；`agent.version` 可锁版本；更新时 `schedule` 传 `null` 改回手动。
- Webhook：工作空间最多 20 个端点，32 个具名事件（不支持 `*` 通配），事件体仅含资源 ID，需反查 GET 接口取最新状态。Signing Secret 仅创建/重置时展示一次。投递至少一次、不保证顺序，按 `event.id` 幂等去重；5 秒内返回 2xx 为成功，408/425/429/5xx 重试 3 次（10s/30s/1min），连续 20 次失败自动禁用，3xx 或 HTTPS 校验失败立即禁用；投递记录保留 7 天。

### CLI（基础设施即代码）

`bl managed-agent init / validate / plan / apply / destroy` 管理 YAML 声明的资源生命周期；`state` 子命令管理本地状态；`project` 子命令支持目录式项目的构建、发布、版本管理与可视化 Workbench；`playground` 启动浏览器调试。

> **注意**：Managed Agent 相关 CLI 能力目前仅对中国站（aliyun.com）账号开放。

## 限制与注意事项汇总

- **区域**：仅 `cn-beijing`；Base URL 为工作空间专属域名。
- **版本语义**：Agent 每次保存产生不可变新版本；Session 创建时锁定快照（默认最新，可显式指定历史版本），回滚 = 发布等价新版本，新会话立即生效，无需部署。
- **工具显式启用**：`configs[]` 逐工具 `enabled: true`，`default_config` 不生效于模型可见工具列表。
- **审批屏障**：`requires_action` 下普通消息返回 `pending_tool_approval_unresolved`，必须裁决或中断。
- **多模态**：图片走 `file_id`，不用 Base64；验证识别效果需用已知答案的可控图片，`end_turn` 不代表模型看到了图。
- **合规**：沙箱内自行安装的软件与操作后果由用户承担，遵守《阿里云产品服务协议》第 6 条。
- **计费**：`web_search` 0.03 元/次；`web_fetch` 限时免费，后续以控制台为准；模型费用按 `model.id` 档位计。

更多实战教程（生产化、版本灰度、多智能体提案、记忆交接、自定义 MCP/Skills 等）见 [最佳实践](../../raw/application-user-guide/agent-development/managed-agents/managed-agents-best-practices.md) 合集。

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


