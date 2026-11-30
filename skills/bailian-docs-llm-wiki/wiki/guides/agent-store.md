# agent store

agent store 是阿里云百炼平台统一管理外部能力的核心模块，包含 MCP（Model Context Protocol）服务和 Skill 两类可插拔能力。MCP 用于标准化接入外部工具（如地图、搜索、数据库），支持广场服务与自定义部署；Skill 则面向文件处理等轻量任务，以 ZIP 包形式封装可复用逻辑。二者均通过智能体或工作流自动触发，无需修改模型代码。

## 支持的模型/功能

- **MCP 服务**：支持两类接入方式  
  - **广场 MCP**：包括 One Key MCP（如[联网搜索 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）和需手动开通的服务（如 Amap Maps）。One Key 服务无需开通，API Key 直接调用；非 One Key 服务需在[MCP 广场](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)完成开通流程。  
  - **自定义 MCP**：支持三种部署方式——使用脚本部署（npx/uvx）、从 AI 网关导入（封装 RESTful API）、从阿里云 OpenAPI 导入（操作云资源），详见[自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。  
- **Skill**：分为官方 Skill（预置文件处理能力，如 xlsx、pdf）和自定义 Skill（用户上传 ZIP 包，含 `SKILL.md` 定义元信息）。Skill 仅支持添加到智能体应用，不适用于工作流。

> **注意**：文档 6 明确指出“MCP 服务能否在调用千问 API 时接入？不可以”，而文档 8 未提及 Skill 的 API 直接调用能力。二者均**必须集成到智能体或工作流应用中使用**，不可作为独立 API 调用。

## 关键参数

- **MCP 公共参数**  
  - `DASHSCOPE_API_KEY`：统一鉴权凭证，用于所有 One Key MCP 及自定义 MCP 的云端调用。  
  - `MCP Server URL`：格式为 `https://dashscope.aliyuncs.com/api/v1/mcps/{service-name}/mcp`（Streamable HTTP）或 `/sse`（SSE），需在 SDK 或客户端中显式配置。  
- **自定义 MCP 部署参数**  
  - `安装方式`：`npx`（Node.js）、`uvx`（Python）、`http`（远程服务），决定启动机制。  
  - `部署方式`：基础模式（按调用时长计费，有冷启动延迟）或极速模式（按部署时长+调用时长双重计费，常驻内存）。  
- **Skill 关键字段**  
  - `name`：ZIP 包内 `SKILL.md` 中必填的唯一标识符，影响智能体匹配逻辑。  
  - `description`：YAML frontmatter 中的描述文本，需明确触发条件、支持操作、不适用场景，直接决定调用准确率。

## 使用方式

- **MCP 集成路径**  
  - **平台内**：在智能体配置中最多添加 5 个 MCP 服务；在工作流中每个 MCP 节点需手动指定单一工具（如 `maps_weather`）并绑定输入参数。  
  - **外部调用**：通过 MCP SDK（如 Python 示例中 `streamablehttp_client`）或 CLI（`bl mcp call --target <server>.<tool>`）集成至第三方应用，支持 Qoder、Codex、Claude Code、Cursor 一键安装，其他客户端需手动配置 Streamable HTTP 地址及 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 请求头。  
- **Skill 集成路径**  
  - 仅支持添加到智能体：可通过 Skill 详情页“添加到智能体”或在智能体配置的“技能”区域直接选择。添加后，智能体根据 `description` 自动识别任务并调用，无需额外提示词指令。  
- **统一管理入口**  
  - MCP：[MCP 管理](https://bailian.console.aliyun.com/?tab=app#/mcp-manage) 页面创建、测试、启停。  
  - Skill：[Skill 管理](https://bailian.console.aliyun.com/?tab=app#/skill) 页面上传、更新、查看版本记录。

## 限制和注意事项

- **配额与限流**  
  - One Key MCP（如联网搜索）有免费额度（2000 次/月）和硬性限流（15 QPS，主账号与 RAM 子账号共享）。  
  - 自定义 MCP 的函数计算部署受 FC 实例规格限制，基础模式冷启动延迟明显，高频调用建议切换极速模式。  
- **安全与网络**  
  - 自定义 MCP 服务托管于函数计算 FC，**无法访问用户本地资源（如本地数据库、文件）**，且无固定出口 IP，访问云数据库需配置 FC IP 白名单或 VPC 打通。  
  - 敏感参数（如第三方 API Key）必须通过 KMS 凭据加密，禁止明文写入配置。  
- **兼容性与维护**  
  - 自定义 MCP 服务版本更新后**不会自动同步**，需手动重新部署（文档 6 第 10 条）。  
  - Skill 的 `description` 质量直接影响调用准确率，需严格遵循规范（如明确触发关键词、排除不适用场景），否则易导致误调用或漏调用。  
- **协议约束**  
  - MCP 服务必须符合 Streamable HTTP 或 SSE 协议，配置中 `type` 字段（`stdio`/`sse`/`streamableHttp`）必须与端点路径（`/sse` 或 `/mcp`）严格匹配，否则报错 `11200058`（HTTP 方法不被允许）或 `11200059`（404 Not Found）。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


