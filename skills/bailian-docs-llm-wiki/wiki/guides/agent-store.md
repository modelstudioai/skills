# agent store

`agent store` 是阿里云百炼平台提供的能力中心，用于统一管理智能体可调用的外部工具与能力模块，核心包括 MCP（Model Context Protocol）服务和 Skill 两类资源。MCP 服务实现大模型与外部系统（如地图、搜索、数据库）的标准协议化交互；Skill 则是面向文件与数据处理的声明式能力包，无需编码即可集成。二者均支持在智能体、工作流中一键配置，并可通过 CLI 或 SDK 进行程序化管理。

## 支持的模型/功能

- **MCP 服务**：支持两类接入方式：
  - **广场 MCP**：包括 One Key MCP（如[联网搜索 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）和需手动开通的服务（如 Amap Maps），覆盖地理信息、天气、图表生成、逻辑推理等场景；
  - **自定义 MCP**：支持三种部署方式——使用脚本（npx/uvx）托管开源或自研服务、从 AI 网关导入现有 RESTful API、从阿里云 OpenAPI 导入云产品能力（如 OSS、ECS）。
- **Skill**：分为官方 Skill（预置 xlsx、pdf、csv 等文件处理能力，开箱即用）和自定义 Skill（通过 ZIP 包上传，含 `SKILL.md` 元信息定义触发逻辑）。

> **注意**：文档 8 明确指出“MCP 服务能否在调用千问 API 时接入？不可以”，而部分旧版文档未强调此限制。实际仅支持在**智能体**或**工作流**应用中集成，不可直接注入千问 API 调用链。

## 关键参数

| 类别 | 参数 | 说明 |
|--------|------|------|
| **MCP 部署** | `type`（`stdio` / `sse` / `streamableHttp`） | 必须与端点路径严格匹配：`sse` 对应 `/sse`，`streamableHttp` 对应 `/mcp`；不匹配将导致错误码 `11200058`（详见[自定义 MCP 服务错误码及排查方案](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)） |
| **MCP 调用** | `DASHSCOPE_API_KEY` | 统一鉴权凭证，用于 One Key MCP 及所有云部署服务；第三方 MCP（如 Firecrawl）需额外提供其自身 API Key |
| **Skill 定义** | `SKILL.md` 中的 `name` 和 `description` | `name` 为唯一标识；`description` 直接影响智能体调用准确性，需明确输入类型、操作、触发关键词及排除场景（见[Skill 编写规范](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)） |

## 使用方式

- **MCP 服务**：
  - **平台内集成**：在智能体中最多添加 5 个 MCP 服务；在工作流中每个 MCP 节点需手动指定单一工具并配置参数映射（如将大模型节点输出 `result` 作为 MCP 节点输入）；
  - **外部调用**：通过 MCP SDK（如 `streamablehttp_client`）或 CLI（`bl mcp call --target <server>.<tool>`）集成至自有项目，或一键安装至 Qoder/Codex/Claude Code/Cursor 等客户端；
  - **CLI 管理**：`bl mcp list` 查看已激活服务，`bl mcp tools --server <code>` 列出工具，`bl mcp call` 直接调用。
- **Skill**：
  - 在智能体配置页的「技能」区域点击加号添加；
  - 或在 Skill 管理页选择目标 Skill → 「添加到智能体」；
  - 自定义 Skill 上传 ZIP 包（≤10 MB，含合规 `SKILL.md`），审查通过后自动生效。

## 限制和注意事项

- **配额与限流**：One Key MCP（如联网搜索）有免费额度（2000 次/月）和 QPS 限制（15 QPS），主账号与 RAM 子账号共享；超出后按量计费或被限流。
- **网络与安全**：
  - 自定义 MCP 服务托管于函数计算 FC，无固定出口 IP，访问云数据库等资源需配置 FC IP 白名单或 VPC 打通；
  - 敏感参数（如第三方 API Key）必须通过 KMS 凭据加密，不可明文配置。
- **兼容性约束**：
  - 不支持访问本地资源（文件、硬件、本地数据库），详见[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)；
  - 私有 npm/PyPI 仓库的 MCP 包暂不支持 npx/uvx 部署，需发布至公共仓库或改用 SSE 连接。
- **版本与更新**：npx/uvx 部署的自定义 MCP 服务版本更新后**不会自动同步**，需手动重新部署；自定义 Skill 更新需重新上传 ZIP 包。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


