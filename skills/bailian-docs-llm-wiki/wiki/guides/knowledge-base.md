# knowledge base

知识库（Knowledge Base）是百炼平台实现[检索增强生成](../concepts/rag.md)（RAG）的核心基础设施，用于结构化组织、索引和检索企业私有文档、表格、图片及音视频等多模态数据。它通过解析、切片、向量化与索引构建，将原始内容转化为可被大模型精准调用的知识单元，并支持通过检索服务或问答服务对外提供语义搜索与自然语言回答能力。

## 支持的模型/功能

- **知识库类型**：支持文档搜索、数据查询、图片问答、音视频搜索四类，分别适配非结构化文本、结构化表格、图像及音视频内容。其中文档搜索为最常用类型，支持向量+关键词混合检索 [原文标题](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)。
- **核心功能**：
  - **Wiki 与本体知识图谱**：仅旗舰版支持，由大模型自动生成主题化 Wiki Page 并构建关联图谱，适用于知识门户、产品售前等需主题理解的场景 [原文标题](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)。
  - **多轮智能检索**：基于 ReAct 框架自动进行意图识别、Query 改写与知识库路由，适用于复杂、模糊或多库综合问题 [原文标题](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)。
  - **自动打标**：利用知识问答服务对单文档切片进行批量标签抽取，实现入库即打标，解决人工标注效率低、口径不一的问题 [原文标题](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md)。

> **注意**：文档 20 和文档 28 均描述 Wiki 功能，但文档 20 明确指出“Wiki 仅在旗舰版知识库中提供”，而文档 28 的“核心概念”节未强调此限制，应以文档 20 为准。

## 关键参数

- **切片配置**：最大分段长度范围为 10–6000 token，默认 600；切片方式（智能切分/按标题/按正则等）在导入时配置且创建后不可更改 [原文标题](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)。
- **检索参数**：
  - `初步向量检索 TopK` / `初步关键词检索 TopK`：取值范围均为 1–100，控制初筛阶段召回数量；
  - `最大召回数量`：最终返回切片数，范围 1–20（问答服务上限）；
  - `相似度阈值`：0.01–1.0，用于过滤低分切片；
  - `标签过滤`：支持按字符串标签精确限定检索范围。
- **模型选择**：
  - 向量模型：默认 `qwen3.7-text-embedding`，另可选 `text-embedding-v4`；
  - 排序模型（Rerank）：纯文本推荐 `qwen3-rerank` 系列，多模态推荐 `qwen3-vl-rerank`；
  - 生成模型：问答服务默认 `qwen3.8-max`，支持按需切换。

## 使用方式

- **控制台快速验证**：通过 Playground 入口选择知识库，直接输入问题测试检索与问答效果，支持模型切换与引用高亮 [原文标题](../../raw/application-user-guide/knowledge-base/playground.md)。
- **API 集成**：
  - **底层检索**：调用 `/api/v1/indices/rag/index/retrieve`，需传 `index_id` 和 `query`，返回原始切片；
  - **应用级检索**：调用 `/api/v1/indices/knowledge/search`，需传已发布的 `agent_id`，检索策略由服务配置驱动；
  - **流式问答**：调用 `/api/v2/apps/knowledge/chat`，返回 SSE 流式响应。
- **CLI 与 SDK**：使用 `bailian-cli` 命令（如 `bl knowledge search`）进行本地调试；生产环境推荐使用官方 SDK 调用 [原文标题](../../raw/application-user-guide/knowledge-base/integration/cli.md)。
- **第三方平台接入**：支持 Dify、Coze、n8n、LangChain 等，均基于 DashScope REST API 实现，例如 LangChain 中可封装 `DashScopeRetriever` 类 [原文标题](../../raw/application-user-guide/knowledge-base/integration/third-party.md)。

## 限制和注意事项

- **地域与权限**：知识库功能在中国站仅支持华北2（北京），国际站仅支持新加坡；子账号需具备 `AliyunBailianDataFullAccess` 权限并加入对应业务空间 [原文标题](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。
- **容量限制**：
  - 单知识库最多 100,000 文档；
  - PDF 单文件上限 150 MB 或 1000 页；
  - 音视频知识库：标准版最多 10 个文件，旗舰版无限制；
  - 切片内容长度上限 6000 字，标题上限 50 字。
- **关键约束**：
  - Metadata 抽取必须在创建知识库时配置，创建后无法补配；
  - 切片方式与最大分段长度在导入数据时确定，不可修改；
  - 标签仅支持中文、英文字母、数字、下划线 `_`、中划线 `-`，单个标签最多 64 字符；
  - 自动打标受限于问答服务最大召回数量（20），切片数超 20 的文档需拆分或分批处理。
- **安全与合规**：启用“防泄漏”参数可防止知识库原文被直接复制输出；启用“拒答”可在检索不足时返回预设话术，避免幻觉回答。

## 来源文档

- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)


