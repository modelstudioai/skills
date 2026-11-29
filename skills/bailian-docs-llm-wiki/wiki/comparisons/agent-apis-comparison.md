# 智能体 API 方案对比：Flow Agent、OpenAI 兼容版与托管 Agent

为帮助开发者在百炼平台上高效选型，本文对三种主流智能体 API 方案——**Flow Agent API**、**OpenAI 兼容版 Agents API** 和 **托管 Agent API（Managed Agents API）**——进行系统性对比分析。三者定位不同：Flow Agent 侧重**可视化编排的确定性业务流程**，OpenAI 兼容版聚焦**快速迁移与标准协议适配**，而托管 Agent 提供**全生命周期可编程控制的生产级智能体基础设施**。本对比基于当前（2024年Q3）平台正式发布能力，覆盖接口设计、能力边界、运维成本与适用阶段，旨在为技术决策提供客观、可落地的参考依据。

## 关键维度对比

| 维度 | Flow Agent API | OpenAI 兼容版 Agents API | 托管 Agent API（Managed Agents） |
|------|----------------|---------------------------|----------------------------------|
| **核心定位** | 流程化智能体：多节点（LLM/工具/分支/循环）的**声明式编排与复用** | 协议兼容型智能体：**零改造接入 OpenAI 生态**，支持 Session 级上下文与工具调用 | 基础设施级智能体：**全链路可编程管理**（Agent/Session/Environment/Memory/Vault/Skill） |
| **输入格式** | JSON 对象，严格匹配 Flow 定义的 `input_schema`（如 `{"query": "..."}`）；不支持 message 数组 | 标准 OpenAI `messages` 数组（含 `role: "user"/"system"`），支持 `tools` + `tool_choice` | 类 OpenAI 的 `messages` 数组（`POST /v1/sessions/{id}/chat`），但需显式传入 `session_id`；部分管理端点（如创建 Agent）使用独立 schema |
| **输出格式** | 同步：完整 JSON 结果对象（含 `output`, `status`, `run_id`）；异步：需轮询 `/v1/runs/{run_id}`；流式：SSE（`data:` 字段） | 同步/流式响应结构与 OpenAI 完全一致（`choices[].message` 或 `choices[].delta`）；工具调用返回 `message.tool_calls` | 同步：标准 JSON（含 `content`, `tool_calls`, `events`）；流式：`text/event-stream`（SSE），事件类型丰富（`agent_message`, `tool_call`, `memory_updated` 等） |
| **支持模型** | 仅限百炼托管 Qwen 系列 Agent 专用模型：<br>`qwen-max`, `qwen-plus`, `qwen-turbo`（作为节点引擎） | 仅限百炼专属 `-agents` 后缀模型：<br>`qwen-max-agents`, `qwen-plus-agents`（强制启用 Agent 模式） | **不限定模型**：Agent 可绑定平台任意支持的推理模型（如 `qwen-max`, `qwen-plus`, `qwen-turbo`，未来支持第三方模型接入） |
| **API 端点** | `POST /v1/flows/{flow_id}/run`（主调用）<br>`GET /v1/runs/{run_id}`（状态轮询） | `POST /v1/chat/completions`（主调用，兼容 OpenAI）<br>`POST /v1/agents/sessions`（会话管理） | `POST /v1/agents`（创建 Agent）<br>`POST /v1/sessions`（创建会话）<br>`POST /v1/sessions/{id}/chat`（交互主入口）<br>另含 `/v1/environments`, `/v1/vaults`, `/v1/memory` 等 10+ 管理端点 |
| **认证方式** | `Authorization: Bearer <access_token>`（DashScope API Key） | `Authorization: Bearer <api_key>`（需开通 Agents 权限的 DashScope API Key） | `x-bailian-auth-token: Bearer <oauth2_token>`（OAuth2 Bearer Token，需通过平台 OAuth2 流程获取） |
| **计费方式** | 按 **Flow 执行次数** + **实际消耗 token** 计费（LLM 节点、工具调用均计入） | 按 **API 调用次数** + **模型 token 消耗** 计费（与 OpenAI 计费逻辑对齐） | 按 **资源实例数**（Agent/Session/Environment） + **token 消耗** + **Memory/Vault 存储量** 分项计费（细粒度资源计量） |
| **典型场景** | - 客服工单自动分派与升级流程<br>- 多步骤数据核查与报告生成<br>- 人机协同审批链（含人工确认节点） | - 将现有 OpenAI Agent 应用无缝迁移到百炼<br>- 快速构建带记忆的对话机器人（如客服助手）<br>- 需要标准 SDK（如 `openai-python`）直接调用的轻量级项目 | - 企业级智能助理（需[长期记忆](../concepts/long-term-memory.md)、多环境隔离、凭证安全管控）<br>- AI 工作流平台（需动态注册 Skill、灰度部署 Agent）<br>- 合规敏感场景（需 Vault 凭证审计、Environment 网络策略） |
| **上下文管理** | Flow 内部变量传递（`input_variables`）；记忆依赖外部向量库绑定（`memory_key`） | Session 级持久化（TTL 24h，默认自动清理）；支持 `session_id` 显式复用 | 全栈记忆：`Session`（短期会话）、`Memory Store`（结构化/向量[长期记忆](../concepts/long-term-memory.md)）、`Vault`（凭证上下文注入） |
| **工具调用** | 内置工具（知识库检索、HTTP 请求、DB 查询）；需在 Flow 编辑器中预配置 | 支持 OpenAI 格式 `tools` 定义；支持 Webhook、内置插件、自定义函数；需 `tool_choice` 触发 | 最灵活：支持 `Skill`（预注册原子能力）、`Webhook`（外部事件触发）、`Credential` 注入；工具可动态绑定/解绑 |
| **扩展性与控制力** | 低：流程逻辑固化于控制台 Flow，修改需重新发布；不支持运行时动态加载工具 | 中：可通过 `tools` 参数动态声明工具，但 Session 生命周期与 Environment 隔离能力有限 | 高：所有组件（Agent 行为、Environment 策略、Memory Schema、Vault 凭证）均可通过 API 动态创建、更新、删除 |

## 各方案适用场景建议

- **选择 Flow Agent API 当：**  
  ✅ 业务逻辑高度结构化、步骤明确且变更频率低（如订单审核、合规检查）；  
  ✅ 团队熟悉可视化编排，希望降低代码开发成本；  
  ✅ 需要强确定性执行（如必须按 A→B→C 分支走，不容跳过）；  
  ❌ 不适合需要频繁迭代 Agent 行为、或要求跨会话[长期记忆](../concepts/long-term-memory.md)的场景。

- **选择 OpenAI 兼容版 Agents API 当：**  
  ✅ 正在将已有 OpenAI Agent 项目迁移至百炼，追求最小改造成本；  
  ✅ 快速验证概念（PoC），需利用 `openai-python` 等成熟 SDK；  
  ✅ 场景以对话交互为主，对 Session 上下文有基础需求，但无需复杂环境隔离或凭证管理；  
  ❌ 不适合需要深度定制运行时环境、或对 Agent 生命周期（如灰度、回滚）有精细管控要求的生产系统。

- **选择 托管 Agent API 当：**  
  ✅ 构建企业级 AI 应用平台，需统一管理数百个 Agent 实例及其依赖资源；  
  ✅ 对安全性、合规性要求极高（如金融、政务），需 Vault 凭证审计、Environment 网络沙箱；  
  ✅ 业务需要长期记忆（如用户画像向量库）、动态技能组合（如“查天气+发邮件+存记录”）、以及事件驱动架构（Webhook）；  
  ❌ 不适合简单脚本式调用或无专职运维团队的早期项目（学习成本与运维开销最高）。

## 技术选型参考指南（面向开发者）

| 你的需求 | 推荐方案 | 关键理由 |
|----------|----------|----------|
| “我有一个 Python 脚本，目前调用 `openai.ChatCompletion.create()`，想换到百炼但不想改代码” | ✅ OpenAI 兼容版 | 直接替换 `base_url` 和 `api_key`，零代码修改即可运行；`messages` 和 `tools` 参数完全兼容。 |
| “我要做一个电商售后流程：用户描述问题 → 自动查订单 → 判断是否超时 → 超时则转人工，否则生成补偿方案” | ✅ Flow Agent | 控制台拖拽即可完成条件分支与节点串联；每个环节（查订单、判超时）可封装为独立工具节点，逻辑清晰易维护。 |
| “我们需要为销售团队部署一个智能 CRM 助手：记住客户历史、调用 CRM API、安全读取邮箱凭证、支持语音转文字输入” | ✅ 托管 Agent | 唯一支持 `Vault` 安全存邮箱密码、`Memory Store` 持久化客户画像、`Webhook` 接入语音服务、`Environment` 隔离 CRM 网络访问的方案。 |
| “我刚接触智能体，想先做个天气查询机器人试试水” | ⚠️ OpenAI 兼容版 或 ⚠️ Flow Agent | 两者均可快速上手：前者用 SDK 示例秒启；后者在控制台选“天气查询模板”一键发布 Flow。避免初期即用托管 Agent 增加复杂度。 |
| “我们的 Agent 需要每周灰度发布新版本，并支持一键回滚到上一版” | ✅ 托管 Agent | 唯一提供 `POST /v1/agents/{id}/deploy` 与 `POST /v1/agents/{id}/rollback` 原生支持的 API，符合 DevOps 流程。 |

> **重要提醒**：  
> - **模型不是万能钥匙**：`qwen-turbo` 在 Flow Agent 中可用，但在 OpenAI 兼容版中**不可用**（必须用 `-agents` 后缀模型）；反之，`qwen-max-agents` 不能用于普通文本生成 API。选型时务必核对模型支持列表。  
> - **认证体系差异显著**：Flow Agent 与 OpenAI 兼容版使用 DashScope API Key；托管 Agent 强制使用 OAuth2 Token，需额外集成认证流程。  
> - **流式响应解析不同**：Flow Agent 用 SSE（需解析 `data:`）；OpenAI 兼容版与托管 Agent 均用标准 SSE，但事件语义不同（托管 Agent 提供更丰富的 `event` 类型）。  
> - **错误处理策略**：Flow Agent 错误码聚焦流程执行（如 `FLOW_NOT_FOUND`, `NODE_EXECUTION_TIMEOUT`）；OpenAI 兼容版沿用 OpenAI 错误码（如 `invalid_request_error`）；托管 Agent 使用统一 `code` 字段（如 `AGENT_NOT_FOUND`, `VAULT_ACCESS_DENIED`），需单独查阅错误码文档。  

根据项目阶段、团队能力与长期演进目标，理性选择起点方案。百炼平台支持方案间平滑演进——例如，可先用 Flow Agent 快速上线核心流程，再逐步将关键节点迁移至托管 Agent 以获得更强管控力。

## 被对比主题页

- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [managed agents api](../api/managed-agents-api.md)


