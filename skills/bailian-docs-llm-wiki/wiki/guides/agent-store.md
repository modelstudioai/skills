# agent store

agent store 是阿里云百炼平台提供的能力中心，用于统一管理智能体可调用的外部工具与能力包，核心包括 MCP（Model Context Protocol）服务和 Skill 两类资源。MCP 服务遵循开源协议，实现大模型与外部系统（如地图、搜索、数据库）的标准对接；Skill 则是面向文件处理等场景的预封装能力包。二者均可在智能体或工作流中一键集成，无需开发者编写底层接口代码。

## 支持的模型/功能

- **MCP 服务**：支持两类接入方式：
  - **广场 MCP**：包括 One Key MCP（如[联网搜索 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）和需手动开通的第三方 MCP（如 Amap Maps），均通过 MCP 协议暴露工具列表供模型调用。
  - **自定义 MCP**：支持三种部署方式——使用脚本（npx/uvx）托管开源或自研服务、从 AI 网关导入现有 RESTful API、从阿里云 OpenAPI 导入云产品能力 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。
- **Skill**：分为官方 Skill（如 xlsx、pdf 处理）和自定义 Skill（ZIP 包上传）。Skill 由平台自动识别触发条件，无需显式工具调用指令，适用于文件解析、数据清洗等任务 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

> **注意**：文档 7 和文档 8 均指向 Skill，但文档 8 仅为目录页，所有技术细节以文档 7 的 `introduction-to-skill.md` 为准；文档 1 为 MCP 目录页，实际内容应引用其子文档（如文档 2、3、4）。

## 关键参数

- **MCP 鉴权**：统一使用 `DASHSCOPE_API_KEY`，One Key MCP 无需额外密钥；需开通的广场 MCP（如 Amap Maps）可能需补充第三方 API Key（如 `AMAP_MAPS_API_KEY`）。
- **MCP 部署模式**：
  - **基础模式**：按调用时长计费（0.000156 元/秒），适合低频调用，有冷启动延迟。
  - **极速模式**：按部署时长（0.000036 元/秒）+ 调用时长（0.000156 元/秒）双重计费，适合高频、低延迟场景 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。
- **Skill 触发关键**：`SKILL.md` 中的 `description` 字段直接影响模型调用准确性，需明确输入类型、支持操作、触发关键词及不适用场景。

## 使用方式

- **MCP 集成**：
  - 在智能体中：最多添加 5 个 MCP 服务，模型根据对话自动选择调用 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
  - 在工作流中：每个 MCP 节点仅绑定一个工具，需手动配置输入参数（如通过大模型节点提取城市名后传给 `maps_weather` 工具）。
- **Skill 集成**：在智能体配置页的“技能”区域直接添加，模型依据 `description` 自动触发，无需提示词指定工具名。
- **外部调用**：
  - CLI：`bl mcp list` 查看服务，`bl mcp call --target <server>.<tool>` 直接调用。
  - SDK：通过 MCP SDK 连接 Streamable HTTP 地址（如 `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`），配合 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)实现多轮工具调用 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。

## 限制和注意事项

- **MCP 限流**：One Key 联网搜索服务限流 15 QPS，主账号与 RAM 子账号共享额度；部分服务（如 Firecrawl）需自行管理服务商 API Key 余额 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。
- **网络与安全**：
  - 自定义 MCP 服务托管于函数计算 FC，无固定出口 IP，访问云数据库需配置 IP 白名单或 VPC 打通。
  - 敏感数据（如第三方 API Key）在云部署 MCP Server 创建时默认使用 KMS 加密。
- **兼容性限制**：
  - MCP 服务**不能访问本地资源**（如本地文件、硬件），仅支持云端可访问的远程服务。
  - Skill 无法在直接调用千问 API 时接入，仅限智能体/工作流应用内使用。
- **版本管理**：npx/uvx 部署的自定义 MCP 服务版本更新后需手动重新部署；自定义 Skill 更新需重新上传 ZIP 包。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)


