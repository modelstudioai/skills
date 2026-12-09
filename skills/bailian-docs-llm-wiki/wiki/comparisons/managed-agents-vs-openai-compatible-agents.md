# Managed Agents API 与 OpenAI 兼容 Agents API 对比

百炼平台同时提供两套智能体托管接口：**Managed Agents API**（DashScope 原生风格）和 **OpenAI 兼容 Agents API**（OpenAI SDK 兼容风格）。两者底层共享相同的 Agent / Session / Environment 资源模型，均支持多轮会话、沙箱执行与 SSE 流式输出，但在接入方式、SDK 生态、字段命名和事件协议上存在显著差异。本文从开发者技术选型角度，对两套 API 的关键维度进行逐项对比，帮助团队根据现有技术栈和业务需求做出合理选择。

---

## 关键维度对比

| 维度 | Managed Agents API | OpenAI 兼容 Agents API |
|------|-------------------|----------------------|
| **API 风格** | DashScope 原生 REST 风格 | OpenAI Beta Agents 兼容风格 |
| **Base URL** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **认证方式** | `Authorization: Bearer <api-key>` | `Authorization: Bearer <api-key>`（可选 `OpenAI-Beta: agents=v1`） |
| **官方 SDK** | DashScope Python SDK（≥ 1.26.2）、Java SDK（≥ 2.22.24） | OpenAI Python SDK（Python ≥ 3.9） |
| **安装方式** | `pip install dashscope` / Maven `com.alibaba:dashscope-sdk-java` | `pip install openai requests` |
| **系统提示词字段** | REST: `system`；Python: `system_prompt`；Java: `systemPrompt` | `instructions` |
| **示例模型** | `qwen-plus` | `qwen3.8-max` |
| **创建 Session 流程** | 分步：先 POST `/sessions` 创建，再 GET SSE 订阅，最后 POST `/events` 提交输入 | 一步：`sessions.create(stream=True)` 同时创建 Session 并返回首轮 SSE 流 |
| **SSE 事件格式** | `session_status` 事件，通过 `content[].data.session_status` + `stop_reason` 判断终态 | `agent.session.idle` / `agent.session.turn.output_text.delta` 等类型化事件 |
| **本轮结束判断** | `idle` + `end_turn` = 正常完成；需区分 `requires_action`、`retries_exhausted` 等停止原因 | `agent.session.idle` 事件即为本轮结束信号 |
| **Environment 配置** | 必须显式创建 Environment 资源（`config.type=cloud`），支持 `apt`/`pip`/`npm` 预装 | 可传 `{"type": "none"}` 跳过沙箱；需要 Shell/文件能力时创建托管环境 |
| **资源模块丰富度** | Agent、Environment、Session/Event、Dynamic Workflow、File、Memory Store、Skill、Vault/Credential、Deployment、Webhook、Usage | Agents、Sessions、Environments、Vaults |
| **分页机制** | `limit`（默认 20，最大 100）+ `page`（游标式 `next_page`）；Session 列表例外（默认 100，最大 1000） | `limit` + `order` 参数，Turn/Items 独立分页 |
| **错误响应结构** | `{"type":"error","error":{"code":"AGENT_001","message":"..."},"request_id":"..."}` | `{"error":{"type":"invalid_request_error","code":"...","message":"...","param":"..."}}` |
| **请求追踪** | 响应头 `x-request-id` + 响应体 `request_id` | 标准 HTTP 状态码 + `error.param` 定位 |
| **地域支持** | 当前仅 `cn-beijing` | 当前仅 `cn-beijing` |
| **多语言支持** | Python + Java 双 SDK | 仅 Python（OpenAI SDK） |
| **计费方式** | 按工作空间用量计费，可通过 Usage 模块查询 | 按工作空间用量计费（与 Managed 共享底层计量） |

---

## 调用流程差异详解

### Managed Agents API：三步分离式

```text
POST /agents          → agent_xxx
POST /environments    → env_xxx
POST /sessions        → sesn_xxx（绑定 agent + environment）
GET  /sessions/{id}/events/stream   → 建立 SSE 长连接
POST /sessions/{id}/events          → 提交用户输入（HTTP 200 仅表示入队）
                                      ↓
                              SSE 异步推送执行结果
```

开发者需自行管理 SSE 连接生命周期，确保先订阅再提交，并根据 `session_status` + `stop_reason` 组合判断任务终态。这种设计给予开发者更细粒度的控制权，但接入复杂度较高。

### OpenAI 兼容 Agents API：一步合并式

```python
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="你好",
    stream=True,
)
for event in stream:
    # 直接消费首轮结果
```

创建 Session 时即可携带首轮输入并开启流式返回，SDK 内部自动处理订阅时序。后续轮次通过 `sessions.stream()` 方法继续，代码量显著减少。

---

## 适用场景建议

### 选择 Managed Agents API 的场景

| 场景 | 理由 |
|------|------|
| **已有 DashScope / Java 技术栈** | 原生 Java SDK 支持，无需引入额外依赖 |
| **需要动态工作流编排** | 提供 Dynamic Workflow 模块，支持复杂多步骤任务 |
| **需要文件管理 / 记忆存储 / 技能管理** | File、Memory Store、Skill 等高级资源模块仅此 API 提供 |
| **需要 Webhook 回调与部署管理** | Deployment / Webhook 模块支持生产级集成 |
| **需要精细控制沙箱环境** | Environment 支持 `apt`/`pip`/`npm` 预装包声明 |
| **需要会话级 Agent 配置覆盖** | 支持 `agent` patch 与 `mcp_configs` 会话级覆盖（SDK ≥ 1.27.7） |
| **需要详细的停止原因诊断** | `stop_reason` 区分 `end_turn` / `requires_action` / `retries_exhausted`，便于构建健壮的异常处理逻辑 |

### 选择 OpenAI 兼容 Agents API 的场景

| 场景 | 理由 |
|------|------|
| **已有 OpenAI SDK 代码基础** | 仅需修改 `base_url` 和 `api_key`，迁移成本极低 |
| **快速原型验证** | 一步创建 Session + 流式输出，最少代码即可跑通 |
| **轻量对话场景（无沙箱需求）** | `environment={"type":"none"}` 即可跳过环境创建 |
| **团队熟悉 OpenAI 事件协议** | 事件类型命名直观（`output_text.delta`、`session.idle`），学习曲线平缓 |
| **纯 Python 项目** | 无需 Java 环境，`pip install openai` 即可开始 |
| **未来可能切换至 OpenAI 原生服务** | 接口兼容设计降低供应商锁定风险 |

---

## 技术选型决策参考

```text
是否需要 Java SDK？
  ├─ 是 → Managed Agents API
  └─ 否 → 是否需要 Dynamic Workflow / Memory Store / Skill / Webhook？
              ├─ 是 → Managed Agents API
              └─ 否 → 团队是否已有 OpenAI SDK 经验？
                        ├─ 是 → OpenAI 兼容 Agents API
                        └─ 否 → 是否需要精细的沙箱预装与停止原因诊断？
                                  ├─ 是 → Managed Agents API
                                  └─ 否 → OpenAI 兼容 Agents API（上手更快）
```

### 混合使用建议

两套 API 共享同一工作空间下的底层资源，但 **Agent ID 和 Session ID 不互通**——通过 Managed API 创建的 Agent 不能直接在 OpenAI 兼容 API 中引用，反之亦然。如果业务中同时使用两套接口，需在应用层维护独立的资源映射。

### 迁移注意事项

| 迁移方向 | 关键改动点 |
|----------|-----------|
| OpenAI 兼容 → Managed | 系统指令字段从 `instructions` 改为 `system`；SSE 事件解析逻辑重写；需显式创建 Environment；分页逻辑适配 `next_page` 游标 |
| Managed → OpenAI 兼容 | 系统指令字段改为 `instructions`；合并 Session 创建与输入提交为一步；事件判断简化为 `agent.session.idle`；放弃 Dynamic Workflow 等高级模块 |

---

## 总结

- **Managed Agents API** 功能更全面、控制粒度更细，适合需要深度定制和生产级运维的企业级场景，尤其是 Java 技术栈团队。
- **OpenAI 兼容 Agents API** 接入门槛更低、代码更简洁，适合快速迭代、原型验证以及已有 OpenAI 生态经验的团队。

两者并非互斥关系，开发者可根据项目阶段灵活选择：原型期用 OpenAI 兼容 API 快速验证，生产期按需切换至 Managed API 获取完整能力。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


