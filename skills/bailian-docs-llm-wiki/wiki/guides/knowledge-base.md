# knowledge base

百炼知识库（Knowledge，原 RAG）是托管式检索增强生成服务，将文档解析、切片、向量化、索引与检索封装为平台能力，对外提供知识检索和知识问答两类服务。开发者通过控制台或 API 创建知识库并导入数据，再通过 REST API、MCP、CLI、Agent Skill 等渠道接入自有应用或 Agent 框架。完整处理链路为：解析 → 切片 → 向量化 → 索引 → 检索 → 重排 → 生成，详见[核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)。

## 知识库类型与版本

创建时需选择类型，不同类型对应不同数据与检索方式（见[创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)）：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**类型需进一步选择使用场景：基础文档问答、视觉理解（富文本文档，无需切片）、极速问答。其他类型无场景选项。

> **注意**：控制台已下线"图文并茂回复"场景入口，但 API 的 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建时使用。

版本选择：

- **标准版**：0.03 元/小时，共享计算资源，适合实验验证；音视频知识库最多 10 个文件。
- **旗舰版**：0.2 元/RCU/小时，支持更高 QPS 与灵活资源配置；独享 Wiki 与本体知识图谱能力。

首次登录控制台自动开通服务并发放 720 小时免费额度。

## 关键参数

### 索引配置（创建后不可更改）

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | text-embedding-v4 |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |
| Metadata 抽取 | 关 | 最多 5 个字段，取值方法：常量 / 变量 / 大模型 / 正则 / 关键词搜索 |

切片选型建议（见[切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)）：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

**Metadata 抽取只能在创建时开启**，创建后无法补配，需新建知识库重新导入。抽取结果仅可查看，不支持手工编辑；API 调用时通过 `rag_options.metadata_filter` 配合 `pipeline_ids` 过滤。

### 检索参数

检索服务支持全局配置与单知识库独立配置（见[知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)）：

| 参数 | 范围 | 默认值 | 层级 |
| --- | --- | --- | --- |
| 初步向量检索 TopK | 1–200 | 100 | 单库 |
| 初步关键词检索 TopK | 1–200 | 100 | 单库 |
| 相似度阈值 | 0.01–1.0 | — | 单库 |
| 最大召回数量 | 1–20 | 5 | 全局 / 单库 |
| Query 改写 | 开/关 | — | 单库 |
| 排序模型 | qwen3.7-text-rerank / qwen3-rerank 系列 / qwen3-vl-rerank / 不使用 | qwen3.7-text-rerank | 单库 |
| 混排模型模式 | 问答模式 / 相似模式 / 自定义高级模式 | — | 全局 |
| 知识库路由 | 开/关（依赖大模型，产生调用费用） | — | 全局 |
| 知识库权重 | 0.5–2 | 1 | 单库 |

检索流程：Query 改写（可选）→ 向量 + 关键词双路召回 → Rerank 精排并按阈值过滤 → 加权分数倒序返回。

### 问答服务参数

问答服务在检索之上叠加生成（见[知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)）：

- **生成模型**：默认 qwen3.8-max，可选 qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus（均为多模态模型），可配置 `temperature` 与 `enable_thinking`。
- **检索模式**：极速（单轮检索直接生成）/ 多轮智能检索（Agentic 多轮规划，自动意图识别、Query 改写与知识库路由，可配 ReAct 最大轮次）。
- **生成控制**：文件预解析（全文引用 / 切片检索）、拒答、防泄漏、多模态回复、引用标注。
- 提示词最长 50000 字符。

> **注意**：[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)中记载"问答提示词最多 500 字符"，与知识问答文档的 50000 字符不一致，疑为过时信息，以控制台实际限制为准。

## 使用方式

### 快速上手

三步流程（详见[快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)）：

1. 控制台创建文档搜索知识库（标准版即可），上传文件，等待状态变为**已就绪**。
2. 在 Playground 切换知识问答 / 知识检索模式验证效果，核对引用与切片命中。
3. 通过 API 接入应用。

### API 调用

服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头；`sk-sp-` 开头的 Coding Plan Key 不支持知识库）。三个主要接口（见[服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)）：

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识搜索 | `POST /api/v1/indices/knowledge/search` | 传 `query` + `agent_id`（检索服务 ID），策略由服务端配置驱动 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | 传 `query` + `agent_id`（问答服务 ID），SSE 流式返回 |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | 传 `index_id` + `query` + `top_k`，单库直查，**不做重排** |

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "<检索服务ID>", "query": "如何配置切片策略？"}'
```

知识库管理类操作（创建索引、上传文件、切片增删改）走阿里云 OpenAPI SDK（`alibabacloud_bailian20231229`），需 AK/SK 与业务空间 ID，子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间，详见[知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。

**多轮对话**：问答服务无状态，需在历史消息中完整传递 `assistant.tool_calls` + `tool` 返回结果，否则模型会重复检索，参见[多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)。

### 其他接入渠道

- **CLI**：`bl knowledge search --agent-id <ID> --query "..."`、`bl knowledge chat --message "..." --agent-id <ID>`，另有 `init` / `doc sync` / `doc import`。仅中国站账号可用。
- **MCP Server**：供 Qoder / Claude Code / Codex 等 MCP 客户端调用。
- **Agent Skill**：`npx skills add aliyun/alibabacloud-aiops-skills --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code`，需 Node.js ≥18，安装后必须重启 Agent 客户端。
- **第三方平台**：Dify（外部知识库）、Coze（MCP 或 API 插件）、n8n（HTTP Request 节点）、LangChain（自定义 Retriever）、AgentScope（自定义中间件，static 注入 / agentic 工具两种模式）。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）已从 CLI 2.5.0 起移除，请改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`。

### 数据接入与同步

数据集是外部数据源统一入口，分文件、表格（平台托管）与数据库（流处理，支持 MySQL / PostgreSQL / PolarDB-X 2.0）三类。文件数据集支持 OSS、飞书、钉钉、语雀、SharePoint 定时同步，周期可选一分钟 / 一小时（默认）/ 一天。同步文件为独立副本，源文件删除后副本保留，需手动删除。钉钉同步消耗开放平台 API 配额，高频同步前需评估。

> **注意**：旧版数据连接需在 **2026 年 9 月 30 日**前迁移至新版 Connector（面向 Agent 场景，支持 MCP）。另外，OSS Bucket 标签要求在不同文档中不一致：数据集文档要求 `bailian-connector-access`（值 `ReadAndWrite`），同步指南要求 `bailian-datahub-access`，配置时以控制台界面提示为准。

### 日志与监控

检索调用日志实时投递到 SLS（需授权 `AliyunServiceRoleForSFMAccessSLS` 并开通 LogStore），关键字段包括 `request_id`、`pipeline_id`、`latency`、`response_code`、`response_body`（含召回切片审计）。关闭开关仅停止新日志投递，历史日志仍计费，彻底停止需删除 LogStore。

## 限制与注意事项

主要容量上限（完整清单见[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)）：

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 单次上传文件数 | 50 |
| 文档单文件 | 150 MB 或 1000 页 |
| 图片单文件 | 20 MB（最短边 >15px，长边 <8192px，长宽比 <50） |
| 音视频单文件 | 512 MB |
| 单服务绑定知识库数 | 15（须同一业务空间） |
| 批量删除切片 / 批量查询文件 | 10 个 / 20 个 ID |
| 标签 | 单个 ≤64 字符，每文档 ≤100 个，仅中英文、数字、`_`、`-` |

> **注意**：容量与限制文档中标签长度记为"每个最多 32 字符"，而文档管理与自动打标实践均记为 64 字符，存在矛盾，建议以控制台校验为准。文件数据集平台存储额度也存在 100,000 与 200,000 个文件两种表述（均 1 TB，限时免费）。

其他要点：

- **地域限制**：知识库功能中国站仅支持华北2（北京），国际站仅支持新加坡。
- **不可变配置**：切片方式、最大分段长度、向量模型、Metadata 抽取均在创建 / 导入时确定，之后不可更改。
- **召回上限**：单次问答最多 20 个切片进入模型，超长文档自动打标等场景需拆分或分批处理。
- **Wiki 能力**：仅旗舰版文档知识库（基础文档问答场景）可开启；Wiki Page 构建独立索引参与检索，图谱数据仅用于展示不参与检索；对合同条款、精确数值等需核对原文的问题，不要仅依赖 Wiki 生成内容。
- **效果优化**：先构造 ≥100 条评测集建立基线，再按"检索无效 / 召回不相关 / 生成不准"分类诊断；常用手段包括统一术语、Markdown 化源文档、启用 Query 改写、标签过滤与 Metadata 过滤，详见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)。

## 来源文档

- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)


