# 托管智能体 API 与 OpenAI 兼容接口对比

## 背景与目的

阿里云百炼平台提供了两种主要的智能体（Agent）开发接口：**Managed Agents API**（原生托管接口）和 **OpenAI Compatible Agents API**（兼容接口）。两者均支持创建具备自主执行能力的智能体，但在设计理念、接入方式、资源模型及适用场景上存在显著差异。

本文旨在帮助开发者理解这两种接口的核心区别，以便根据项目需求（如是否依赖现有 OpenAI SDK 生态、对沙箱环境的复杂程度要求、会话状态管理策略等）进行合理的技术选型。

---

## 关键维度对比

| 对比维度 | Managed Agents API (原生) | OpenAI Compatible Agents API (兼容) |
| :--- | :--- | :--- |
| **设计哲学** | **全托管运行时**：平台深度介入会话状态、沙箱生命周期及工具执行细节，强调企业级隔离与控制。 | **标准兼容优先**：遵循 OpenAI Agents SDK 规范，旨在降低迁移成本，简化从模型调用到任务编排的开发流程。 |
| **API 端点格式** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio`<br>*(注：Region 当前仅支持 cn-beijing)* | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **SDK 支持** | **专用 SDK**：<br>- Python SDK ≥ v1.26.2<br>- Java SDK ≥ v2.22.24<br>*(高级功能需更高版本)* | **通用 SDK**：<br>- 官方 `openai` Python 库 (v3.x+)<br>- 其他兼容 OpenAI 协议的客户端 |
| **核心资源模型** | **Agent, Environment, Session, Event**<br>Environment 为独立资源，需显式创建并等待预热（Ready）后方可绑定 Session。 | **Agents, Sessions, Environments, Vaults**<br>Environment 通常在创建 Session 时内联配置或引用；引入 Vault 概念用于敏感信息管理。 |
| **输入/输出格式** | **RESTful JSON + SSE**<br>通过 POST `/sessions/{id}/events` 提交消息，通过 GET `/sessions/{id}/events/stream` 接收 SSE 流。 | **OpenAI Schema + SSE**<br>使用 `client.beta.agents.sessions.create(..., stream=True)`，事件类型遵循 OpenAI Beta 规范（如 `agent.session.turn.output_text.delta`）。 |
| **会话状态管理** | **显式状态机**：<br>Session 有明确状态 (`idle`, `terminated`)。<br>`idle` 状态下上下文保留，不自动删除。<br>需监听 `session_status` 事件判断轮次结束。 | **隐式/事件驱动**：<br>以 `agent.session.idle` 事件作为本轮结束标志。<br>HTTP 201 仅代表受理，需持续读取流直至空闲。 |
| **环境预热机制** | **强制预热**：<br>若 Environment 配置了预装包 (apt/pip/npm)，必须轮询状态直至 `ready`，否则创建 Session 报错 `invalid_parameter`。 | **按需/透明化**：<br>通常由底层自动处理环境初始化，开发者无需显式轮询 Environment 状态即可发起对话。 |
| **认证方式** | Bearer Token (`Authorization: Bearer <key>`) | Bearer Token (`Authorization: Bearer $DASHSCOPE_API_KEY`) |
| **典型错误码结构** | 业务错误码位于 `error.code` (如 `AGENT_001`)，网关错误返回扁平结构。 | 遵循 OpenAI 标准错误结构 (`type`, `code`, `message`)，如 `invalid_request_error`, `authentication_error`。 |
| **分页参数差异** | 列表端点默认 `limit=20`，最大 100。<br>**例外**：会话列表 `limit` 范围 1~1000，默认 100。 | 遵循 OpenAI 标准分页约定，通常基于 `after` / `before` 游标或标准 limit/offset。 |

---

## 技术选型建议

### 1. 选择 Managed Agents API (原生) 的场景

*   **需要精细化的沙箱控制**：如果你的应用依赖于特定的预装软件包（Python 库、系统工具等），且需要严格控制环境的启动时间和状态（例如在创建 Session 前确保环境已完全就绪），原生 API 提供的显式 `Environment` 生命周期管理更为可靠。
*   **Java 后端集成**：虽然两者都支持 REST，但原生 API 提供了成熟的 Java SDK，且其资源模型更贴近传统微服务架构中的“资源-实例”关系，便于 Java 开发者理解和维护。
*   **复杂的工具审批流程**：原生 API 明确区分了 `requires_action` 状态，适合构建需要人工介入或复杂权限校验的工具调用工作流。
*   **非 OpenAI 生态依赖**：如果你不使用 OpenAI SDK，或者希望避免受限于 OpenAI 的特定 Schema 变更，原生 API 提供了更稳定的私有协议扩展能力。

### 2. 选择 OpenAI Compatible Agents API (兼容) 的场景

*   **快速原型开发与迁移**：如果你已有基于 OpenAI SDK 的代码库，或团队熟悉 OpenAI 的 Agent 模式，使用兼容接口可以最小化代码改动，直接复用现有的客户端初始化和请求逻辑。
*   **多语言前端/轻量级后端**：由于兼容标准的 `openai` 库，Node.js、Go、Rust 等语言的开发者可以使用社区广泛支持的 OpenAI 客户端库，无需寻找阿里云专用的 SDK。
*   **简化环境管理**：对于大多数不需要自定义重型沙箱镜像的场景，兼容接口隐藏了环境预热的复杂性，允许开发者专注于 Prompt 工程和任务编排，实现“开箱即用”。
*   **统一的多模型网关**：如果项目中同时调用了 OpenAI 官方 API 和百炼的其他模型，使用兼容接口可以保持代码风格的一致性，便于统一管理日志、重试策略和监控指标。

---

## 开发者注意事项

1.  **SSE 连接时序**：
    *   **Managed API**：务必在建立 SSE 连接**之后**再发送用户消息。因为 SSE 不回放历史事件，先发消息可能导致丢失初始响应。
    *   **Compatible API**：同样建议先建立流式连接或在创建 Session 时开启 `stream=True`，并确保正确处理 `agent.session.idle` 事件以终止循环。

2.  **幂等性与重试**：
    *   在 **Compatible API** 中，对于写操作（如创建 Agent），遇到网络超时或 5xx 错误时，强烈建议使用相同的幂等键（Idempotency Key）进行重试，以防止重复创建资源。
    *   **Managed API** 的错误处理更侧重于业务状态码（如 409 Conflict），需根据具体状态调整重试逻辑。

3.  **SDK 版本兼容性**：
    *   使用 **Managed API** 时，请严格检查 SDK 版本。基础功能与高级功能（如 MCP 请求头、会话级配置覆盖）对 SDK 版本有不同要求，旧版 SDK 调用新功能会静默失败或报错。
    *   使用 **Compatible API** 时，确保 `openai` 库版本支持 `beta.agents` 命名空间。

4.  **地域限制**：
    *   目前两种 API 均主要支持 `cn-beijing` 地域。在多地域部署规划时，需注意 Endpoint 的动态拼装规则差异（Managed 包含 `{region}` 变量，Compatible 固定域名结构）。

通过上述对比，开发者可根据项目的技术栈偏好、对基础设施控制的粒度需求以及迁移成本，灵活选择最适合的智能体接入方案。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


