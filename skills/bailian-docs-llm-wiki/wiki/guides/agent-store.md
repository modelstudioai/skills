# agent store

agent store 是阿里云百炼平台提供的统一能力中心，用于管理和集成外部工具与服务，使智能体（Agent）能够通过标准化协议调用各类功能。核心能力包括 MCP（Model Context Protocol）服务和 Skill 两类：MCP 面向通用工具接入（如搜索、地图、天气），支持广场服务与自定义部署；Skill 面向文件与数据处理任务，以 ZIP 包形式封装可复用的能力单元。二者均深度集成于智能体和工作流应用中，无需修改模型代码即可扩展智能体行为。

## 支持的模型/功能

- **MCP 服务**：基于开源 Model Context Protocol 标准，支持两类接入方式：
  - **广场 MCP**：包括 One Key MCP（如[联网搜索 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）和需手动开通的服务（如 Amap Maps）。One Key 服务无需开通，API Key 直接调用；非 One Key 服务需在 MCP 广场完成开通流程 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
  - **自定义 MCP**：支持三种部署方式——使用脚本部署（npx/uvx）、从 AI 网关导入（封装现有 RESTful API）、从阿里云 OpenAPI 导入（操作云资源）[自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。
- **Skill**：分为官方 Skill（预置文件处理能力，如 xlsx、pdf 解析）和自定义 Skill（用户上传 ZIP 包，含 `SKILL.md` 元信息定义触发逻辑）[Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

> **注意**：文档 6 明确指出“MCP 服务能否在调用千问 API 时接入？不可以。阿里云百炼 MCP 服务需集成在**智能体**或**工作流**应用中使用，不能直接在调用千问 API 时接入”，而文档 8 未提及此限制，此处以文档 6 的明确声明为准。

## 关键参数

- **MCP 鉴权**：统一使用 `DASHSCOPE_API_KEY`（阿里云百炼通用 API Key），One Key 服务无需额外密钥；部分第三方广场服务（如 Amap Maps 商业化版）可能需额外提供服务商 API Key。
- **MCP 协议版本**：已全面升级为 Streamable HTTP 协议（`/mcp` 端点），旧版 SSE（`/sse` 端点）仅限兼容场景；配置时必须确保 `type` 字段（`"streamableHttp"` 或 `"sse"`）与端点路径严格匹配 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。
- **Skill 触发参数**：由 `SKILL.md` 中的 `description` 字段决定，该字段直接影响智能体调用准确率，需明确包含适用输入类型、支持操作、触发关键词及不适用场景 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。
- **自定义 MCP 部署参数**：包括 `安装方式`（npx/uvx/http）、`部署方式`（基础模式/极速模式）、`部署地域` 及 `MCP 服务配置` JSON（含 `mcpServers` 定义）[自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。

## 使用方式

- **MCP 集成**：
  - **智能体中**：创建/编辑智能体 → 在「MCP 服务」区域最多添加 5 个服务 → 保存后模型自动根据对话意图调用 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
  - **工作流中**：拖入 MCP 节点 → 手动指定工具（如 `maps_weather`）→ 配置输入参数（常需前置大模型节点解析自然语言）→ 连接输出至后续节点 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
  - **外部调用**：通过 MCP SDK（如 Python 示例）或 CLI（`bl mcp call --target <Server>.<Tool>`）集成到自有项目；或一键安装至 Qoder/Codex/Claude Code/Cursor 等客户端 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。
- **Skill 集成**：
  - **官方 Skill**：进入「Skill 管理」→ 点击目标 Skill 卡片 → 「添加到智能体」或在智能体配置页「技能」区域点击加号添加。
  - **自定义 Skill**：准备含 `SKILL.md` 的 ZIP 包（≤10 MB）→ 「Skill 管理」→ 「自定义 Skill」→ 上传 → 审查通过后同官方 Skill 方式添加 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 限制和注意事项

- **调用限制**：One Key MCP 服务（如联网搜索）有明确限流（15 QPS，主账号与 RAM 子账号共享）和免费额度（2000 次/月），超限后按量计费 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。
- **网络与安全**：自定义 MCP 服务托管于函数计算 FC，无固定出口 IP，若需访问云数据库等远程资源，须配置 IP 白名单或 VPC 打通；敏感数据（如 KMS 凭据）由平台加密管理 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
- **部署约束**：自定义 MCP 不支持访问本地资源（如本地数据库、硬件）；私有 npm/PyPI 仓库暂不支持 npx/uvx 部署；本地端依赖 GUI 或文件系统的 MCP Server 无法云端部署 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。
- **版本与更新**：自定义 MCP 服务版本更新需手动重新部署；自定义 Skill 更新需重新上传同名 ZIP 包；官方 Skill 自动更新，已添加的智能体会即时生效 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)、[Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


