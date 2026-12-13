# 函数调用与工具调用

函数调用（Function Calling）指模型不直接返回自然语言答案，而是输出结构化的调用意图——工具名与符合 JSON Schema 的参数，由调用方执行后把结果回传模型继续推理；工具调用（Tool Calling）是其上位概念，除自定义函数外还涵盖平台内置工具（联网搜索、代码解释器、文件读写等）与 MCP 服务。在百炼平台，它是把模型接入私有数据、实时信息与外部系统的统一机制。

## 两种执行模式

| 模式 | 谁执行工具 | 典型入口 | 特点 |
| --- | --- | --- | --- |
| 客户端执行 | 开发者代码 | Chat Completions / DashScope 的 `tools`（`type: function`） | 模型只产出调用意图，需自行执行并回传结果，多轮往返 |
| 服务端托管 | 百炼平台 | Responses 内置工具、Agents API + Session、Managed Agents、智能体应用 | 平台负责调度与执行，开发者只消费事件流与最终产物 |

选型经验：需要严格控制执行环境、审计与副作用的写操作，用客户端执行；需要多步自主规划、代码执行、文件处理的长任务，用托管模式。

## 各场景中的用法

### 文本生成 API

四套接口（OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages、DashScope）均支持工具调用，但参数口径不同：

- **自定义函数**：通过 `tools` 声明函数名、描述与参数 Schema，模型返回调用意图后由业务代码执行。
- **内置工具与 MCP**：`tools` 在 Responses / Anthropic 协议下承载内置工具与 MCP；Chat Completions / DashScope 侧则用 `enable_search` + `search_options`（策略 `turbo` / `max` / `agent` / `agent_max`）开启联网搜索，用 `enable_code_interpreter` 开启代码解释器（需思考模式 + 流式输出）。
- **用量核对**：`include_tool_usage` 可返回工具用量明细（如 PDF 解析页数 `x_tools.pdf_page_parser.count`），便于成本归因。
- 部分第三方模型的联网搜索仅通过 Responses / Anthropic 协议提供（如 `glm-5.3`），迁移时不要假设各协议能力等价。

### 视觉理解与 GUI 模型

工具调用能力在视觉模型上高度受限，选型时必须先查能力表：

- `qwen3-vl-plus`：支持 Function Calling，但**仅华北2（北京）可用**，新加坡 / 法兰克福 / 弗吉尼亚 / 中国香港均不支持。
- `qwen-vl-ocr`、`qwen3.5-ocr`、`gui-plus` 稳定版：不支持 Function Calling。
- `gui-plus-2026-02-26` 快照版：支持 Function Calling，是 GUI Agent 需要工具调用时的唯一选择。

### OpenAI 兼容 Agents API

Agent 资源保存工具配置，Session 负责执行。`tools` 数组每项必须带 `type`，当前支持 `function`、`mcp`、`web_search`、`automations`：

- `function`：`name`（同一 Agent 内唯一）、`description`（必填，可为 `null`）、`parameters`（必填，JSON Schema 且必须声明 `type: object`）。
- `mcp`：`server_label`（同一 Agent 内唯一）、`transport`；`transport.type=http` 时 `server_url` 条件必填，`headers` 可选且不要放密钥；`stdio` 走命令行配置。
- `text.format.type=json_schema` 约束最终输出，不影响 Function 调用。

### Managed Agents

工具在会话绑定的 Environment 沙箱中执行，内置工具包 `builtin_toolkit` 提供 `bash`、`write` / `read` / `edit`、`glob` / `grep`、`web_search` / `web_fetch`、`todo_write`、`mark_artifacts`；`search_knowledgebases` 走平台知识检索，通过「知识库-检索策略」配置而非工具列表。MCP 分市场托管（`type: official`，如 `bailian_web_search`）与自定义（`type: customer`），密钥通过 Vault / Credential 在运行时引用。会话以 SSE 事件流暴露每轮工具调用，支持中断与人工审批。

### 智能体应用与工作流（Flow Agent）

- **Agent 2.0**：知识库与 MCP 统一抽象为工具，由模型自主规划调用顺序，并完整展示「规划-执行-反思」链路；多步规划建议选具备强工具调用能力的模型（千问-Max 系列或智能模式「性能」档）。
- **工作流应用**：API、MCP、插件、数据连接器、应用组件等节点是**确定性**工具调用，由画布连线而非模型决定执行时机，适合流程已知、要求可复现的场景。

### MCP API：直接调用工具

不经模型也能直接执行 MCP 工具，适合把工具能力嵌入既有业务代码：

1. `GET /{mcpCode}/tools` 获取 `name` / `description` / `inputSchema`；
2. `POST /{mcpCode}/tools/call`，传 `tool_name` + `tool_params`；
3. `GET /tools/recommend?query=...&topN=...` 按自然语言推荐工具。

官方 MCP 需先 `activate` 开通；判断结果要区分传输层 `success` 与工具执行结果 `data.isError`。

### 开发框架

LangChain / LangChain4j 等框架只需替换 `api_key`、`base_url`、`model` 即可迁移，工具绑定与 Agent 编排沿用框架自身写法；需要服务端内置工具与上下文托管时改用 Responses + Conversations 组合。

## 关键参数速查

| 参数 / 字段 | 所在位置 | 说明 |
| --- | --- | --- |
| `tools` | 各文本生成接口、Agent | 声明函数、内置工具或 MCP |
| `name` / `description` / `parameters` | function 工具项 | 三者均必填；`parameters` 须为 `type: object` 的 JSON Schema |
| `server_label` / `transport` | mcp 工具项 | 标签唯一；`http` 需 `server_url`，`stdio` 需命令配置 |
| `enable_search` / `search_options` | Chat Completions / DashScope | 联网搜索及策略（turbo / max / agent / agent_max） |
| `enable_code_interpreter` | Chat Completions / DashScope | 代码解释器，需思考模式 + 流式 |
| `include_tool_usage` | 文本生成接口 | 返回工具用量明细 |
| `default_config.enabled` / `configs[].enabled` | Managed Agents 工具包 | 建议 `default_config.enabled: false` + 逐工具显式开启 |
| `tool_name` / `tool_params` | MCP 工具调用接口 | 参数需匹配 `inputSchema` |

## 注意事项

- **地域是第一道门槛**：视觉模型的 Function Calling 仅北京可用；跨地域部署前重新评估工具链路，不要假设能力随模型名平移。
- **保存成功 ≠ 可执行**：Agents API 的 Agent 只保存配置，工具能否真正执行取决于 Session 侧与模型能力；结构化输出、`verbosity` 等字段也存在「可保存但执行侧不生效」的情况。
- **`default_config.enabled` 语义在文档中不一致**：一处称设为 `true` 会启用全部内置工具，另一处称不会下发给模型。保守做法是关闭默认、在 `configs[]` 中逐个显式 `enabled: true`。
- **成本与下线项**：Managed Agents 的 `web_search` 按次计费（0.03 元/次），`web_fetch` 限时免费；`download_file` 已下线，取产物走 Files API。
- **Schema 质量决定调用成功率**：函数名与描述应写清用途与边界，参数用 JSON Schema 明确类型与必填项；工具数量过多时优先按场景裁剪，或改用工作流的确定性编排。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [model experience text generation model](../guides/model-experience-text-generation-model.md)
- [get started with models model list visual understanding](../guides/get-started-with-models-model-list-visual-understanding.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [agent development llm application](../guides/agent-development-llm-application.md)


