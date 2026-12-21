---
source_url: https://help.aliyun.com/zh/model-studio/rag/integration
---

# 将知识库接入应用

从 API、命令行、智能体工具和第三方框架中选择知识库接入方式。

直接检索一个知识库时使用知识库 ID。调用已发布的检索或问答服务时，使用对应的服务 ID。

| 任务 | 相关文档 |
| --- | --- |
| 用 API Key 和业务空间 ID，从后端建库、检索或更新 | [知识库 API 指南](integration/rag-knowledge-base-api-guide.md) → [检索与问答](../../../application-api-reference/rag-api/knowledge.md) |
| 在终端或脚本中调用已发布服务 | [命令行工具](integration/cli.md) |
| 在 Qoder 或 Claude Code 中安装 Skill | [智能体 Skill](integration/agent-cli.md) |
| 连接 MCP 客户端、百炼智能体或工作流 | [MCP 与百炼应用](integration/channels.md) |
| 配置 Dify、Coze、n8n 或 LangChain | [第三方平台](integration/third-party.md) |
| 给 AgentScope 添加知识库中间件 | [AgentScope](integration/knowledge-as-memory.md) |
| 维护已有的 AccessKey 签名调用 | [OpenAPI SDK 示例](../../../_short/rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md) → [知识库](../../../_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) |

如需按员工权限访问文档，先在[业务服务端传入身份](best-practices/acl-best-practice.md#h-aclbp-backend)，再核对返回的来源和引用。
