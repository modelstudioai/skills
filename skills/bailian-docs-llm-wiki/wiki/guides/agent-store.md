# agent store

agent store 是阿里云百炼平台中统一管理外部能力的核心模块，主要包含 MCP（Model Context Protocol）服务和 Skill 两类可插拔能力。它使智能体和工作流无需硬编码即可动态接入工具、API 和专业处理能力，实现上下文感知的自动化任务执行。所有能力均通过标准化协议（MCP v1.0 Streamable HTTP）或声明式描述（Skill）进行注册与调用。

## 支持的模型/功能

agent store 当前支持两类核心能力：

- **MCP 服务**：遵循 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 的标准化工具接口，支持联网搜索、地图服务、天气查询、图表生成、知识图谱记忆等场景。分为广场 MCP（含 One Key Service）和自定义 MCP 两大类。
- **Skill**：面向文件与数据处理的声明式能力包，如 `xlsx`、`pdf`、`csv` 等官方 Skill，以及用户上传的 ZIP 自定义 Skill。Skill 通过 `SKILL.md` 中的 YAML 描述触发条件与能力边界，由智能体自动匹配调用。

> **注意**：文档 5 明确指出“MCP 服务能否在调用千问 API 时接入？不可以。阿里云百炼 MCP 服务需集成在**智能体**或**工作流**应用中使用，不能直接在调用千问 API 时接入”，而部分旧版文档未强调此限制，开发者须以该为准。

## 关键参数

| 参数类别 | 参数名 | 说明 | 来源参考 |
|----------|--------|------|----------|
| **通用鉴权** | `DASHSCOPE_API_KEY` | 所有 One Key MCP 服务及外部 SDK 调用的统一认证凭证，无需为单个服务单独配置密钥 | [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) |
| **MCP 部署** | `deploymentMode`（基础/极速） | 自定义 MCP 服务部署模式，影响计费方式与冷启动延迟；基础模式按调用时长计费（0.000156 元/秒），极速模式额外收取部署时长费用（0.000036 元/秒） | [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) |
| **Skill 触发** | `description`（in `SKILL.md`） | 决定智能体是否调用该 Skill 的核心字段，需明确输入类型、支持操作、触发关键词及不适用场景 | [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) |

## 使用方式

- **MCP 服务接入**：
  - *平台内集成*：在智能体配置中最多添加 5 个 MCP 服务；在工作流中每个 MCP 节点需手动指定一个工具并配置参数映射（如将大模型节点输出 `result` 作为 `maps_weather` 工具的 `city` 输入）。
  - *外部调用*：通过 MCP SDK（如 `mcp.client.streamable_http`）或 CLI（`bl mcp call --target <server>.<tool>`）调用，需设置 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 请求头。
- **Skill 接入**：
  - 官方 Skill 直接在智能体「技能」区域点击加号添加；
  - 自定义 Skill 需上传符合规范的 ZIP 包（含 `SKILL.md`），经审查后即可添加；更新时重新上传同名包即自动升级版本。

## 限制和注意事项

- **调用限制**：One Key MCP 服务（如联网搜索）存在 QPS 限流（15 QPS），主账号与 RAM 子账号共享该配额；超出后返回 `HTTP 429` 错误码 `MCP_HTTP_RATE_LIMIT`，需降频或申请扩容。
- **网络与安全**：自定义 MCP 服务托管于函数计算 FC，无固定出口 IP，若需访问云数据库等资源，必须配置 IP 白名单或 VPC 打通；本地资源（如本地数据库、文件）**暂不支持**访问。
- **兼容性要求**：MCP 服务必须支持新版 Streamable HTTP 协议（`POST /mcp`）；SSE 方式（`GET /sse`）已逐步淘汰，旧服务需通过“取消开通→重新开通”完成协议升级。
- **版本管理**：npx/uvx 部署的自定义 MCP 服务**不会自动同步上游包更新**，版本变更后必须手动重新部署；自定义 Skill 更新需重新上传 ZIP 包，历史版本保留但不自动回滚。

> **注意**：文档 4 与文档 5 均指出“并非全部 MCP 服务都支持 npx/uvx/http 方式部署”，且“MCP 服务商可能修改或关闭服务，阿里云百炼仅提供获取渠道，不保证其一直可用”。因此，生产环境应避免强依赖未经验证的第三方 MCP 服务，并做好降级预案。

## 来源文档

- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


