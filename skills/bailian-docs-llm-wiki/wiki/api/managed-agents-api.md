# managed agents api

Managed Agent API 是百炼平台提供的托管式智能体服务接口，允许开发者通过 RESTful API 创建、管理和运行 AI Agent。该 API 覆盖了从 Agent 定义、会话管理到技能编排、持久化记忆等完整的智能体生命周期管理能力。

## 核心功能模块

根据 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 的文档结构，该服务包含以下核心模块：

| 模块 | 说明 |
|------|------|
| **Agent** | 智能体的创建、配置与管理 |
| **Dynamic Workflow** | 动态工作流编排，支持多步骤任务串联 |
| **Session and Event** | 会话与事件管理，维护对话上下文 |
| **Environment** | 运行环境配置 |
| **File** | 文件上传与管理 |
| **Memory Store** | 持久化记忆存储，支持长期知识积累 |
| **Skill** | 技能注册与调用 |
| **Vault / Credential** | 密钥与凭证的安全管理 |
| **Deployment** | Agent 部署管理 |
| **Webhook** | 事件回调通知 |
| **Usage** | 用量统计与查询 |

## 使用方式

### 认证

调用 Managed Agent API 前需完成身份认证。详细的认证流程参见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的认证章节（`managed-agents-api-authentication`）。

### 快速开始

建议开发者按照以下步骤接入：

1. **阅读概览** — 了解整体架构与核心概念
2. **完成认证** — 获取 API 访问凭证
3. **创建 Agent** — 通过 Agent API 定义智能体
4. **发起会话** — 通过 Session API 与 Agent 交互
5. **扩展能力** — 按需接入 Skill、Memory Store、File 等模块

### 关键资源关系

```
Agent
 ├── Environment（运行环境）
 ├── Skill（技能集）
 ├── Memory Store（记忆存储）
 ├── Vault → Credential（凭证链）
 └── Deployment（部署实例）
       └── Session → Event（会话与事件流）
             └── Webhook（异步回调）
```

## 限制和注意事项

- 各模块的详细参数规格、请求/响应格式及错误码，请查阅 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 对应的子文档。
- Dynamic Workflow 支持动态编排，具体的节点类型和执行语义需参考 `dynamic-workflow-api` 子文档。
- Vault 与 Credential 模块用于安全管理第三方服务的访问凭证，避免在代码中硬编码敏感信息。

> **注意**：当前原始文档为目录索引页，各子模块的具体参数限制、速率配额及计费规则需进入对应子文档确认。如子文档间存在版本差异，以最新发布的 API 版本为准。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)


