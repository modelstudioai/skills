# 智能体 API 方案对比：托管型、流程型与 OpenAI 兼容型

为帮助开发者快速理解百炼平台提供的三类智能体（Agent）API 能力边界与技术定位，本文从架构设计、使用范式、能力覆盖和运维成本等维度进行系统性对比。该对比面向实际工程落地场景，聚焦**技术选型决策依据**，不涉及产品路线图或未来规划。三类方案并非互斥替代关系，而是服务于不同抽象层级与协作模式的智能体构建需求：  
- **托管型（Managed Agents API）** 面向需深度定制 Agent 行为与生命周期的中大型业务系统；  
- **流程型（Flow Agent API）** 适用于已封装发布、以“应用”为交付单元的轻量级集成场景；  
- **OpenAI 兼容型（OpenAI Compatible Agents API）** 专为平滑迁移现有 OpenAI 生态代码、追求接口一致性与开发效率的团队设计。

---

## 关键维度对比表

| 维度 | 托管型（Managed Agents API） | 流程型（Flow Agent API） | OpenAI 兼容型（OpenAI Compatible Agents API） |
|------|------------------------------|---------------------------|-----------------------------------------------|
| **输入格式** | JSON 结构化请求，含 `model_id`、`skills`、`memory_store_id` 等显式配置字段；消息通过 `/messages` 子路径提交，支持 `initial_context` 注入 | 分两类：<br>• 应用调用：JSON body 含 `app_id`/`workflow_id` + `memoryId`（可选）<br>• 组件管理（如记忆）：RESTful 资源路径（如 `/memories/{id}/memoryNodes`），参数嵌入路径或 query | 完全兼容 OpenAI `chat.completions` 格式：`messages` 数组（含 `system`/`user`/`assistant`）、`tools`、`tool_choice`、`session_id` 等字段；无资源路径语义 |
| **输出格式** | 流式响应（SSE），返回 `text`、`tool_calls`、`status` 及事件元数据；支持 Webhook 异步回调（如 `tool_call.executed`） | 分两类：<br>• 应用调用：同步 JSON 响应，含 `output`、`session_id`、`request_id`；<br>• 组件接口：标准 OpenAPI JSON 响应（如 `CreateMemory` 返回 `memoryId`, `createdTime`） | 同步 JSON 响应，结构与 OpenAI 一致：含 `id`、`choices[0].message`（含 `content` 和 `tool_calls`）、`usage`；**不支持流式（`stream: true`）** |
| **支持模型** | 仅限平台托管模型：`qwen-max`、`qwen-plus`、`qwen-turbo`（严格校验 model_id 字符串） | **不暴露模型参数**；能力由后端已发布的智能体/工作流应用决定，模型选择在控制台配置阶段完成 | 仅限两个专用 Agent 微调模型：`qwen2.5-72b-instruct`、`qwen2.5-32b-instruct`（其他 Qwen 模型被拒绝） |
| **API 端点** | 统一 Base URL（如 `https://dashscope.aliyuncs.com/api/v1`），资源路径体现生命周期：`/agents`、`/agents/{id}/sessions`、`/agents/{id}/memory` 等 | **双端点体系**：<br>• 应用调用：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/v1/apps/{app_id}/chat`<br>• 组件管理：`https://bailian.{regionId}.aliyuncs.com`（AccessKey 签名） | 单一端点：`https://dashscope.aliyuncs.com/api/v1/agents/chat/completions`（与 OpenAI `v1/chat/completions` 对齐） |
| **认证方式** | OAuth2 Bearer [Token](../concepts/token.md)（`Authorization: Bearer <access_token>`），需通过平台 OAuth2 流程获取 | **鉴权分离**：<br>• 应用调用：Bearer [Token](../concepts/token.md)（API Key）<br>• 组件接口（记忆等）：阿里云 AccessKey 签名（ACS3-HMAC-SHA256），**不支持 Bearer** | Bearer [Token](../concepts/token.md)（API Key），需具备 `agents:read` 和 `agents:invoke` 权限 |
| **计费方式** | 按 Agent 实例运行时长（秒） + 会话消息数 + 工具调用次数 + 文件解析量（PDF/CSV）多维计费；用量实时可查（`/usage` 接口） | 按调用次数计费：<br>• 应用调用：按次计费（含会话内多轮交互）<br>• 组件接口（如 `CreateMemory`）：单独计费，部分操作（如 `ListMemories`）可能免费 | 按 token 总消耗量（[prompt](../guides/prompt.md) + completion）计费；`session_id` 不产生额外费用；工具描述 tokens 计入总 token |
| **典型场景** | • 需[长期记忆](../concepts/long-term-memory.md)跨会话复用的客服 Agent<br>• 多技能协同（如“查订单+改地址+发短信”）的销售助手<br>• 要求环境隔离与凭证安全注入的金融合规 Agent | • 前端 App 直接调用已上线的“会议纪要生成”智能体<br>• 低代码平台嵌入工作流应用（如审批流）<br>• 运维侧管理用户[长期记忆](../concepts/long-term-memory.md)（非实时交互，如批量归档） | • 将现有基于 OpenAI 的 Agent 代码（LangChain/LlamaIndex）零改造接入百炼<br>• 快速验证 Agent 工具调用逻辑（原型阶段）<br>• 需统一 SDK 管理多云 Agent 的混合部署场景 |

---

## 适用场景建议

### ✅ 推荐选择 **托管型（Managed Agents API）** 当：
- 你需要**完全掌控 Agent 的生命周期**（创建、暂停、销毁、状态快照）；
- 业务逻辑复杂，需**动态编排多个 Skill**（如同时调用数据库查询、第三方 API、文件解析），且 Skill 需独立审核与版本管理；
- 对**会话上下文持久性与一致性要求极高**（例如：用户中断后 7 天内恢复对话，仍能准确引用历史文件与记忆）；
- 需要**细粒度可观测性**（如监控每个 tool_call 的耗时、错误率、凭证注入日志）；
- 团队具备 RESTful API 集成经验，能接受稍高的初始配置成本。

### ✅ 推荐选择 **流程型（Flow Agent API）** 当：
- 你的智能体已通过百炼控制台**发布为成熟应用（App/Workflow）**，目标是让前端或第三方系统“即插即用”；
- 集成方**无权限或无意愿管理底层 Agent 配置**，只需传入 `app_id` 和用户输入即可获得结果；
- 需要**独立管理[长期记忆](../concepts/long-term-memory.md)数据**（如为不同客户创建隔离的记忆体，并定期审计/清理），但不与实时对话强耦合；
- 你正在构建**低代码/无代码平台**，需将智能体能力作为可拖拽组件提供给业务人员；
- 技术栈依赖阿里云原生生态（如 RAM 角色、AccessKey 管理），且偏好 OpenAPI 标准协议。

### ✅ 推荐选择 **OpenAI 兼容型（OpenAI Compatible Agents API）** 当：
- 你已有大量基于 OpenAI `chat.completions` + `tools` 的 Agent 代码（如 LangChain 的 `ToolCallingAgentExecutor`），希望**最小化迁移成本**；
- 团队熟悉 OpenAI 的错误码（`400`, `429`, `500`）、重试策略与 token 计算逻辑，**拒绝学习新协议**；
- 场景对**首字延迟（TTFT）不敏感**，且单次推理结果完整返回即可满足需求（无需 SSE 流式更新）；
- 你正在做 A/B 测试，需**快速切换底层模型供应商**（如对比 Qwen vs. Claude），而保持上层框架不变；
- 项目处于 PoC 或 MVP 阶段，优先保障开发速度而非长期运维灵活性。

---

## 技术选型参考指南（致开发者）

| 你的关键诉求 | 推荐方案 | 理由说明 |
|--------------|----------|----------|
| “我要把公司内部的 CRM 查询 Agent 改造成支持自然语言下单的智能体，且必须保证每次调用都使用最新客户画像” | **托管型** | 唯一支持 `Credential` 安全注入 + `Environment` 绑定动态数据源 + `Memory Store` 关联实时用户画像 ID |
| “我们 SaaS 产品的客户想在自己的网站嵌入一个‘合同条款解读’小工具，他们只愿提供一个 API Key 和 App ID” | **流程型（应用调用）** | 符合“开箱即用”设计；客户无需理解 Skill、Memory 等概念，只需调用 `/v1/apps/{id}/chat` |
| “我们用 LangChain 开发了 20+ 个 Agent，现在想迁移到百炼，但不能重写所有 `agent_executor.run()` 调用” | **OpenAI 兼容型** | 请求/响应结构 100% 对齐，替换 `openai.base_url` 和 `api_key` 即可运行，无需修改业务逻辑 |
| “需要为 VIP 客户建立专属记忆库，并允许客服主管随时查看/编辑其历史交互片段” | **流程型（组件接口）** | `CreateMemory` + `ListMemoryNodes` + `UpdateMemoryNode` 提供完整的 CRUD 能力，且权限可基于 RAM 精确控制 |
| “Agent 必须在沙箱中执行 Python 代码，并确保每次调用都加载最新的风控规则 YAML 文件” | **托管型** | `Environment` 支持声明式挂载文件、限制网络出口、配置系统工具白名单（如仅允许 `python3`），且 `session_timeout_seconds` 可控防资源泄漏 |
| “我们用 OpenAPI Explorer 调试过很多阿里云服务，希望智能体记忆管理也有一致的调试体验” | **流程型（组件接口）** | 所有长期记忆接口均支持 OpenAPI Explorer 在线调试，自动生成签名、填充示例、可视化响应结构 |

> **重要提醒**：  
> - **不要混用认证方式**：流程型的“应用调用”与“组件管理”使用不同密钥体系，强行复用会导致 `403 Forbidden`；  
> - **模型不可跨方案通用**：`qwen-plus` 仅托管型可用，`qwen2.5-72b-instruct` 仅 OpenAI 兼容型可用，不存在“同一模型在三套 API 中表现一致”的假设；  
> - **长期记忆非银弹**：托管型的 `Memory Store` 与流程型的“长期记忆（旧）”是两套独立系统，数据不互通，迁移需自行导出导入；  
> - **生产环境务必设置超时**：托管型默认 `session_timeout_seconds=3600`，OpenAI 兼容型 `session_id` 有效期 24 小时，需根据业务会话特征主动调整，避免资源闲置。  

如需进一步评估具体场景，建议使用 [百炼 API Playground](https://playground.bailian.console.aliyun.com) 进行三方案并行测试，并参考各方案的 [Usage 接口](https://dashscope.aliyuncs.com/api/v1/usage) 实时监控资源消耗。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


