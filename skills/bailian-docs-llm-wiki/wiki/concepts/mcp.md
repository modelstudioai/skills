# 模型上下文协议（MCP）

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台定义的标准化工具接入协议，用于将外部能力（如搜索、地图、数据库、API 服务等）安全、可扩展地注入大模型推理上下文，使模型能在生成过程中动态调用真实世界能力。MCP 不是模型自身能力，而是平台级的**工具通信契约**——它规定了工具如何被发现、声明、调用与响应，确保模型、智能体运行时与外部服务之间语义一致、传输可靠、权限可控。

## 在百炼平台的不同场景中，这个概念如何使用

MCP 是百炼 Agent 能力体系的核心基础设施，其使用严格绑定于具体运行载体，**不可独立调用或直连模型 API**：

- **在智能体（Agent）中**：  
  - Managed Agent 和 Flow Agent 均支持在配置界面添加 MCP 服务（最多 5 个）；添加后，模型在推理中自动识别任务意图，按需触发对应 MCP 工具，无需修改提示词或编写调用逻辑。  
  - Sandbox 模式下，开发者可通过 `bailian.tool_call(tool_name, parameters)` 显式发起 MCP 调用，参数自动序列化并路由至已注册的 MCP 服务端点。

- **在工作流（Flow Agent）中**：  
  - 使用「MCP 节点」作为流程图中的独立执行单元，需手动指定一个已注册的 MCP 工具（如 `amap_weather`），并绑定输入参数（支持 JSON Schema 校验）。该节点不依赖模型决策，适用于确定性工具链编排。

- **在外部客户端集成中**：  
  - 支持通过官方 MCP SDK（Python/CLI）或兼容 Streamable HTTP/SSE 协议的任意 HTTP 客户端调用，例如集成到 Qoder、Cursor 等 IDE 插件。调用时需配置 `MCP Server URL` 并携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 请求头。

> ⚠️ 注意：MCP 服务**不能**在调用千问原生 API（如 `/v1/services/aigc/text-generation`）时直接接入；也**不能**脱离智能体或工作流作为独立 API 被业务系统直调——所有 MCP 调用必须经由百炼 Agent 运行时调度或 MCP SDK 代理。

## 关键参数和配置

| 参数 | 类型 | 说明 | 必填性 |
|------|------|------|--------|
| `DASHSCOPE_API_KEY` | string | 统一鉴权凭证，用于所有 One Key MCP 及自定义 MCP 的云端调用（含广场服务与自建服务） | 是（所有场景） |
| `MCP Server URL` | string | MCP 服务端点地址，格式为：<br>• Streamable HTTP：`https://dashscope.aliyuncs.com/api/v1/mcps/{service-name}/mcp`<br>• SSE：`https://dashscope.aliyuncs.com/api/v1/mcps/{service-name}/sse` | 是（SDK/CLI/外部集成必需） |
| `type`（部署配置） | enum | 协议类型，必须与 URL 路径严格匹配：<br>• `streamableHttp` → `/mcp`<br>• `sse` → `/sse`<br>• `stdio`（仅本地调试） | 是（自定义 MCP 部署时必填） |
| `install_method` | enum | 自定义 MCP 启动方式：<br>• `npx`（Node.js）、`uvx`（Python）、`http`（远程托管） | 是（自定义 MCP） |
| `deploy_mode` | enum | 函数计算部署模式：<br>• `basic`（按调用计费，有冷启动）<br>• `ultra`（常驻内存，按部署+调用双重计费） | 否（默认 `basic`） |

> ✅ 提示：One Key MCP（如联网搜索）无需手动配置 URL，平台自动注入；自定义 MCP 必须在 [MCP 管理](https://bailian.console.aliyun.com/?tab=app#/mcp-manage) 页面完成注册、测试与启用后，才可在智能体/工作流中可见并使用。

## 面向开发者，简洁实用

- **快速上手**：优先选用 One Key MCP（如 `search_web`），零配置即可在智能体中启用联网搜索，适合验证场景。  
- **自建服务**：推荐使用 `uvx` 方式部署 Python 工具（基于 `mcp-server` CLI），5 分钟内可完成从本地脚本到云端 MCP 服务的发布。  
- **调试技巧**：在控制台「MCP 管理」页面点击「测试」，输入 JSON 参数实时查看响应结构与耗时；失败时重点检查 `type` 与 URL 路径是否匹配，避免 `11200058` 或 `11200059` 错误。  
- **安全红线**：敏感凭据（如第三方 API Key）必须通过 KMS 加密注入环境变量，禁止硬编码或明文写入配置文件。  
- **性能优化**：高频调用场景务必切换至 `ultra` 部署模式，规避冷启动延迟；同时注意 `tool_whitelist` 配置（见 [agent governance](../guides/agent-governance.md)），缩小治理范围以提升调度效率。  
- **版本管理**：自定义 MCP 更新后需**手动重新部署**，旧版本不会自动替换——建议在服务名中加入版本号（如 `weather-v2`）便于灰度切换。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [agent development](../guides/agent-development.md)
- [agent governance](../guides/agent-governance.md)
- [application support](../guides/application-support.md)
- [agent legacy](../guides/agent-legacy.md)


