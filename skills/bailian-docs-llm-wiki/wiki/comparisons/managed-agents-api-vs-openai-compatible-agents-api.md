# Managed Agents API 与 OpenAI 兼容 Agents API 对比

百炼平台目前提供两套面向智能体（Agent）运行时的 API：**Managed Agents API**（原生托管运行时，路径前缀 `/api/v1/agentstudio`）与 **OpenAI 兼容 Agents API**（路径前缀 `/compatible-mode/v1`）。两者都围绕「Agent + Session + Environment」的资源模型组织，都通过工作空间专属域名访问、使用百炼 API Key 鉴权、以 SSE 流式返回执行事件，但在**接口路径、字段命名、SDK 生态、能力覆盖面与首轮调用时序**上存在明显差异。

本文对两套接口做横向对比，帮助开发者在接入前完成技术选型，并为已有代码的迁移提供字段映射参考。文中结论均来自各自的接口文档；文档未明确说明的部分（如计费口径）会显式标注，不做推断。

---

## 一、总体定位

| | Managed Agents API | OpenAI 兼容 Agents API |
| --- | --- | --- |
| 定位 | 百炼原生的智能体**托管运行时**，平台托管会话、沙箱、工具执行与事件流 | 面向 OpenAI Agents 客户端的**兼容层**，复用 OpenAI SDK 调用习惯 |
| 资源模型 | Agent、Session/Event、Environment、Dynamic Workflow、File、Memory Store、Skill、Vault、Credential、Deployment、Webhook、Usage | Agents、Sessions（Turn / Items）、Environments、Vaults |
| 能力广度 | 覆盖编排、记忆、技能、部署、回调、用量查询等完整生命周期 | 聚焦「创建 Agent → 会话 → 流式输出 → 查历史 → 清理」主链路 |
| 心智负担 | 资源多、五步调用链路，需自行保证 SSE 与提交的时序 | 链路短，SDK 封装了订阅与提交顺序 |

---

## 二、关键维度对比

| 维度 | Managed Agents API | OpenAI 兼容 Agents API |
| --- | --- | --- |
| **Base URL / 端点** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **支持地域** | 当前仅 `cn-beijing` | 当前仅 `cn-beijing` |
| **认证方式** | `Authorization: Bearer <api-key>`；主账号可调用全部接口，RAM 子账号需授权 | `Authorization: Bearer <api-key>`；Key 必须属于目标工作空间，只能访问该空间资源；RAM 子账号需授权 |
| **权限口径** | 文档中「工作空间级」与「账号级」两种表述并存，**口径不一致**，以控制台配置为准 | 明确为工作空间级隔离 |
| **SDK / 语言** | DashScope Python SDK（基础 ≥ 1.26.2，会话级覆盖与 `mcp_configs` ≥ 1.27.7）、Java SDK（基础 ≥ 2.22.24，高级能力 ≥ 2.23.2），也可直接 REST | OpenAI Python SDK（`client.beta.agents.*`，Python ≥ 3.9），也可直接 HTTP/curl |
| **创建 Agent** | `POST /agents`，字段 `name`、`model`、系统提示词 | `POST /agents`，字段 `model`（必填）、`name`、`instructions` |
| **模型字段形态** | REST 为对象 `{"id": "qwen-plus"}`；Python/Java SDK 可直接传字符串 | 字符串模型名，如 `qwen3.8-max`（**占位示例**，须以工作空间可用模型列表为准） |
| **系统提示词字段** | REST `system` / Python `system_prompt` / Java `systemPrompt` | `instructions` |
| **创建会话** | `POST /sessions`，绑定 `agent={"type":"agent","id":"agent_xxx"}` 与 `environment_id="env_xxx"` | `POST /agents/sessions`，传 `agent_id`、`environment`、`input`、`stream` |
| **输入格式** | 消息数组：元素含 `role`、`type=message`、`content`（如 `{"type":"text","text":"..."}`），通过 `POST /sessions/{id}/events` 提交 | 创建会话时直接传 `input`（首轮用户输入）；续聊用 `sessions.stream(session_id, input=...)` |
| **输出格式** | SSE 事件流，订阅 `GET /sessions/{id}/events/stream`（`Accept: text/event-stream`） | SSE 事件流，如 `agent.session.created`、`agent.session.turn.output_text.delta`、`agent.session.idle` |
| **首轮时序** | **必须先建立 SSE 连接并确认 HTTP 就绪，再提交任务**；`POST` 返回 200 仅表示输入已入队 | `stream=true` 时创建响应中直接返回首轮 SSE；续聊的 `sessions.stream()` 内部先订阅再提交，避免漏事件 |
| **历史查询** | 通过 Session / Event 模块查询（会话列表 `limit` 1～1000，默认 100） | `turns.list` / `turns.items.list`，参数 `limit`、`order`（`asc`/`desc`），Items 需同时传 `session_id`；实时订阅**不补发历史事件** |
| **沙箱环境** | 独立 Environment 资源，`config.type=cloud`，可预装 `apt`/`pip`/`npm` 包 | 会话内联 `environment`，`{"type":"none"}` 表示不创建沙箱；Environments 模块支持沙箱、文件、命令、环境侧 MCP |
| **扩展能力** | Dynamic Workflow、File、Memory Store、Skill、Vault、Credential、Deployment、Webhook、Usage | Environments（含环境侧 MCP）、Vaults（凭据保管） |
| **分页约定** | `limit` 默认 20、最大 100；`page` 首次不传，后续传 `next_page`，无 `next_page` 即末页（会话列表例外） | `limit` + `order` 排序参数 |
| **错误结构** | 文档未在本页展开，以各子模块接口文档为准 | `{"error": {"type","code","message","param"}}`；判断逻辑基于 `type`/`code`，`message` 非稳定枚举，`param` 为字段路径 |
| **请求追踪** | 响应头 `x-request-id` | 响应头 `x-request-id`；成功响应正文**无统一 `request_id` 字段** |
| **资源 ID 前缀** | `agent_xxx` / `env_xxx` / `sesn_xxx` | `agent_xxx`（Session ID 从 `agent.session.created` 事件获取） |
| **清理语义** | 由 Session / Deployment 等模块管理生命周期 | 删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 快照 |
| **计费方式** | 两套接口文档均**未给出计费口径**。Managed 侧提供 Usage 模块用于用量查询；兼容模式文档未涉及用量接口。实际计费规则与单价请以百炼控制台账单与官方计费说明为准 | 同左 |
| **典型场景** | 长生命周期、需要沙箱与工具执行的复杂智能体后端 | 快速原型、OpenAI 存量代码迁移、轻量对话式 Agent |

---

## 三、调用链路差异（最容易踩坑的地方）

### Managed Agents：五步链路，顺序不可颠倒

1. `POST /agents` 创建 Agent（`name`、`model`、系统提示词）；
2. `POST /environments` 创建 Environment（`config.type=cloud`）；
3. `POST /sessions` 创建 Session，绑定 `agent` 与 `environment_id`，并保存业务会话 ↔ `sesn_xxx` 的映射；
4. `GET /sessions/{id}/events/stream` 建立 SSE，**确认连接就绪**；
5. `POST /sessions/{id}/events` 提交 `input`，结果异步从 SSE 读取。

> 关键风险：第 4、5 步顺序颠倒会丢失早期事件。HTTP 200 不代表任务完成，只代表入队成功，业务侧不能以 POST 返回作为「回答已生成」的判据。

### OpenAI 兼容：一次调用拿到首轮流

- 创建 Session 时带 `stream=true`，首轮 SSE 直接在创建响应中返回，从 `agent.session.created` 事件里取 `session.id`；
- 续聊统一用 `client.beta.agents.sessions.stream(session_id, input=...)`，该方法已封装「先订阅后提交」；
- 调用前需确认 Session 已回到 `idle`（可用 `agent.session.idle` 事件判定）；
- 若单独用 `GET /agents/sessions/{session_id}/events` 订阅，**不会补发历史事件**，历史必须走 Turns / Items 查询。

---

## 四、适用场景建议

### 优先选择 Managed Agents API

- **需要 Java 技术栈**：提供官方 DashScope Java SDK（≥ 2.22.24 / 高级能力 ≥ 2.23.2），兼容模式文档只给出 Python SDK 路径。
- **需要云端沙箱与依赖预装**：Environment 支持 `config.type=cloud` 并预装 apt/pip/npm 包，适合代码执行、数据分析、文件处理类 Agent。
- **需要平台级配套能力**：动态工作流编排（Dynamic Workflow）、长期记忆（Memory Store）、技能（Skill）、凭证与密钥（Credential / Vault）、部署（Deployment）、回调通知（Webhook）、用量查询（Usage）。
- **需要会话级灵活覆盖**：会话级 `agent` 对象与 patch、会话级 MCP 请求头 `mcp_configs`（注意需 Python ≥ 1.27.7 / Java ≥ 2.23.2）。
- **企业级长生命周期服务**：Agent 一次创建长期复用，Session 与业务会话做持久化映射，配合 Webhook 做异步集成。

### 优先选择 OpenAI 兼容 Agents API

- **存量 OpenAI Agents 代码迁移**：可直接复用 `OpenAI(base_url=..., api_key=...)` 与 `client.beta.agents.*` 调用形态，改造成本最低。
- **快速原型 / Demo / 轻量问答**：`environment={"type":"none"}` 不创建沙箱，一次 `sessions.create(stream=True)` 即可拿到流式输出。
- **纯 Python 团队**：Python ≥ 3.9 + `openai` SDK 即可，无需引入 DashScope SDK 及其版本约束。
- **需要结构化历史回溯**：Turns / Items 分层查询，配合 `order=asc/desc` 便于渲染对话记录。
- **需要明确的错误处理契约**：`error.type` / `error.code` / `error.param` 结构清晰，便于做参数校验与重试策略。

---

## 五、面向开发者的选型参考

### 决策要点速查

| 你的约束 | 建议 |
| --- | --- |
| 语言是 Java | Managed Agents API |
| 已有 OpenAI Agents SDK 代码 | OpenAI 兼容 Agents API |
| 需要预装系统/Python/Node 依赖的沙箱 | Managed Agents API（Environment 预装能力） |
| 需要工作流编排、长期记忆、技能体系 | Managed Agents API |
| 需要 Webhook 回调、Deployment、Usage 用量接口 | Managed Agents API |
| 只做无沙箱的对话式 Agent，追求最短链路 | OpenAI 兼容 Agents API |
| 需要会话级 MCP 请求头覆盖 | Managed Agents API（高版本 SDK） |
| 需要按字段路径定位参数错误 | OpenAI 兼容 Agents API（`error.param`） |
| 部署地域不在 `cn-beijing` | 两者当前均不支持，需重新评估方案 |

### 迁移字段映射（Managed → 兼容模式）

| 语义 | Managed Agents API | OpenAI 兼容 Agents API |
| --- | --- | --- |
| 系统提示词 | `system` / `system_prompt` / `systemPrompt` | `instructions` |
| 模型 | `{"id": "qwen-plus"}`（REST）或字符串（SDK） | 字符串模型名 |
| 会话绑定 Agent | `agent = {"type":"agent","id":"agent_xxx"}` | `agent_id = "agent_xxx"` |
| 环境 | 独立资源 `environment_id = "env_xxx"` | 会话内联 `environment = {"type":"none"}` 等 |
| 提交输入 | `POST /sessions/{id}/events`，`input` 为消息数组 | `sessions.create(input=...)` / `sessions.stream(session_id, input=...)` |
| 订阅事件 | `GET /sessions/{id}/events/stream` | 创建响应内 SSE 或 `GET /agents/sessions/{id}/events` |

> 迁移时不要只改路径：输入结构（消息数组 vs 直接 `input`）、首轮时序（先订阅 vs 创建即流）、历史获取方式都需要同步改造。

### 通用工程注意事项

1. **模型名不要硬编码**：`qwen-plus`、`qwen3.8-max` 均为文档示例，实际取值以当前工作空间可用模型列表为准。
2. **保留 `x-request-id`**：两套接口都在响应头返回，是排障的关键线索；兼容模式成功响应正文没有统一 `request_id` 字段，日志需从 Header 采集。
3. **Key 管理**：写入环境变量（如 `DASHSCOPE_API_KEY`），不提交到仓库；按最小权限原则分发。Managed 侧权限口径存在文档不一致，务必以控制台配置为准并做实测验证。
4. **SDK 版本对齐**：Managed 的概览页给出最低版本（1.26.2 / 2.22.24），快速开始示例固定用 1.27.7 / 2.23.2；使用会话级覆盖或 `mcp_configs` 时必须按高版本安装。直接调 REST 不受 SDK 版本限制。
5. **错误判断基于枚举字段**：兼容模式按 `error.type` / `error.code` 分支，不要匹配 `message` 文本；`error` 对象字段顺序不固定，按字段名取值。
6. **清理与生命周期**：兼容模式删除 Session 会停止执行并清理公开历史，删除 Agent 不影响已有 Session 快照；托管侧请结合 Session / Deployment 模块设计回收策略。
7. **计费需另行核实**：两套接口文档均未描述计费规则，上线前请以控制台账单与官方计费说明核对成本模型，必要时用 Managed 的 Usage 模块做用量监控。

---

## 六、小结

- 两者**不是替代关系，而是同一托管能力的两种接入面**：Managed Agents API 是能力完整的原生接口，OpenAI 兼容 Agents API 是降低迁移与上手成本的兼容入口。
- 若项目重心在**沙箱执行、编排、记忆、部署与企业集成**，或技术栈为 Java，选 Managed Agents API。
- 若项目重心在**快速验证、轻量对话、复用 OpenAI 生态**，选 OpenAI 兼容 Agents API。
- 无论选哪一套，都要把「SSE 订阅与输入提交的时序」「历史事件的获取方式」「模型名与权限的动态确认」作为接入验收项，这三点是实际落地中最常见的故障来源。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


