# agent context knowledge base

阿里云百炼 Knowledge（原 RAG）提供从数据接入到知识服务的一体化能力，支持文档、表格、图片及音视频等多种数据源的自动解析、切片、向量化与索引构建。通过控制台或 API，开发者可实现多路召回检索、基于大模型的流式问答以及 Wiki 主题知识组织，将私有知识与前沿大模型高效连接。

## 核心功能与知识库类型

Knowledge 平台根据数据类型和检索需求，提供四种主要知识库类型，每种类型对应不同的处理链路和应用场景：

| 知识库类型 | 适用数据格式 | 检索/查询方式 | 典型场景 |
| :--- | :--- | :--- | :--- |
| **文档搜索** | PDF, Word, Markdown, HTML, Excel | 向量 + 关键词混合检索 | 产品手册、合同模板、内部 Wiki |
| **数据查询** | CSV, Excel, RDS 表格 | 自然语言转 SQL (NL2SQL) | 订单数据、库存报表分析 |
| **图片问答** | 商品图, 设计稿, 海报 | 多模态 Embedding / 以图搜图 | 视觉搜索、图文问答 |
| **音视频搜索** | 会议录屏, 培训课程 | 语音转文本后片段定位 | 视频内容检索、会议纪要 |

对于**文档搜索**类知识库，进一步细分为“基础文档问答”、“视觉理解（富文本文档）”和“极速问答”三种使用场景。旗舰版文档知识库还支持开启 **Wiki 与本体知识图谱**，系统利用大模型提取摘要、实体和概念，生成可阅读、可检索的主题知识页面（Wiki Page），适合需要主题理解和关联知识召回的场景 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md)。

> **注意**：Wiki 不替代原有的切片与向量索引。对于合同条款、错误码等需要严格核对原文的问题，建议同时使用切片检索并查看来源文档，不要仅依赖模型生成的 Wiki 内容。

## 关键参数配置

在创建知识库和配置检索/问答服务时，以下参数对最终效果有决定性影响：

### 1. 切片与向量化
*   **切片方式**：支持智能切分（默认）、按长度、按页、按标题、按正则、按符号切分。不同场景推荐不同策略，如 FAQ 文档推荐按长度切分（256 token），长篇报告推荐智能切分（2048 token） [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。
*   **最大分段长度**：取值范围 10–6000 token，默认值为 600。
*   **向量模型**：默认使用 `qwen3.7-text-embedding`，也可选择 `text-embedding-v4`。
*   **重要限制**：切片方式和最大分段长度在导入数据时配置，**创建后不可更改**。如需调整，需重新创建知识库或重新导入数据。

### 2. 检索服务参数
*   **Top-K**：初步向量检索和关键词检索的 TopK 范围均为 1–200，默认值通常为 100。
*   **混排模型（Rerank）**：支持 `qwen3.7-text-rerank`（默认）、`qwen3-rerank` 等。开启后可对多知识库结果统一排序，提升相关性。
*   **相似度阈值**：范围 0.01–1.0，用于过滤低分切片。值越高结果越精确，但可能遗漏相关内容。
*   **知识库路由**：开启后系统依据意图自动判断查询哪些知识库，无需全部检索，但会产生额外的模型调用费用。

### 3. 问答服务参数
*   **生成模型**：支持 Qwen 系列多模态模型，如 `qwen3.8-max`, `qwen3.7-plus` 等。
*   **检索模式**：
    *   **极速模式**：单轮直接检索，延迟最低，适合简单事实性问题。
    *   **多轮智能模式**：模型驱动多轮规划搜索，自动改写查询，适合复杂推理问题。
*   **提示词**：最多 50000 字符，用于指导模型回答风格和行为。

## 使用方式与集成

开发者可以通过多种渠道接入 Knowledge 服务：

### 1. REST API
所有检索与问答能力通过 DashScope API 提供，服务地址为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。鉴权方式为 `Authorization: Bearer <API-Key>`。
*   **底层检索**：`POST /api/v1/indices/rag/index/retrieve`，直接指定 `index_id`，返回原始切片，不做重排。
*   **应用级检索**：`POST /api/v1/indices/knowledge/search`，传入 `agent_id`（检索服务 ID），由服务端配置驱动多库联合检索和重排。
*   **流式问答**：`POST /api/v2/apps/knowledge/chat`，返回 SSE 事件流，包含带引用的自然语言回答 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md)。

### 2. CLI 命令行
使用阿里云百炼 CLI (`bailian-cli`) 可在终端直接调试：
```bash
bl knowledge search --query "查询内容" --agent-id <检索服务ID>
bl knowledge chat --message "提问内容" --agent-id <问答服务ID>
```
> **注意**：CLI 2.5.0 起不再提供按知识库 ID 直接检索的 `bl knowledge retrieve` 命令，请改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`。

### 3. MCP Server 与 Agent Skill
*   **MCP Server**：支持 Qoder、Claude Code、Codex 等 AI 编码助手通过 MCP 协议直接调用外部工具进行知识检索。
*   **Agent Skill**：可通过 `npx skills add aliyun/alibabacloud-aiops-skills` 安装技能包，使 AI Agent 具备知识库访问能力。

### 4. 第三方平台接入
支持接入 Dify、Coze、n8n、LangChain 等平台。通常通过配置外部知识库 Endpoint 或使用自定义 Retriever 实现。例如在 LangChain 中，可封装 HTTP 请求调用 DashScope 检索接口 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md)。

## 限制与注意事项

### 容量限制
*   **文件上传**：单次最多上传 50 个文件；单个文档不超过 150 MB 或 1000 页；单个图片不超过 20 MB。
*   **知识库规模**：单知识库最多包含 100,000 篇文档；单业务空间下知识库数量无限制，但账号总业务空间数上限为 30。
*   **服务绑定**：单个检索或问答服务最多绑定 15 个知识库。

### 地域与支持
*   **地域限制**：知识库相关功能在中国站仅支持**华北2（北京）**地域，在国际站仅支持**新加坡**地域。其他地域（如德国法兰克福）不支持知识库功能 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。
*   **版本差异**：标准版适合快速实验，共享计算资源；旗舰版支持更高 QPS、灵活配置 RCU 以及 Wiki 功能。

### 计费说明
*   **免费额度**：首次登录控制台自动开通服务并发放 720 小时免费额度。
*   **按量付费**：超出免费额度后，标准版按 0.03 元/小时计费，旗舰版按 0.2 元/RCU/小时计费。此外，Wiki 生成、Query 改写、知识库路由等涉及大模型调用的功能，会按实际输入/输出 Token 产生额外费用。

### 最佳实践建议
*   **评估基线**：优化前建议构造至少 100 条测试用例（覆盖事实型、比较型、教程型等），运行基线测试以量化效果 [原文标题](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md)。
*   **数据质量**：优先使用 Markdown 格式；确保标题层次分明；避免复杂合并单元格表格；统一术语表述以减少歧义。
*   **监控审计**：开启日志服务（SLS）监控，记录 `request_id`、`latency`、`response_status_code` 等字段，便于排查慢查询和错误调用。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [应用集成](../../raw/application-user-guide/agent-context/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/agent-context/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)


