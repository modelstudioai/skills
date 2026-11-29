# knowledge base

知识库（Knowledge Base）是百炼平台 RAG 能力的核心载体，用于组织、索引和检索企业私有文档与结构化数据。它将原始内容经解析、切片、向量化后构建可检索的语义索引，并支持通过检索服务或问答服务对外提供能力。知识库类型覆盖文档、数据、图片、音视频四类，适用于从条款查询到多模态问答的广泛场景。

## 支持的模型/功能

- **知识库类型**：支持四种类型，对应不同数据形态与检索逻辑：
  - **文档搜索**：处理 PDF/DOCX/MD 等非结构化文档，采用向量 + 关键词混合检索；[创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)中明确列出其适用数据与场景。
  - **数据查询**：对接 CSV/Excel/RDS 表格，通过 NL2SQL 实现自然语言查表。
  - **图片问答**：基于多模态 Embedding，支持图文混排文档与商品图检索。
  - **音视频搜索**：通过语音转写与时间戳定位实现内容片段检索。

- **核心功能**：
  - **Wiki 与本体知识图谱**：仅旗舰版支持，由大模型自动生成主题化 Wiki Page 并构建关联图谱，与传统切片检索并行存在、互为补充；该能力在[Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)中有完整说明。
  - **Query 改写**：在多轮对话中自动补全用户不完整输入（如将“手机X1”改写为“请提供产品库中所有在售版本的手机X1及其参数信息”），显著提升召回率；启用方式见[Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)。
  - **标签过滤与 Metadata 抽取**：支持按业务标签（如 `产品_阿里云百炼`）或结构化元数据（如 `作者`、`发布日期`）精准缩小检索范围。

> **注意**：文档 2 中说明“控制台已不再提供‘图文并茂回复’场景入口”，但文档 28 的“关键术语”表格仍将“视觉理解（富文本文档）”列为使用场景之一。该场景实际已弃用，开发者应以控制台当前可用选项为准，避免依赖过时配置。

## 关键参数

| 参数 | 取值范围 | 说明 | 配置位置 |
|------|----------|------|-----------|
| **最大分段长度** | 10–6000 token | 决定切片粒度，默认 600；过小导致上下文断裂，过大降低召回精度 | [导入数据](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) → 索引设置 |
| **初步向量/关键词 TopK** | 1–100 | 向量与关键词双路召回的初始数量，影响后续重排质量 | [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) 或 [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) 的知识库独立配置 |
| **相似度阈值** | 0.01–1.0 | 过滤低分切片，值越高结果越精确但可能漏召 | 同上 |
| **最大召回数量** | 1–20 | 最终返回给模型的切片数上限（问答服务）或展示数（检索服务） | 同上；注意此值直接影响生成质量与成本 |
| **混排模型** | `qwen3-rerank` / `qwen3-vl-rerank` / 不使用 | 对多知识库结果统一精排，纯文本选 `qwen3-rerank`，多模态选 `qwen3-vl-rerank` | [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) 全局配置 |

## 使用方式

- **控制台快速验证**：通过 [Playground](../../raw/application-user-guide/knowledge-base/playground.md) 选择知识库，切换“知识问答”或“知识检索”模式，实时调试效果。
- **服务化集成**：
  - **知识检索服务**：绑定多个知识库，配置权重、混排模型与标签过滤，发布后通过 `/api/v1/indices/knowledge/search` 接口调用（需传 `agent_id`）。
  - **知识问答服务**：在检索基础上叠加大模型生成，支持流式响应 `/api/v2/apps/knowledge/chat`，可启用拒答、防泄漏等生成控制。
- **API 直接调用**：对单知识库进行底层检索，使用 `/api/v1/indices/rag/index/retrieve`（需传 `index_id`），适用于需绕过混排或定制路由的场景。
- **CLI 与 Agent 集成**：`bl knowledge search` 命令调用已发布检索服务；AgentScope 等框架可通过自定义中间件接入 [知识检索 API](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)，实现 static 注入或 agentic 自主调用。

## 限制和注意事项

- **容量限制**：
  - 单知识库最多 100,000 文档；单文件上限：PDF/DOCX ≤ 150 MB 或 1000 页，图片 ≤ 20 MB，音视频 ≤ 512 MB。
  - 切片最大长度 6000 字符，标题 ≤ 50 字；知识库名称 ≤ 20 字，描述 ≤ 200 字。
  - API 批量操作有严格上限：如批量删除切片限 10 个，详见[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)。

- **地域与权限**：
  - 知识库功能仅在中国站（华北2 北京）和国际站（新加坡）可用，其他地域不支持。
  - 子账号需被授予 `AliyunBailianDataFullAccess` 策略并加入对应业务空间，否则无法调用 API。

- **关键注意事项**：
  - **切片与向量化配置不可变**：切片方式、最大分段长度、向量模型等均在知识库创建或导入时确定，创建后无法修改；若需调整，必须新建知识库并重新导入。
  - **Metadata 抽取不可补配**：开启 Metadata 抽取必须在创建知识库时完成，知识库创建后无法追加；需提前规划字段（最多 5 个），命名仅支持英文与下划线。
  - **Wiki 与切片检索互补而非替代**：Wiki Page 是模型生成的主题摘要，适合概念理解；合同条款、错误码等需严格核对原文的场景，必须结合切片检索查看来源文档。

## 来源文档

- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)


