# Managed Agents API 与 OpenAI 兼容 API 对比

## 背景与目的

阿里云百炼平台同时提供两套智能体托管运行时接口：**Managed Agents API**（DashScope 原生协议）和 **OpenAI 兼容 Agents API**（兼容 OpenAI Agents SDK 协议）。两者底层共享同一套 Agent、Session、Environment 等核心资源模型，但在接入方式、SDK 生态、端点路径和部分功能覆盖上存在差异。本文从开发者技术选型角度，对两套 API 进行多维度对比，帮助团队根据现有技术栈和业务需求快速做出决策。

---

## 关键维度对比

| 维度 | Managed Agents API | OpenAI 兼容 Agents API |
|------|-------------------|----------------------|
| **API 基地址** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **支持地域** | 当前仅 `cn-beijing` | 当前仅 `cn-beijing` |
| **认证方式** | `Authorization: Bearer <api-key>`（百炼 API Key） | 同左，额外可选 `OpenAI-Beta: agents=v1` Header |
| **官方 SDK** | DashScope Python SDK（≥v1.26.2）、Java SDK（≥v2.22.24） | OpenAI Python SDK（标准 `openai` 包），Python ≥3.9 |
| **REST 直调** | ✅ 支持，无 SDK 版本限制 | ✅ 支持，标准 HTTP + SSE |
| **Agent 创建 — 系统提示词字段** | REST: `system`；Python SDK: `system_prompt`；Java SDK: `systemPrompt` | 统一为 `instructions` |
| **Agent 创建 — 模型字段** | REST: `{"id": "qwen-plus"}`；Python SDK: 字符串 `"qwen-plus"` | 字符串，如 `"qwen3.8-max"` |
| **Session 创建端点** | `POST /sessions` | `POST /agents/sessions` |
| **SSE 事件流端点** | `GET /sessions/{id}/events/stream` | `GET /agents/sessions/{id}/events`；或创建时 `stream=true` 直接返回首轮流 |
| **SSE 事件命名风格** | 通过 `session_status` + `stop_reason` 组合判断状态 | 语义化事件类型：`agent.session.created`、`agent.session.turn.output_text.delta`、`agent.session.idle` |
| **执行完成判断** | `session_status=idle` + `stop_reason=end_turn` | 收到 `agent.session.idle` 事件 |
| **工具审批等待** | `stop_reason=requires_action`，需显式处理 | 文档未单独列出等价状态，需参考完整事件清单 |
| **Dynamic Workflow** | ✅ 支持（`POST /dynamic_workflows`，含版本管理） | ❌ 未在核心资源中列出 |
| **Memory Store** | ✅ 支持（持久化记忆、版本历史、正文擦除） | ❌ 未在核心资源中列出 |
| **Skill（技能包）** | ✅ 支持（`POST /skills`，含版本发布） | ❌ 未在核心资源中列出 |
| **Webhook 回调** | ✅ 支持（注册、启禁用、签名密钥重置） | ❌ 未在核心资源中列出 |
| **Usage 用量查询** | ✅ 支持（`POST /usage/summary`、`POST /usage/trend`） | ❌ 未在核心资源中列出 |
| **Artifact（产物下载）** | 未在核心资源中单独列出 | ✅ 支持（`GET .../artifacts/{id}/content`） |
| **History 查询** | 通过 Session Events 获取 | ✅ 独立端点：Turns、Items、SubAgents 分层查询 |
| **Vault & Credential** | ✅ 支持 | ✅ 支持 |
| **Environment（沙箱）** | ✅ `config.type=cloud` | ✅ 托管环境 + `{"type": "none"}` 无沙箱模式 |
| **File 上传** | `POST /files`（multipart） | `POST /agents/file` + 写入环境端点 |
| **分页机制** | `limit`（默认 20，最大 100）+ `page`（游标式 `next_page`） | 遵循 OpenAI 分页惯例（具体参数以接口文档为准） |
| **计费方式** | 按模型 Token 用量 + 沙箱执行时长计费（通过 Usage API 可查） | 同一计费体系，Token + 沙箱时长 |
| **多语言 SDK 覆盖** | Python + Java | Python（借助 OpenAI 生态可扩展至 Node.js 等社区 SDK） |

---

## 核心差异解读

### 1. 协议与生态归属

- **Managed Agents API** 是百炼平台的原生协议，字段命名、资源路径和事件模型均为平台自定义设计。适合已深度使用 DashScope SDK 的团队，尤其是 Java 后端服务。
- **OpenAI 兼容 API** 遵循 OpenAI Agents SDK 的协议规范，开发者可直接复用 `openai` Python 包及其周边工具链（如 tracing、evals 框架）。对于已有 OpenAI 接入经验或需要多云切换的团队，迁移成本最低。

### 2. 功能完备度

Managed Agents API 在资源覆盖上更为全面，独有 Dynamic Workflow、Memory Store、Skill、Webhook、Usage 五大模块，适合构建复杂的多步骤编排、长期记忆和外部系统集成场景。

OpenAI 兼容 API 则在 History 分层查询（Turn → Item → SubAgent）和 Artifact 产物管理上提供了更细粒度的接口，适合需要审计追溯和文件产物交付的场景。

### 3. 事件流与状态机

两套 API 均采用 SSE 推送执行结果，但状态表达方式不同：

```text
# Managed Agents API — 组合判断
session_status = "idle", stop_reason = "end_turn"  → 本轮完成

# OpenAI 兼容 API — 语义事件
event.type = "agent.session.idle"                  → 本轮完成
```

OpenAI 兼容 API 的事件类型更具自描述性，客户端只需按 `event.type` 分发即可；Managed Agents API 则需要同时检查两个字段，逻辑稍复杂但能表达更多中间状态（如 `requires_action`、`retries_exhausted`）。

### 4. SDK 与语言支持

| 场景 | 推荐方案 |
|------|---------|
| Java 后端微服务 | Managed Agents API（官方 Java SDK） |
| Python 快速原型 / Notebook | 两者均可；OpenAI 兼容 API 上手更快 |
| 已有 OpenAI SDK 代码迁移 | OpenAI 兼容 API（改 `base_url` 即可） |
| Node.js / Go 等非官方 SDK 语言 | OpenAI 兼容 API（社区 SDK 丰富）或两者 REST 直调 |

---

## 适用场景建议

### 选择 Managed Agents API 的场景

1. **复杂工作流编排**：需要 Dynamic Workflow 实现多 Agent 协作、条件分支和版本管理。
2. **长期记忆与知识积累**：利用 Memory Store 为 Agent 提供跨会话持久化记忆。
3. **技能复用与发布**：通过 Skill 模块将通用能力封装为可版本化的技能包。
4. **外部系统联动**：通过 Webhook 将 Agent 执行事件推送到下游业务系统。
5. **精细化用量监控**：通过 Usage API 实现部门级成本分摊和趋势分析。
6. **Java 技术栈**：团队以 Java 为主，需要官方 SDK 的类型安全和长期维护保障。

### 选择 OpenAI 兼容 API 的场景

1. **快速迁移**：已有基于 OpenAI Agents SDK 的应用，希望最小改动切换到百炼平台。
2. **多供应商策略**：需要在 OpenAI 与百炼之间灵活切换，保持代码一致性。
3. **轻量对话 Agent**：不需要工作流、记忆等高级功能，仅需 Agent + Session + 沙箱的基础能力。
4. **产物交付型应用**：Agent 生成文件/代码等产物，需要通过 Artifact API 提供下载。
5. **审计与回溯**：需要 Turn / Item / SubAgent 分层历史查询，满足合规审计要求。
6. **社区生态集成**：依赖 OpenAI 生态中的 tracing、evaluation、guardrails 等第三方工具。

---

## 技术选型决策流程

```text
开始
 │
 ├─ 团队主力语言是 Java？ ──→ Managed Agents API
 │
 ├─ 已有 OpenAI SDK 代码需要迁移？ ──→ OpenAI 兼容 API
 │
 ├─ 需要 Dynamic Workflow / Memory / Skill / Webhook？ ──→ Managed Agents API
 │
 ├─ 需要 Artifact 下载 / 分层 History？ ──→ OpenAI 兼容 API
 │
 ├─ 需要多供应商无缝切换？ ──→ OpenAI 兼容 API
 │
 └─ 以上均不强烈 ──→ 任选其一，优先团队熟悉的 SDK 生态
```

---

## 注意事项

1. **两套 API 不可混用端点**：虽然底层资源共享，但请求路径和字段命名不同，请勿将 Managed Agents 的请求体发送到 compatible-mode 端点，反之亦然。
2. **地域限制**：当前两套 API 均仅部署在 `cn-beijing`，海外访问需考虑网络延迟。
3. **API Key 通用**：同一个百炼 API Key 可同时调用两套 API，无需分别申请。
4. **功能演进**：两套 API 的功能边界可能随版本迭代趋同，建议关注平台更新日志获取最新支持情况。
5. **计费一致**：无论选择哪套 API，底层模型推理和沙箱执行的计费规则相同，不会因协议选择产生额外费用。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


