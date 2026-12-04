# get started with agents

本页整理百炼平台应用用户指南中 Agent 服务的入门内容。根据 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)，该章节是 Agent 相关文档的入口，正文以导航形式指向下级文档《Agent 服务概览》（`get-started-with-agents/agent-overview.md`）。开发者应从该入口进入，再按概览 → 配置 → 调用的顺序阅读后续文档。

> **注意**：当前收录的 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 仅包含一条目录链接，未提供模型清单、参数定义、代码示例或配额说明。下文中标注为"待确认"的内容不得作为实现依据，需以下级文档和控制台实际界面为准。

## 文档入口与结构

| 层级 | 文档 | 路径 | 作用 |
| --- | --- | --- | --- |
| 入口 | 开始使用 | `application-user-guide/get-started-with-agents.md` | Agent 服务文档导航 |
| 下级 | Agent 服务概览 | `get-started-with-agents/agent-overview.md` | 服务能力与概念说明（未收录） |

原始入口见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。该文档本身不含操作步骤，属于章节索引页。

## 支持的模型与功能

待确认。入口文档未列出可用模型、Agent 类型（如单 Agent / 多 Agent 编排）或内置工具能力。建议在《Agent 服务概览》中核对以下信息后再做技术选型：

- 可选基础模型及其版本、上下文长度；
- 是否支持工具调用（Function Calling）、知识库检索、插件；
- 是否支持流式输出与多轮会话状态托管。

## 关键参数

待确认。入口文档未给出任何请求参数或配置字段。集成前至少需要明确：

- Agent / 应用标识（如 `app_id` 或 `agent_id`）的获取方式；
- 鉴权方式（API Key 的创建与传递位置）；
- 会话标识（如 `session_id`）与历史消息的管理责任方（平台侧或调用方）；
- 输入输出结构体与流式事件格式。

## 使用方式

在缺少具体接口定义的情况下，建议按以下顺序推进：

1. 阅读 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 指向的《Agent 服务概览》，确认服务边界与适用场景。
2. 在百炼控制台完成 Agent 创建与基础配置，记录应用标识。
3. 创建并保存 API Key，通过环境变量注入，避免硬编码。
4. 先用控制台调试面板验证提示词与工具链路，再接入 SDK / HTTP 接口。
5. 补充超时、重试与错误码处理，并对流式响应做断连兜底。

## 限制与注意事项

- **文档完整性**：本页依据的原始文档为导航页，信息密度低；不要把本页的推断项当作平台承诺。
- **版本漂移**：Agent 相关能力迭代较快，模型列表与参数以控制台与最新 API 文档为准。
- **凭据安全**：API Key 不应出现在前端代码或客户端包体中，应由服务端代理调用。
- **可观测性**：建议在调用侧记录请求 ID，便于对照平台日志排查工具调用失败与超时问题。

> **注意**：若后续补充的《Agent 服务概览》与本页描述不一致，应以概览文档为准，并同步更新本页的"待确认"条目。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


