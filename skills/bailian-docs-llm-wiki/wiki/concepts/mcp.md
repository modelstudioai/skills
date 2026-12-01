# 模型上下文协议

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台定义的标准化接口规范，用于在大语言模型推理过程中安全、可控地扩展其能力边界——通过结构化方式将外部工具（如搜索、地图、数据库、图表生成等）动态注入模型上下文，使模型能基于实时数据和确定性操作生成更准确、可执行的响应。

## 在百炼平台的不同场景中，这个概念如何使用

MCP 不是独立服务，而是贯穿智能体（Agent）与工作流（Flow）运行时的核心交互机制：

- **智能体中集成**：在创建或编辑智能体时，可在「工具」区域添加最多 5 个 MCP 服务（如“联网搜索”“高德地图”）。模型在生成过程中若需调用工具，会按 MCP 协议输出标准 `tool_call` 请求；平台自动路由、执行并注入结果回上下文，无需修改模型本身。
  
- **工作流中编排**：在 Flow 编辑器中，MCP 节点作为独立计算单元存在。每个节点绑定一个 MCP 工具，并支持参数映射（例如将上游 LLM 节点输出的 `location` 字段，映射为 MCP 节点的 `address` 输入），实现多步协同与状态传递。

- **外部系统接入**：开发者可通过 CLI（`bl mcp call --target xxx`）、SDK（如 `streamablehttp_client`）或直接 HTTP 调用已部署的 MCP 服务端点，将其嵌入自有应用或 IDE 插件（如 Qoder/Cursor），复用百炼统一鉴权与治理能力。

- **不支持的场景**：MCP **不可直接注入千问 API（`/v1/services/aigc/text-generation`）调用链**。它仅在智能体或工作流的完整运行时环境中生效，不能作为普通模型请求的插件式中间件使用。

## 关键参数和配置

| 参数 | 说明 | 注意事项 |
|------|------|----------|
| `type`（服务端声明） | MCP 服务部署类型，决定通信协议与端点路径：<br>• `stdio`：本地进程标准 I/O（调试用）<br>• `sse`：Server-Sent Events，对应 `/sse` 端点<br>• `streamableHttp`：HTTP 流式响应，对应 `/mcp` 端点 | 必须严格匹配端点路径，否则返回错误码 `11200058`；CLI 和平台均据此自动选择客户端协议 |
| `DASHSCOPE_API_KEY` | 统一认证凭证，用于调用所有百炼托管的 MCP 服务（含 One Key MCP 及云产品导入服务） | 第三方 MCP（如 Firecrawl）需额外提供其自身 API Key，通过 `x-api-key` header 或请求体传入 |
| `server` / `tool`（调用侧标识） | 服务唯一标识（如 `web-search`）与工具名（如 `search_web`），构成 `--target server.tool` 的 CLI 调用语法 | 在平台内配置时由服务注册自动解析；自定义 MCP 需在 `mcp-tools.json` 中明确定义 |
| `timeout_ms`（可选） | 单次工具调用超时时间（毫秒），默认 30000（30 秒） | 旧版 Agent 1.0 中硬性限制为 5 秒，新版智能体与工作流支持显式配置 |

> ⚠️ 安全提示：敏感参数（如第三方 API Key、数据库密码）**必须通过 KMS 凭据加密注入**，禁止明文写入配置或环境变量。

## 面向开发者，简洁实用

- ✅ **快速上手**：优先使用 One Key MCP（如 `web-search`），开箱即用，无需部署；查看可用服务：`bl mcp list`  
- ✅ **自定义接入**：推荐 `npx @modelcontextprotocol/server-http` 快速托管开源 MCP 服务；生产环境建议部署至函数计算（FC），自动获得弹性扩缩与可观测性  
- ✅ **调试技巧**：用 `bl mcp tools --server <code>` 查看工具列表及参数 Schema；用 `bl mcp call --target xxx --input '{"query":"杭州天气"}'` 直接测试端到端连通性  
- ❌ **避坑指南**：  
  - 不要尝试在 `qwen-plus` 等纯模型 API 调用中手动拼接 MCP 响应——协议由智能体/工作流运行时自动处理；  
  - 自定义 MCP 更新后需重新部署（`npx` 方式不会热更新）；  
  - 访问 VPC 内资源（如 RDS）时，务必为函数计算配置 VPC 打通或 FC 出口 IP 白名单。  

MCP 的本质是「让模型像人一样，需要时才查资料、调系统、做计算」——你只需关注工具能力定义与业务逻辑编排，协议层、安全层、可观测层均由百炼平台统一承载。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [changelog group](../guides/changelog-group.md)
- [agent governance](../guides/agent-governance.md)
- [agent legacy](../guides/agent-legacy.md)
- [agent development](../guides/agent-development.md)


