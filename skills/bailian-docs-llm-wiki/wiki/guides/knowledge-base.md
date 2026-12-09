# knowledge base

阿里云百炼 Knowledge（原 RAG）是企业级知识库与检索服务：上传文档后平台自动完成解析、切片、向量化与索引，再通过控制台或 API 提供多路召回检索与基于大模型的流式问答。本页汇总知识库类型、关键参数、接入方式与容量限制，供开发者快速查阅；完整流程见 [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md) 与 [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)。

## 处理链路与核心实体

| 阶段 | 作用 |
| --- | --- |
| 解析 | 识别标题、段落、表格、图片与公式，结构化存储 |
| 切片（Chunking） | 拆分为最小检索单元，通常 256–4096 token |
| 向量化（Embedding） | 文本转向量，用于语义匹配 |
| 索引（Index） | 存储切片与向量 |
| 检索 / 重排 | 向量 + 关键词双路召回，Rerank 精排 |
| 生成 | 大模型基于召回切片生成带引用的回答 |

核心实体：**业务空间**（资源隔离，单账号最多 30 个）→ **数据集**（外部数据源接入通道）→ **知识库**（文档 + 切片 + 嵌入 + 索引配置）→ **检索服务 / 问答服务**（对外调用入口，通过 `agent_id` 标识）。

## 知识库类型与使用场景

创建时先选类型，详见 [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**需进一步选择使用场景：

- **基础文档问答**：召回切片后由模型生成答案（默认推荐）。
- **视觉理解（富文本文档）**：不切片，大模型直接理解视觉信息丰富的文档。
- **极速问答**：面向高度结构化或简单文档的低延时问答。

> **注意**：控制台已下线"图文并茂回复"场景入口，但 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建时使用。多模态回复能力现由问答服务的**多模态回复**开关提供。

### 版本

| 版本 | 计费 | 说明 |
| --- | --- | --- |
| 标准版 | 0.03 元/小时 | 共享计算资源，适合实验验证；音视频文件总数上限 10 个 |
| 旗舰版 | 0.2 元/RCU/小时 | 可配置更高算力与检索 QPS；独享 Wiki 与本体知识图谱能力 |

首次登录控制台自动开通服务并发放 720 小时免费额度。

## 支持的模型

| 用途 | 可选模型 |
| --- | --- |
| 向量模型（创建时选定，不可更改） | `qwen3.7-text-embedding`（默认）、`text-embedding-v4` |
| 排序 / 混排模型 | `qwen3.7-text-rerank`（默认）、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`（多模态库）、不使用模型 |
| 问答生成模型 | `qwen3.8-max`（默认）、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus`，均为多模态模型，以控制台下拉列表为准 |
| 文档解析 | 电子文档解析、文档智能解析（版面 OCR）、大模型文档解析、Qwen-VL 解析、音视频解析 |

排序模型模式分**问答模式**（按 QA 匹配度）与**相似模式**（按语义相似度），全局混排另支持自定义高级模式。

## 关键参数

### 索引设置（导入时配置，创建后不可更改）

| 参数 | 默认值 | 范围 / 选项 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 / 关键词 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |

切片选型参考 [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

### 检索参数（服务级，可随时调整）

| 参数 | 默认值 | 范围 | 层级 |
| --- | --- | --- | --- |
| 绑定知识库数 | — | ≤ 15，须同一业务空间 | 服务 |
| 知识库权重 | 1 | 0.5–2（检索服务） | 单库 |
| 知识库路由 | 关 | 开/关，依赖大模型判定，产生模型调用费用 | 全局 |
| Query 改写 | 关 | 开/关，多轮对话补全省略上下文 | 单库 |
| 初步向量 / 关键词检索 TopK | 100 | 1–200 | 单库 |
| 相似度阈值 | — | 0.01–1.0，越高越精确但可能漏召回 | 单库 |
| 最大召回数量 | 5 | 1–20 | 全局 / 单库 |
| 标签过滤 | — | 按文档 `tags` 缩小检索范围 | 单库 |

检索流程：Query 改写（可选）→ 向量 + 关键词双路召回 → Rerank 精排并过滤低分 → 按加权分数返回切片。

### 问答服务专属参数

- **检索模式**：`极速`（单轮检索直接生成）/ `多轮智能检索`（Agentic 多轮规划，自动意图识别、Query 改写与知识库路由，可配 ReAct 最大轮次）。
- **生成控制**：文件预解析（全文引用 / 切片检索）、拒答、防泄漏、多模态回复、引用来源展示。
- **模型参数**：`temperature`、`enable_thinking`。

> **注意**：问答提示词长度在 [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 中记为「最多 500 字符」，而 [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) 记为「最多 50000 个字符」，两处不一致，请以控制台实际校验为准。

## 数据接入

数据集分管控两类三种：**文件**、**表格**（平台托管或自有 OSS）、**数据库**（流处理，数据留在原库，支持 MySQL / PostgreSQL / PolarDB-X 2.0，仅 DMS 导入方式支持执行 SQL）。PostgreSQL 需将 `wal_level` 设为 `logical`。

文件数据集支持定时同步 OSS、飞书、钉钉、语雀、SharePoint，周期可选一分钟 / 一小时（默认）/ 一天。要点：

- 同步文件为**独立副本**，源文件删除后副本仍保留，需手动删除。
- OSS 通过服务关联角色访问，需给 Bucket 打 `bailian-datahub-access` 标签，无需 AccessKey。
- 钉钉每次同步消耗开放平台 API 配额，高频同步前先评估配额；语雀仅支持公网版本；飞书不支持 MindNote 导出。

> **注意**：旧版数据连接需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector，参见 [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)。

> **注意**：平台托管文件数据集容量在容量与限制文档中为「100,000 个文件 / 1 TB」，数据集文档中为「最大 200,000 个文件 / 1 TB」，数值不一致，建议以控制台配额显示为准。

## 使用方式

### 控制台

1. **Agent → Knowledge → 知识管理** 创建知识库并上传文档，等待状态变为**解析完成 / 已就绪**。
2. 在 [Playground](../../raw/application-user-guide/knowledge-base/playground.md) 切换「知识检索 / 知识问答」验证召回与回答质量，检查引用是否命中原文。
3. **知识服务 → 知识检索 / 知识问答** 创建服务、绑定知识库、调参、**发布**后方可 API 调用。

### REST API

服务地址 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`，API Key 自动路由到对应业务空间。

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识搜索 | `POST /api/v1/indices/knowledge/search` | 应用级联合检索，传 `query` + `agent_id`，策略由服务配置驱动 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | 流式问答，返回 SSE |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | 单库检索，传 `index_id` + `query` + `top_k`，**不做重排** |

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"<知识库ID>","query":"如何配置切片策略？","top_k":5}'
```

返回 `data.nodes[]`，每项含 `score`、`text`、`metadata`（`doc_name`、`doc_id` 等）。需要 Rerank 精排请走知识搜索接口。

知识库管理类接口（创建索引、导入文档、切片增删改）走阿里云 OpenAPI `bailian 2023-12-29` + AccessKey 鉴权，与 DashScope 检索接口鉴权方式不同，详见 [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间。

### 其他渠道

| 渠道 | 适用场景 | 要点 |
| --- | --- | --- |
| MCP Server | AI Agent 框架 | 从控制台服务渠道页获取 URL 与认证信息 |
| CLI `bailian-cli` | 终端 / 脚本 | `bl knowledge search --query ... --agent-id ...`、`bl knowledge chat --message ...`；另有 `init`、`doc sync`、`doc import` |
| Agent Skill | Claude Code / Qoder 等 | `npx skills add aliyun/alibabacloud-aiops-skills --skill alibabacloud-bailian-rag-knowledgebase --agent <agent>`，装完须**手动重启客户端** |
| 第三方平台 | Dify / Coze / n8n / LangChain | Dify 用外部知识库；Coze 用 MCP 或 API 插件；n8n 用 HTTP Request 节点；LangChain 自定义 Retriever |
| AgentScope | 高代码 Agent | 自定义中间件，`static`（注入 system [prompt](prompt.md)）与 `agentic`（暴露 `search_knowledge` 工具）两种模式 |

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自 CLI 2.5.0 起移除，改用 `bl knowledge search --agent-id <已发布检索服务ID>`。

## Wiki 与本体知识图谱

旗舰版文档知识库（文档搜索 + 基础文档问答）可开启 Wiki，由大模型从文档提取摘要、实体、概念，生成主题化 **Wiki Page** 并构建**独立索引**参与召回；同时生成**本体知识图谱**用于关系浏览，图谱数据本身不参与检索。

关键配置：抽取模型、提取粒度（聚焦 / 标准 / 详尽）、Wiki 内容生成要求（≤4000 字）、Wiki 提取重点（≤4000 字）、更新方式（自动更新按 Token 计费）。

Wiki 与切片检索并存互补：Wiki 适合主题理解、实体与概念查询、跨文档关联；切片检索适合精确条款、原文定位。**Wiki 内容由模型生成，不能替代原文**，核对合同条款、错误码、精确数值时必须同时使用切片检索并查看来源文档。端到端流程见 [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/knowledge-base/best-practices/wiki-best-practice.md)。

## 容量与限制

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单业务空间知识库数 | 无限制 |
| 单知识库文档数 | 100,000（超出建议拆分） |
| 知识库名称 / 描述 | 1–20 字（空间内唯一）/ 200 字 |
| 单次上传文件数 | 50 |
| 文档 .doc/.docx/.ppt/.pptx/.pdf | ≤150 MB 或 1000 页 |
| 纯文本 .md/.txt/.html、表格（文档搜索） | 建议 ≤10 MB；表格建议 ≤10 万行 |
| 数据表（数据查询） | ≤20 MB |
| 图片 | ≤20 MB，最短边 >15px，长边 <8192px，长宽比 <50 |
| 音视频 | ≤512 MB，单次 50 个；标准版总数 ≤10 个 |
| 切片内容 / 标题 | 0–6000 字 / 0–50 字 |
| 服务名称 / 描述 | 40 字符 / 200 字符 |

> **注意**：标签规格两处不一致——容量与限制文档写「每个最多 32 字符」，[文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) 写「单个最多 64 字符、每篇文档最多 100 个」。标签仅支持中文、英文字母、数字、`_`、`-`，不支持冒号与空格，建议用 `字段名_值` 形式表达语义。

## 注意事项

- **地域限制**：知识库功能中国站仅支持**华北2（北京）**，国际站仅支持**新加坡**，其他地域（如法兰克福）不支持。CLI 能力仅对中国站账号开放。
- **API Key 类型**：必须使用 `sk-xxx`；`sk-sp-xxx`（Coding Plan Key）不支持知识库服务。未开通服务时调用返回 `403 Forbidden`。
- **不可变配置**：知识库类型、使用场景、切片方式、最大分段长度、向量模型在创建/导入后不可更改，需重建知识库。
- **无状态服务**：问答服务不保存对话上下文。多轮对话必须回传完整工具调用链路（`assistant.tool_calls` + `tool` 结果），否则会重复检索、浪费 token 且答案可能不一致，参见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)。
- **召回上限 20**：单次问答最多 20 个切片进入模型，超长文档无法一次读全，自动打标等全文场景需拆分文档或分批处理。
- **效果优化顺序**：先建 ≥100 条评测集跑基线，再按「检索无效 / 召回不相关 / 生成不准」分类诊断。常用手段：补充内容、优化源文档排版（优先 Markdown、避免合并单元格与水印）、统一术语、启用 Query 改写、标签过滤、Metadata 抽取。详见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)。
- **日志与监控**：检索调用可投递到 SLS（角色 `AliyunServiceRoleForSFMAccessSLS`），字段含 `request_id`、`pipeline_id`、`latency`、`response_code`、`response_body` 等，可做审计与慢查询分析。关闭开关只停止新日志投递，历史日志仍按 SLS 计费，需删除 LogStore 才彻底停止。
- **成本敏感项**：知识库路由、Query 改写、Rerank、Wiki 生成与自动更新均产生模型调用费用；Playground 问答同样消耗额度。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)


