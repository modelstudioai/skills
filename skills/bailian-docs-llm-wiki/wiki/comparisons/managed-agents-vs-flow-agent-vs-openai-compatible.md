# 三种 Agent API 方案对比

百炼平台提供了三种不同定位的 Agent API 方案：**Managed Agents API**、**Flow Agent API** 和 **OpenAI Compatible Agents API**。三者在接口风格、功能覆盖、鉴权机制和适用场景上各有侧重，开发者在技术选型时容易混淆。本文从多个关键维度进行横向对比，帮助开发者根据业务需求快速选择最合适的接入方案。

---

## 核心维度对比

| 维度 | Managed Agents API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **定位** | 托管式智能体全生命周期管理 | 应用调用 + 组件管理双轨体系 | OpenAI 风格的资源管理接口 |
| **API 端点** | 独立服务端点（详见子模块文档） | DashScope 网关：`dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`；Responses 兼容模式：`.../api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`；组件类：`bailian.{regionId}.aliyuncs.com` | 兼容 OpenAI 风格的资源端点（Agents / Sessions / Environments / Vaults） |
| **鉴权方式** | 百炼 API Key | 应用调用：`Authorization: Bearer <API-Key>`；组件类：阿里云 AccessKey ACS3-HMAC-SHA256 签名 | 兼容 OpenAI 鉴权头（具体以子文档为准） |
| **输入格式** | 通过 Session Event 发送用户消息，支持多轮上下文 | DashScope：`input.prompt` 字符串 + `session_id`；Responses：`input` 字符串或消息数组（system/user/assistant） | 通过 Sessions 资源承载多轮交互上下文 |
| **输出格式** | Agent 回复 + 事件流（含工具调用结果） | DashScope：同步/流式响应；Responses：同步返回或异步任务轮询 | 资源操作的标准 JSON 响应 |
| **流式输出** | 支持（通过事件流机制） | DashScope 支持 `stream=true`；Responses 异步模式暂不支持流式 | 以子文档为准 |
| **会话管理** | Session + Event 模型，完整的多轮对话与事件追踪 | `session_id` 自动携带云端历史（1 小时无请求失效）；Responses 模式需每次传完整历史 | Sessions 资源独立管理，依附于 Agent |
| **工作流编排** | ✅ Dynamic Workflow 模块，支持多步骤异步任务 | ✅ 工作流应用类型，通过控制台可视化编排后 API 调用 | ❌ 不直接提供工作流编排能力 |
| **记忆存储** | ✅ Memory Store 模块，跨会话持久化知识 | ✅ 长期记忆组件（通过组件类接口 CRUD） | ❌ 无独立记忆模块 |
| **技能/工具扩展** | ✅ Skill 模块，可复用能力单元注册与调用 | 通过应用配置绑定插件与工具 | ❌ 无独立技能模块 |
| **凭证管理** | ✅ Vault / Credential 模块 | 无独立凭证管理模块 | ✅ Vaults 资源 |
| **文件处理** | ✅ File 模块，上传与处理 | 无独立文件模块 | ❌ 无独立文件模块 |
| **部署发布** | ✅ Deployment 模块 | 通过控制台发布应用，获取 APP ID 后调用 | ❌ 无独立部署模块 |
| **Webhook 回调** | ✅ 支持事件回调通知 | ❌ 未提及 | ❌ 未提及 |
| **用量统计** | ✅ Usage 模块 | 通过控制台查看 | ❌ 未提及 |
| **地域限制** | 以子模块文档为准 | 应用调用仅支持华北2（北京） | 以子文档为准 |
| **SDK 兼容性** | 百炼原生 SDK | DashScope SDK + OpenAI SDK（Responses 模式） | OpenAI SDK 低成本迁移 |
| **计费方式** | 以各子模块文档中的配额与用量说明为准 | 按应用调用量计费（DashScope 体系） | 以子文档为准 |

---

## 功能覆盖度一览

| 功能 | Managed Agents API | Flow Agent API | OpenAI Compatible Agents API |
|------|:--:|:--:|:--:|
| Agent 创建与管理 | ✅ | ✅（控制台 + API） | ✅ |
| 多轮会话 | ✅ | ✅ | ✅ |
| 动态工作流 | ✅ | ✅ | — |
| 长期记忆 | ✅ | ✅ | — |
| 技能注册 | ✅ | — | — |
| 凭证托管 | ✅ | — | ✅ |
| 文件处理 | ✅ | — | — |
| 运行环境配置 | ✅ | — | ✅ |
| 部署发布 | ✅ | ✅（控制台） | — |
| Webhook | ✅ | — | — |
| Prompt 模板管理 | — | ✅ | — |
| OpenAI 协议兼容 | — | ✅（Responses 模式） | ✅ |

---

## 各方案适用场景建议

### Managed Agents API —— 全功能托管，适合复杂智能体系统

**推荐场景：**
- 需要构建具备工具调用、多步工作流、长期记忆的**复杂 Agent 系统**
- 要求通过 API 完成从定义、配置到部署的**全生命周期管理**，而非依赖控制台
- 需要 Webhook 事件驱动、文件处理、凭证安全托管等**企业级能力**
- 多 Agent 协作场景，需要精细的会话与事件追踪

**典型用例：** 智能客服系统（多技能编排 + 记忆 + 工单工具调用）、自动化运维 Agent（动态工作流 + 凭证管理 + Webhook 告警）。

### Flow Agent API —— 快速调用已有应用，适合集成与轻量接入

**推荐场景：**
- 已在百炼控制台搭建好智能体或工作流应用，需要**通过 API 快速集成到业务系统**
- 团队已有 OpenAI SDK 代码库，希望以**最低改造成本**接入百炼应用（使用 Responses 兼容模式）
- 需要通过 API 管理 Prompt 模板、长期记忆等**平台组件**
- 对异步任务有需求（Responses 模式的 `background=True`）

**典型用例：** 将控制台配置好的 FAQ 机器人嵌入企业 App、用 OpenAI SDK 调用百炼工作流应用、批量异步处理文档摘要任务。

### OpenAI Compatible Agents API —— 协议兼容优先，适合迁移与标准化

**推荐场景：**
- 团队深度使用 OpenAI 生态，希望以**统一的接口风格**管理 Agent 资源
- 需要程序化管理 Agent、Session、Environment、Vault 等**基础资源**，但不需要工作流、技能等高级编排
- 从 OpenAI Assistants API **迁移至百炼平台**，追求接口层面的平滑过渡
- 注重凭证安全管理（Vaults），但整体架构相对简洁

**典型用例：** 将现有 OpenAI Assistants 项目迁移到百炼、构建标准化的多租户 Agent 管理服务。

---

## 技术选型决策参考

```
你的需求是什么？
│
├─ 需要完整的工作流 + 技能 + 记忆 + 部署能力？
│   └─ ✅ Managed Agents API
│
├─ 已在控制台建好应用，只需 API 调用？
│   ├─ 希望用 OpenAI SDK？ → Flow Agent API（Responses 模式）
│   └─ 用百炼原生 SDK？   → Flow Agent API（DashScope 模式）
│
├─ 从 OpenAI Assistants 迁移，追求协议兼容？
│   └─ ✅ OpenAI Compatible Agents API
│
└─ 需要管理 Prompt 模板等平台组件？
    └─ ✅ Flow Agent API（组件类接口）
```

### 组合使用建议

三种方案并非互斥。在实际项目中，可以组合使用：

- **Managed Agents API** 负责 Agent 的定义、技能编排与部署，**Flow Agent API** 负责运行时调用与前端集成。
- **OpenAI Compatible Agents API** 管理基础资源与凭证，**Managed Agents API** 补充工作流与记忆等高级能力。
- 组件管理（Prompt 模板、长期记忆）统一走 **Flow Agent API** 的组件类接口，应用运行走其他两种方案。

---

## 注意事项

1. **文档完整性差异**：Managed Agents API 和 OpenAI Compatible Agents API 的汇总页均为索引性质，具体参数、速率限制和配额需查阅各子模块文档。Flow Agent API 的应用调用部分文档较为完整。
2. **地域约束**：Flow Agent API 的应用调用目前仅支持华北2（北京）地域，其他方案的地域支持以各自文档为准。
3. **鉴权体系隔离**：Flow Agent API 的应用调用与组件管理使用不同鉴权方式（API Key vs AccessKey 签名），开发时注意区分，避免混用。
4. **Responses 模式限制**：Flow Agent API 的 Responses 兼容模式尚不支持基于 `pre_response_id` 的上下文续接，异步模式不支持流式输出，选型时需评估是否满足业务需求。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


