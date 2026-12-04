# managed agents api

Managed Agent API 是百炼平台提供的托管式智能体服务接口，允许开发者通过 API 创建、管理和运行具备工具调用、动态工作流、记忆存储等能力的 Agent。该 API 覆盖了从 Agent 定义到部署运行的完整生命周期，支持会话管理、文件处理、技能编排和凭证管理等核心功能。

## 核心功能模块

根据 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 的文档结构，该服务包含以下主要模块：

| 模块 | 说明 |
|------|------|
| **Agent** | 智能体的创建、配置与管理 |
| **Dynamic Workflow** | 动态工作流编排，支持多步骤任务执行 |
| **Session and Event** | 会话与事件管理，维护对话上下文 |
| **Environment** | 运行环境配置 |
| **File** | 文件上传与处理 |
| **Memory Store** | 持久化记忆存储，支持跨会话知识保留 |
| **Skill** | 技能定义与注册，扩展 Agent 能力 |
| **Vault / Credential** | 密钥与凭证的安全管理 |
| **Deployment** | Agent 部署与发布 |
| **Webhook** | 事件回调通知 |
| **Usage** | 用量统计与查询 |

## 认证方式

调用 Managed Agent API 前需完成身份认证。具体的认证机制和密钥获取方式参见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的认证（Authentication）章节。通常使用百炼平台的 API Key 进行请求签名。

## 快速开始

1. **获取 API Key**：在百炼控制台创建并获取访问凭证。
2. **创建 Agent**：通过 Agent API 定义智能体的模型、技能和工具配置。
3. **发起会话**：通过 Session API 创建会话并发送用户消息。
4. **处理响应**：接收 Agent 的回复及事件流，处理工具调用结果。

详细的接入流程和代码示例可参考 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的快速开始（Quickstart）部分。

## 关键参数与概念

- **Agent**：核心实体，绑定模型、技能和工作流配置。
- **Session**：一次交互会话，包含多轮 Event（用户消息、Agent 回复、工具调用等）。
- **Skill**：可复用的能力单元，Agent 通过技能调用外部工具或服务。
- **Memory Store**：为 Agent 提供长期记忆能力，支持知识的存取与检索。
- **Credential / Vault**：安全管理第三方服务的访问凭证，避免明文暴露。
- **Deployment**：将配置好的 Agent 发布为可调用的服务端点。

## 限制和注意事项

> **注意**：原始文档为目录索引页，各模块的详细参数限制、速率限制和配额信息需查阅对应子页面。开发时请以各子模块文档中的具体约束为准。

- 使用前务必完成认证配置，未认证请求将返回错误码，具体错误码列表见错误码（Errors）章节。
- Webhook 回调需确保接收端点的可用性和安全性。
- Memory Store 和 File 模块涉及数据存储，注意数据生命周期和清理策略。
- Dynamic Workflow 的执行可能涉及多步异步操作，建议结合 Session Event 机制跟踪执行状态。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)



