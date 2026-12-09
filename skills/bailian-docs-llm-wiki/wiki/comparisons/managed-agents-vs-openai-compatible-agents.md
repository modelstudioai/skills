# 托管智能体 API 与 OpenAI 兼容智能体 API 对比

百炼平台同时提供两套智能体运行时接口：**Managed Agents API**（原生托管智能体 API）和 **OpenAI Compatible Agents API**（OpenAI 兼容智能体 API）。两者底层共享同一套 Agent / Session / Environment 资源模型，但在协议风格、SDK 生态、功能覆盖和集成方式上存在显著差异。本文从开发者技术选型的角度，对两套 API 进行系统对比，帮助团队根据项目需求选择最合适的接入路径。

---

## 核心维度对比

| 维度 | Managed Agents API | OpenAI Compatible Agents API |
|------|-------------------|------------------------------|
| **API 端点** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **服务地域** | `cn-beijing` | `cn-beijing` |
| **认证方式** | `Authorization: Bearer <API Key>` | `Authorization: Bearer <API Key>`；可选 `OpenAI-Beta: agents=v1` |
| **SDK 支持** | DashScope SDK（Python ≥ 1.27.7 / Java ≥ 2.23.2）；REST 直调无版本限制 | OpenAI Python SDK（≥ 3.9）；标准 REST 调用 |
| **请求格式** | JSON（File 上传为 `multipart/form-data`） | JSON，遵循 OpenAI SDK 约定 |
| **流式输出** | SSE：先建立 `GET /sessions/{id}/events/stream` 连接，再 `POST` Event 提交输入 | SSE：`stream=True` 在创建 Session 时直接返回首轮事件流；续轮使用 `sessions.stream()` |
| **会话状态判断** | `session_status` + `stop_reason` 组合（`running`/`idle`/`terminated` × `end_turn`/`requires_action`/`retries_exhausted`） | 事件类型驱动：`agent.session.idle` 表示本轮结束；Turn 终态判断 |
| **错误响应结构** | 业务错误嵌套 `{"type":"error","error":{...}}`；网关错误扁平 `{"code":"...","message":"..."}` | 统一 OpenAI 风格 `{"error":{"type":"...","code":"...","message":"...","param":"..."}}` |
| **分页机制** | `limit`（默认 20，1–100）+ `page` 令牌；Session 列表特殊（默认 100，1–1000） | 遵循 OpenAI SDK 分页约定 |

---

## 功能覆盖对比

| 功能模块 | Managed Agents API | OpenAI Compatible Agents API |
|----------|:------------------:|:----------------------------:|
| Agent 生命周期（创建/版本/归档） | ✅ | ✅ |
| Session 多轮会话 | ✅ | ✅ |
| Environment 云端沙箱 | ✅（`config.type=cloud`，支持 apt/pip/npm 预装） | ✅（`type=none` 或托管环境） |
| Dynamic Workflow（动态工作流） | ✅ | ❌ |
| File 文件上传与挂载 | ✅（`multipart/form-data`） | 通过 Environment API 管理 |
| Memory Store（持久化记忆） | ✅（版本历史与正文擦除） | ❌ |
| Skill（可复用技能包） | ✅（多版本上传/下载） | ❌ |
| Vault & Credential（密钥管理） | ✅ | ✅（Vault） |
| Webhook（事件回调） | ✅（启用/禁用、签名重置、测试） | ❌ |
| Usage（用量查询） | ✅（工作空间/Agent/Session 维度） | ❌ |
| Automation（自动化任务） | ❌ | ✅（定时/触发式） |
| History（Turn/Item/子 Agent 历史） | 通过 Event 回溯 | ✅（专用 `/turns` 端点） |
| Artifact（会话产物下载） | ❌ | ✅ |
| 会话级配置覆盖（`agent` patch） | ✅（SDK ≥ 1.27.7） | — |
| 会话级 MCP 请求头（`mcp_configs`） | ✅（SDK ≥ 1.27.7） | — |

> **说明**：✅ 表示该 API 文档中明确列出的能力；❌ 表示当前文档未涉及，不代表平台底层不支持，可能后续迭代补齐。

---

## 开发体验对比

### 上手流程

**Managed Agents API** 采用显式的分步编排：

```text
创建 Agent → 创建 Environment → 创建 Session → 建立 SSE 连接 → 发送 Event
```

每一步都是独立的 REST 调用，开发者对执行时序有完全控制权。需要注意 **SSE 连接必须在提交输入之前就绪**，否则可能丢失早期事件。

**OpenAI Compatible Agents API** 将创建与首轮交互合并：

```python
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="你好",
    stream=True,
)
```

一次调用即完成 Session 创建 + 输入提交 + 流式订阅，减少了网络往返和时序管理的复杂度。续轮使用 `sessions.stream()` 上下文管理器，自动处理"先订阅再提交"的竞态问题。

### SDK 生态适配

| 场景 | 推荐 API |
|------|----------|
| 已有 OpenAI SDK 代码库，希望最小改动迁移 | OpenAI Compatible |
| 需要 Java SDK 原生支持 | Managed Agents（DashScope Java SDK） |
| 纯 REST / curl 调试 | 两者均可，Managed Agents 端点语义更显式 |
| 需要与 LangChain / LlamaIndex 等框架集成 | OpenAI Compatible（社区适配器更成熟） |

---

## 适用场景建议

### 选择 Managed Agents API 的场景

1. **复杂智能体编排**：需要 Dynamic Workflow、Skill 技能包、Memory Store 等高级资源，构建多步骤、有状态的智能体应用。
2. **企业级运维需求**：需要 Webhook 事件回调对接内部系统、Usage 用量审计、Vault 凭据集中管理。
3. **Java 技术栈**：团队以 Java 为主，DashScope Java SDK 提供原生类型安全和异步支持。
4. **精细控制执行时序**：需要对 SSE 连接建立、Event 投递、工具审批（`requires_action`）等环节做细粒度管控。
5. **会话级动态配置**：需要在运行时通过 `agent` patch 覆盖模型/提示词，或通过 `mcp_configs` 注入会话级 MCP 请求头。

### 选择 OpenAI Compatible Agents API 的场景

1. **快速原型验证**：利用 OpenAI SDK 的简洁 API，几行代码即可跑通 Agent 创建 → 对话 → 流式输出的完整链路。
2. **存量系统迁移**：已有基于 OpenAI Assistants / Agents API 的应用，切换 `base_url` 和 `api_key` 即可接入百炼模型。
3. **自动化任务驱动**：需要 Automation 资源实现定时触发、事件驱动的无人值守智能体任务。
4. **产物管理需求**：需要 Artifact 端点查询和下载会话生成的文件产物。
5. **社区生态集成**：依赖 OpenAI 兼容协议的第三方工具链（如评测框架、监控面板、UI 组件）。

---

## 技术选型决策参考

```text
是否需要 Dynamic Workflow / Skill / Memory Store / Webhook？
├── 是 → Managed Agents API
└── 否 → 团队是否已使用 OpenAI SDK 或需要 Automation / Artifact？
    ├── 是 → OpenAI Compatible Agents API
    └── 否 → 主要开发语言？
        ├── Java → Managed Agents API
        └── Python / 其他 → 两者均可，按团队偏好选择
```

### 混合使用策略

两套 API 共享同一工作空间下的 Agent 和 Session 资源。在实际项目中可以混合使用：

- 用 **Managed Agents API** 完成 Agent 定义、Environment 配置、Skill 上传等管理面操作；
- 用 **OpenAI Compatible Agents API** 处理面向终端用户的会话交互，享受更简洁的流式 API。

> **注意**：混合使用时需确认同一资源在两套 API 中的 ID 互通性，建议以实际接口返回为准。

---

## 共同约束与注意事项

| 事项 | 说明 |
|------|------|
| API Key 安全 | 两套 API 均使用账号级 API Key，务必通过环境变量注入，禁止硬编码或提交到代码仓库 |
| RAM 授权 | 子账号需获得工作空间相应权限后方可调用 |
| 地域限制 | 当前均仅支持 `cn-beijing` |
| 沙箱预热 | 配置了预装包的 Environment 需等待预热完成后再创建 Session |
| 流式不回放 | SSE 均为实时推送，不回放历史事件；断线重连需自行处理状态恢复 |
| HTTP 200/201 ≠ 执行完成 | 提交输入的 HTTP 成功响应仅表示入队/受理，须以流式终态事件判断执行结果 |

---

## 总结

两套 API 并非替代关系，而是面向不同集成深度和生态偏好的互补方案。**Managed Agents API** 功能覆盖面更广，适合需要深度定制和企业级治理的场景；**OpenAI Compatible Agents API** 以协议兼容性和开发简洁性见长，适合快速接入和生态复用。建议团队在选型时优先评估功能刚需（Workflow / Skill / Automation 等），再结合技术栈和迁移成本做出决策。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


