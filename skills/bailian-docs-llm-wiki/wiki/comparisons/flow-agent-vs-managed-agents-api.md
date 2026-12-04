# Flow Agent API 与 Managed Agents API 对比

## 背景与目的

百炼平台提供两套面向智能体的编程接口：**Flow Agent API** 和 **Managed Agents API**。两者虽然都围绕"AI Agent"展开，但设计哲学截然不同——前者以**已发布应用**为调用单元，后者以**Agent 生命周期管理**为核心。开发者在技术选型时容易混淆两者的边界，本文从接口架构、调用方式、功能覆盖等维度进行系统对比，帮助团队快速判断哪套 API 更契合业务需求。

---

## 核心定位差异

| | Flow Agent API | Managed Agents API |
|---|---|---|
| **一句话定义** | 调用已在控制台发布的智能体/工作流应用，获取推理结果 | 通过 API 完成 Agent 的创建、配置、部署、运行全生命周期管理 |
| **操作对象** | 已发布的 Application（APP_ID） | Agent 资源及其关联的 Session、Skill、Memory 等子资源 |
| **设计理念** | "构建在控制台，调用走 API" | "一切皆 API，代码即编排" |

---

## 关键维度对比

### 1. 接口架构与端点

| 维度 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **应用调用端点** | DashScope：`POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`；Responses API：`POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses` | RESTful 风格，按模块组织（Agent / Session / Skill / Memory Store 等），具体端点见各子文档 |
| **组件管理端点** | 阿里云 OpenAPI 网关 `bailian.{regionId}.aliyuncs.com`（Prompt 模板、长期记忆等 CRUD） | 统一在同一套 API 体系内，无需切换到 OpenAPI 网关 |
| **地域限制** | 应用调用当前仅支持华北2（北京） | 需查阅各子文档确认地域可用性 |
| **协议兼容性** | 同时支持 [DashScope 原生协议](../concepts/dashscope-native-protocol.md)与 OpenAI 兼容协议（Responses API） | 标准 RESTful API，无 OpenAI SDK 兼容层 |

### 2. 认证方式

| 维度 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **应用调用鉴权** | `Authorization: Bearer <API-Key>`，密钥在百炼控制台「密钥管理」创建 | 独立认证流程，详见 managed-agents-api-authentication 子文档 |
| **组件管理鉴权** | AccessKey 签名（`ACS3-HMAC-SHA256`），推荐阿里云 SDK 或 OpenAPI Explorer | 不适用（组件管理与应用调用共用同一认证体系） |
| **凭证安全管理** | 无内置凭证托管机制 | 提供 Vault / Credential 模块，安全管理第三方服务访问凭证，避免硬编码 |

> **注意**：Flow Agent API 的应用调用与组件管理使用**完全不同的鉴权机制**，混用会导致 401 错误。Managed Agents API 则在统一认证体系下管理所有模块。

### 3. 输入与输出格式

| 维度 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **输入格式** | DashScope：`prompt`（字符串）+ 可选 `messages` 数组；Responses API：`input`（字符串或消息数组，含 system/user/assistant 角色） | 通过 Session API 发起交互，具体请求格式见 session-and-event 子文档 |
| **输出格式** | DashScope：`response.output.text`；Responses API：兼容 OpenAI Responses 结构 | 事件流（Event）驱动，支持 Webhook 异步回调 |
| **流式输出** | 两套协议均支持 `stream=true`（Responses API 异步模式下不支持流式） | 需查阅子文档确认流式能力 |
| **异步调用** | Responses API 设置 `background=true`，提交后轮询任务状态 | 通过 Webhook 模块实现事件回调通知 |

### 4. 上下文与会话管理

| 维度 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **会话标识** | DashScope 提供 `session_id`，云端自动维护对话历史，连续 1 小时无请求后失效 | Session 模块提供完整的会话生命周期管理 |
| **多轮对话** | DashScope：`session_id` 自动管理或 `messages` 手动传入；Responses API：需每次传递完整对话历史（`pre_response_id` / `conversation_id` 尚未上线） | Session → Event 结构化事件流，天然支持多轮上下文 |
| **持久化记忆** | 组件类 OpenAPI 提供长期记忆的 CRUD（旧版） | Memory Store 模块，支持长期知识积累，与 Agent 资源绑定 |

### 5. 功能模块覆盖

| 能力 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **Agent 创建与配置** | ✗ 需在控制台完成 | ✓ Agent API 全生命周期管理 |
| **工作流编排** | ✓ 调用已发布的工作流应用 | ✓ Dynamic Workflow 动态编排，支持多步骤任务串联 |
| **技能管理** | ✗ 在控制台配置 | ✓ Skill 模块注册与调用 |
| **文件管理** | 组件类提供临时文件上传许可 | ✓ File 模块完整文件上传与管理 |
| **运行环境配置** | ✗ | ✓ Environment 模块 |
| **部署管理** | ✗ 控制台发布 | ✓ Deployment 模块 |
| **事件回调** | ✗ | ✓ Webhook 模块 |
| **用量统计** | ✗ 需通过控制台或其他途径 | ✓ Usage 模块查询 |
| **Prompt 模板管理** | ✓ 组件类 OpenAPI CRUD | 未见独立模块，可能集成于 Agent 配置中 |

### 6. SDK 与开发体验

| 维度 | Flow Agent API | Managed Agents API |
|------|---------------|-------------------|
| **Python SDK** | DashScope SDK（`dashscope.Application.call`）；OpenAI SDK（`AsyncOpenAI` + 自定义 base_url） | 需查阅子文档确认 SDK 支持情况 |
| **Java SDK** | DashScope SDK（`appId` 参数） | 同上 |
| **上手成本** | 低——控制台搭建应用后，几行代码即可调用 | 中——需理解 Agent → Session → Event 资源模型，按步骤完成认证、创建、会话等流程 |
| **OpenAI 生态兼容** | ✓ Responses API 可直接使用 OpenAI SDK | ✗ 无原生兼容层 |

---

## 适用场景建议

### 选择 Flow Agent API 的场景

1. **快速集成已有应用**：团队已在百炼控制台搭建了智能体或工作流，只需通过 API 嵌入到业务系统中，无需关心 Agent 内部编排细节。
2. **OpenAI SDK 迁移**：现有代码基于 OpenAI SDK 开发，希望以最小改动切换到百炼平台——Responses API 提供兼容层，改 `base_url` 即可接入。
3. **轻量级对话场景**：客服问答、知识检索等标准对话场景，利用 `session_id` 自动管理上下文，开发量极小。
4. **异步长任务**：报告生成、多步工具调用等耗时任务，使用 Responses API 的 `background=true` 模式提交后轮询。

### 选择 Managed Agents API 的场景

1. **全代码化 Agent 管理**：需要通过 CI/CD 流水线批量创建、更新、部署 Agent，不依赖控制台手工操作。
2. **复杂编排与动态工作流**：业务逻辑涉及多步骤动态串联、条件分支，需要 Dynamic Workflow 的细粒度控制。
3. **企业级安全合规**：第三方服务凭证需集中托管（Vault / Credential），避免在代码或环境变量中散落敏感信息。
4. **事件驱动架构**：下游系统需要实时感知 Agent 执行状态变化，通过 Webhook 回调实现异步解耦。
5. **精细化运营**：需要 Usage 模块做用量统计与成本分摊，或需要 Memory Store 做跨会话的长期知识积累。

---

## 技术选型决策参考

```
你的 Agent 是否已在百炼控制台发布？
├── 是 → 是否需要通过 API 修改 Agent 配置/技能/部署？
│        ├── 否 → ✅ Flow Agent API（DashScope 或 Responses API）
│        └── 是 → ✅ Managed Agents API
└── 否 → 是否需要全代码化管理 Agent 生命周期？
         ├── 是 → ✅ Managed Agents API
         └── 否 → 先在控制台搭建，再用 Flow Agent API 调用
```

**混合使用也是合理选择**：部分团队用 Managed Agents API 做 Agent 的自动化创建与部署，再用 Flow Agent API 的 Responses API 做终端用户侧的轻量调用，兼顾管理灵活性与调用便捷性。

---

## 注意事项

- Flow Agent API 的 Responses API 中 `pre_response_id` 和 `conversation_id` 上下文管理功能**尚未上线**，多轮对话需自行维护完整历史，迁移时需评估这一限制。
- Flow Agent API 概览文档中的 Base URL（`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`）与实际接口文档中的 endpoint（`dashscope.aliyuncs.com`）存在差异，**以各接口文档中的具体地址为准**。
- Managed Agents API 当前原始文档为目录索引页，各子模块的参数规格、速率配额及计费规则需进入对应子文档确认，选型前务必核实所需模块的成熟度与可用性。

## 被对比主题页

- [flow agent api](../api/flow-agent-api.md)
- [managed agents api](../api/managed-agents-api.md)


