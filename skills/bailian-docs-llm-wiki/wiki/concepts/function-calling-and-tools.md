# 函数调用与工具接入

函数调用（Function Calling）是让大模型在对话中输出结构化的调用意图、由应用侧执行并把结果回传给模型的机制；工具接入则是把外部能力（API、数据库、企业系统、沙箱命令等）封装成模型可识别的工具描述并挂载到智能体或请求上。在百炼平台，两者共同构成"模型决策 + 外部执行"的闭环：模型负责判断何时调用哪个工具、传什么参数，平台或你的代码负责真正执行。

## 三种接入层次

百炼提供三条不同抽象层次的接入路径，选型取决于你希望谁承担编排与执行。

| 层次 | 形态 | 谁执行工具 | 典型入口 |
| --- | --- | --- | --- |
| 模型 API 层 | 请求里声明 `tools`，模型返回 tool_calls，你自己执行并回传 | 你的应用 | Chat Completions / Responses / Anthropic Messages / DashScope |
| 内置工具层 | 平台托管的工具（联网搜索、代码解释器等），服务端直接执行 | 百炼 | Responses API、Managed Agents 内置工具包 |
| 应用/Agent 层 | 控制台或 API 配置工具集合，模型自主多轮规划调用 | 百炼运行时（含沙箱） | Agent 2.0、工作流 MCP/API 节点、Managed Agents |

如果你已有自己的业务函数和后端，走模型 API 层最直接；如果只想让模型能上网、跑代码、读写文件，用内置工具层可以省掉全部执行代码；如果需要长时任务、会话续接和多步编排，用 Managed Agents。

## 模型 API 层的函数调用

四种接口协议共享同一套模型与 API Key 体系，但工具能力和参数命名并不等价：

- **OpenAI 兼容 Chat Completions**（`/compatible-mode/v1/chat/completions`）：迁移成本最低，标准 `tools` + `tool_choice` 语义，适合复用 OpenAI SDK 的既有代码。
- **OpenAI 兼容 Responses**（`/compatible-mode/v1/responses`）：面向 Agent 场景，支持内置工具与服务端上下文托管，配合 Conversations 接口可自动注入历史，减少手工拼接 tool 结果消息的工作量。
- **Anthropic 兼容 Messages**（`/apps/anthropic/v1/messages`）：支持思考块回传与工具调用，适合已有 Anthropic 应用迁移。
- **DashScope 原生**：参数集最完整，通过 Python/Java SDK 接入。

> **注意**：Responses 与 Anthropic Messages 文档给出了显式的模型枚举列表，未列出的模型即使能调通也只具备基础兼容能力，Agent/内置工具能力受限。跨接口切换时以目标接口自身的模型列表为准，不要假设三者等价。旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须迁移到 `/compatible-mode/v1/responses`。

多步规划场景应优先选择工具调用能力强的模型档位（如千问 Max 系列）。在工作流的智能模式档位中，只有「性能」档明确标注支持工具调用，AUTO 会在复杂任务或上下文超过 200K token 时路由到该档。

### CLI 快速验证

```bash
bl text chat --message "北京今天天气怎么样" \
  --builtin-tool web_search

bl text chat --message "帮我查订单 A123" \
  --tool ./order_tool.json
```

`--tool` 接受 JSON 字符串或文件路径；`--builtin-tool` 可选 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`。**在 Chat API 下 `--builtin-tool` 仅映射 `web_search` 和 `code_interpreter`**，其余需改用 `--api responses`。另外 `--batch` 不能与 `--api responses`、`--stream`、`--prime` 同用，Prime 模式仅支持 Chat Completions。

## MCP：统一的工具接入协议

MCP（Model Context Protocol）是百炼对外暴露工具的标准协议层。一个业务空间级的 MCP 地址即可访问该空间下全部已连接的工具，无需为每个工具单独写客户端代码。

### 服务来源与开通方式

| 类别 | 开通方式 | 鉴权 |
| --- | --- | --- |
| One Key MCP | 首次调用自动生效，无需预开通 | 直接用 `DASHSCOPE_API_KEY` |
| 广场 MCP | 需在 MCP 广场手动开通，部分需填第三方 API Key | 视服务而定 |
| 自定义 MCP | 脚本部署（npx/uvx）、AI 网关导入、阿里云 OpenAPI 导入 | 自有凭证 |

自定义 MCP 支持四种 `server_type`：`STDIO`（npx/uvx 启动，托管在函数计算 FC）、`HTTP`（远程 Streamable HTTP）、`SSE`、`OPENAPI`（把已有 HTTP API 转成 MCP）。

### 协议与端点必须匹配

百炼 MCP 已从旧版 SSE 升级为 Streamable HTTP。配置中的 `type` 与 URL 路径必须对应：`"sse"` → `/sse`，`"streamableHttp"` → `/mcp`，否则报 405/404。已开通的旧版服务需先取消开通再重新开通完成升级。

```json
{
  "mcpServers": {
    "本地 MCP 服务": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@your_acc_name/your_pkg_name"],
      "env": { "YOUR_ENV_KEY": "YOUR_ENV_VALUE" }
    },
    "远程 MCP 服务": {
      "type": "sse/streamableHttp",
      "url": "https://your-mcp-server/sse"
    }
  }
}
```

> **注意**：自定义 MCP 部署后只能编辑名称和描述。修改部署方式、地域、安装方式或配置代码必须先停止再重新部署；npx/uvx 部署的服务在上游版本更新后不会自动同步。

### MCP 管理 API

Endpoint：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`，`Authorization: Bearer <API_KEY>`。

工具相关三个接口最常用：

| 接口 | 方法 | 路径 |
| --- | --- | --- |
| 查询工具列表（名称、描述、inputSchema） | GET | `/{mcpCode}/tools` |
| 调用工具（`tool_name` + `tool_params`） | POST | `/{mcpCode}/tools/call` |
| 按自然语言推荐工具（`query` + `topN`） | GET | `/tools/recommend` |

> **注意**：工具调用接口返回 `success=true` 只代表请求成功，**不代表工具执行成功**，必须再检查 `data.isError`。这是最容易漏掉的一层错误处理。

服务状态流转为 `INACTIVE → ACTIVATING → ACTIVATED`（失败为 `ACTIVATE_FAILED`）。`dashscope_endpoint` 仅在 `ACTIVATED` 或 `ACTIVATING` 时返回，未开通时拿不到接入地址。官方 MCP 用 `activate`/`deactivate`，自定义 MCP 用 `enable`/`disable`，One Key 不支持关闭。

CLI 侧对应 `bl mcp list`、`bl mcp tools --server <Server Code>`、`bl mcp call --target <Server Code>.<工具>`。

## Connector：把企业系统变成工具

Connector 是更上层的连接抽象：在控制台完成一次授权，外部系统的能力就被自动生成标准工具并通过 MCP 暴露。它不拉取数据、不切片建索引，多数 App 在工具被调用时实时访问原系统（只有文件/表格连接器把数据副本托管在平台）。

层级关系为 **App → 身份验证配置 → 连接器 → 工具 → MCP**。工具按 App 类型自动生成，**不能手动增删**；连接器创建后类型不可更改。

自动生成的工具及其入参示例：

| 工具 | 入参 |
| --- | --- |
| 搜索文件（文件连接器） | `keyWord`（必填）、`maxCount`（默认 5，最大 10） |
| 获取文件（文件连接器） | `fileId`（必填） |
| 获取表结构（表格连接器） | `tableId`、`fuzzyTableName`（均非必填，支持模糊匹配） |

**连接器描述直接影响模型选择工具的准确度**，建议写明数据内容与适用场景，而不是只写一个名字。这与函数调用中 tool description 的作用完全一致——描述质量决定路由质量。

选型上：从大量文档归纳答案用知识库；在业务系统里查一条记录、写一份文档、发一条消息用 Connector。两者可并用。Connector 目前处于 Beta，App 列表以控制台实际显示为准。

## Skill：以技能包形式挂载能力

Skill 是 ZIP 形式的能力包，智能体在对话中自动识别匹配任务并调用。与 MCP 的"远程工具"不同，Skill 更接近"随包携带的执行逻辑与说明"。

关键

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [agent store](../guides/agent-store.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)
- [agent context overview](../guides/agent-context-overview.md)
- [cli capabilities](../guides/cli-capabilities.md)


