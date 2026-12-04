# openai compatible agents api

百炼平台提供兼容 OpenAI 风格的 Agents API，用于以编程方式创建和管理智能体（Agent）、会话（Session）、运行环境（Environment）及密钥库（Vault）等资源。该接口体系遵循 OpenAI 兼容规范，开发者可使用熟悉的请求格式与百炼平台的 Agent 能力进行交互。完整的接口索引参见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 接口资源概览

Agents API 按资源类型划分为以下模块：

| 资源 | 说明 |
|------|------|
| **Agents** | 智能体的创建、查询、更新与删除 |
| **Sessions** | 会话管理，维护多轮对话上下文 |
| **Environments** | 运行环境配置与管理 |
| **Vaults** | 密钥/凭据的安全存储与访问 |

各资源的详细接口定义可在 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 的子页面中查阅。

## 认证

调用 Agents API 前需完成身份认证。认证方式与百炼平台其他 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)一致，使用 API Key 进行鉴权。具体认证流程请参考原始文档中的「认证」章节。

## 快速开始

1. **获取 API Key**：在百炼控制台创建并获取 API Key。
2. **设置 Base URL**：将请求地址指向百炼平台的 OpenAI 兼容端点。
3. **发起请求**：按照 OpenAI SDK 或 HTTP 请求格式调用对应的 Agents / Sessions 等资源接口。

详细的端到端示例见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 中的「快速开始」部分。

## 关键参数

由于原始文档为索引页，各资源接口的具体请求参数、响应结构需参阅对应子文档：

- **Agents 接口**：涉及 agent 名称、模型选择、工具配置等参数。
- **Sessions 接口**：涉及 session ID、消息列表、上下文窗口等参数。
- **Environments 接口**：涉及运行时环境变量、依赖配置等参数。
- **Vaults 接口**：涉及密钥名称、加密存储策略等参数。

> **注意**：原始文档为接口索引页，未包含各资源的具体参数定义和请求示例。开发时请务必进入对应子页面获取完整的参数说明与约束条件。

## 错误处理

Agents API 定义了统一的错误码体系，调用失败时会返回结构化的错误响应。错误码列表及含义详见原始文档中的「错误码」章节。建议在集成时实现完善的错误重试与日志记录逻辑。

## 限制和注意事项

- 该 API 为 **OpenAI 兼容**接口，并非 OpenAI 官方 API；部分高级特性或参数可能存在差异，请以百炼文档为准。
- 使用前需确保已开通百炼平台相关服务并完成实名认证。
- 各资源的速率限制、配额及计费规则请参照平台最新公告。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)


