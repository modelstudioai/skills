# 模型上下文协议

模型上下文协议（Model Context Protocol，简称 MCP）是百炼平台定义的标准化工具接入与调用规范，用于将外部服务（如天气、地图、数据库、搜索等）以统一语义接口的形式注入大模型推理流程，使模型能按需发现、理解并安全调用真实世界能力。MCP 不是模型自身能力，而是运行时上下文扩展机制，屏蔽底层通信协议差异，实现“模型懂工具、工具可编排”。

## 在百炼平台的不同场景中，这个概念如何使用

- **智能体（Agent）中自动调用**：当用户提问涉及外部信息或操作（如“查北京今天天气”），启用 MCP 的智能体会自动识别意图、匹配已挂载的 MCP 工具（如 `maps_weather`）、填充参数并执行调用，结果直接融入模型响应生成过程，无需开发者编写提示词或调度逻辑。

- **工作流（Workflow）中显式编排**：在可视化工作流节点中，MCP 作为独立“工具节点”被拖入画布；开发者手动配置输入参数（如从上游节点提取的城市名传给 `weather` 工具），实现确定性、可调试的能力串联。

- **外部系统集成（CLI/SDK/API）**：通过 `bl mcp call` CLI 命令、MCP SDK 或直接 HTTP 调用（如 `POST /api/v1/mcp/servers/{mcpCode}/tools/call`），开发者可在自有应用中复用百炼托管的 MCP 服务，享受统一鉴权、限流、日志和错误处理。

- **自定义能力封装**：开发者可将任意 HTTP API、OpenAPI 3.0 接口、本地进程（npx/uvx 启动）或 SSE 流服务，按 MCP 协议要求描述其工具列表（schema）与调用方式，一键注册为工作空间内可用的 MCP 服务，供所有智能体共享。

- **插件生态互通**：自定义插件发布时可选择“发布为 MCP 服务”，即自动转换为标准 MCP 格式，从而同时支持插件式调用与 MCP 原生调用，实现能力一次开发、多处复用。

## 关键参数和配置

- **服务类型（`server_type`）**：决定 MCP 底层通信方式，取值为 `STDIO`（本地进程）、`HTTP`（同步 REST）、`SSE`（服务端事件流）、`OPENAPI`（OpenAPI 3.0 封装）。不同类型的配置字段不同：
  - `STDIO`：`command`（启动命令）、`args`（参数数组）、`env`（环境变量映射）；
  - `HTTP`/`SSE`：`url`（公网地址）、`headers`（请求头，可含密钥，需加密存储）；
  - `OPENAPI`：`api_host`（基础域名）、`api_list`（工具数组，每项含 `name`、`path`、`method`、`input_params` 等完整 OpenAPI 描述）。

- **唯一标识（`mcpCode`）**：MCP 服务的全局唯一编码（区分大小写），用于 API 路径（如 `/servers/{mcpCode}`）和工具调用（如 `{mcpCode}.{toolName}`），创建后不可修改。

- **工具 Schema 字段**：每个 MCP 工具必须提供结构化描述，核心字段包括：
  - `name`：工具名称（小写字母+下划线，如 `get_weather_by_city`）；
  - `description`：自然语言描述（影响模型调用准确性，需包含用途、输入示例、限制）；
  - `input_schema`：JSON Schema 格式，明确定义参数名、类型、是否必填、默认值；
  - `output_schema`（可选）：预期返回结构，便于模型解析关键字段。

- **部署模式参数**（仅自定义 MCP）：
  - `deployment_mode`：`basic`（基础模式，按调用时长计费，有冷启延迟）或 `pro`（极速模式，按部署+调用双重计费，常驻实例，低延迟）。

- **认证参数**：统一使用 `DASHSCOPE_API_KEY` 鉴权；One Key MCP 无需额外密钥；需第三方密钥的 MCP（如高德地图）应在 `mcp_config.headers` 或 `mcp_config.env` 中安全配置（推荐 KMS 加密）。

## 面向开发者，简洁实用

- ✅ **快速上手**：用 `bl mcp list` 查看可用服务，`bl mcp call --target weather.get --city 北京` 直接测试调用。
- ✅ **零侵入集成**：在智能体配置页勾选 MCP 服务即可启用，模型自动规划，无需改提示词。
- ✅ **安全第一**：敏感配置（如 `headers.Authorization`）默认 KMS 加密；禁止硬编码 API Key，务必通过环境变量或密钥管理服务注入。
- ✅ **调试友好**：所有 MCP API 响应带 `x-request-id`；工具调用成功但业务失败时，检查响应体 `data.isError === true` 及 `data.error_msg`。
- ⚠️ **注意限制**：  
  - MCP 服务不能访问本地资源（文件、硬件、`localhost`）；  
  - 自定义 MCP 修改配置前必须先 `disable`，否则返回 `400 OperationNotSupported`；  
  - One Key MCP（如联网搜索）不支持关闭，且共享主账号 QPS 配额（默认 15 QPS）。

## 关联主题页

- [overview](../api/overview.md)
- [overview 1e06e5e20b81f10d](../api/overview-1e06e5e20b81f10d.md)
- [agent store](../guides/agent-store.md)
- [agent context](../guides/agent-context.md)
- [plug in](../guides/plug-in.md)


