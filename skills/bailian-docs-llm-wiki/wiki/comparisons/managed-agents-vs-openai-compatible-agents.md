# 托管 Agent API 与 OpenAI 兼容 Agent API 对比

百炼平台同时提供两套 Agent API：**Managed Agents API**（原生托管接口）和 **OpenAI Compatible Agents API**（[OpenAI 兼容接口](../concepts/openai-compatible-api.md)）。两者共享底层智能体运行时，但在接入方式、资源模型丰富度、SDK 生态和流式交互模式上存在显著差异。本文从开发者技术选型角度，对两套接口进行多维度对比，帮助团队根据业务需求选择最合适的接入路径。

---

## 核心维度对比

| 维度 | Managed Agents API | OpenAI Compatible Agents API |
|------|-------------------|------------------------------|
| **API 基地址** | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **认证方式** | `Authorization: Bearer <api-key>` | `Authorization: Bearer <api-key>`，可附加 `OpenAI-Beta: agents=v1` Header |
| **支持地域** | 仅 `cn-beijing` | 仅 `cn-beijing` |
| **SDK 依赖** | DashScope Python SDK（≥v1.26.2）/ Java SDK（≥v2.22.24）；也可直接 REST 调用 | 标准 OpenAI Python SDK（`pip install openai`），Python ≥3.9 |
| **支持模型** | 通义千问系列，示例使用 `qwen-plus` | 通义千问系列，示例使用 `qwen3.8-max` |
| **系统提示词字段** | REST: `system`；Python SDK: `system_prompt`；Java SDK: `systemPrompt` | `instructions` |
| **输入格式** | 结构化 JSON：`input` 数组包含 `role`、`type`、`content` 内容块 | 简化文本：`input` 直接传字符串 |
| **输出 / 流式协议** | SSE 独立订阅端点 `GET /sessions/{id}/events/stream`，需先建立连接再提交任务 | SSE 内嵌于创建/继续会话响应中（`stream=True`），一次请求完成订阅+提交 |
| **核心资源** | Agent、Environment、Session/Event、Dynamic Workflow、File/Memory Store、Skill/Vault/Credential、Deployment/Webhook/Usage | Agent、Session、Environment、Vault |
| **环境类型** | `config.type=cloud`（托管沙箱） | `type: "none"`（无沙箱）或托管环境配置 |
| **多轮会话** | 同一 Session 发送多个 Event，上下文自动保留 | `sessions.stream(session_id, input=...)` 继续对话，需确认 Session 处于 `idle` |
| **分页机制** | `limit`（默认 20，最大 100）+ `page` 游标；Session 列表例外（默认 100，最大 1000） | 遵循 OpenAI 标准分页约定 |
| **错误结构** | 响应头 `x-request-id` 用于排查 | 统一 `error` JSON 结构（含 `type`/`code`/`message`/`param`），附 `x-request-id` |
| **幂等性** | 文档未显式说明 | 写请求遇 `409` 时使用相同幂等键重试 |
| **SSE 断线恢复** | 文档未显式说明 | 不支持断线重放历史事件，需重新获取 Session/Turns/Items |
| **计费方式** | 按工作空间用量统计（Usage 资源可查询） | 按模型调用量计费，与百炼平台统一账单 |

---

## 端到端流程对比

### Managed Agents API 流程

```
创建 Agent → 创建 Environment → 创建 Session
    → 建立 SSE 连接（GET /sessions/{id}/events/stream）
    → 确认连接就绪
    → 发送 Event（POST /sessions/{id}/events）
    → 通过 SSE 接收异步执行结果
```

**特点**：步骤解耦，SSE 订阅与任务提交分离，适合需要精细控制执行时序的场景。HTTP 200 仅表示输入入队，不代表执行完成。

### OpenAI Compatible Agents API 流程

```
创建 Agent → 创建 Session（stream=True，首轮输入一并提交）
    → 直接从响应流中读取事件
    → 等待 agent.session.idle 判断本轮结束
    → sessions.stream() 继续后续轮次
```

**特点**：步骤精简，创建即执行，SDK 内部自动处理"先订阅再提交"的时序问题，降低漏事件风险。

---

## 功能覆盖深度对比

| 能力 | Managed Agents API | OpenAI Compatible Agents API |
|------|:-:|:-:|
| 基础对话 & 多轮会话 | ✅ | ✅ |
| 托管沙箱执行（Shell / 文件） | ✅ | ✅ |
| MCP 工具集成 | ✅（会话级 `mcp_configs`） | ✅（Environment 配置） |
| 动态工作流编排 | ✅（Dynamic Workflow） | ❌ |
| 文件 & 记忆存储 | ✅（File / Memory Store） | ❌ |
| 技能管理 | ✅（Skill） | ❌ |
| 密钥库 & 凭据管理 | ✅（Vault / Credential） | ✅（Vault） |
| 部署 & Webhook 回调 | ✅（Deployment / Webhook） | ❌ |
| 用量统计接口 | ✅（Usage） | ❌（通过控制台查看） |
| 会话级配置覆盖（patch） | ✅（SDK ≥v1.27.7） | ❌ |

---

## 适用场景建议

### 选择 Managed Agents API 的场景

| 场景 | 理由 |
|------|------|
| **复杂 Agent 应用**：需要动态工作流、文件存储、记忆持久化 | 资源模型完整，覆盖 Agent 全生命周期 |
| **企业级部署**：需要 Webhook 回调、用量监控、部署管理 | 提供 Deployment / Webhook / Usage 等运维资源 |
| **Java 技术栈**：团队以 Java 为主 | 官方提供 Java SDK，类型安全、IDE 友好 |
| **精细执行控制**：需要在提交任务前确认通道就绪、自定义事件消费逻辑 | SSE 订阅与任务提交解耦，时序可控 |
| **会话级动态配置**：运行时覆盖模型参数或注入 MCP 请求头 | 支持 `agent` patch 和 `mcp_configs` |

### 选择 OpenAI Compatible Agents API 的场景

| 场景 | 理由 |
|------|------|
| **快速原型验证**：希望最少代码跑通 Agent 对话 | 3 行代码创建 Agent + Session，无需手动管理 SSE 连接 |
| **已有 OpenAI 生态**：项目已使用 OpenAI SDK 或 LangChain 等框架 | 切换 `base_url` 即可迁移，学习成本极低 |
| **轻量对话场景**：不需要工作流、文件存储等高级能力 | 资源模型精简，认知负担小 |
| **跨平台兼容需求**：未来可能切换到其他 OpenAI 兼容服务 | 接口协议标准化，供应商锁定风险低 |
| **Python 快速迭代**：纯 Python 团队追求开发效率 | 标准 `openai` 包，社区资源丰富 |

---

## 技术选型决策树

```
你的需求是什么？
│
├─ 需要动态工作流 / 文件存储 / Webhook / 部署管理？
│   └─ ✅ → Managed Agents API
│
├─ 团队主力语言是 Java？
│   └─ ✅ → Managed Agents API（官方 Java SDK）
│
├─ 已有 OpenAI SDK 集成，希望最小改动接入？
│   └─ ✅ → OpenAI Compatible Agents API
│
├─ 只需基础多轮对话 + 工具调用，追求最快上手？
│   └─ ✅ → OpenAI Compatible Agents API
│
└─ 需要会话级配置覆盖或精细 SSE 时序控制？
    └─ ✅ → Managed Agents API
```

---

## 迁移与共存注意事项

1. **两套 API 共享同一工作空间和 API Key**，可在同一项目中并行使用，不存在互斥关系。
2. **Agent / Session 资源不互通**：通过 Managed API 创建的 Agent 无法在 OpenAI Compatible API 中引用，反之亦然。迁移时需重新创建资源。
3. **模型名称一致**：两套接口均使用百炼平台模型 ID（如 `qwen-plus`、`qwen3.8-max`），模型能力无差异。
4. **地域限制相同**：当前均仅支持 `cn-beijing`，Endpoint 中的 `workspace_id` 格式一致。
5. **渐进式迁移建议**：先用 OpenAI Compatible API 快速验证业务逻辑，待需求明确后再按需切换到 Managed API 获取高级能力。

---

## 总结

| | Managed Agents API | OpenAI Compatible Agents API |
|--|--|--|
| **一句话定位** | 功能完整的原生托管运行时，面向生产级复杂 Agent 应用 | 标准化兼容层，面向快速集成与生态复用 |
| **核心优势** | 资源模型丰富、执行控制精细、Java 支持 | 上手极快、OpenAI 生态兼容、代码量少 |
| **核心代价** | 接入步骤多、SDK 版本要求高、学习曲线陡 | 高级功能缺失、无 Java SDK、无运维接口 |

两套接口并非替代关系，而是面向不同阶段和不同复杂度需求的互补方案。建议开发者根据当前业务阶段选择起点，并预留向另一套接口演进的空间。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


