# agent store

Agent Store 是阿里云百炼平台提供的应用能力扩展中心，主要包含 **MCP（模型上下文协议）** 和 **Skill（技能包）** 两大核心模块。通过 Agent Store，开发者可以将外部工具、API 或特定业务逻辑无缝集成到智能体和工作流中，实现大模型与第三方服务的标准化连接及本地化能力增强。

## MCP (Model Context Protocol)

MCP 旨在搭建大模型和外部工具之间的信息传递通道，使百炼应用能够接入海量第三方工具而无需为每个工具编写复杂接口 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

### 服务类型
1.  **广场 MCP**：上架于 MCP 广场的服务，对全部账号可见。
    *   **One Key Service**：部分服务支持“一键调用”，只需使用阿里云百炼 API Key (`DASHSCOPE_API_KEY`) 即可访问，无需单独开通或订阅，首次调用自动生效 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。
    *   **需手动开通**：部分服务需在控制台点击“立即开通”后方可使用，可能涉及第三方服务商的 API Key 配置。
2.  **自定义 MCP**：仅当前账号可见，支持三种部署方式 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)：
    *   **脚本部署**：托管遵循 MCP 协议的代码包（Node.js/Python），利用函数计算 FC 运行。
    *   **从 AI 网关导入**：将现有的 RESTful API 封装为 MCP 服务。
    *   **从阿里云 OpenAPI 导入**：快速发布阿里云产品（如 OSS, ECS）的 OpenAPI 为 MCP 服务。

### 计费模式
*   **广场 MCP**：按量后付费，具体费率因服务而异。例如联网搜索 MCP 免费额度用尽后按 29 元/千次计费 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。
*   **自定义 MCP**：
    *   **基础模式**：无部署费，调用时按时长计费（0.000156 元/秒），适合低频调用。
    *   **极速模式**：有部署费（0.000036 元/秒）+ 调用费，适合高频且需低延迟的场景。

> **注意**：阿里云百炼 MCP 服务已从旧版 SSE 协议升级为新版 Streamable HTTP 协议。若已开通旧版服务，建议在控制台取消开通后重新开通以升级协议 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。

### 使用方式
*   **平台内集成**：在智能体应用中可添加最多 5 个 MCP 服务；在工作流中，每个 MCP 节点只能指定一个工具，需手动配置输入输出参数 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
*   **外部调用**：
    *   **客户端集成**：支持一键安装至 Qoder、Codex、Claude Code 和 Grok Build。其他客户端（如 Cherry Studio）需手动添加地址并配置 `Authorization: Bearer ${DASHSCOPE_API_KEY}` [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。
    *   **SDK 开发**：支持通过 Python (OpenAI SDK + MCP SDK) 或 Java (Spring AI) 进行深度定制开发 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。
    *   **CLI 管理**：可使用 `bl mcp list` 查看服务，`bl mcp call` 直接调用工具。

## Skill (技能包)

Skill 是可添加到智能体的能力包，用于处理特定类型的任务（如文件解析、数据分析），无需额外编码即可让智能体获得专业处理能力 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 类型与创建
1.  **官方 Skill**：平台预置，覆盖常见场景（如 xlsx 处理），由平台统一维护，添加即用。
2.  **自定义 Skill**：通过上传 ZIP 包创建。
    *   **结构要求**：ZIP 包根目录必须包含 `SKILL.md` 文件，定义 YAML frontmatter（`name`, `description`）。
    *   **大小限制**：整个 ZIP 包不超过 10 MB。
    *   **命名规范**：`name` 字段在当前账号下必须唯一。

### SKILL.md 关键参数
`description` 字段的质量直接决定智能体调用 Skill 的准确率。建议包含：
*   适用的输入类型（文件格式、数据类型）。
*   支持的具体操作。
*   触发关键词。
*   **不适用的场景**（避免误调用）[Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 更新机制
*   **官方 Skill**：自动同步最新版本。
*   **自定义 Skill**：重新上传同名 ZIP 包即创建新版本，审查通过后（约 2 分钟），已关联的智能体自动使用最新版 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 限制与注意事项

1.  **网络与安全**：
    *   云部署的 MCP Server 无法访问用户本地资源（如本地数据库、文件），此类需求建议本地部署 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。
    *   自定义 MCP 服务托管在函数计算 FC，无固定出口公网 IP。若需访问远程资源（如云数据库），需配置 FC 的 IP 白名单或打通 VPC [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。
    *   敏感数据在云部署 MCP Server 中会通过 KMS 加密管理 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

2.  **版本管理**：
    *   通过 npx/uvx 部署的自定义 MCP 服务，若上游软件包版本更新，**不会**自动同步，需手动重新部署 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。

3.  **共享限制**：
    *   自定义 Skill 仅在当前阿里云账号的业务空间内可见，暂不支持跨账号共享。如需共享，需下载 ZIP 包由其他账号重新上传 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

4.  **故障排查**：
    *   遇到 `MCP_CONNECTION_REFUSED` 或 `MCP_REQUEST_TIMEOUT` 等错误时，请检查下游服务状态、防火墙配置及网络连通性。对于超时问题，可尝试切换为“极速模式”以减少冷启动延迟 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)


