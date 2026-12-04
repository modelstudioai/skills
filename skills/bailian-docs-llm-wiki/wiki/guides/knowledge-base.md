# knowledge base

阿里云百炼 Knowledge（原 RAG）是托管式知识库与检索服务：文档上传后平台自动完成解析、切片、向量化与索引构建，再通过控制台或 DashScope API 提供多路召回检索与基于大模型的流式问答。开发者无需自建向量库和检索链路，只需管理数据源、配置切片与检索参数，即可把私有知识接入应用或 Agent。整体能力与入口见 [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md)。

## 核心概念与处理链路

RAG（Retrieval-Augmented Generation）先从知识库检索相关片段，再把片段与问题一起送入大模型生成有依据的回答。完整链路为：**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**，各阶段职责见 [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)。

关键实体：

| 术语 | 说明 |
| --- | --- |
| 知识库 | 一组文档的逻辑集合，共享切片、嵌入与索引配置 |
| 切片（Chunk） | 文档拆分后的最小检索单元 |
| 数据集 | 外部数据源接入通道（文件 / 表格 / 数据库） |
| 检索服务 | 多知识库联合检索的配置单元，发布后获得 `agent_id` |
| 问答服务 | 在检索之上叠加大模型生成，返回带引用的回答 |
| 业务空间 | 资源隔离单元，API Key 与知识库须属于同一空间 |

## 知识库类型与版本

创建时先选类型，再选使用场景（仅文档搜索类型有场景选项），详见 [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)。

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索的使用场景：**基础文档问答**（切片召回后生成）、**视觉理解**（不切片，大模型直接理解富文本文档）、**极速问答**（结构化简单文档的低延时问答）。

> **注意**：[核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) 中的类型名为"文档知识库 / 数据知识库 / 图片知识库 / 音视频知识库"，与控制台实际名称（文档搜索 / 数据查询 / 图片问答 / 音视频搜索）不一致，以创建页为准。另外控制台已下线"图文并茂回复"场景，但 API 的 `knowledgeScene` 仍接受 `visual_document_qa`，新建知识库不建议使用。

版本与计费：

- **标准版**：0.03 元/小时，共享计算资源，适合实验验证；音视频知识库最多 10 个文件。
- **旗舰版**：0.2 元/RCU/小时，可配置更高算力与检索 QPS；支持 Wiki 与本体知识图谱。
- 首次登录控制台自动开通服务并发放 720 小时免费额度。

### Wiki 与本体知识图谱

旗舰版文档知识库（基础文档问答场景）可开启 Wiki：大模型从文档提取摘要、实体、概念，生成主题化的 Wiki Page 并构建**独立索引**参与检索召回；本体知识图谱基于 Page 关联生成关系视图，**图谱数据本身不参与检索**。Wiki 不替代切片索引——合同条款、错误码、精确数值等需核对原文的问题应同时使用切片检索。配置与计费见 [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)。Wiki 生成按所选大模型的实际输入/输出 Token 计费。

## 数据接入

### 数据集

数据集是外部数据源的统一入口，分三种类型（[数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)）：

| 类型 | 存储方式 | 用途 |
| --- | --- | --- |
| 文件 | 平台托管或自有 OSS | 非结构化文档，支持飞书、钉钉、SharePoint、语雀、OSS 持续同步 |
| 表格 | 平台托管或自有 OSS | CSV / Excel 结构化数据 |
| 数据库 | 数据留在原库，实时访问 | MySQL / PostgreSQL / PolarDB-X 2.0，SQL 查询（仅 DMS 导入方式支持执行） |

语雀、OSS、钉钉、飞书、SharePoint 不是独立数据集类型，只作为文件数据集的导入与同步来源。PostgreSQL 需将 `wal_level` 设为 `logical`；OSS 同步基于服务关联角色，需为 Bucket 添加 `bailian-datahub-access` 标签。

> **注意**：平台托管文件存储额度在不同文档中不一致——[数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) 写"最大 200,000 个文件 / 1 TB"，而 [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 写"100,000 个文件 / 1 TB"。以控制台实际配额为准。另据数据集文档，面向 Agent 场景的新版 Connector 已上线，旧版数据连接需在 **2026 年 9 月 30 日**前完成迁移。

### 定时同步

文件数据集详情页的**定时同步**页签可创建同步规则，周期支持一分钟 / 一小时（默认）/ 一天。同步流程为连接 → 扫描 → 导入（触发解析与向量化）→ 确认。要点（[知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md)）：

- 同步文件是**独立副本**，源文件删除后平台副本仍保留，需手动删除。
- 钉钉同步每次消耗开放平台 API 配额，高频同步前先评估配额。
- 语雀仅支持公网版本；飞书不支持 MindNote 导出。

### 文档格式与解析

支持格式与限制（[文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md)）：

| 类型 | 扩展名 | 限制 |
| --- | --- | --- |
| 文档 | .doc / .docx / .ppt / .pptx / .pdf | ≤ 150 MB 或 1000 页，扫描件自动 OCR |
| 表格 | .xls / .xlsx | 建议 ≤ 10 MB、10 万行以内，按行切片、首行作字段名 |
| 图片 | .png / .jpg / .jpeg / .bmp / .gif | ≤ 20 MB，最短边 > 15px，长边 < 8192px，长宽比 < 50 |
| 纯文本 | .md / .txt / .html | 建议 ≤ 10 MB，HTML 自动剥离 script/style |
| 音视频 | mp3 / wav / mp4 / mkv 等 | ≤ 512 MB，单次导入合计 50 个 |

解析方式可选：电子文档解析、文档智能解析（版面 OCR）、大模型文档解析、Qwen-VL 解析、音视频解析；默认由系统按文件类型自动选择。文档状态变为**解析完成**后即可被检索命中。

## 关键参数

### 切片与向量化

在导入数据的索引设置步骤配置，**创建后不可更改**（[切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)）：

| 参数 | 默认值 | 范围 / 可选项 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | 另可选 text-embedding-v4，创建后不可更改 |
| 向量存储 | 平台存储 | 另可选自购 ADB-PG |
| Metadata 抽取 | 关 | 最多 5 个字段，取值方法：常量 / 变量 / 大模型 / 正则 / 关键词搜索 |

选型参考：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

### 检索参数

检索服务与问答服务均支持全局配置 + 单知识库独立配置（[知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)）：

| 参数 | 范围 | 说明 |
| --- | --- | --- |
| 绑定知识库数 | 最多 15 | 须在同一业务空间 |
| 知识库权重 | 0.5–2（默认 1） | 仅检索服务，影响最终排序优先级 |
| 初步向量 / 关键词检索 TopK | 1–200（默认 100） | 双路初步召回数量 |
| 排序模型 | qwen3.7-text-rerank（默认）/ qwen3-rerank 系列 / qwen3-vl-rerank / 不使用 | 多模态知识库用 vl-rerank |
| 相似度阈值 | 0.01–1.0 | 过滤低分切片 |
| 最大召回数量 | 1–20 | 排序后最终返回的切片数 |
| Query 改写 | 开/关 | 补全多轮对话中的省略输入 |
| 知识库路由 | 开/关 | 大模型判定查哪些库，产生模型调用费用 |
| 标签过滤 | — | 按文档标签缩小检索范围 |

检索模式两种：**极速**（单轮直接检索，延迟最低）与**多轮智能检索**（Agentic 多轮规划，自动意图识别、Query 改写与知识库路由，可配 ReAct 最大轮次）。

### 问答生成控制

问答服务额外提供（[知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)）：生成模型（默认 qwen3.8-max，可选 qwen3.8-flash / qwen4-max / qwen3.7-plus / qwen3.6-plus，均为多模态模型，可配 `temperature` 与 `enable_thinking`）、提示词、文件预解析（全文引用 / 切片检索两种模式）、拒答、防泄漏、多模态回复、引用标注。

> **注意**：问答提示词长度上限存在矛盾——[知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) 写"最多 50000 个字符"，[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 写"最多 500 字符"；标签长度也不一致（自动打标实践为单个 64 字符，容量页为 32 字符）。集成前建议在控制台实测确认。

## 使用方式

### 快速开始（3 步）

按 [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)：① 控制台创建标准版文档搜索知识库并上传文件，等待**已就绪**；② 在 Playground 切换"知识问答"验证召回与回答（支持模型对比、引用高亮）；③ 通过 API 接入应用。

### REST API

服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头）。三个主要接口（[服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)）：

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识搜索 | `POST /api/v1/indices/knowledge/search` | 应用级联合检索，传 `query` + `agent_id`，策略由检索服务配置驱动 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | 流式问答，返回 SSE 事件 |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | 单库检索，传 `index_id` + `query` + `top_k`，**不做重排** |

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "<知识库ID>", "query": "<查询内容>", "top_k": 5}'
```

返回 `data.nodes[]` 按相关性分数倒序，含 `score`、`text`、`metadata`。需要 Rerank 精排时改用知识搜索接口。知识库管理类接口（创建/删除等）走阿里云 OpenAPI（bailian 2023-12-29）+ AccessKey 鉴权，与 DashScope 检索接口是两套体系，见 [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。

**多轮对话**：问答服务是无状态的，服务端不保存上下文。多轮调用必须把完整的 `assistant.tool_calls` + `tool` 返回结果作为历史消息传入，否则模型会重复检索同一问题，浪费 token 且答案可能不一致，端到端示例见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)。

### CLI / MCP / Skill / 第三方

- **CLI**：`bl knowledge search --agent-id <检索服务ID> --query "..."`、`bl knowledge chat --agent-id <问答服务ID> --message "..."`，仅中国站账号可用（[使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md)）。
- **MCP Server**：供 Qoder / Claude Code / Codex 等 MCP 客户端在对话中直接检索知识库。
- **Agent Skill**：`npx skills add aliyun/alibabacloud-aiops-skills --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code`，需 Node.js ≥ 18，安装后必须重启 Agent 客户端（[快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)）。
- **第三方平台**：Dify（外部知识库）、Coze（MCP 或 API 插件）、n8n（HTTP Request 节点）、LangChain（自定义 Retriever），见 [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md)。
- **AgentScope**：通过自定义中间件调用知识检索 API，支持 static（注入 system [prompt](prompt.md)）与 agentic（暴露 `search_knowledge` 工具）两种模式，见 [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）已从 CLI 2.5.0 起移除，请改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`。

## 效果优化

按"建立评估基线 → 诊断 → 改进"流程操作（[Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)）：准备至少 100 条覆盖事实/比较/教程/分析型的评测集，跑一次基线后逐条定位问题：

- **召回不到**：补充知识库内容；优化源文档排版（优先 Markdown、去水印、避免复杂合并表格）；统一实体术语；启用 Query 改写。
- **召回不相关**：用标签过滤缩小范围；开启 Metadata 抽取按属性筛选（创建后无法补配，需提前规划）。
- **批量打标**：可用问答服务对单文档全部切片自动抽取标签写回，注意最大召回上限 20 个切片，超长文档需拆分或分批，见 [文件自动打标](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md)。

## 限制与注意事项

主要容量上限（[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md)）：

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超过建议拆库） |
| 单次上传文件数 | 50 |
| 单服务绑定知识库数 | 15 |
| 最大召回数量 | 20 |
| 批量删除切片 | 单次 10 个 |
| 知识库名称 / 描述 | 1–20 字（空间内唯一）/ 200 字 |

其他注意事项：

- **地域限制**：知识库功能中国站仅支持华北2（北京），国际站仅支持新加坡，其他地域不可用。
- **不可变配置**：切片方式、最大分段长度、向量模型在创建/导入后不可更改，Metadata 模板也无法事后补配，务必在创建前规划。
- **API Key 类型**：`sk-sp-xxx` 是 Coding Plan Key，不支持知识库服务；未开通服务时调用返回 `403 Forbidden`。
- **权限**：RAM 子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间，且只能操作已加入空间的知识库。
- **日志与监控**：检索调用可投递到 SLS 做审计与告警，按 SLS 存储/流量计费；关闭开关只停止新日志投递，历史日志仍计费，需删 LogStore 才彻底停止，见 [知识库日志与监控](../../

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)


