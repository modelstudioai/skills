# 函数调用与工具使用

函数调用（Function Calling）是让大模型在生成过程中输出结构化的工具调用请求，由应用侧执行后将结果回传模型继续推理的机制；百炼在此基础上进一步提供内置工具、插件、MCP 服务和托管运行时，使模型能够访问实时信息、执行业务 API 和运行代码。它是构建 Agent 类应用的核心能力，贯穿从底层模型 API 到上层可视化编排的全部层次。

## 基本调用循环

无论使用哪种协议或产品形态，工具调用都遵循同一闭环：

1. 开发者声明可用工具（名称、描述、参数 Schema）。
2. 模型根据用户输入与工具描述判断是否需要调用，输出工具名与入参。
3. 执行方（应用代码 / 平台沙箱 / MCP 服务）执行工具并返回结果。
4. 结果合并进上下文再次输入模型，生成最终回复；必要时重复多轮。

**关键区别在于"谁来执行"**：Chat Completions 中由开发者自行执行；Responses、插件、MCP、Managed Agents 中由平台代为执行。这一差异决定了集成成本与可控性。

## 各场景中的使用方式

### 1. 模型 API 层：自定义 Function Calling

通过 `tools` 参数定义函数，对接业务 API、数据库等。四种协议均支持工具调用：

| 协议 | 端点 | 工具相关特点 |
|------|------|-------------|
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 标准 `tools` + `tool_choice`，需自行执行函数并回填 `role=tool` 消息 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 支持内置工具，平台侧执行；可通过 `previous_response_id` 自动串联多轮 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 支持思考与工具调用，便于从 Anthropic SDK 迁移 |
| DashScope 原生 | `/api/v1/services/aigc/text-generation/generation` | 功能集与参数支持最完整 |

> **注意**：非阿里云直供的第三方模型在 Responses 协议下 Agent 能力（内置工具）受限，仅有基础兼容能力。选型时需确认目标模型是否具备强工具调用能力。

### 2. 模型 API 层：内置工具

无需自建服务端，直接开启即可：

| 工具 | 启用方式 | 说明 |
|------|----------|------|
| 联网搜索 | `enable_search: true` 或 `web_search` 工具 | 获取实时信息 |
| 代码解释器 | `code_interpreter` 工具或 `enable_code_interpreter: true` | 沙箱执行 Python |
| 网页抓取 | `web_extractor` + `web_search` | **必须同时开启联网搜索** |
| 知识检索 | `file_search` | 检索已上传文件 |

### 3. 插件（Plugin）

插件是应用层的工具扩展机制，一个插件可包含多个工具（API），分为官方、第三方、自定义三类。当前支持插件调用的模型为 `qwen-plus` 与 `qwen-max`。

常用官方插件工具 ID：`code_interpreter`、`calculator`、`text_to_image`、`quark_search`、`generate_qrcode`、`github_search`。

三种接入路径：
- **控制台添加至智能体**：单个智能体最多 10 个工具，官方插件只能关联同业务空间的应用。
- **发布为 MCP 服务**：自定义插件可转换为 MCP 后在智能体 MCP 区块引用。
- **Assistant API**：通过 `tools` 传入工具 ID；存在业务透传参数或用户级鉴权时用 `biz_params` 传递。

> **易混淆点**：夸克搜索插件与 `enable_search` 同源但行为不同——插件由模型显式调用并将搜索结果文本用于生成；`enable_search` 是模型利用互联网信息丰富内容，不直接返回搜索结果。

### 4. MCP 服务（Agent Store）

MCP 用于标准化接入外部工具与 API，分广场 MCP（含免开通的 One Key MCP）与自定义 MCP。

- **智能体中**：配置面板添加，最多 5 个 MCP 服务，模型自主判断调用。
- **工作流中**：每个 MCP 节点只能绑定一个工具，需手动指定输入输出，通常前置大模型节点提取参数。
- **外部调用**：通过 MCP SDK 连接 `https://dashscope.aliyuncs.com/api/v1/mcps/{Service}/mcp`，`list_tools()` 后 `call_tool()`。

MCP API 提供程序化管理能力，其中三个接口与工具使用直接相关：

| 接口 | 方法与路径 | 用途 |
|------|-----------|------|
| 查询工具列表 | GET `/{mcpCode}/tools` | 返回工具名称、描述、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传入 `tool_name` 与 `tool_params` |
| 推荐工具 | GET `/tools/recommend` | 按自然语言 `query` 推荐，`topN` 控制条数（默认 10） |

Endpoint：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`。

### 5. 可视化应用编排（LLM Application）

- **智能体应用**：知识库、MCP、插件统一抽象为工具，由模型自主规划调用顺序。Agent 2.0 展示完整"规划-执行-反思"链路，无旧版依赖时优先选用。
- **工作流应用**：工具作为节点按编排顺序执行，**不由模型主动规划**。工具类节点包括 API、MCP、插件、函数计算、AppFlow、应用组件、数据连接器等。

> **注意**：脚本节点在沙箱中执行，无法访问公网或做 DNS 解析。需要外部调用时必须改用 API / MCP / 插件节点。

### 6. Managed Agents（托管运行时）

平台负责会话管理、沙箱环境、工具执行与事件流推送，开发者只需处理事件。工具审批通过 Session 状态识别：

| session_status | stop_reason | 含义 |
|---|---|---|
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断 |
| `idle` | `end_turn` | 本轮正常完成 |
| `running` | `null` | 执行中，继续接收 SSE 事件 |

会话级 MCP 请求头通过 `mcp_configs` 覆盖（Python SDK ≥ v1.27.7 / Java SDK ≥ v2.23.2）。

### 7. 实时语音（Qwen-Audio-Live）

前台语音模型同样支持函数调用：通过 `session.update` 的 `tools` 声明函数，收到 `session.event` 后在客户端执行，再用 `session.item.create` 回传结果。若设置 `delegation.type = responses`，则任务委派给后台模型（如 `qwen4-max`）由服务端执行。

## 关键参数与配置速查

### 工具声明

| 字段 | 说明 |
|------|------|
| `tools` | 工具数组，每项含名称、描述、参数 Schema |
| 工具名称 | 语义化标识，模型据此选择 |
| 工具描述 | 自然语言说明功能与使用场景，**直接影响召回准确率** |
| 参数 Schema | JSON Schema 定义入参；MCP 中对应 `inputSchema` |

### 自定义插件参数

| 层级 | 参数 | 要点 |
|------|------|------|
| 插件 | 名称 / 描述 / URL | URL 为共享域名 |
| 工具 | 工具路径 | 以 `/` 开头，拼接到插件 URL |
| 工具 | 请求方法 | GET / POST |
| 工具 | 提交方式 | `application/json` 或 `application/x-www-form-urlencoded` |
| 工具 | 输入参数传参方式 | **大模型识别**（从用户输入提取）/ **业务透传**（`biz_params`、`user_defined_params` 外部注入） |
| 工具 | 输出参数 | 模型据此筛选重组结果 |
| 工具 | 高级配置 | 提供 Query + 期望入参示例，减少漏召回与误召回 |

鉴权分服务级（固定 Token）与用户级（每用户独立凭据）两种。工具必须**发布后**才能在应用中被调用。

### 影响工具调用的模型参数

| 参数 | 默认值 | 与工具使用的关系 |
|------|--------|-----------------|
| `enable_thinking` | 开启 | 思考模式有助于多步工具规划 |
| `thinking_budget` | 4000 | 思维链最大输出 tokens |
| `temperature` | 0.70 | 过高会增加工具选择的不稳定性 |
| 最长回复长度 | 1024 | 需容纳工具调用结构化输出 |
| `enable_search` | 关闭 | 部分模型不支持 |

### 数量

## 关联主题页

- [model experience text generation model](../guides/model-experience-text-generation-model.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [plug in](../guides/plug-in.md)
- [agent store](../guides/agent-store.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)
- [managed agents api](../api/managed-agents-api.md)
- [llm application](../guides/llm-application.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


