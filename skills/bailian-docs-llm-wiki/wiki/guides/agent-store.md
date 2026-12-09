# agent store

Agent Store 是阿里云百炼平台的能力市场，为智能体和工作流应用提供可复用的扩展能力。当前包含两大模块：**[MCP（模型上下文协议）](../concepts/mcp-protocol.md)服务**和 **Skill（技能包）**，开发者可通过统一入口发现、开通和集成第三方工具与专业能力，无需为每个外部服务单独编写接口。

## 核心模块

### MCP 服务

MCP 旨在搭建大模型与外部工具之间的标准化信息传递通道。百炼支持两类 MCP 服务：

- **广场 MCP**：平台上架的公开服务，对所有账号可见。其中标记为 **One Key MCP** 的服务无需手动开通，使用 `DASHSCOPE_API_KEY` 即可直接调用，按量后付费；其余广场 MCP 需在控制台手动开通，部分需填写第三方 API Key。详见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。
- **自定义 MCP**：仅当前账号可见，支持三种部署方式——脚本部署（npx/uvx/http）、从 AI 网关导入已有 RESTful API、从阿里云 OpenAPI 导入云产品操作接口。详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。

### Skill 技能包

Skill 是可添加到智能体的能力包，智能体在对话中自动识别匹配任务并调用对应 Skill 处理，无需额外编码。分为官方 Skill（平台预置，如 xlsx 文件处理）和自定义 Skill（上传 ZIP 技能包创建）。自定义 Skill 的 ZIP 包须包含 `SKILL.md` 文件定义元信息，整包不超过 10 MB。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 关键参数与配置

| 配置项 | 说明 |
|---|---|
| **鉴权方式** | One Key MCP 统一使用 `DASHSCOPE_API_KEY`；其他服务可能需要第三方密钥，敏感信息通过 KMS 加密管理 |
| **传输协议** | 已从旧版 SSE 升级为 Streamable HTTP；端点路径 `/mcp` 对应 `streamableHttp`，`/sse` 对应 `sse` |
| **智能体 MCP 上限** | 单个智能体最多同时添加 5 个 MCP 服务 |
| **工作流 MCP 节点** | 每个节点只能绑定一个工具，需手动指定输入输出参数 |
| **自定义部署模式** | 基础模式（按调用时长计费，有冷启动延迟）；极速模式（持续在线，部署+调用双重计费） |
| **Skill description** | 直接影响智能体调用准确率，建议明确输入类型、支持操作、触发关键词和不适用场景 |

## 使用方式

### 平台内集成

1. **智能体应用**：在应用配置中添加 MCP 服务或 Skill，大模型根据对话内容自动判断是否调用。
2. **工作流应用**：拖入 MCP 节点并选择具体工具，通常需前置一个大模型节点将自然语言解析为工具所需的结构化参数。

### 外部调用

- **第三方客户端**：控制台支持一键安装到 Qoder、Codex、Claude Code、Grok Build；Cherry Studio、Cline 等需手动添加 MCP 地址并配置 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 请求头。
- **SDK 集成**：通过 MCP SDK + OpenAI SDK 连接服务端点，获取工具列表后转为 function calling 格式进行多轮调用。示例端点：`https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`。
- **CLI**：`bl mcp list` 查看已激活服务，`bl mcp call --target <名称>.<工具>` 直接调用。

> **注意**：[外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 文档指出协议已从 SSE 升级为 Streamable HTTP，但 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中仍提及"通过 SSE 连接"作为自定义部署选项。实际上两种协议均受支持，新接入建议优先使用 Streamable HTTP。

## 计费概要

| 类别 | 计费规则 |
|---|---|
| One Key MCP | 按量后付费，部分服务提供免费额度（如联网搜索免费 2000 次，超出 29 元/千次） |
| 自定义部署-基础模式 | 调用费率 0.000156 元/秒，无调用不计费 |
| 自定义部署-极速模式 | 部署费率 0.000036 元/秒 + 调用费率 0.000156 元/秒 |
| Skill | 上传和管理不独立计费，调用时按会话运行时费、模型调用费和工具调用费计算 |

## 限制与注意事项

- **本地资源不可达**：云端托管的 MCP 服务无法访问用户本地文件、硬件或本地数据库。需要本地资源的服务应在本地部署。
- **无固定出口 IP**：自定义 MCP 托管在函数计算 FC，访问远程数据库等资源需配置 IP 白名单或 VPC 网络打通。
- **版本不自动更新**：通过 npx/uvx 部署的自定义 MCP 服务，上游版本更新后需手动重新部署。官方 Skill 则自动使用最新版本。
- **私有 npm 仓库不支持**：自定义脚本部署要求包发布到公共 npm/PyPI 仓库，私有仓库需改用 http 连接方式。
- **自定义 Skill 不跨账号共享**：仅当前业务空间可见，如需迁移可通过 API 导出 ZIP 包后在目标账号重新上传。
- **联网搜索限流**：15 QPS，主账号与 RAM 子账号共享限额。

## 来源文档

- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)


