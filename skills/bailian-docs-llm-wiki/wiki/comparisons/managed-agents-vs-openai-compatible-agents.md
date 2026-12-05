# Managed Agents API 与 OpenAI 兼容 Agents API 对比

百炼平台同时提供两套智能体托管接口：**Managed Agents API**（DashScope 原生风格）和 **OpenAI 兼容 Agents API**（OpenAI SDK 兼容风格）。两者底层共享同一套智能体运行时能力——会话管理、沙箱执行、工具调用与 SSE 事件流推送，但在接入方式、资源模型、参数命名和生态兼容性上存在显著差异。本文从开发者技术选型的角度，对两套 API 进行系统对比，帮助团队根据现有技术栈和业务需求做出合理选择。

---

## 核心维度对比

| 对比维度 | Managed Agents API | OpenAI 兼容 Agents API |
|---------|-------------------|----------------------|
| **API 风格** | DashScope 原生 REST + DashScope SDK | OpenAI 兼容 REST + OpenAI SDK |
| **Endpoint 路径** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **支持地域** | 当前仅 `cn-beijing` | 当前仅 `cn-beijing` |
| **认证方式** | `Authorization: Bearer <api-key>` | `Authorization: Bearer <api-key>`，可选 `OpenAI-Beta: agents=v1` |
| **SDK 依赖** | Python `dashscope ≥ 1.26.2`；Java `dashscope-sdk-java ≥ 2.22.24` | Python `openai`（标准 pip 包） |
| **创建 Agent 时 model 字段** | REST：对象 `{"id": "qwen-plus"}`；Python SDK：字符串 `"qwen-plus"` | 字符串，如 `"qwen3.8-max"` |
| **系统提示词字段名** | REST `system` / Python `system_prompt` / Java `systemPrompt` | `instructions` |
| **Session 创建方式** | 独立端点 `POST /sessions`，绑定 `agent` 对象 + `environment_id` | `POST /agents/sessions`，内联 `agent_id` + `environment` 对象 + `input` |
| **首轮输入提交** | Session 创建后单独发送 Event（`POST /sessions/{id}/events`） | 创建 Session 时直接携带 `input`，可同步开启 `stream=True` |
| **SSE 事件流获取** | 独立 GET 端点 `/sessions/{id}/events/stream` | 创建 Session 时 `stream=True` 直接返回流，或后续 `sessions.stream()` |
| **环境配置** | 必须先创建 Environment 资源（`config.type=cloud`），再绑定到 Session | 可内联 `{"type": "none"}` 跳过沙箱，也可引用已创建的托管环境 |
| **Agent 更新机制** | `POST /agents/{id}` 自动生成新版本号，支持版本回溯 | `DELETE` + 重建，无显式版本管理 |
| **Agent 归档** | 支持 `POST /agents/{id}/archive` | 不支持归档，仅支持删除 |
| **Dynamic Workflow** | ✅ 支持，含版本发布与查询 | ❌ 未提供 |
| **Memory Store** | ✅ 记忆存储、记忆文件、历史版本、正文擦除 | ❌ 未提供 |
| **Skill 管理** | ✅ 技能包上传、版本管理与下载 | ❌ 未提供 |
| **Webhook** | ✅ 事件回调订阅、签名密钥、enable/disable/test | ❌ 未提供 |
| **Usage 查询** | ✅ `POST /usage/summary`、`POST /usage/trend` | ❌ 未提供 |
| **History 查询** | 通过 Session Events 获取 | ✅ 专用端点：Turns、Items、SubAgents 分层查询 |
| **Artifact（产物）** | 通过 Session Resources 获取 | ✅ 专用端点：列表查询 + 内容下载 |
| **Vault / Credential** | ✅ 完整 CRUD | ✅ 创建保险库与凭据 |
| **File 管理** | ✅ 独立 File 资源 CRUD | ✅ 上传源文件 + 写入环境 |
| **分页约定** | `limit` 默认 20（最大 100），`page` 游标翻页；Session 列表例外（默认 100，最大 1000） | 遵循 OpenAI 分页惯例 |
| **计费方式** | 按工作空间 / Agent / Session 维度查询用量，具体计费以百炼控制台为准 | 同平台统一计费，具体以百炼控制台为准 |

---

## 调用流程对比

### Managed Agents API（五步链路）

```
创建 Agent → 创建 Environment → 创建 Session（绑定 Agent + Env）
    → 建立 SSE 连接（GET）→ 发送 Event（POST）→ 异步接收结果
```

- Agent 和 Environment 通常**一次创建、长期复用**。
- Session 创建与消息投递是**两个独立请求**，HTTP 200 仅表示入队，执行结果通过 SSE 异步返回。
- 适合需要精细控制生命周期、多轮上下文管理的场景。

### OpenAI 兼容 Agents API（精简链路）

```
创建 Agent → 创建 Session（内联 input + stream=True）→ 直接接收 SSE 流
    → 继续会话（sessions.stream）→ 清理资源
```

- 无需预先创建 Environment（`type=none` 即可启动纯对话）。
- Session 创建与首轮输入**合并为一次请求**，减少网络往返。
- 以 `agent.session.idle` 事件判断本轮结束，语义清晰。
- 适合快速原型验证和已有 OpenAI 代码迁移。

---

## 适用场景建议

### 优先选择 Managed Agents API 的场景

| 场景 | 理由 |
|------|------|
| **复杂工作流编排** | 独有 Dynamic Workflow 资源，支持版本化发布与回滚 |
| **长期记忆与知识管理** | Memory Store 提供记忆文件、版本历史和正文擦除能力 |
| **技能扩展与复用** | Skill 资源支持技能包上传、版本管理，适合构建插件化 Agent |
| **事件驱动架构** | Webhook 支持签名验证、enable/disable/test，适合与外部系统集成 |
| **精细化用量监控** | Usage API 支持按工作空间、Agent、Session 多维度查询趋势 |
| **Java 技术栈** | 提供官方 Java SDK（`dashscope-sdk-java`），OpenAI 兼容侧无 Java SDK |
| **Agent 版本治理** | 更新自动产生新版本号，支持归档而非直接删除，满足审计合规需求 |

### 优先选择 OpenAI 兼容 Agents API 的场景

| 场景 | 理由 |
|------|------|
| **已有 OpenAI 代码迁移** | 直接使用 `openai` Python SDK，仅需替换 `base_url` 和 `api_key` |
| **快速原型 / Demo** | 无需预创建 Environment，`type=none` + 内联 input 一步启动 |
| **轻量对话型 Agent** | 不需要沙箱、工作流、记忆等重型能力时，接口更简洁 |
| **结构化历史查询** | Turns / Items / SubAgents 分层 History 端点，便于构建对话回放 UI |
| **产物下载** | Artifact 专用端点支持列表 + 内容下载，适合代码生成、报告输出等场景 |
| **多语言生态兼容** | 任何支持 OpenAI SDK 的语言（Node.js、Go 等）均可直接接入 |

---

## 技术选型决策参考

```
你的团队是否已有 OpenAI SDK 集成？
├── 是 → 是否需要 Dynamic Workflow / Memory / Skill / Webhook？
│       ├── 是 → Managed Agents API（功能不可替代）
│       └── 否 → OpenAI 兼容 Agents API（迁移成本最低）
└── 否 → 主要开发语言？
        ├── Java → Managed Agents API（唯一官方 Java SDK）
        ├── Python → 是否需要沙箱执行 / 版本治理 / 用量监控？
        │       ├── 是 → Managed Agents API
        │       └── 否 → 两者均可，OpenAI 兼容侧上手更快
        └── 其他语言 → OpenAI 兼容 Agents API（生态覆盖广）
```

### 混合使用策略

两套 API 共享同一工作空间下的底层资源（Agent、Environment、Vault 等），**可以在同一项目中混合调用**。例如：

- 用 Managed Agents API 创建 Agent、配置 Memory Store 和 Webhook；
- 用 OpenAI 兼容 Agents API 在面向用户的前端服务中发起会话和流式交互。

> **注意**：混合使用时需留意参数命名差异（如 `system` vs `instructions`、`model` 对象 vs 字符串），建议在业务层封装统一的适配层，避免字段混淆。

---

## 已知差异与注意事项

1. **SDK 版本锁定**：Managed Agents API 的会话级配置覆盖（`agent` patch、`mcp_configs`）要求 Python ≥ 1.27.7 / Java ≥ 2.23.2，旧版本不可用。OpenAI 兼容侧无此限制，但需关注 `openai` SDK 对 `beta.agents` 命名空间的支持版本。
2. **资源清单不一致**：Managed Agents API 目录页列出了 Deployment 资源，但概览页未包含对应端点；Webhook 更新使用 `PUT` 而非其他资源的 `POST` 风格。接入前请以最新接口文档为准。
3. **环境能力边界**：OpenAI 兼容侧 `environment.type=none` 不提供 Shell、文件读写等内置工具，需要这些能力时必须先通过 Environment API 创建托管环境。
4. **删除语义差异**：Managed Agents API 的 Agent 归档保留历史快照；OpenAI 兼容侧删除 Agent 不影响已有 Session 快照，但删除 Session 会停止执行并清理历史。

---

*本文基于百炼平台当前公开文档整理，接口能力以最新官方文档为准。*

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)


