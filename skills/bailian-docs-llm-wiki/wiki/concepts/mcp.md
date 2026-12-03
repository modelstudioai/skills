# 模型上下文协议（MCP）

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台定义的标准化工具接入协议，用于在智能体（Agent）和工作流（Workflow）中**安全、可扩展、上下文感知地调用外部能力**。它通过统一的 HTTP 接口规范与运行时契约，使大模型能在推理过程中动态发现、选择并执行符合语义意图的工具，而无需硬编码集成。

## 在百炼平台的不同场景中，这个概念如何使用

MCP 不是独立服务，而是贯穿于百炼 Agent 架构中的**能力连接层**，其使用严格限定于以下两类运行时环境：

- **智能体（Agent）中**：在 Managed Agent 或 Flow Agent 的「工具配置」区域，可添加最多 5 个已注册的 MCP 服务（如 `web_search`、`maps_weather`）。智能体运行时会基于用户输入与当前上下文，自动匹配并调用对应 MCP 工具；参数由 LLM 输出结构化后，经平台自动映射至 MCP 接口字段。
  
- **工作流（Workflow）中**：在 Flow 编排画布中，通过「MCP 节点」显式调用指定工具。需手动配置输入参数映射（例如将上游 LLM 节点的 `output.city` 字段绑定为 `maps_weather` 工具的 `city` 参数），支持多工具串联与条件分支。

> ⚠️ 重要限制：MCP **不可直接用于调用千问 API（如 `/v1/chat/completions`）**；也不支持在 Harness Agent 的自定义 Python 代码中直接 import 或调用。所有 MCP 调用必须经由百炼 Agent 或 Workflow 引擎统一调度。

此外，MCP 服务分为两类：
- **One Key MCP**：平台预置的开箱即用服务（如联网搜索、天气、图表生成），开通即用，共享主账号 QPS 配额（默认 15 QPS）；
- **自定义 MCP**：开发者通过函数计算（FC）部署符合 MCP 协议的服务，支持 npx/uvx 快速部署或手动 HTTP 实现，需主动注册到 [agent store](../guides/agent-store.md)。

## 关键参数和配置

| 参数 | 说明 | 是否必需 | 备注 |
|------|------|----------|------|
| `DASHSCOPE_API_KEY` | 统一鉴权凭证，用于所有 One Key MCP 及 SDK 调用 | 是 | 所有请求头需携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}`；无需为单个 MCP 服务单独配置密钥 |
| `deploymentMode` | 自定义 MCP 的部署模式 | 否（默认 `basic`） | `basic`：按调用时长计费（0.000156 元/秒）；`express`：额外收取部署时长费用（0.000036 元/秒），冷启动更快 |
| `tool_name` | MCP 工具唯一标识符（格式：`<server>.<tool>`） | 是（调用时） | 如 `onekey.web_search`、`myorg.pdf_analyzer`；在 [agent store](../guides/agent-store.md) 中注册时定义 |
| `input` | 工具调用参数对象（JSON 格式） | 是（调用时） | 必须严格匹配该工具在 MCP 注册时声明的 JSON Schema；不合法参数将导致 `400 Bad Request` |

> ✅ 协议要求：所有 MCP 服务必须实现 `POST /mcp` 端点，支持 Streamable HTTP 协议（SSE 已淘汰）；响应需包含 `tool_use_id`、`content` 和状态字段，确保与百炼引擎兼容。

## 面向开发者，简洁实用

- **快速验证**：使用 CLI 一键调用  
  ```bash
  bl mcp call --target onekey.web_search --input '{"query":"阿里云百炼最新功能"}'
  ```

- **调试技巧**：  
  - 查看调用日志 → 进入「Agent 观测」Trace 页面，筛选 `event: tool_call` 类型节点；  
  - 检查参数映射失败 → 在 Flow Agent 节点配置页点击「测试映射」，传入模拟 LLM 输出 JSON；  
  - 本地开发自定义 MCP → 使用 `mcp.client.streamable_http` SDK 启动 mock 服务，再在控制台注册测试。

- **避坑指南**：  
  - ❌ 不要尝试在 `main.py`（Harness Agent）里 `requests.post()` 直接调用 MCP 地址——这绕过百炼调度，无法记录 Trace、不计入配额、且无上下文注入；  
  - ❌ 不要依赖未审核的第三方 MCP 服务生产上线——服务可能下线或变更接口，务必做降级（如 fallback 到 Skill 或静态提示词）；  
  - ✅ 生产推荐组合：One Key MCP（稳定高频） + 自定义 Skill（文件处理） + RAG（知识增强），分层解耦，便于治理与替换。

- **升级提醒**：旧版 SSE 协议（`GET /sse`）服务已停用，若发现 MCP 调用失败且返回 `405 Method Not Allowed`，请重新开通服务以强制升级至 Streamable HTTP。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [agent development](../guides/agent-development.md)
- [agent governance](../guides/agent-governance.md)
- [agent legacy](../guides/agent-legacy.md)
- [get started with agents](../guides/get-started-with-agents.md)


