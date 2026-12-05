# 函数调用与工具使用

函数调用（Function Calling）是让大模型在生成过程中输出结构化的调用请求、由外部程序执行并把结果回传给模型的机制；工具使用（Tool Use）是它在百炼平台上的产品化形态，把自定义函数、内置工具、MCP 服务和 Skill 统一抽象为模型可自主规划调用的"工具"。二者的核心区别在于：函数调用只负责"决定调什么、传什么参数"，真正的执行与结果回填始终由调用方或平台运行时完成。

## 基本调用回路

无论使用哪种协议，一次完整的工具调用都遵循同一循环：

1. 请求中声明可用工具（名称、描述、JSON Schema 入参）。
2. 模型判断需要调用工具，返回工具名与结构化参数，而非最终答案。
3. 调用方执行工具（本地函数 / HTTP 接口 / 沙箱命令 / MCP 服务）。
4. 将执行结果作为新消息追加到上下文，再次请求模型。
5. 模型基于结果继续推理，可能发起下一轮调用，直到产出最终回复。

在裸 API 场景下第 3–4 步需要开发者自己实现；在 Managed Agents、Flow Agent 等托管场景中，平台代为执行并维护多轮循环，开发者只需处理审批事件和读取产物。

## 各场景中的使用方式

### 模型 API：Chat Completions / Responses / Messages

- **OpenAI 兼容 Chat**（`/compatible-mode/v1/chat/completions`）：标准 Function Calling 路径，适合迁移已有 OpenAI 应用或接入第三方工具生态，迁移成本最低。工具执行完全由客户端负责。
- **OpenAI 兼容 Responses**（`/compatible-mode/v1/responses`）：面向 Agent 的原生接口，除自定义函数外可直接启用平台内置工具（联网搜索、代码解释器、网页抽取等），并支持 `previous_response_id` 续接对话，减少手工拼接上下文的工作量。
- **Anthropic 兼容 Messages**（`/apps/anthropic/v1/messages`）：支持思考模式与工具调用，便于迁移 Anthropic SDK 应用。
- **DashScope 原生协议**：参数集最完整，适合需要精细控制的场景。

选型建议：只做自定义函数调用选 Chat；希望"开箱即用"的托管工具选 Responses。注意非阿里云直供的第三方模型通常只有基础兼容能力，内置工具等 Agent 能力受限，且三方直供模型仅在华北2（北京）可用并需先在控制台开通。

### OpenAI 兼容 Agents API

Agent 配置中的 `tools` 数组每项必须带 `type`，支持三类：

| type | 用途 | 关键字段 |
|---|---|---|
| `function` | 自定义函数，由客户端执行 | `name`、`description`、`parameters` |
| `mcp` | 挂载 MCP Server，由服务端连接 | `server_label`、`transport`、`allowed_tools` |
| `web_search` | 平台内置联网搜索 | 仅需 `{"type": "web_search"}` |

Agent 接口只管理配置，不会启动 Session、模型或 MCP 服务；实际的工具执行发生在会话运行阶段。

### Managed Agents

服务端托管会话状态、沙箱与工具执行，适合多步工具调用、代码执行、文件处理等长时任务。工具来源分三层：

- **builtin_toolkit**：`bash`、`write` / `read` / `edit`、`glob` / `grep`、`web_search` / `web_fetch`、`todo_write`、`search_knowledgebases`；`mark_artifacts` 由平台自动注入，无需声明。
- **mcp_toolkit**：引用已注册的 MCP Server，可配置多项。
- **Skill**：ZIP 技能包，挂载时必须锁定版本号。

需要 bash / 文件读写的 Agent 必须绑定 Environment（沙箱）；纯分类型、无工具调用的 Agent 可以不挂沙箱。工具审批（人工确认）仅支持主智能体，子智能体不支持。

### Flow Agent（智能体应用与工作流应用）

- **Agent 2.0**：知识库、MCP、插件统一视为工具，由模型自主决定何时、以何顺序调用，并完整展示"规划-执行-反思"链路。多步规划场景推荐工具调用能力强的模型（如千问-Max 系列）。
- **Agent 1.0**：先检索知识库再决策是否调用其他工具，调度自由度较低。
- **工作流应用**：工具调用是显式编排的节点。每个 MCP 节点只能绑定一个工具且需手动指定输入参数，通常需要前置一个大模型节点，把自然语言解析成工具所需的结构化参数——这本质上是"用编排替代模型自主函数调用"。

### Agent Store：MCP 与 Skill

MCP 为大模型与外部工具提供标准化通道，分广场 MCP（含 One Key MCP，用 `DASHSCOPE_API_KEY` 直接调用、首次调用自动生效）与自定义 MCP（脚本部署 / AI 网关导入 / 阿里云 OpenAPI 导入）。Skill 是可添加到智能体的能力包，模型在对话中自动匹配任务并触发，`SKILL.md` 中 `description` 的质量直接影响触发准确率。

单个智能体最多添加 5 个 MCP 服务。

### MCP API：直接调用工具

不经过模型也能调用工具，适合确定性流程与调试：

| 接口 | 方法与路径 |
|---|---|
| 查询工具列表 | GET `/{mcpCode}/tools` |
| 调用工具 | POST `/{mcpCode}/tools/call` |
| 推荐工具 | GET `/tools/recommend` |

工具列表返回名称、描述与 `inputSchema`；调用结果的成功与否看 `data.isError`，而不是外层的 `success`（后者只表示 HTTP 请求成功）。`/tools/recommend` 可按自然语言需求推荐工具，适合工具数量多、需要动态裁剪工具集的场景。

### CLI 与外部客户端

`bl` 的每条命令都是结构化工具调用，可被 Claude Code、Qwen Code、Codex 等 Agent 框架组合成任务流水线。MCP 相关常用命令：

```bash
bl mcp list                              # 查看可用服务
bl mcp call --target <服务名>.<工具名>    # 直接调用某个工具
```

外部客户端接入时复制 MCP 服务地址并配置 `Authorization: Bearer ${DASHSCOPE_API_KEY}`，端点形如 `https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp`。

## 关键参数与配置

### 自定义函数定义

```json
{
  "type": "function",
  "name": "get_weather",
  "description": "查询指定城市的实时天气",
  "parameters": {
    "type": "object",
    "properties": {
      "city": { "type": "string", "description": "城市名称" }
    },
    "required": ["city"]
  }
}
```

约束：`name` 在同一 Agent 内不可重复；`description` 必填（可为 `null`，但强烈建议写清楚）；`parameters` 必须是 JSON Schema 且顶层声明 `type: object`。描述与参数说明是模型选择工具的唯一依据，含糊的描述会显著降低调用准确率。

### Managed Agents 的 tools 结构

| 字段 | 说明 |
|---|---|
| `type` | `builtin_toolkit`（至多一项）或 `mcp_toolkit`（可多项） |
| `default_config` | 默认配置，含 `enabled`、`permission_policy` |
| `configs[]` | 单个工具配置，覆盖默认配置 |
| `configs[].params` | 工具专属参数，与 `name`、`enabled` 同级 |
| `mcp_server_name` | MCP 工具包需指定的 Server 名称 |

权限策略：

| `permission_policy.type` | 行为 |
|---|---|
| `always_allow` | 直接执行 |
| `always_ask` | 每次调用前暂停，等待人工确认 |

知识检索工具需在 `builtin_toolkit.configs[]` 中显式配置：

```json
{
  "name": "search_knowledgebases",
  "enabled": true,
  "params": { "knowledge_application_id": "aid-xxxxxxxx" }
}
```

一个 Agent 最多配置一个知识检索工具。MCP 工具的审批策略写在 `tools[].type=mcp_toolkit` 的 `default_config` 或 `configs` 中，不在 `mcp_servers[]` 里设置。

### MCP 连接配置

```json
{
  "mcpServers": {
    "本地服务": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@your_acc_name/your_pkg_name"],
      "env": { "YOUR_ENV_KEY": "YOUR_ENV_VALUE" }
    },
    "远程服务": {
      "type": "sse/streamableHttp",
      "url": "https://your-mcp-server/sse"
    }
  }

## 关联主题页

- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [agent store](../guides/agent-store.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [agent development tongyi deepsearch](../guides/agent-development-tongyi-deepsearch.md)
- [cli getting started](../guides/cli-getting-started.md)


