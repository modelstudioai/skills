# 模型上下文协议（MCP）

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台统一的工具接入标准，用于将外部服务（如搜索、地图、天气、图像生成等）以标准化方式注入大模型的推理上下文。它不修改模型本身，而是通过协议层实现“模型调用工具 → 工具执行 → 结果回填上下文”的闭环，使智能体具备动态扩展能力。

## 在百炼平台的不同场景中，这个概念如何使用

MCP 是百炼 Agent 能力扩展的核心基础设施，**仅在智能体（Agent）和工作流（Flow）应用中生效**，不可直接用于千问 API（`/v1/chat/completions`）调用：

- **智能体中使用**：在智能体配置页的「MCP 服务」区域，最多添加 5 个已开通的 MCP 服务（如 `web_search`、`amap_weather`）。保存后，模型在对话中自动识别意图并调用对应工具，结果直接融入后续推理上下文。
- **工作流中使用**：拖入「MCP 节点」，手动指定目标服务（如 `qwen_image_generate`），并配置输入参数（常由前置大模型节点解析自然语言后结构化输出）。支持多 MCP 节点串联与条件分支。
- **外部项目集成**：通过百炼 MCP SDK（Python/CLI）或标准 HTTP 客户端调用 MCP 服务端点（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`），需使用 `DASHSCOPE_API_KEY` 鉴权；也支持一键安装至 Qoder、Codex、Claude Code 等 IDE 客户端。
- **Token Plan 用户注意**：Harness 权益中的联网搜索增强版、图像生成等工具，本质即 MCP 服务，**必须使用标准 `sk-xxx` Key 调用 `/api/v1/mcps/.../mcp` 接口**，不消耗 Token Plan Credits。

## 关键参数和配置

- **协议版本与端点**：  
  - 当前默认使用 **Streamable HTTP 协议**（端点路径为 `/mcp`），支持流式响应与错误重试；  
  - 旧版 SSE 协议（`/sse`）仅限兼容场景，配置时 `type` 字段必须严格匹配（`"streamableHttp"` 或 `"sse"`）。

- **鉴权方式**：  
  - 统一使用 `DASHSCOPE_API_KEY`（即百炼通用 API Key）；  
  - One Key 服务（如基础联网搜索）无需额外密钥；  
  - 部分第三方广场服务（如高精度 Amap Maps 商业版）需在请求 Header 中补充服务商专属 Key（如 `X-Amap-Key: xxx`）。

- **自定义 MCP 部署参数**（适用于从 AI 网关或 OpenAPI 导入）：  
  - `install_method`: `npx` / `uvx` / `http`；  
  - `deploy_mode`: `basic`（基础模式）或 `express`（极速模式）；  
  - `region`: 部署地域（如 `cn-beijing`）；  
  - `mcpServers`: JSON 数组，定义服务名、URL、认证方式及工具列表（符合 MCP 规范的 `tools` Schema）。

- **调用限制（One Key 类服务）**：  
  - 默认限流：15 QPS（主账号与 RAM 子账号共享）；  
  - 免费额度：2000 次/月，超限后按量计费（如 `web_search` 0.03 元/次）。

## 面向开发者，简洁实用

- ✅ **快速上手**：优先选用广场中带「One Key」标识的 MCP 服务（如 `web_search`），开通即用，无需部署、无需额外密钥。  
- ✅ **调试建议**：在智能体测试中开启「显示工具调用详情」，可实时查看模型生成的工具请求参数与返回结果，快速定位 schema 不匹配或参数缺失问题。  
- ✅ **安全合规**：所有 MCP 调用均经百炼网关鉴权与审计，敏感操作（如云资源管理）需显式授权，符合企业级权限管控要求。  
- ❌ **禁止场景**：勿尝试在 `chat/completions` 请求中通过 `tools` 字段调用 MCP 服务——该字段仅触发模型原生内置能力（如 Token Plan 的 `web_search`），与 MCP 协议无关。  
- 📌 **关键区分**：  
  - `web_search`（模型内置）→ 走 `/v1/chat/completions` → 消耗 Credits；  
  - `EnhancedSearch`（MCP 服务）→ 走 `/api/v1/mcps/.../mcp` → 消耗 Harness 额度或按次计费。  
  二者协议、凭证、计费完全独立，混用将导致 401 或计费异常。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [agent billing](../guides/agent-billing.md)
- [token plan personal](../guides/token-plan-personal.md)
- [capabilities](../guides/capabilities.md)
- [application support](../guides/application-support.md)


