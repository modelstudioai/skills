# MCP（模型上下文协议）

MCP（Model Context Protocol）是 Anthropic 提出的开源标准协议，用于统一大模型与外部工具、数据源之间的连接方式，避免为每个工具单独编写适配接口。在百炼平台中，MCP 既是 Agent Store 中的一类可开通/可自建的服务资源，也是智能体、工作流、Managed Agents、Connector 等能力对外暴露和调用工具的统一协议层。

## 在百炼中的定位

MCP 在平台中承担两种角色：

- **作为工具来源**：把外部系统（搜索、地图、图表、GitHub、数据库、企业文档等）的能力封装成模型可理解、可调用的工具，供智能体自主规划调用。
- **作为对外协议**：平台把已连接的能力（如 Connector 自动生成的工具）以 MCP 协议暴露，一个业务空间级地址即可访问该空间下全部工具，供平台内应用或外部客户端调用。

层级上，一个 MCP 服务（Server）包含若干工具（Tool），每个工具有 `name`、`description` 和 `inputSchema`；模型依据描述与 schema 决定是否调用及如何传参。

## 服务分类

| 类别 | 可见性 | 鉴权 / 开通方式 |
| --- | --- | --- |
| One Key MCP（广场） | 全部账号 | 无需手动开通，首次调用自动生效；统一用百炼 API Key（`DASHSCOPE_API_KEY`）；按量后付费，有免费额度的服务首次调用自动激活。典型：联网搜索 WebSearch |
| 需开通的广场 MCP | 全部账号 | MCP 广场「立即开通 → 确认开通」；部分需填第三方 API Key（Firecrawl、Notion、GitHub 等）。Amap Maps 试用无需填 `AMAP_MAPS_API_KEY` |
| 自定义 MCP | 仅当前账号及授权 RAM 用户 | 支持脚本部署、AI 网关导入、阿里云 OpenAPI 导入 |

第三方 API Key 等敏感信息在云部署 MCP Server 创建时通过 KMS 加密管理；Managed Agents 中可通过 Vault / Credential 在运行时引用密钥。

## 各场景中的使用方式

### Agent Store（MCP 广场 / MCP 管理）

服务资源的入口：在 MCP 广场浏览并开通官方/第三方服务，在 MCP 管理创建与维护自定义服务。自定义部署三种方式：

| 方式 | 面向对象 | 前置条件 |
| --- | --- | --- |
| 使用脚本部署 | 已有 MCP 代码包（自研或开源） | 由函数计算 FC 托管；`npx`（Node.js）/ `uvx`（Python）/ `http`（远程） |
| 从 AI 网关导入 | 现成的非 MCP RESTful API | 已在 AI 网关托管 MCP 服务 |
| 从阿里云 OpenAPI 导入 | 操作 OSS / ECS 等云资源 | 已在 OpenAPI 门户创建 MCP 服务并配置 RAM 角色与权限策略 |

### Flow Agent：智能体应用与工作流应用

- **智能体应用（Agent 2.0）**：知识库与 MCP 统一为工具，由模型自主决定是否调用、调用哪个服务，可多服务组合（如 Amap Maps + QuickChart 完成天气查询与绘图）。**最多同时添加 5 个 MCP 服务**。
- **工作流应用**：MCP 属于「工具」类节点，**每个 MCP 节点只能绑定一个工具**，需手动指定输入参数并把输出传给下游。典型编排：开始节点（`query`）→ 大模型节点「信息提取」（System Prompt 写明工具名称、描述、输入输出 schema，只输出参数值）→ MCP 节点（如 `maps_weather`，输入引用「信息提取/result」）→ 大模型节点「信息总结」→ 结束节点。

> 只绑定单个工具的工作流无法回答与该工具无关的问题；通用问答场景应使用智能体应用。

### Managed Agents

Agent 配置中通过 `mcp_servers` 引用 MCP Server，通过 `tools` 中的 `mcp_toolkit` 分组控制启用与审批：

```json
{
  "mcp_servers": [
    { "type": "official", "name": "WebSearch" },
    { "type": "customer", "name": "my-mcp" }
  ],
  "tools": [
    {
      "type": "mcp_toolkit",
      "mcp_server_name": "WebSearch",
      "default_config": { "enabled": false, "permission_policy": { "type": "always_allow" } },
      "configs": [
        { "name": "bailian_web_search", "enabled": true,
          "permission_policy": { "type": "always_allow" } }
      ]
    }
  ]
}
```

- `type`：`official`（百炼托管市场服务，开箱即用）/ `customer`（自定义）。
- `tools[].type`：`builtin_toolkit` 至多一项，`mcp_toolkit` 可多项，用 `mcp_server_name` 关联。
- `permission_policy.type`：`always_allow`（直接执行）或 `always_ask`（调用前暂停等待人工确认）。
- 保守做法：`default_config.enabled: false` + 在 `configs[]` 中显式列出需要的工具（文档对 `enabled: true` 是否自动下发全部工具表述不一致）。
- Agent 每次更新自动升 `version`，会话创建时锁定快照，修改 MCP 配置不影响进行中的会话。

### OpenAI 兼容 Agents API

`tools[]` 中 `type: mcp` 即为 MCP 工具项：

| 字段 | 说明 |
| --- | --- |
| `server_label` | 必填，同一 Agent 内不可重复 |
| `transport.type` | 必填，`http` 或 `stdio` |
| `transport.server_url` | `http` 时条件必填 |
| `transport.headers` | 可选，**不要在此放密钥** |

Agent 只保存配置，不启动 MCP 服务，实际连接与执行由 Session 侧完成；保存成功不代表工具可执行。

### Agent Context（Connector）

Connector 的层级为 App → 身份验证配置 → 连接器 → 工具 → **MCP**。连接建立后工具按 App 类型自动生成、不可手动增删，再通过 MCP 协议对外暴露：**一个业务空间级 MCP 地址即可访问该空间下全部已连接 App 的工具**。钉钉系列 App 则反向使用 MCP——连接时填入来源系统提供的含 `?key=` 的完整 MCP 接入地址。

### MCP API（服务管理接口）

基址：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers`

| 分组 | 接口 | 适用对象 |
| --- | --- | --- |
| 服务管理 | `GET /list`、`GET /{mcpCode}` | 官方 + 自定义 |
| 服务管理 | `POST /`（创建）、`POST /{mcpCode}`（更新）、`DELETE /{mcpCode}` | 仅自定义 |
| 生命周期 | `POST /{mcpCode}/activate`、`/deactivate` | 仅官方（One Key MCP 不支持 deactivate） |
| 生命周期 | `POST /{mcpCode}/disable`、`/enable` | 仅自定义 |
| 工具 | `GET /{mcpCode}/tools` | 返回 `name` / `description` / `inputSchema` |
| 工具 | `POST /{mcpCode}/tools/call` | 传 `tool_name` + `tool_params` |
| 工具 | `GET /tools/recommend` | 按自然语言 `query` 推荐，`topN` 控制条数 |

> 官方与自定义的操作互不通用：对官方 MCP 调 update/delete/disable/enable，或对自定义 MCP 调 activate/deactivate，均返回 `400 OperationNotSupported`。

### 外部调用

服务详情页「安装 → 客户端」可复制 Qoder、Codex、Claude Code、Grok Build 的一键安装命令，将 `${DASHSCOPE_API_KEY}` 替换为实际 Key；也可通过 Endpoint / SDK / CLI 在平台外部直接调用工具。

## 关键参数与配置

### 自定义脚本部署配置

| 配置项 | 说明 |
| --- | --- |
| 服务名称 / 描述 | 仅用于区分服务，不影响模型判断与调用 |
| 安装方式 | `npx` / `uvx`（本地 stdio 托管）、`http`（连接远程服务） |
| 部署方式 | 基础模式（按需启动，有冷启动延迟）/ 极速模式（常驻，响应快、成本高），仅 npx/uvx |
| 部署地域 | 建议靠近已有云服务，不确定时选「北京」，仅 npx/uvx |
| MCP 服务配置 | JSON 配置代码 |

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

`type` 必须与端点路径匹配：`sse` → GET `/sse`，`streamableHttp` → POST `/mcp`，否则出现 405 / 404 / 协议解析错误。

### 鉴权与 Endpoint

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- API Key 为工作空间级权限，不要写入代码仓库或公开渠道；工作空间 ID 从控制台右上角工作空间菜单获取。
- 主账号可调用全部接口，RAM 子账号需单独授权；认证失败或缺少工作空间信息返回 `403 AccessDenied`。

### 命名与响应约定

MCP API 统一响应信封：`success`、`error_code`、`error_msg`、`data`、`request_id`（响应头含 `x-request-id`）。分页用 `pageNo` / `pageSize`，路径参数用 `mcpCode`；请求体与响应字段为 snake_case，**工具相关字段例外**——沿用 MCP 协议的 `inputSchema`、`additionalProperties`，调用结果用 `isError`。注意 `success` 表示请求成功，工具是否执行成功另看 `data.isError`。

服务详情 `DetailResponse` 含 `mcp_code`、`server_name`、`type`、`server_type`、`server_status`、`dashscope_endpoint`、`meta_info`、`mcp_config`；`meta_info` 提供调用量、平均耗时（毫秒）、成功率（0~1）等统计。

## 计费

- **One Key MCP**：按量后付费，有免费额度的服务首次调用自动激活。
- **Flow Agent**：编排本身不收费；部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费，涉及第三方 API 的部分由第三方收费。工作流按执行路径上实际执行的计费节点求和。
- **Managed Agents**：「工具及 MCP 调用费」独立计费，按工具标准（如 `web_search` 0.03 元/次，`web_fetch` 限时免费），不含在会话运行时费中；赠送额度仅抵扣运行时费。

## 常见限制与注意事项

- 智能体应用最多同时挂载 5 个 MCP 服务；工作流 MCP 节点只能绑定一个工具。
- 自定义 MCP 部署后仅可编辑**服务名称**和**描述**；修改部署方式、地域、安装方式或服务配置，必须先停止当前部署再重新部署。
- Java 实现的 MCP 服务需自行部署到函数计算，再以 `http` 方式托管。
- 官方 MCP 与自定义 MCP 的管理操作不可混用（见上文 `400 OperationNotSupported`）。
- 第三方 API Key、钉钉接入地址等凭证等同密码，平台加密存储且不回显；泄露后需在来源系统重置并重建连接。
- 服务名称与描述在自定义部署中不影响模型判断，但工具的 `description` 与 `inputSchema` 直接决定模型能否正确选择与传参，应写清用途与参数含义。

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [agent context overview](../guides/agent-context-overview.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [agent billing](../guides/agent-billing.md)


