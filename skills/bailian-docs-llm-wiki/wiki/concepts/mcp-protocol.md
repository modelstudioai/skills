# MCP 模型上下文协议

MCP（Model Context Protocol，模型上下文协议）是百炼平台用于标准化 Agent 与外部工具、数据源交互方式的协议规范。通过 MCP，开发者可以为 Agent 以统一接口接入搜索、文生图、语音合成等外部能力，而无需为每个工具单独编写适配逻辑。

## 在百炼平台中的使用场景

### Agent Store：发现与集成 MCP 资源

Agent Store 将 MCP 作为独立资源分类进行管理。开发者可在应用管理界面的 **Store → MCP** 分类下浏览可用的 MCP 服务，选择目标组件后直接集成到对应的 Agent 应用中。MCP 与 Skill 并列为 Store 当前支持的两大资源类别。

### Agent 开发：为各类 Agent 接入工具能力

Managed Agent、Flow Agent、Harness Agent 三种开发模式均可使用 MCP 扩展工具调用能力。典型场景包括：

- **Managed Agent**：在托管式智能体中挂载 MCP 工具，运行时由平台调度调用。
- **Flow Agent（智能体应用）**：在智能体应用中配置 MCP，部分官方 MCP（如文生图、文生视频、语音合成）按底层模型调用计费；涉及第三方 API 的 MCP 由第三方收费。
- **工作流应用**：MCP 可作为工作流节点参与编排，费用计入执行路径上的计费节点总和。

### CLI 管理：命令行操作 MCP 服务

百炼 CLI（`bl`）提供一组 MCP 子命令，支持在终端完成服务查询与连接：

| 命令 | 用途 |
|------|------|
| `bl mcp list` | 列出可用的 MCP 服务 |
| `bl mcp get` | 查看指定 MCP 服务的详细信息 |
| `bl mcp tools` | 查看 MCP 服务暴露的工具列表及入参 |
| `bl mcp connect` | 连接到目标 MCP 服务 |

这些命令自 CLI 2.14.0 版本起可用，建议保持 CLI 更新至最新版本以获得完整功能支持。

## 计费要点

MCP 调用费用在不同 Agent 类型中独立计算，需注意以下口径差异：

| Agent 类型 | MCP 计费方式 |
|---|---|
| Managed Agent | 按工具/MCP 标准独立计费（如内置 `web_search` 0.03 元/次），不含在会话运行时费中 |
| Flow Agent（智能体应用） | 官方 MCP 按底层模型调用计费；第三方 API 类 MCP 由第三方收费 |
| Flow Agent（工作流应用） | MCP 节点费用计入该次执行路径的计费节点总和 |

> **注意**：Managed Agent 赠送的 10 小时免费运行时额度**仅抵扣运行时费**，不抵扣 MCP 调用费用。估算成本时需将 MCP 调用量单独核算。

## 关键参数与配置

MCP 的具体接入参数（服务端点、鉴权方式、工具入参 schema 等）因服务而异，需查阅各 MCP 服务的详情文档。通用获取路径：

1. **控制台**：进入 Agent Store → MCP 分类，点击目标服务查看配置说明。
2. **CLI**：执行 `bl mcp get <service-id>` 获取服务详情，`bl mcp tools <service-id>` 查看工具定义与参数 schema。
3. **Connector 联动**：CLI 2.15.0 起新增 `bl connector tools/schema/call` 命令，可查找已授权的连接器实例并执行工具调用，与 MCP 配合使用。

## 注意事项

- MCP 服务的可用列表、版本兼容性及调用配额以 Agent Store 子页面和 CLI 输出的最新信息为准。
- 不同 MCP 服务的地域可用性可能存在差异，集成前请确认目标服务在所需 Region 的支持情况。
- 生产环境部署时，建议对第三方 MCP 的调用延迟、错误率和费用进行监控，避免费用超预期。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [agent development](../guides/agent-development.md)
- [agent billing](../guides/agent-billing.md)
- [changelog group](../guides/changelog-group.md)
- [capabilities](../guides/capabilities.md)


