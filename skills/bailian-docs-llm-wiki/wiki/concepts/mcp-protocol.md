# MCP（模型上下文协议）

MCP（Model Context Protocol，模型上下文协议）是连接大模型与外部工具、数据源的标准化协议，把各类服务能力统一封装为可被模型发现和调用的「工具」。在百炼平台上，MCP 既是 Agent Store 中的一类可复用能力，也是智能体、工作流、Managed Agents、Connector 对外暴露工具的统一通道。

## 核心模型

| 概念 | 说明 |
| --- | --- |
| MCP 服务（Server） | 一个可接入的服务实例，由 `mcpCode` 唯一标识，下挂若干工具 |
| 工具（Tool） | 服务暴露的能力单元，含 `name`、`description`、`inputSchema` |
| 归属类型 `type` | `OFFICIAL`（官方/广场 MCP）与 `CUSTOMER`（自定义 MCP，仅当前账号可见） |
| 服务类型 `server_type` / `mcp_type` | 自定义 MCP 的四种接入方式：STDIO、HTTP、SSE、OPENAPI |
| 服务状态 `server_status` | `INACTIVE`、`ACTIVATING`、`ACTIVATED`、`ACTIVATE_FAILED`、`DELETED`（仅自定义） |

### 四种自定义接入方式

| 类型 | 说明 | 关键配置 |
| --- | --- | --- |
| STDIO | 通过 npx/uvx 启动，部署到函数计算 FC | `command`、`args`、`env`、`fc_deploy_region`；需先授权 FC |
| HTTP | 远程 Streamable HTTP 服务 | `url`（公网地址）、`headers`；无路径时默认 `/mcp` |
| SSE | 远程 SSE 服务 | `url`、`headers`；无路径时默认 `/sse` |
| OPENAPI | 将已有 HTTP API 转为 MCP | `api_host`、`headers`、`api_list`（`path`、`method`、`input_params`） |

> **注意**：传输协议已从旧版 SSE 升级为 Streamable HTTP，两者均受支持，新接入优先选 Streamable HTTP。控制台自定义部署中的 `http` 安装方式是纯注册现成端点，不产生部署费用；`npx`/`uvx` 会真正部署到 FC 并计费。

## 在百炼各场景中的使用

### Agent Store：发现与开通

- **广场 MCP**：平台上架的公开服务。标记为 **One Key MCP** 的无需手动开通，用 `DASHSCOPE_API_KEY` 直接调用、按量后付费；其余需在控制台开通，部分要填第三方 API Key（敏感信息经 KMS 加密）。One Key MCP 不支持关闭接口。
- **自定义 MCP**：脚本部署（npx/uvx/http）、从 AI 网关导入 RESTful API、从阿里云 OpenAPI 导入云产品接口。

### LLM Application（Flow Agent）

- **智能体应用**：在应用配置中添加 MCP 服务，模型自主判断是否调用。Agent 2.0 将知识库与 MCP 统一为工具，自主规划调用顺序；单个智能体最多同时添加 **5 个** MCP 服务。
- **工作流应用**：拖入 **MCP 节点**并选择具体工具，每个节点只能绑定一个工具，需手动指定输入输出参数；通常前置一个大模型节点，把自然语言解析为工具所需的结构化参数。

### Managed Agents

在 Agent 定义的 `mcp_servers` 中挂载，分市场（`type: official`）与自定义（`type: customer`，支持插件、脚本部署、AI 网关、阿里云 OpenAPI 四种接入）。挂载后服务下工具**默认全部启用**，可逐个关闭。工具及 MCP 调用费独立于会话运行时费计算。

### Agent Context（Connector）

Connector 完成一次授权后，外部系统能力自动封装为标准工具并通过 MCP 协议暴露。**一个业务空间级地址即可访问该空间下全部已连接工具**，新增或删除连接器无需改客户端配置，刷新即可看到最新工具列表。钉钉系列 App 则反向使用 MCP——粘贴钉钉签发的完整 MCP 接入地址（含 `?key=`）完成连接。

### CLI 与外部客户端

```bash
bl mcp list                              # 查看已激活服务
bl mcp call --target <服务名>.<工具名>    # 直接调用工具
```

- 控制台支持一键安装到 Qoder、Codex、Claude Code、Grok Build；Cherry Studio、Cline 等需手动填 MCP 地址并配置 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- SDK 集成：MCP SDK + OpenAI SDK 连接服务端点，拉取工具列表后转为 function calling 格式做多轮调用。示例端点 `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`。
- `--model auto` 的 AIGC 调用通过 MCP 自动路由模型，但只接受 MCP 支持的参数，传入 `--seed`、`--watermark`、`--async` 等会直接报用法错误，不回退 REST。

## 关键参数与配置

### 管理 API Endpoint 与鉴权

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。主账号可调用全部接口，RAM 子账号需对应授权；认证失败或缺工作空间信息返回 `403 AccessDenied`。

Connector 的 MCP 接入地址是另一条路径，注意版本号为 `v2`：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

### 接口清单

| 分类 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询列表 | GET `/list` | 分页，支持 `type`、`keywords`、`classification` 筛选 |
| 创建自定义 | POST `/` | 创建即部署，返回 `201` 与 `Location` 头 |
| 查询详情 | GET `/{mcpCode}` | 返回完整 `DetailResponse` |
| 更新 / 删除 | POST / DELETE `/{mcpCode}` | 仅自定义 MCP，删除不可恢复 |
| 开通 / 关闭 | POST `/{mcpCode}/activate`、`/deactivate` | 官方 MCP（One Key MCP 不支持 deactivate） |
| 停用 / 启用 | POST `/{mcpCode}/disable`、`/enable` | 自定义 MCP，停用保留配置，启用按已存配置重新部署 |
| 工具列表 | GET `/{mcpCode}/tools` | 返回 `name`、`description`、`inputSchema` |
| 调用工具 | POST `/{mcpCode}/tools/call` | 传 `tool_name`、`tool_params` |
| 推荐工具 | GET `/tools/recommend` | 自然语言 `query` + `topN` |

### 命名与取值约定

- 分页用 `pageNo`、`pageSize`，推荐条数用 `topN`，路径参数用 `mcpCode`；请求体与响应字段为 snake_case。
- 例外：工具 schema 沿用 MCP 协议原字段 `inputSchema`、`additionalProperties`，调用结果用 `isError`。
- `pageSize` 取值 1–100（默认 20），且 `pageNo × pageSize ≤ 10000`。
- 创建请求体 `server_name`、`description`、`mcp_type`、`mcp_config` 均必填，`mcp_config` 结构随 `mcp_type` 变化。

> **安全提示**：API Key 具备工作空间级权限，不要写入代码仓库或公开渠道。查询详情接口会按保存值原样返回 `mcp_config.headers`，其中可能包含下游服务的 API Key，请妥善保护响应内容。

## 计费概要

| 类别 | 规则 |
| --- | --- |
| One Key MCP | 按量后付费，部分有免费额度（如联网搜索免费 2000 次，超出 29 元/千次） |
| 自定义部署 · 基础模式 | 调用 0.000156 元/秒，无调用不计费，有冷启动延迟 |
| 自定义部署 · 极速模式 | 部署 0.000036 元/秒 + 调用 0.000156 元/秒，持续在线 |
| 自定义 http 注册 | 仅注册现成端点，不产生部署费用 |

Flow Agent 编排本身不收费，MCP 调用费按实际执行路径计入；Managed Agents 的工具及 MCP 调用费与会话运行时费分项计算。

## 限制与注意事项

- **本地资源不可达**：云端托管的 MCP 无法访问用户本地文件、硬件或本地数据库，此类需求应在本地部署。
- **无固定出口 IP**：自定义 MCP 托管在 FC，访问远程数据库需配置 IP 白名单或打通 V

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [agent context overview](../guides/agent-context-overview.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [llm application](../guides/llm-application.md)
- [cli capabilities](../guides/cli-capabilities.md)
- [agent billing](../guides/agent-billing.md)


