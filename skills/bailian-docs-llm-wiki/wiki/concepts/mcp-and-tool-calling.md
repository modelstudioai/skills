# MCP 与工具调用

MCP（Model Context Protocol，模型上下文协议）是百炼平台用于连接大模型与外部工具的标准化通道；工具调用则是通过 MCP 服务暴露的工具接口，让模型或开发者执行具体操作（如联网搜索、数据库查询、文件处理等）的能力。在百炼中，MCP 服务承载工具定义与执行，工具调用是消费这些能力的统一方式。

## 核心概念

### MCP 服务的分类

| 维度 | 类型 | 说明 |
|------|------|------|
| 归属 | `OFFICIAL`（官方 MCP） | 平台预置，部分为 One Key MCP（首次调用自动生效） |
| 归属 | `CUSTOMER`（自定义 MCP） | 用户创建，仅当前账号可见 |
| 协议 | `STDIO` | 通过 npx/uvx 启动进程，底层由函数计算 FC 运行 |
| 协议 | `HTTP` | 远程 Streamable HTTP 服务 |
| 协议 | `SSE` | 远程 Server-Sent Events 服务（旧版，已升级为 Streamable HTTP） |
| 协议 | `OPENAPI` | 将已有 RESTful API / OpenAPI 规范转换为 MCP 工具集 |

### 工具调用的三个核心操作

1. **查询工具列表**：获取某个 MCP 服务提供的所有工具名称、描述和 `inputSchema`。
2. **调用工具**：传入 `tool_name` 和 `tool_params`，执行指定工具并获取结果。
3. **推荐工具**：根据自然语言描述的需求，智能匹配最相关的工具。

## 在不同场景中的使用方式

### 智能体中使用

在 Managed Agent 配置中添加 MCP 服务（最多 5 个），大模型根据对话上下文自动判断是否调用工具、调用哪个工具以及传入什么参数。开发者无需编写调度逻辑，只需关注提示词优化。

### 工作流中使用

每个 MCP 节点绑定一个具体工具，需手动指定输入参数映射。通常需要前置一个大模型节点，将自然语言解析为工具所需的结构化参数后再传入 MCP 节点。

### API 直接调用

通过 MCP API 的 `POST /{mcpCode}/tools/call` 接口，开发者可绕过模型推理，直接以编程方式调用工具。适用于确定性任务流水线或测试验证。

### CLI 调用

```bash
bl mcp list                                # 查看已激活的 MCP 服务
bl mcp tools --server <ServerCode>         # 列出可用工具
bl mcp call --target <ServerCode>.<工具名>  # 直接调用工具
```

### 外部客户端集成

支持将 MCP 服务接入 Qoder、Codex、Claude Code 等第三方客户端。连接时使用 Streamable HTTP 协议，请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

### 意图理解模型的工具选择

`tongyi-intent-detect-v3` 模型可在 System Message 中接收工具列表定义，输出结构化的函数调用指令（含工具名和参数），适合低延迟的工具路由场景。注意其输出格式为自定义标签（`<tool_call>`），不是标准 OpenAI `tool_calls` 字段。

## 关键参数与配置

### API Endpoint

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

认证方式：`Authorization: Bearer <API_KEY>`

### 工具调用请求体

```json
{
  "tool_name": "工具名称",
  "tool_params": { /* 符合 inputSchema 的参数 */ }
}
```

### 响应结构与错误判断

| 字段 | 含义 |
|------|------|
| `success` | API 请求本身是否成功 |
| `data.isError` | 工具实际执行是否出错 |

> **重要**：工具执行失败时可能返回 HTTP 200 + `success=true` + `data.isError=true`。必须同时检查这两个字段才能确认调用结果。

### 自定义 MCP 的关键配置项

| 协议类型 | 必填配置 |
|----------|----------|
| `STDIO` | `command`、`args`、`env`；需授权函数计算 FC |
| `HTTP` | `url`（默认路径 `/mcp`）、`headers` |
| `SSE` | `url`（默认路径 `/sse`）、`headers` |
| `OPENAPI` | `api_host`、`api_list`（含 path / method / input_params） |

### 服务生命周期状态

`INACTIVE` → `ACTIVATING` → `ACTIVATED` / `ACTIVATE_FAILED` → `DELETED`

创建自定义 MCP 即使部署失败也返回 HTTP 201，需检查 `server_status` 和 `activate_fail_reason`。

## 计费要点

- **One Key MCP**：按量后付费，部分有免费额度（如联网搜索免费 2000 次）。
- **自定义部署 — 基础模式**：无部署费，调用按 0.000156 元/秒计费，有冷启动延迟。
- **自定义部署 — 极速模式**：部署费 0.000036 元/秒 + 调用费 0.000156 元/秒，适合高频场景。
- MCP 返回内容作为上下文传入模型，会增加模型的输入/输出 Token 消耗。

## 限制与注意事项

- MCP 不能直接在千问 API 的 Chat Completions 调用中接入，必须通过智能体或工作流应用使用。
- 自定义 MCP 不支持访问用户本地资源（文件、硬件、本地数据库），云端环境无法触达。
- 私有 npm 仓库的 MCP Server 暂不支持部署，需发布到公共仓库或改用 HTTP/SSE 连接。
- npx/uvx 部署的服务不会自动更新版本，上游包更新后需手动重新部署。
- 函数计算 FC 无固定出口公网 IP，访问云数据库等需配置白名单或 VPC 打通。
- 智能体无法正确调用 MCP 时，优先优化提示词明确意图，或更换更强的推理模型。
- 百炼 MCP 已从旧版 SSE 协议升级为 Streamable HTTP，已开通服务需取消再重新开通以完成升级。

## 关联主题页

- [overview 1e06e5e20b81f10d](../api/overview-1e06e5e20b81f10d.md)
- [overview](../api/overview.md)
- [agent store](../guides/agent-store.md)
- [agent development](../guides/agent-development.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [capabilities](../guides/capabilities.md)
- [changelog group](../guides/changelog-group.md)
- [more models](../api/more-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


