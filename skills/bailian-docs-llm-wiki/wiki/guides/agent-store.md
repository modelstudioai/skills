# agent store

Agent Store 是阿里云百炼平台中用于扩展智能体能力的核心组件库，主要包含 **MCP（Model Context Protocol）** 服务和 **Skill** 技能包两大模块。通过 Agent Store，开发者可以将外部工具、API 接口或特定业务逻辑封装为标准能力，使智能体能够处理文件解析、联网搜索、数据库操作等复杂任务，而无需编写底层集成代码。

## MCP 服务 (Model Context Protocol)

MCP 旨在搭建大模型与外部工具之间的信息传递通道，支持接入海量第三方工具及自定义服务。根据来源和部署方式，MCP 分为广场官方服务和自定义服务两类。

### 1. 广场官方 MCP
广场内的 MCP 服务对全部账号可见，分为两种模式：
*   **One Key Service**：无需单独开通或订阅，直接使用阿里云百炼 API Key (`DASHSCOPE_API_KEY`) 即可调用。部分服务提供免费额度，用完后转为按量后付费。详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。
*   **需手动开通的 MCP**：需在 MCP 广场点击“立即开通”后方可使用，部分服务可能需要配置第三方服务商的 API Key。

> **注意**：联网搜索 MCP 服务已加入 One Key Service，免费额度为 2000 次，超出后按 29 元/千次计费，限流为 15 QPS。

### 2. 自定义 MCP 服务
仅当前账号可见，支持以下三种部署方式：
*   **使用脚本部署**：适用于自行开发或开源社区的 MCP 代码包。支持 `npx` (Node.js)、`uvx` (Python) 启动本地 stdio 服务，或通过 `http` 连接远程 SSE/Streamable HTTP 服务。部署基于函数计算 FC，提供“基础模式”（按调用时长计费，有冷启动延迟）和“极速模式”（按部署+调用时长计费，低延迟）。详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。
*   **从 AI 网关导入**：将已有的 RESTful API 通过 AI 网关封装为 MCP 服务后导入。
*   **从阿里云 OpenAPI 导入**：快速将阿里云产品（如 OSS, ECS）的 OpenAPI 发布为 MCP 服务。

### 3. 使用方式
*   **平台内集成**：在智能体应用中可添加最多 5 个 MCP 服务，由大模型自动判断调用；在工作流应用中，每个 MCP 节点只能绑定一个工具，需手动配置输入输出参数。
*   **外部调用**：支持通过 SDK（Python/Java）、CLI (`bl mcp call`) 或安装到第三方客户端（Qoder, Codex, Claude Code, Grok Build）进行调用。鉴权统一使用 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## Skill 技能包

Skill 是可添加到智能体的能力包，用于让智能体自动处理特定类型的任务（如 Excel 处理、数据分析），无需额外编码。

### 1. 类型
*   **官方 Skill**：平台预置，覆盖常见文件处理场景，自动维护更新，添加即用。
*   **自定义 Skill**：通过上传 ZIP 包创建，适用于特定行业或自定义格式解析。

### 2. 自定义 Skill 规范
ZIP 包必须包含根目录下的 `SKILL.md` 文件，且总大小不超过 10 MB。`SKILL.md` 使用 YAML frontmatter 定义元信息：

```yaml
---
name: my-custom-skill
description: "详细描述触发条件、适用场景、支持的操作及不适用场景。"
---
```

*   **name**：唯一标识，建议小写英文加连字符。
*   **description**：**关键参数**。智能体依据此描述判断是否调用该 Skill。建议明确列出支持的输入类型、具体操作、触发关键词以及**不适用的场景**以提高调用准确率。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 3. 生命周期管理
*   **创建与审查**：上传 ZIP 包后系统自动审查（约 2 分钟），通过后出现在自定义列表。
*   **更新**：重新上传同名 ZIP 包即创建新版本，已关联的智能体自动使用最新版。
*   **隔离性**：自定义 Skill 仅在当前账号的业务空间内可见，不支持跨账号共享。如需共享，需下载 ZIP 包由其他账号重新上传。

## 限制与注意事项

1.  **网络与安全**：
    *   云部署的 MCP Server 无固定出口公网 IP。若需访问远程资源（如云数据库），需配置函数计算 FC 的 IP 白名单或打通 VPC。
    *   MCP 服务暂不支持访问用户本地资源（如本地文件、硬件）。
    *   敏感数据在云部署 MCP Server 创建时会自动通过 KMS 加密。

2.  **版本与维护**：
    *   通过 `npx/uvx` 部署的自定义 MCP 服务，若上游代码包版本更新，**不会**自动同步，需手动重新部署。
    *   官方 Skill 由平台统一维护，智能体自动获取最新版本。

3.  **计费说明**：
    *   **MCP**：广场服务按各服务卡片标准计费；自定义部署按函数计算 FC 规则计费（基础模式仅收调用费，极速模式收部署+调用费）。
    *   **Skill**：上传和管理不收费，但智能体调用 Skill 时产生的模型推理费和工具调用费正常计费。

4.  **故障排查**：
    *   遇到 `MCP_CONNECTION_REFUSED` 或 `TIMEOUT` 时，检查服务状态、防火墙及网络连通性。
    *   遇到 `MCP_PROTOCOL_ERROR` 时，确认传输类型（SSE vs Streamable HTTP）与端点路径匹配（`/sse` vs `/mcp`）。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)


