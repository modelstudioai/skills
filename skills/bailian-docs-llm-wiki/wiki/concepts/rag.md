# 检索增强生成（RAG）

检索增强生成（Retrieval-Augmented Generation，RAG）是一种在模型生成回答前先从外部知识源检索相关片段、并将其注入提示词作为上下文的技术范式，用于让大模型基于私有或实时数据作答，减少幻觉。在百炼平台中，RAG 既指托管式的知识库服务（Knowledge，旧称 RAG），也泛指由向量模型、排序模型与生成模型组合而成的完整检索管线。

## 核心处理链路

百炼将 RAG 的完整流程封装为平台能力：

**解析 → 切片 → 向量化 → 索引 → 检索 → 重排 → 生成**

其中检索阶段进一步细化为：Query 改写（可选）→ 向量 + 关键词双路召回 → Rerank 精排并按相似度阈值过滤 → 加权分数倒序返回。开发者可选择使用平台托管的端到端服务，也可自行调用底层向量与排序模型搭建自定义管线。

> **命名说明**：Knowledge 模块在旧版文档与部分 API 字段中称为 RAG，两者指同一能力，并非两套独立功能。检索历史资料时需注意名称映射。

## 在百炼平台的使用场景

### 1. 托管知识库服务（Knowledge）

最直接的使用方式。通过控制台或 API 创建知识库并导入数据，平台自动完成解析、切片、向量化与索引，对外提供两类服务：

- **知识检索**：只返回命中片段，供应用自行拼装上下文。
- **知识问答**：在检索之上叠加生成模型，直接返回带引用标注的答案。

支持四种知识库类型：文档搜索（向量+关键词混合）、数据查询（NL2SQL）、图片问答（多模态 Embedding）、音视频搜索（转写+片段定位）。接入渠道包括 REST API、MCP、CLI、Agent Skill。

### 2. Agent 上下文中的 Knowledge 模块

在智能体应用中，RAG 作为 Agent 上下文四大模块之一（Knowledge / Memory / Connector / ParseX）。Agent 运行时自动检索知识库片段作为上下文注入。典型入库链路为：ParseX 解析原始文件 → 写入 Knowledge 完成切片与索引 → Agent 挂载后由平台完成检索与上下文拼装。

边界划分：**共享且稳定的内容放 Knowledge，随用户变化的内容放 Memory**，混用会导致召回噪声与记忆污染。

### 3. 自建 RAG 管线（Vector & Sort）

需要更细粒度控制时，可直接调用底层模型自行组装：文本/多模态向量模型负责语义表示，Rerank 模型对召回结果二次精排，再接生成模型。适合 LlamaIndex 等框架集成或本地知识库场景。

### 4. 应用集成与终端渠道

网站、企业微信、微信公众号、钉钉等渠道均可通过关联知识库实现私域问答；也可用 Python + Gradio + 通义千问 API 构建本地 RAG 应用。新版智能体（Agent 2.0）需通过「知识检索服务」关联知识库，而非旧版的直接绑定方式。

## 关键参数与配置

### 索引配置（创建后不可更改）

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | text-embedding-v4 |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |
| Metadata 抽取 | 关 | 最多 5 个字段 |

切片选型建议：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

> **注意**：Metadata 抽取只能在创建时开启，创建后无法补配，需新建知识库重新导入。API 调用时通过 `rag_options.metadata_filter` 配合 `pipeline_ids` 过滤。

### 检索参数

| 参数 | 范围 | 默认值 | 层级 |
| --- | --- | --- | --- |
| 初步向量检索 TopK | 1–200 | 100 | 单库 |
| 初步关键词检索 TopK | 1–200 | 100 | 单库 |
| 相似度阈值 | 0.01–1.0 | — | 单库 |
| 最大召回数量 | 1–20 | 5 | 全局 / 单库 |
| Query 改写 | 开/关 | — | 单库 |
| 排序模型 | qwen3.7-text-rerank / qwen3-rerank 系列 / qwen3-vl-rerank / 不使用 | qwen3.7-text-rerank | 单库 |
| 知识库路由 | 开/关（依赖大模型，产生费用） | — | 全局 |
| 知识库权重 | 0.5–2 | 1 | 单库 |

调优要点：召回片段数越大参考信息越多但噪声也越多；相似度阈值用于剔除低质片段（设为 0 表示不剔除）；调用方式可设为「必定调用」（每次强制检索）或按需调用。

### 问答服务参数

- **生成模型**：默认 qwen3.8-max，可选 qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus，可配 `temperature` 与 `enable_thinking`。
- **检索模式**：极速（单轮检索直接生成）/ 多轮智能检索（Agentic 多轮规划，自动意图识别、Query 改写与知识库路由，可配 ReAct 最大轮次）。
- **生成控制**：文件预解析、拒答、防泄漏、多模态回复、引用标注。

### 底层模型参数（自建管线）

- **文本向量**：`model`、`input`、`dimensions`（仅部分模型支持维度可调）、`text_type`（`document` / `query`，非对称检索建议区分）。
- **多模态向量**：`input.contents`（text/image/video/multi_images）、`enable_fusion`（融合为单一向量）。
- **Rerank**：qwen3.7-text-rerank 最大 500 文档、单条 30000 token；gte-rerank 将于 2026-05-30 下线，推荐迁移至 qwen3-rerank。

## 快速上手

1. 控制台创建文档搜索知识库（标准版即可），上传文件，等待状态变为**已就绪**。
2. 在 Playground 切换知识问答 / 知识检索模式验证效果，核对引用与切片命中。
3. 通过 API 接入应用，服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

版本选择：标准版 0.03 元/小时（共享资源，适合验证）；旗舰版 0.2 元/RCU/小时（更高 QPS，独享 Wiki 与本体知识图谱）。首次登录自动开通并发放 720 小时免费额度。

## 注意事项

- **解析质量决定召回效果**：表格、扫描件、多栏排版等复杂版式易丢失结构，入库前建议抽检 ParseX 解析结果。
- **文档口径不一致**：容量限制文档记载"问答提示词最多 500 字符"，与知识问答文档的 50000 字符不符，疑为过时信息，以控制台实际限制为准。
- **已下线场景**：控制台已下线"图文并茂回复"入口，API 的 `knowledgeScene` 虽仍接受 `visual_document_qa`，但不建议新建时使用。

## 关联主题页

- [knowledge base](../guides/knowledge-base.md)
- [agent context](../guides/agent-context.md)
- [vector and sort](../api/vector-and-sort.md)
- [application use cases](../guides/application-use-cases.md)
- [use cases](../guides/use-cases.md)
- [get started with agents](../guides/get-started-with-agents.md)


