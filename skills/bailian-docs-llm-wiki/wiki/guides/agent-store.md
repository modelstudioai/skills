# agent store

Agent Store 是百炼平台应用用户指南中的资源目录模块，用于集中管理和发现可复用的 Agent 能力组件。当前 Store 包含 MCP（Model Context Protocol）和 Skill 两大类别，开发者可通过该模块为 Agent 集成外部工具协议与技能扩展。详细分类结构参见 [Store](../../raw/application-user-guide/agent-store.md)。

## 支持的功能模块

根据 [Store](../../raw/application-user-guide/agent-store.md) 的目录结构，Agent Store 目前提供以下两类资源：

| 模块 | 说明 | 文档路径 |
|------|------|----------|
| **MCP** | Model Context Protocol，模型上下文协议相关资源，用于标准化 Agent 与外部工具/数据源的交互方式 | `agent-store/model-context-protocol.md` |
| **Skill** | 技能组件，为 Agent 提供可插拔的能力扩展 | `agent-store/skill.md` |

## 使用方式

1. 在百炼平台的应用管理界面中进入 **Store** 模块。
2. 按需浏览 **MCP** 或 **Skill** 分类下的可用资源。
3. 选择目标组件并集成到对应的 Agent 应用中。

> **注意**：原始文档 [Store](../../raw/application-user-guide/agent-store.md) 仅提供了目录索引，MCP 和 Skill 的具体配置参数、接入流程及限制条件需参阅各自的子页面文档（`model-context-protocol.md` 与 `skill.md`）。本页面不包含这些子页面的详细内容，建议开发者直接查阅对应子文档获取完整技术规格。

## 限制和注意事项

- Agent Store 当前仅列出 MCP 与 Skill 两个分类，其他类型的资源（如插件、模板等）尚未在该目录下体现，后续可能随平台迭代扩展。
- MCP 与 Skill 的具体可用列表、版本兼容性及调用配额等信息依赖子页面文档，请以各子页面的最新内容为准。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md)


