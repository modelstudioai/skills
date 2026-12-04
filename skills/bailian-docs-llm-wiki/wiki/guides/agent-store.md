# agent store

Agent Store 是阿里云百炼平台的应用能力市场，提供 MCP（模型上下文协议）服务和 Skill（技能包）两大类可复用组件。开发者可通过 Agent Store 为智能体和工作流快速接入外部工具与专业能力，无需逐一编写集成代码。

## 核心能力

### MCP 服务

MCP 旨在搭建大模型和外部工具之间的信息传递通道，支持在智能体、工作流中配置使用，也支持通过 Endpoint 远程调用。详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

**广场 MCP**（对全部账号可见）分为两类：

| 类型 | 开通方式 | 鉴权 |
|------|----------|------|
| **One Key MCP** | 无需手动开通，首次调用自动生效 | 统一使用 `DASHSCOPE_API_KEY` |
| **需开通的广场 MCP** | 需在 MCP 广场手动开通，部分需填写第三方 API Key | 视服务而定 |

**自定义 MCP**（仅当前账号可见）支持三种部署方式：

1. **使用脚本部署**：托管遵循 MCP 协议的代码包（npx / uvx / http），底层由函数计算 FC 运行。
2. **从 AI 网关导入**：将已有的 RESTful API 封装为 MCP 服务。
3. **从阿里云 OpenAPI 导入**：让大模型操作 OSS、ECS 等阿里云产品。

详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。

### Skill（技能包）

Skill 是可添加到智能体的能力包，智能体在对话中自动识别匹配任务并调用对应 Skill 处理，无需额外编码。分为**官方 Skill**（平台预置，如 xlsx 文件处理）和**自定义 Skill**（上传 ZIP 技能包创建）。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 关键参数与计费

### MCP 计费

- **One Key MCP**：按量后付费，部分服务提供免费额度（如联网搜索免费 2000 次，超出后 29 元/千次，限流 15 QPS）。
- **自定义部署 — 基础模式**：无部署费，调用时按 0.000156 元/秒计费，有冷启动延迟。
- **自定义部署 — 极速模式**：部署费 0.000036 元/秒 + 调用费 0.000156 元/秒，适合高频调用场景。

### Skill 约束

| 项目 | 要求 |
|------|------|
| ZIP 包大小 | ≤ 10 MB |
| 必须包含 | 根目录下的 `SKILL.md`（YAML frontmatter 定义 `name` 和 `description`） |
| 名称唯一性 | 不可与当前账号下已有 Skill 重名 |
| 审查耗时 | 约 2 分钟 |

Skill 管理本身不收费，调用时按会话运行时费、模型调用费和工具/MCP 调用费计费。

## 使用方式

### 在智能体中使用

- **MCP**：在智能体配置中添加 MCP 服务（最多 5 个），大模型根据对话自动判断是否调用。
- **Skill**：在应用配置的"技能"区域添加，或从 Skill 详情页选择目标智能体添加。

### 在工作流中使用

每个 MCP 节点只能绑定一个工具，需手动指定输入参数。通常需要前置一个大模型节点将自然语言解析为工具所需的结构化参数。

### 外部调用

支持将 MCP 服务集成至第三方客户端（Qoder、Codex、Claude Code、Grok Build 等），也可通过 MCP SDK 编码调用。连接时使用 Streamable HTTP 协议，请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。

> **注意**：百炼 MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP 协议。已开通的服务需先取消开通再重新开通以完成协议升级。

### CLI 管理

```bash
bl mcp list                              # 查看已激活的 MCP 服务
bl mcp tools --server <ServerCode>       # 列出可用工具
bl mcp call --target <ServerCode>.<工具>  # 直接调用工具
```

## 限制与注意事项

- **MCP 不能直接在千问 API 调用时接入**，必须集成在智能体或工作流应用中使用。
- **自定义 MCP 不支持访问用户本地资源**（文件、硬件、本地数据库），云端环境无法触达。
- **私有 npm 仓库的 MCP Server 暂不支持部署**，需发布到公共 npm 仓库或改用 SSE/http 连接。
- **npx/uvx 部署的服务不会自动更新版本**，上游包更新后需手动重新部署。
- **函数计算 FC 无固定出口公网 IP**，访问云数据库等远程资源需配置 IP 白名单或 VPC 网络打通。
- **自定义 Skill 仅限当前账号当前业务空间可见**，不支持跨账号共享；如需迁移可通过 API 导出 ZIP 包。
- 调用 MCP 会增加模型的输入/输出 Token 消耗，MCP 返回内容作为上下文传入模型。
- 智能体无法正确调用 MCP 时，优先优化提示词明确意图，或更换更强的推理模型。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)


