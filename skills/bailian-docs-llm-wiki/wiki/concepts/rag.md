# 检索增强生成（RAG）

检索增强生成（Retrieval-Augmented Generation，RAG）是一种在模型推理前先从外部知识源召回相关片段、再将其作为上下文送入大模型生成回答的技术范式，用于解决私有知识缺失、事实幻觉与知识时效性问题。在百炼平台中，该能力以 **Knowledge（原 RAG）** 模块对外提供：上传文档后平台自动完成解析、切片、向量化与索引，并通过控制台或 API 提供多路召回检索与流式问答。

> **命名说明**：文档与控制台中的「Knowledge」即原「RAG」。旧版代码或历史文档中的 RAG 命名指向同一能力，不是独立功能。

## 处理链路

| 阶段 | 作用 | 平台承载 |
| --- | --- | --- |
| 解析（Parse） | 识别标题、段落、表格、图片、公式并结构化存储 | ParseX / 文档智能解析 / Qwen-VL 解析 |
| 切片（Chunking） | 拆分为可检索的小片段 | 知识库导入配置 |
| 向量化（Embedding） | 文本/图像转向量，用于语义匹配 | Text Embedding / Multimodal Embedding 模型 |
| 索引（Index） | 存储切片与向量，支持快速搜索 | 平台存储或自购 ADB-PG |
| 检索（Retrieval） | 按查询返回 Top-K 片段（向量 + 关键词混合） | 知识检索服务 |
| 重排（Rerank） | 对初步召回结果二次精排 | Rerank 模型 |
| 生成（Generation） | 大模型基于片段生成回答 | 知识问答服务 / Agent |

典型精度调优路径：**Embedding 召回 50–100 个候选 → Rerank 筛选 Top 5–10 → 送入 LLM 生成**。

关键实体层级：**业务空间**（资源隔离）→ **知识库**（共享切片/嵌入/索引配置的文档集合）→ **文档 / 切片**；对外调用入口是**检索服务**与**问答服务**。

## 在百炼平台的使用场景

### 1. 云端知识库（托管 RAG）

最省心的路径：控制台创建知识库 → 上传文档 → 发布检索/问答服务 → API 调用。

| 知识库类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

「文档搜索」需进一步选择使用场景：**基础文档问答**、**视觉理解（富文本文档）**（不切片，模型直接理解版面）、**极速问答**（低延时）。

版本差异：**标准版** 0.03 元/小时（共享算力）；**旗舰版** 0.2 元/RCU/小时（更高算力与检索 QPS），且仅旗舰版支持 Wiki 与本体知识图谱。

### 2. Knowledge API（编程接入）

通过 DashScope 网关的 HTTP REST 接口管理知识库并执行检索/问答。

```
Base URL: https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
```

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多知识库联合语义检索，返回排序后的切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式问答，输出规划 → 工具调用 → 生成三阶段 |

两者均需先在控制台**创建并发布**对应服务，取得 `agent_id`；未发布会返回 Agent 未发布错误。检索策略（多库权重、混排模型等）预置在服务实例中，调用方只传检索意图。

> **注意**：百炼同时提供另一套阿里云 OpenAPI（bailian 2023-12-29，如 `CreateIndex`、`ListIndices`），使用 AccessKey + SDK 签名。两套 API 鉴权凭证与调用方式完全不同，请勿混用。

### 3. Agent 上下文中的 Knowledge 模块

Agent 上下文由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个模块组成：

- **Knowledge** 面向静态领域知识，**Memory** 面向动态积累的用户/会话状态，两者互补而非替代。
- **ParseX** 负责把原始文件转成可用文本，Knowledge 负责索引与召回——解析质量直接影响检索效果。
- 所需信息不在本地知识库时，通过 **Connector** 访问外部系统获取实时数据。

> **注意**：新版智能体（Agent 2.0）需先创建并发布「知识检索服务」，再在应用的「检索策略」中关联；旧版直接在应用配置中打开知识库开关并添加知识库。集成前请确认控制台版本。

### 4. 框架集成（自建 RAG 管线）

**LlamaIndex（Python ≥3.9 且 ≤3.12）** 提供覆盖全链路的专用组件：

| 环节 | 组件 | 安装包 |
| --- | --- | --- |
| 文档解析 | `DashScopeParse` | `llama-index-readers-dashscope` |
| 文本切分 | `DashScopeJsonNodeParser` | `llama-index-node-parser-dashscope` |
| 向量化 | `DashScopeEmbedding` | `llama-index-embeddings-dashscope` |
| 生成 | `DashScopeLLM` / `OpenAILike` | `llama-index-llms-dashscope` / `-openai-like` |
| 云端知识库 | `DashScopeCloudIndex` / `DashScopeCloudRetriever` | `llama-index-indices-managed-dashscope` |

环境变量：`DASHSCOPE_API_KEY`（必需）、`DASHSCOPE_WORKSPACE_ID`（使用云端知识库组件时必需）。Java 侧可用 **Spring AI Alibaba**。

> **注意**：`DashScopeParse` 实际只对 PDF、DOC、DOCX 做智能化解析，TXT/MD/PPT/XLS 等格式仅原样上传到云端不做解析处理。单文档 ≤100MB 且 ≤1000 页，单次最多 200 个文件。

### 5. 本地 RAG 应用

本地向量检索 + 百炼千问 API 的组合，适合数据不出域的场景。非结构化数据支持 pdf/docx，结构化数据支持 xlsx/csv；可选模型 `qwen-max`、`qwen-plus`、`qwen3.5-flash`。示例工程基于 Gradio + uvicorn（默认端口 7866），支持临时文件上传与持久化知识库两种模式。

### 6. 渠道集成中的 RAG 增强

网站悬浮挂件、企业微信、钉钉群机器人、微信公众号等 AppFlow 方案，均可通过在百炼应用中关联知识库让 AI 回答私域问题。通用流程：创建应用 → 获取 API Key 与应用 ID → AppFlow 对接渠道 → 配置知识库。注意智能体与 API Key 必须属于同一业务空间，否则鉴权失败。

## 关键参数与配置

### 索引与切片（导入时配置，创建后不可更改）

| 参数 | 默认值 | 范围 / 选项 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 / 关键词 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |
| 向量存储 | 平台存储 | 可选自购 ADB-PG 引擎 |
| 向量模型 | `qwen3.7-text-embedding` | 或 `text-embedding-v4`，**创建后不可更改** |

选型建议：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

> **注意**：核心概念文档描述切片"通常 256–4096 token"，而实际配置项「最大分段长度」范围为 10–6000 token（默认 600），以配置文档为准。

### 检索参数

**全局配置**（对所有绑定知识库生效）：知识库路由（开关，依赖大模型判定，产生模型调用费用）、混排模型及模式（问答 / 相似 / 自定义高级）、最大召回数量 1–20。

**单知识库独立

## 关联主题页

- [knowledge base](../guides/knowledge-base.md)
- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [vector and sort](../api/vector-and-sort.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [frameworks](../api/frameworks.md)
- [agent context](../guides/agent-context.md)
- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)


