# 托管Agent、流程Agent与OpenAI兼容Agent API对比

## 背景与目的

百炼平台当前提供三套面向智能体（Agent）场景的 API 体系：**Managed Agent API**（托管式智能体服务）、**Flow Agent API**（应用调用与组件管理）和 **OpenAI Compatible Agents API**（OpenAI 兼容风格的 Agent 接口）。三者在设计理念、接入方式、资源模型和适用场景上存在显著差异，开发者在技术选型时容易混淆。

本文从输入输出格式、认证机制、功能覆盖、SDK 兼容性等关键维度进行横向对比，帮助开发者根据业务需求快速定位最合适的 API 方案。

---

## 核心定位一览

| 方案 | 一句话定位 |
|------|-----------|
| **Managed Agent API** | 全生命周期托管——从 Agent 定义、技能编排到部署运维的一站式 RESTful 服务 |
| **Flow Agent API** | 面向已创建应用的运行时调用——通过 DashScope 网关或 OpenAI Responses 兼容模式触发智能体/工作流执行 |
| **OpenAI Compatible Agents API** | OpenAI SDK 无缝迁移——以熟悉的 Agents / Sessions / Environments / Vaults 资源模型接入百炼 Agent 能力 |

---

## 关键维度对比

### 1. 接口架构与端点

| 维度 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **API 风格** | 百炼自有 RESTful 规范 | 双网关：DashScope API + 阿里云 OpenAPI；另有 OpenAI Responses 兼容模式 | OpenAI 兼容 RESTful 规范 |
| **主要 Base URL** | 独立端点（详见子文档） | DashScope: `https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`<br>Responses: `https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`<br>组件类: `bailian.{regionId}.aliyuncs.com` | 百炼 Agents API 端点（配置为 OpenAI SDK 的 `base_url`） |
| **地域限制** | 以子文档为准 | DashScope API 仅华北2（北京） | 以子文档为准 |

### 2. 认证方式

| 维度 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **鉴权机制** | 独立认证机制（API Key / Token） | 应用调用: Bearer Token（DashScope API Key）<br>组件管理: AccessKey 签名（ACS3-HMAC-SHA256） | API Key（请求头携带） |
| **凭证获取** | 按认证文档申请 | 控制台「密钥管理」创建 API Key；组件类需阿里云 AccessKey | 百炼控制台创建 API Key |
| **复杂度** | 中等 | 较高（两套鉴权体系并存） | 低（与 OpenAI 一致） |

### 3. 资源模型与功能覆盖

| 功能模块 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|----------|:-:|:-:|:-:|
| Agent 创建/管理 | ✅ 完整 CRUD | ❌ 需在控制台预创建 | ✅ 完整 CRUD |
| 会话管理 (Session) | ✅ Session + Event 事件流 | ⚠️ `session_id` 参数（1h 超时自动失效） | ✅ Sessions 资源 |
| 动态工作流编排 | ✅ Dynamic Workflow | ✅ 工作流应用调用 | ❌ 未提及 |
| 技能注册 (Skill) | ✅ | ❌ | ❌ |
| 运行环境 (Environment) | ✅ | ❌ | ✅ |
| 文件处理 (File) | ✅ | ❌ | ❌ |
| 长期记忆 (Memory Store) | ✅ | ✅ 组件类接口 | ❌ |
| 密钥托管 (Vault/Credential) | ✅ | ❌ | ✅ Vaults |
| 部署管理 (Deployment) | ✅ | ❌ | ❌ |
| Webhook 回调 | ✅ | ❌ | ❌ |
| 用量统计 (Usage) | ✅ | ❌ | ❌ |
| Prompt 模板管理 | ❌ | ✅ 组件类 CRUD | ❌ |

### 4. 输入输出格式

| 维度 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **输入格式** | 自定义 JSON（按模块定义） | DashScope: `input.prompt` 字符串<br>Responses: `input` 字符串或消息数组（system/user/assistant） | OpenAI 风格消息数组 |
| **输出格式** | 事件流（Event）机制 | DashScope: 自定义响应结构<br>Responses: OpenAI 兼容响应结构 | OpenAI 兼容响应结构 |
| **流式输出** | 通过事件机制支持 | DashScope: `stream=true`<br>Responses 同步: 支持<br>Responses 异步: **不支持** | 以子文档为准 |
| **多轮上下文** | Session 自动维护 | DashScope: `session_id` 云端历史<br>Responses: 需手动传递完整历史（`pre_response_id` 尚未支持） | Sessions 资源维护 |

### 5. SDK 与生态兼容

| 维度 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **官方 SDK** | 无专用 SDK，HTTP 直调 | DashScope Python/Java SDK | 复用 OpenAI Python SDK |
| **OpenAI SDK 兼容** | ❌ | ⚠️ 仅 Responses API 部分兼容 | ✅ 核心兼容（非所有方法可映射） |
| **迁移成本** | 需全新对接 | DashScope 模式需学习专有协议；Responses 模式可复用部分 OpenAI 代码 | 最低——修改 `base_url` 和 `api_key` 即可启动 |

### 6. 异步与高级能力

| 维度 | Managed Agent API | Flow Agent API | OpenAI Compatible Agents API |
|------|-------------------|----------------|------------------------------|
| **异步调用** | 通过 Webhook 实现异步通知 | Responses API `background=True`，轮询 retrieve 获取结果 | 以子文档为准 |
| **多 Agent 编排** | ✅ Dynamic Workflow 支持多 Agent/技能组合 | ⚠️ 工作流应用内编排（控制台配置） | ❌ |
| **外部服务集成** | Vault/Credential 安全引用 | 无内置凭证管理 | Vaults 安全引用 |

---

## 适用场景建议

### Managed Agent API — 适合「从零构建复杂智能体系统」

- **典型场景**：需要编程式创建和管理多个 Agent，绑定技能、编排工作流、处理文件附件、持久化长期记忆，并通过 Webhook 实现事件驱动架构。
- **推荐团队**：有后端开发能力，追求对 Agent 全生命周期的精细控制。
- **关键词**：技能编排、动态工作流、部署管理、文件处理、Webhook。

### Flow Agent API — 适合「调用已有应用 + 组件管理」

- **典型场景**：已在百炼控制台搭建好智能体或工作流应用，需要通过 API 触发执行并获取结果；同时需要管理 Prompt 模板、长期记忆等平台组件。
- **推荐团队**：前端/全栈开发者，希望快速将控制台应用集成到业务系统；或已有 OpenAI 代码基础，想通过 Responses API 低成本迁移。
- **关键词**：应用调用、DashScope SDK、Responses 兼容、Prompt 模板、异步任务。

### OpenAI Compatible Agents API — 适合「OpenAI 生态迁移与轻量 Agent 管理」

- **典型场景**：团队已深度使用 OpenAI SDK，希望以最小改动切换到百炼平台；需要编程式管理 Agent、Session、Environment 和 Vault，但不需要复杂的技能编排或工作流。
- **推荐团队**：熟悉 OpenAI 开发范式，追求快速上手和低迁移成本。
- **关键词**：OpenAI 兼容、SDK 复用、Agents/Sessions/Vaults、低门槛。

---

## 技术选型决策树

```
你的需求是什么？
│
├─ 需要完整的 Agent 生命周期管理（技能、工作流、部署、Webhook）？
│   └─→ Managed Agent API
│
├─ 已在控制台创建应用，只需 API 调用执行？
│   ├─ 团队使用 DashScope SDK 或接受专有协议？
│   │   └─→ Flow Agent API · DashScope 模式
│   └─ 希望复用 OpenAI SDK 代码？
│       └─→ Flow Agent API · Responses 模式
│
├─ 需要编程式创建 Agent，且优先 OpenAI SDK 兼容？
│   └─→ OpenAI Compatible Agents API
│
└─ 不确定？
    └─→ 先明确是否需要「控制台预建应用」还是「纯 API 驱动」，再参照上表选择
```

---

## 注意事项

1. **文档完整性差异**：Managed Agent API 和 OpenAI Compatible Agents API 当前原始文档为目录索引页，具体参数规格、QPS 限制、计费规则需进入子文档查阅。Flow Agent API 文档相对完整，但概览与实际接口的 Base URL 存在描述不一致，以具体接口文档为准。
2. **Responses API 上下文限制**：Flow Agent API 的 Responses 模式中 `pre_response_id` / `conversation_id` 尚未支持，多轮对话需每次传递完整历史，token 消耗较高。
3. **兼容性边界**：OpenAI Compatible Agents API 虽遵循 OpenAI 风格，但并非所有 SDK 方法都可直接映射，务必以百炼文档为准。
4. **安全最佳实践**：三套 API 均涉及凭证管理，Vault / Credential / API Key 应遵循最小权限原则，避免硬编码，建议通过环境变量注入。

---

## 相关文档

- Managed Agent API 完整接口索引
- Flow Agent API 概览与认证
- Flow Agent API DashScope 调用参考
- Flow Agent API Responses 同步/异步调用参考
- OpenAI Compatible Agents API 资源与接口索引

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


