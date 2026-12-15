# agent context knowledge base

阿里云百炼 Agent Context Knowledge Base（原 RAG）提供从数据接入、解析切片、向量化索引到多路召回检索与流式问答的一体化知识服务。开发者可通过控制台或 API 将私有文档、结构化数据及多媒体内容转化为大模型可理解的知识源，支持标准版与旗舰版两种模式，满足快速验证至企业级高并发场景的需求。

## 核心功能与知识库类型

Knowledge Base 根据数据类型和检索需求划分为四种主要知识库类型，不同版本在功能上存在差异：

| 知识库类型 | 适用数据 | 检索方式 | 典型场景 |
| :--- | :--- | :--- | :--- |
| **文档搜索** | PDF, Word, Markdown, HTML, Excel | 向量 + 关键词混合 | 产品手册、内部 Wiki、合同模板 |
| **数据查询** | CSV, Excel, RDS 表格 | 自然语言转 SQL (NL2SQL) | 订单数据、库存报表分析 |
| **图片问答** | 商品图, 设计稿 | 多模态 Embedding | 以图搜图、视觉问答 |
| **音视频搜索** | 会议录屏, 培训课程 | 语音转文本 + 片段定位 | 视频内容检索、培训资料查询 |

> **注意**：
> *   **Wiki 能力限制**：仅**旗舰版**文档知识库支持开启 Wiki 与本体知识图谱功能，标准版不包含此能力。Wiki 生成的页面参与独立索引检索，但不替代原有的切片向量索引 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md)。
> *   **地域限制**：知识库相关功能在中国站仅支持**华北2（北京）**地域，在国际站仅支持**新加坡**地域 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

## 关键参数配置

### 1. 切片与向量化策略
切片决定了检索的最小单元，向量化决定语义匹配精度。这些配置在导入数据时确定，**创建后不可更改**。

*   **切片方式**：支持智能切分（默认）、按长度、按页、按标题、按正则、按符号切分。
    *   *建议*：FAQ 文档推荐“按长度切分”（256 token）；长篇报告推荐“智能切分”（2048 token） [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。
*   **最大分段长度**：默认 600 token，取值范围 10–6000。
*   **向量模型**：默认使用 `qwen3.7-text-embedding`，也可选择 `text-embedding-v4`。

### 2. 检索服务参数
在创建知识检索服务时，可配置全局及单库参数以优化召回效果：

*   **Top-K**：最终返回的切片数量，常用值 3–10，最大支持 20。
*   **相似度阈值**：范围 0.01–1.0，用于过滤低相关性结果。
*   **混排模型（Rerank）**：支持 `qwen3.7-text-rerank`（默认）、`qwen3-rerank` 等，用于对多路召回结果进行二次排序。
*   **Query 改写**：开启后可自动优化用户输入，提升多轮对话中的检索准确率。

### 3. 问答生成参数
*   **模型选择**：支持 Qwen 系列多模态模型（如 qwen3.8-max, qwen3.7-plus）。
*   **提示词（Prompt）**：最多 50,000 字符，用于指导回答风格和行为。
*   **生成控制**：支持文件预解析、拒答机制、防泄漏检测及引用标注开关。

## 使用方式与集成

### 1. API 调用
通过 DashScope HTTP 接口或 SDK 进行集成。鉴权使用 `Authorization: Bearer <API-Key>`。

*   **底层检索**：直接指定知识库 ID，返回原始切片，无重排。
    ```bash
    POST /api/v1/indices/rag/index/retrieve
    Body: { "index_id": "<ID>", "query": "...", "top_k": 5 }
    ```
*   **应用级检索**：通过已发布的检索服务 ID (`agent_id`) 调用，自动执行路由、混排等复杂策略。
    ```bash
    POST /api/v1/indices/knowledge/search
    Body: { "agent_id": "<Service_ID>", "query": "..." }
    ```
*   **流式问答**：结合检索与大模型生成，返回 SSE 事件流。
    ```bash
    POST /api/v2/apps/knowledge/chat
    ```

### 2. CLI 工具
使用阿里云百炼 CLI (`bailian-cli`) 可在终端快速调试。
*   **命令变更注意**：CLI 2.5.0 起移除了 `bl knowledge retrieve`（按知识库 ID 直接检索），请改用 `bl knowledge search --agent-id <检索服务ID>` [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md)。

### 3. 其他集成渠道
*   **MCP Server**：支持 Claude Code, Qoder 等 AI 编码助手直接调用知识库工具。
*   **第三方平台**：可通过 External Knowledge 插件接入 Dify，或通过自定义插件/API 节点接入 Coze, n8n, LangChain [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md)。

## 限制与注意事项

### 容量限制
*   **文件上传**：单次最多上传 50 个文件；单个文档不超过 150 MB 或 1000 页；单个图片不超过 20 MB。
*   **知识库规模**：单知识库最多包含 100,000 篇文档；单账号下业务空间上限为 20 个。
*   **服务绑定**：单个检索或问答服务最多绑定 15 个知识库。

### 计费与资源
*   **版本差异**：
    *   **标准版**：0.03 元/小时，共享计算资源，适合实验与低并发场景。
    *   **旗舰版**：0.2 元/RCU/小时，独享计算资源，支持更高 QPS 和灵活配置，且包含 Wiki 功能。
*   **Token 消耗**：Wiki 生成、Query 改写、知识库路由及大模型回答均会产生 Token 费用。

### 最佳实践建议
*   **数据同步**：对于 OSS、飞书、钉钉等外部数据源，建议配置定时同步规则（一分钟/一小时/一天），注意高频同步可能消耗 API 配额 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md)。
*   **效果优化**：若召回不准，优先检查切片策略是否合理，其次启用 Query 改写和标签过滤。对于需要严格核对原文的场景（如合同条款），建议同时保留切片检索并查看来源文档，不要仅依赖 Wiki 生成的摘要 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [应用集成](../../raw/application-user-guide/agent-context/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/agent-context/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)


