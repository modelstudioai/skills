# MCP（模型上下文协议）

MCP（Model Context Protocol，模型上下文协议）是一种把外部工具、数据源与服务标准化暴露给大模型的开放协议：服务端声明工具的名称、描述与入参 schema，客户端（模型或智能体）据此自主决定何时调用哪个工具。在阿里云百炼中，MCP 既是 Agent Store 中的一类可获取能力，也是智能体、工作流、Connector 与各类 Agent API 统一的工具接入方式。

## 一、在百炼能力体系中的位置

百炼 Agent 服务按「开发与运行 / 上下文 / 工具与能力包 / 治理与进化」四层组织，MCP 属于**工具与能力包**层，与 Skill 并列：

- **MCP**：标准化接入单个或一组外部工具（官方服务、第三方服务、自有服务）。
- **Skill**：封装好的复合能力包（ZIP 技能包、平台预置能力）。
- **Connector**：企业系统连接层，其对外暴露形式同样是一个 MCP 地址——一次授权，工具自动生成。

选型上：需要实时访问业务系统 → Connector；需要现成的通用工具（搜索、地图、图表）→ 广场 MCP；需要把自有脚本或 RESTful API 变成工具 → 自定义 MCP。

## 二、服务来源与类型

| 来源 | 说明 | 可见范围 |
| --- | --- | --- |
| One Key MCP | 广场中带 One Key 标识，无需手动开通，首次调用自动生效，统一用百炼 API Key 鉴权 | 全部账号 |
| 需开通的广场 MCP | 广场点击「立即开通 → 确认开通」；部分需填第三方 API Key（Firecrawl、Notion、GitHub 等） | 全部账号 |
| 自定义 MCP | 脚本部署（FC 托管）、AI 网关导入、阿里云 OpenAPI 导入 | 仅当前主账号及授权 RAM 用户 |

自定义 MCP 的四种服务类型（创建时字段 `mcp_type`，响应中字段 `server_type`）：

| 类型 | 含义 | 要点 |
| --- | --- | --- |
| `STDIO` | 通过 `npx` / `uvx` 启动，部署在函数计算 FC | 需先为账号授权 FC |
| `HTTP` | 远程 Streamable HTTP 服务 | URL 无路径时默认 `/mcp` |
| `SSE` | 远程 SSE 服务 | URL 无路径时默认 `/sse`，仅用于兼容存量端点 |
| `OPENAPI` | 把已有 HTTP API 转换为 MCP 工具 | 适合内部 RESTful API |

> **判断是否需要开通，以「是否带 One Key 标识」为准**，不要以「官方 MCP 服务」这一称谓推断。

## 三、各场景中的使用方式

### 3.1 Agent Store（控制台）

从 MCP 广场获取服务或部署自有服务，再挂载到应用。第三方 API Key 等敏感信息在云部署 MCP Server 创建时通过 KMS 加密管理。Amap Maps 由百炼部署云端试用实例，试用无需填写 `AMAP_MAPS_API_KEY`。

### 3.2 Flow Agent：智能体应用与工作流应用

- **智能体应用**：配置中添加 MCP 服务，**单个智能体最多 5 个 MCP 服务**；模型根据对话自主判断是否调用、调用哪个工具，可多轮串联（如 Amap Maps + QuickChart 完成天气查询与绘图）。
- **工作流应用**：**每个 MCP 节点只能绑定一个工具**，需手动指定，执行链路固定可复现。
- 文件问答的「自定义处理」模式依赖所配置的插件 / MCP 工具。

### 3.3 Managed Agents API

Agent 配置中分两处声明，职责不同：

```json
{
  "mcp_servers": [
    {"type": "official", "name": "WebSearch"},
    {"type": "customer", "name": "my-mcp"}
  ],
  "tools": [
    {
      "type": "mcp_toolkit",
      "mcp_server_name": "my-mcp",
      "default_config": {"enabled": true, "permission_policy": {"type": "always_allow"}},
      "configs": [
        {"name": "delete_record", "enabled": true,
         "permission_policy": {"type": "always_ask"}}
      ]
    }
  ]
}
```

- `mcp_servers[]`：`type` 为 `official` / `customer`，`name` 在控制台 **MCP 管理** 服务卡片查看（自定义服务在创建时指定）。
- `tools[]` 中 `mcp_toolkit` 可多项（`builtin_toolkit` 至多一项），`mcp_server_name` 必填。
- **审批策略必须写在 `mcp_toolkit` 的 `default_config` / `configs` 中，不能配置在 `mcp_servers[]` 里**；`always_allow` 直接执行，`always_ask` 调用前暂停等待人工确认。工具审批仅支持主智能体，子智能体不支持。
- `default_config.enabled=false` 时，仅启用 `configs` 中显式 `enabled: true` 的工具。
- 更新为全量替换语义，需保留其他仍在使用的工具配置；写操作递增 `version`，进行中的 Session 锁定旧快照。

### 3.4 OpenAI 兼容 Agents API

在 `tools[]` 中使用 `type: "mcp"`，请求需带 `OpenAI-Beta: agents=v1`：

| 字段 | 说明 |
| --- | --- |
| `server_label` | 必填，同一 Agent 内不可重复 |
| `transport.type` | `http`（需 `server_url`，可选 `headers`）或 `stdio`（需 `command`、`cwd`，可选 `args`） |
| `cwd` | 必须为绝对路径，路径段不含 `.` / `..` |
| `allowed_tools` | 工具白名单，`null` 表示不过滤 |
| `required` | 是否要求 MCP 初始化成功 |
| `connection_origin` | `service` / `environment`，默认 `service` |

**不要在 `headers` 中放密钥。**

### 3.5 Connector（Beta）

Connector 把已连接 App 的工具通过一个业务空间级 MCP 地址统一暴露：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

```json
{
  "mcpServers": {
    "bailian-connector": {
      "url": "https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp",
      "headers": {"Authorization": "Bearer sk-xxxxxxxx"}
    }
  }
}
```

- 路径版本号是 `v2`；API Key 必须属于连接器所在业务空间。
- 新增 / 删除连接器无需改地址，客户端刷新即可看到最新工具列表；工具由连接成功后自动生成，不能手动增删或改参数。
- 连接器描述直接影响模型是否选择该工具，务必写明数据内容与适用场景。

### 3.6 MCP API（服务管理与工具调用）

Endpoint 固定为工作空间级：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers
```

| 分组 | 接口 |
| --- | --- |
| 服务管理 | `GET /list`、`POST /`（创建，返回 201 + Location）、`GET /{mcpCode}`、`POST /{mcpCode}`（更新）、`DELETE /{mcpCode}` |
| 生命周期 | 官方：`/activate`、`/deactivate`；自定义：`/enable`、`/disable` |
| 工具 | `GET /{mcpCode}/tools`、`POST /{mcpCode}/tools/call`、`GET /tools/recommend` |

写操作仅适用于自定义 MCP；官方开通为异步，需轮询详情；One Key MCP 不支持 `deactivate`；`enable` 用已保存配置重新部署，无请求体；删除不可恢复。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/list?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 3.7 外部调用与 CLI

- 单个广场 MCP 也可直接作为远程端点调用，例如联网搜索：`https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`。
- 百炼 CLI 提供 `bl mcp` 命令组管理 MCP，`bl connector` 管理连接器；完整参数以 `bl mcp --help` 为准。
- 图像 / 视频 / 语音命令的 `--model auto` 通过百炼自研 MCP 自动路由；此模式下不兼容参数（如 `--seed`、`--watermark`、`--async`、`--format`、`--stream`）直接报用法错误，**不会回退 REST**。

## 四、关键参数与配置

### 鉴权与命名

- 所有 MCP 相关接口统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`；主账号可调用全部接口，RAM 子账号需单独授权；认证失败或缺少工作空间信息返回 `403 AccessDenied`。
- 请求侧路径 / 分页参数为 camelCase：`mcpCode`、`pageNo`、`pageSize`、`topN`；请求体与响应字段为 snake_case。例外：工具 schema 沿用协议的 `inputSchema`、`additionalProperties`，调用结果用 `isError`。
- **创建 / 更新用 `mcp_type`，响应 / 详情用 `server_type`**，取值相同但字段名不同，集成时不要混用。

### 枚举与分页

| 项 | 取值 / 约束 |
| --- | --- |
| `type`（归属） | `OFFICIAL` / `CUSTOMER`，区分大小写 |
| `server_status` | `INACTIVE`、`ACTIVATING`、`ACTIVATED`、`ACTIVATE_FAILED`、`DELETED`（自定义文案：未启用 / 部署中 / 已启用 / 部署失败 / 已删除；官方：未开通 / 开通中 / 已启用 / 开通失败） |
| 查询过滤 | `keywords`（名称 / 描述全文匹配）、`classification`（分类 code，`ALL` 不筛选） |
| `pageNo` / `pageSize` | 默认 1 / 20；`pageSize` 取值 1–100；`pageNo × pageSize` ≤ 10000 |
| 工具调用 | `tool_name` + `tool_params` |
| 工具推荐 | `query` + `topN` |

### 传输协议

百炼 MCP 已从旧版 **SSE** 升级为 **Streamable HTTP**。客户端配置的 `type` 必须与端点路径匹配：

- `"sse"` → `GET /sse`
- `"streamableHttp"` → `POST /mcp`

已开通的旧服务需在服务详情页「取消开通 → 立即开通 → 确认开通」完成协议升级，否则外部调用可能连接失败。新建服务优先使用 Streamable HTTP。

### 计费

- **广场 MCP**：计费模式因服务而异，以广场服务卡片为准；部分服务由第三方通过云市场提供，计量数据由服务商推送。以 WebSearch 为例：One Key、免费额度 2000 次、超出 29 元/千次、限流 15 QPS（主账号与 RAM 子账号共享）。
- **自定义部署 MCP（npx/uvx，FC 托管）**：

| 模式 | 部署费用 | 调用费用 | 适用场景 |
| --- | --- | --- | --- |
| 基础模式 | 无 | 0.000156 元/秒（按调用时长） | 偶发调用，可容忍冷启动 |
| 极速模式 | 0.000036 元/秒（常驻计费） | 0.000156 元/秒 | 高频调用、低延迟 |

无调用时基础模式不计费；FC 日志服务另行计费。

## 五、限制与易踩坑点

1. **数量限制**：智能体最多 5 个 MCP 服务；工作流每个 MCP 节点只绑定一个工具；Managed Agents 中 `mcp_toolkit` 可多项但 `builtin_toolkit` 至多一项。
2. **审批配置位置**：MCP 工具审批写在 `tools[].mcp_toolkit`，不是 `mcp_servers[]`；子智能体不支持审批。
3. **字段名不一致**：`mcp_type` vs `server_type`；camelCase 路径参数 vs snake_case 请求体。
4. **协议版本**：SSE 为兼容存量端点的旧表述，新服务用 Streamable HTTP；Connector 端点是 `v2`，MCP 管理 API 是 `v1`。
5. **额度口径存在文档冲突**：联网搜索额度用尽后「转按量计费」与「自动停止」两种说法并存，实际以控制台服务卡片与账单为准。
6. **可见性隔离**：自定义 MCP 仅当前账号可见；Connector 资源按业务空间隔离，跨空间不可见，API Key 必须属于对应空间。
7. **地域**：上述 Endpoint 均为 `cn-beijing`，跨地域使用前确认服务可用性。

## 关联主题页

- [mcp api overview](../api/mcp-api-overview.md)
- [agent store](../guides/agent-store.md)
- [agent context overview](../guides/agent-context-overview.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [llm application](../guides/llm-application.md)
- [cli capabilities](../guides/cli-capabilities.md)


