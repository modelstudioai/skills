# MCP（模型上下文协议）与工具接入

MCP（Model Context Protocol）是百炼平台统一的工具接入协议：平台把官方服务、第三方服务、企业系统与自定义脚本封装为标准 MCP Server，向模型暴露带有 `name`、`description`、`inputSchema` 的工具列表，由模型自主决定何时调用。无论是控制台里的智能体、工作流节点，还是托管 Agent、Connector 与外部客户端，最终都通过同一套 MCP 语义完成「发现工具 → 传参调用 → 拿到结果」。

## 一、服务模型与分类

**归属（`type`）**：`OFFICIAL`（官方/广场服务）与 `CUSTOMER`（自定义，仅当前账号及授权 RAM 用户可见）。在 Managed Agents 与 OpenAI 兼容 API 中对应小写的 `official` / `customer`。

**服务类型（`server_type`）**：

| 值 | 说明 |
| --- | --- |
| STDIO | 通过 `npx` / `uvx` 启动，真实部署到函数计算 FC，需先授权 FC，产生部署费用 |
| HTTP | 远程 Streamable HTTP 服务，未指定路径时默认 `/mcp` |
| SSE | 远程 SSE 服务，未指定路径时默认 `/sse`（旧协议，兼容保留） |
| OPENAPI | 把已有 HTTP API 转换为 MCP 工具 |

**状态（`server_status`）**：`INACTIVE` → `ACTIVATING` → `ACTIVATED`，失败为 `ACTIVATE_FAILED`，自定义服务删除后为 `DELETED`。

**生命周期语义**：官方服务用 `activate` / `deactivate`（One Key 服务不支持 deactivate）；自定义服务用 `disable` / `enable`。`disable` 只关实例、保留配置；`enable` 用已保存配置重新部署，**不接受新配置或环境变量**，改配置必须走更新接口。

## 二、各场景中的使用方式

### Agent Store（能力市场）
广场 MCP 分两类：**One Key Service** 无需开通，用 `DASHSCOPE_API_KEY` 首次调用即自动生效、按量后付费；其余服务需在控制台「立即开通 → 确认开通」，部分需填第三方 API Key（如 Amap Maps 的 `AMAP_MAPS_API_KEY`，试用可免填），敏感凭证经 KMS 加密存储。自定义 MCP 支持脚本部署、AI 网关导入、阿里云 OpenAPI 导入。

### 智能体应用与工作流应用（Flow Agent）
- **智能体应用（Agent 2.0）**：MCP 与知识库统一为工具，由模型自主规划调用顺序；单个智能体最多同时添加 **5 个 MCP 服务**。
- **工作流应用**：MCP 节点**一个节点只绑定一个工具**，需手动指定入参，输出 `result.content` 与 `result.isError`。典型链路为「开始 → 大模型（信息提取）→ MCP 节点 → 大模型（结果总结）→ 输出」，信息提取节点的 System Prompt 应写明工具名、描述与输入输出参数以约束格式。

### Managed Agents（托管智能体）
Agent 配置中用 `mcp_servers[]`（`{type, name}`，`name` 从控制台 MCP 管理卡片获取）挂载服务，挂载后该服务下工具默认启用；再用 `tools[]` 中 `type: mcp_toolkit`（带 `mcp_server_name`）的 `default_config` / `configs[]` 逐个开关工具并设置审批策略。**审批策略写在 `tools[]` 里，不在 `mcp_servers[]` 里**。已有 MCP Server 选「脚本部署 + 安装方式 `http`」属纯注册，不产生部署费；`npx` / `uvx` 会真实部署并计费。

### OpenAI 兼容 Agents API
在 `tools[]` 中声明 `type: mcp`：`server_label`（同一 Agent 内唯一）、`transport.type` 为 `http`（需 `server_url`，可选 `headers`）或 `stdio`（需 `command` 与绝对路径 `cwd`，路径段不得为 `.` / `..`，可选 `args`）；通用可选项 `allowed_tools`（`null` 表示不过滤）、`required`（是否要求初始化成功）、`connection_origin`。Agent 接口只保存配置，实际连接与执行发生在 Session 侧。

### Agent Context / Connector（企业系统接入）
层级为 **App → 身份验证配置（可选）→ 连接器 → 工具 → MCP**。在控制台完成一次授权后，工具按 App 类型**自动生成、不可手动增删**，通过一个业务空间级 MCP 地址即可访问该空间下全部已连接 App 的工具。与知识库不同，Connector 不做切片与向量索引，调用时直连原系统（平台托管的文件/表格除外）。连接器描述直接影响模型是否选中该工具，建议写明数据内容与适用场景；状态为「已过期」时工具调用会失败。

### MCP API 与 CLI
MCP API 覆盖服务管理、生命周期、工具三组接口，基础路径：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

| 用途 | 方法与路径 |
| --- | --- |
| 列表 / 详情 | GET `/list`、GET `/{mcpCode}` |
| 创建 / 更新 / 删除自定义 | POST `/`、POST `/{mcpCode}`、DELETE `/{mcpCode}` |
| 开通 / 关闭官方 | POST `/{mcpCode}/activate`、`/deactivate` |
| 启用 / 停用自定义 | POST `/{mcpCode}/enable`、`/disable` |
| 工具列表 / 调用 / 推荐 | GET `/{mcpCode}/tools`、POST `/{mcpCode}/tools/call`、GET `/tools/recommend` |

推荐接口用自然语言检索，返回 `mcp_code` + `tool_name`，可直接用作调用接口的路径参数与请求体，适合构建「需求 → 工具 → 调用」的自动编排。终端侧对应 `bl mcp` 与 `bl connector` 命令组。

## 三、关键参数与配置

### 创建/更新自定义 MCP
`server_name`、`description`、`mcp_type`、`mcp_config` 均必填，`mcp_config` 按类型：

- **STDIO**：`command`（`npx` / `uvx`）、`args`（非空，每项匹配 `[A-Za-z0-9_@./:=,+-]+`）、`env`（名称匹配 `[A-Za-z_][A-Za-z0-9_]*`，值必须为字符串）、`fc_deploy_region`（控制台支持的地域）。
- **HTTP / SSE**：`url`（公网 HTTP(S)，不含凭据、`#` 片段、反斜杠）、`headers`（合法 Header 名，值不含 CR/LF）。
- **OPENAPI**：`api_host`（不含查询串、片段、凭据）、`headers`、`api_list`（每项含唯一的 `name`、`description`、以 `/` 开头且支持 `{param}` 的 `path`、`method`）。

### 查询与命名约定
分页用 `pageNo`（默认 1）、`pageSize`（默认 20，1–100），**`pageNo × pageSize` ≤ 10000**；推荐条数用 `topN`；路径参数 `mcpCode`。`type` 区分大小写，不传返回官方 + 当前空间自定义；`keywords` 全文匹配，`classification` 精确匹配（`ALL` 不筛选）。列表项 `mcp_config` 恒为 `null`，取配置须调详情接口。请求体与响应为 snake_case，例外是沿用 MCP 协议的 `inputSchema`、`additionalProperties` 与调用结果 `isError`。

### 工具调用
`POST /{mcpCode}/tools/call` 传 `tool_name` + `tool_params`；工具入参结构以 `GET /{mcpCode}/tools` 返回的 `inputSchema` 为准。

### 外部调用与鉴权
统一请求头：

```
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

典型 Endpoint：广场服务 `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`；Connector `https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp`。三种接入方式：一键安装到客户端（Qoder、Codex、Claude Code、Grok Build）、手动添加（Cherry Studio、Cline 等，类型选 Streamable HTTP，地址以 `/sse` 结尾才选 SSE）、SDK 集成（`pip install openai mcp`，用 `streamablehttp_client` + `ClientSession` 拉工具列表转成 OpenAI function calling 格式，再走多轮 `tool_calls` 循环）。

## 四、计费与限制

| 项 | 说明 |
| --- | --- |
| One Key MCP | 免开通，API Key 直接鉴权，按量后付费，部分含免费额度 |
| 联网搜索 WebSearch | 免费 2000 次，超出 29 元/千次，15 QPS（主账号与 RAM 子账号共享） |
| 自定义部署（FC）基础模式 | 无部署费，调用 0.000156 元/秒，有冷启动延迟 |
| 自定义部署（FC）极速模式 | 在线即计 0.000036 元/秒 + 调用 0.000156 元/秒 |
| 纯注册（http 安装方式） | 不产生部署费用 |

其他限制：智能体应用最多 5 个 MCP 服务；工作流/插件节点一节点一工具；自定义 MCP 删除不可恢复、不可重复删除；Connector 资源以业务空间隔离，跨空间不可见。

## 五、注意事项

- **协议优先 Streamable HTTP**：百炼 MCP 已从旧版 SSE 升级，已开通的旧服务需「取消开通 → 重新开通」完成升级；FAQ 中「远程服务器通过 SSE 连接」属遗留表述，新建连接优先 `/mcp`。
- **WebSearch 额度口径不一致**：MCP 简介称额度用尽转按量计费，外部调用 FAQ 称额度用尽自动停止，以 MCP 广场服务卡片上的实际计费说明为准。
- **配置可保存 ≠ 执行时生效**：OpenAI 兼容 Agents API 中部分字段配置层接受但执行侧受限，接入前建议小流量验证。
- **不要硬编码能力清单**：Connector 处于 Beta，App 与工具持续扩充；MCP 广场服务与模型列表同样以控制台实际显示为准。

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [agent context overview](../guides/agent-context-overview.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [cli capabilities](../guides/cli-capabilities.md)


