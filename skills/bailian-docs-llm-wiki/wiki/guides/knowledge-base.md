# knowledge base

阿里云百炼 Knowledge（原 RAG）是企业级知识库与检索服务：上传文档后平台自动完成解析、切片、向量化与索引，再通过控制台或 API 提供多路召回检索与基于大模型的流式问答。本文汇总知识库类型、关键参数、API/CLI/MCP 接入方式以及容量限制，面向需要把私有知识接入应用的开发者。整体能力入口见 [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md)。

## 核心概念与处理链路

| 阶段 | 作用 |
| --- | --- |
| 解析 | 识别标题、段落、表格、图片与公式，结构化存储 |
| 切片（Chunking） | 拆分为可检索的小片段 |
| 向量化（Embedding） | 文本转向量，用于语义匹配 |
| 索引（Index） | 存储切片与向量，支持快速搜索 |
| 检索（Retrieval） | 按查询返回 Top-K 片段 |
| 重排（Rerank） | 对初步召回结果二次排序 |
| 生成（Generation） | 大模型基于片段生成回答 |

关键实体：**业务空间**（资源隔离单元）→ **知识库**（共享切片/嵌入/索引配置的文档集合）→ **文档 / 切片**；对外调用入口是**检索服务**与**问答服务**。详见 [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)。

> **注意**：[核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) 描述切片"通常 256–4096 token"，而实际配置项「最大分段长度」的取值范围是 10–6000 token（默认 600），以配置文档为准。

## 知识库类型与使用场景

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | 自然语言转 SQL（NL2SQL） |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

选择「文档搜索」时需进一步选择使用场景：**基础文档问答**、**视觉理解（富文本文档）**（不切片，模型直接理解版面）、**极速问答**（低延时）。其他类型无使用场景选项。

版本差异：**标准版** 0.03 元/小时，共享计算资源；**旗舰版** 0.2 元/RCU/小时，可配置更高算力与检索 QPS，且只有旗舰版支持 Wiki 与本体知识图谱。完整创建流程见 [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)。

> **注意**：控制台已下线「图文并茂回复」场景入口，但通过 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建时使用。

### Wiki 与本体知识图谱

旗舰版文档知识库开启 Wiki 后，系统用大模型从文档提取摘要、实体、概念，生成主题化的 **Wiki Page** 并构建独立索引参与召回；同时生成**本体知识图谱**（仅用于浏览展示，图谱数据本身不参与检索）。Wiki 不替代切片索引——合同条款、错误码、精确数值等需核对原文的问题应同时使用切片检索。配置项包括抽取模型、提取粒度（聚焦/标准/详尽）、内容生成要求与提取重点（各最多 4000 字）、更新方式，按实际输入/输出 Token 计费。参见 [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)。

## 支持的模型

| 用途 | 可选模型 |
| --- | --- |
| 向量模型（创建时选定，不可更改） | `qwen3.7-text-embedding`（默认）、`text-embedding-v4` |
| 排序 / 混排模型 | `qwen3.7-text-rerank`（默认）、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`（多模态）、不使用模型 |
| 问答生成模型 | `qwen3.8-max`（默认）、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus` |
| 文档解析 | 电子文档解析、文档智能解析（版面 OCR）、大模型文档解析、Qwen-VL 解析、音视频解析 |

问答服务当前仅提供多模态模型，具体以控制台下拉列表为准；模型侧可配置 `temperature` 与 `enable_thinking`。

## 关键参数

### 索引与切片（导入时配置，创建后不可更改）

| 参数 | 默认值 | 范围 / 选项 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 / 关键词 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |
| 向量存储 | 平台存储 | 可选自购 ADB-PG 引擎 |

选型建议：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。详见 [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)。

### 检索参数

全局配置（对所有绑定知识库生效）：知识库路由（开关，依赖大模型判定，产生模型调用费用）、混排模型及其模式（问答 / 相似 / 自定义高级）、最大召回数量 1–20。

单知识库独立配置：

| 参数 | 范围 | 默认 |
| --- | --- | --- |
| Query 改写 | 开 / 关 | — |
| 初步向量检索 TopK | 1–200 | 100 |
| 初步关键词检索 TopK | 1–200 | 100 |
| 排序模型模式 | 问答 / 相似 | — |
| 相似度阈值 | 0.01–1.0 | — |
| 最大召回数量 | 1–20 | 5 |
| 标签过滤 | 字符串数组 | — |
| 知识库权重（检索服务） | 0.5–2 | 1 |

检索流程：Query 改写 → 向量 + 关键词双路召回 → Rerank 精排并过滤低分 → 加权后按分数倒序返回。参数细节见 [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)。

### 生成控制（问答服务）

文件预解析（全文引用 / 切片检索）、拒答（自定义话术）、防泄漏、多模态回复、引用标注。检索模式分**极速**（单轮）与**多轮智能检索**（Agentic，自动意图识别、Query 改写、知识库路由，可配 ReAct 最大轮次）。参见 [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)。

> **注意**：问答提示词长度上限在不同文档中不一致——[知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) 写「最多 50000 个字符」，[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 写「最多 500 字符」。以控制台实际校验为准。

> **注意**：标签长度上限同样存在冲突：[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 为每个 32 字符，[文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) 与 [文件自动打标](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) 为 64 字符（每篇文档最多 100 个标签）。标签仅支持中文、英文字母、数字、`_`、`-`。

## 使用方式

### 1. 控制台快速上手

创建知识库（文档搜索 + 基础文档问答）→ 上传文件 → 等待状态变为「已就绪 / 解析完成」→ 在 Playground 切换「知识检索 / 知识问答」验证召回与引用。首次登录自动开通服务并发放 720 小时免费额度。步骤见 [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)。

### 2. REST API

服务地址 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头）。

| 接口 | 路径 | 关键参数 |
| --- | --- | --- |
| 知识搜索（应用级联合检索） | `POST /api/v1/indices/knowledge/search` | `query`、`agent_id` |
| 知识问答（SSE 流式） | `POST /api/v2/apps/knowledge/chat` | `agent_id`、消息历史 |
| 底层检索（单知识库） | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` |

```bash
curl -X POST https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "如何配置切片策略？", "agent_id": "aid-xxxxxxxx"}'
```

底层检索直接返回向量 + 关键词召回结果，**不做重排**；需要 Rerank 精排请走知识搜索接口。渠道对比与示例见 [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)。

知识库管理类接口（创建索引、上传文档、切片增删改）走阿里云 OpenAPI（`bailian 2023-12-29`）+ AccessKey 鉴权，需安装百炼 SDK 并配置 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`WORKSPACE_ID`；RAM 子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间。完整示例见 [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。

### 3. CLI / MCP / Skill

```bash
bl knowledge search --query "如何配置切片策略？" --agent-id <检索服务ID>
bl knowledge chat  --message "如何配置切片策略？" --agent-id <问答服务ID>
```

初始化与同步：`bl knowledge init`、`bl knowledge doc sync`、`bl knowledge doc import`。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自 CLI 2.5.0 起已移除，改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`。CLI 能力目前仅对中国站账号开放，见 [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md)。

AI 编码工具可通过 Skill 一键接入（Claude Code / Qoder / Qwen Code / Codex / Gemini CLI 等）：

```bash
npx skills add aliyun/alibabacloud-aiops-skills \
  --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code -y --full-depth
```

需 Node.js ≥ 18、已开通知识库服务（未开通返回 `403 Forbidden`）；`sk-sp-xxx`（Coding Plan Key）不支持知识库服务。安装后必须手动重启 Agent 客户端。详见 [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)。

### 4. 第三方框架

Dify（外部知识库）、Coze（MCP 或 API 插件）、n8n（HTTP Request 节点）、LangChain（自定义 Retriever）均基于同一套 DashScope 接口，示例见 [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md)。AgentScope 可通过自定义中间件实现 static 注入与 agentic 自主检索两种模式，见 [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)。

### 5. 数据接入与同步

数据集（原数据连接）分**文件**、**表格**（平台托管）与**数据库**（流处理，MySQL / PostgreSQL / PolarDB-X 2.0）。文件数据集支持 OSS、飞书、钉钉、语雀、SharePoint 定时同步，周期可选一分钟 / 一小时（默认）/ 一天。同步文件为独立副本，源文件删除后副本仍保留，需手动删除。详见 [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) 与 [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md)。

> **注意**：旧版数据连接需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector。另：文件数据集存储上限在 [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) 中为 200,000 个文件 / 1 TB，而 [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 记为 100,000 个文件 / 1 TB，请以控制台配额为准。

## 限制与注意事项

**地域与权限**

- 知识库功能中国站仅支持**华北2（北京）**，国际站仅支持**新加坡**；其他地域（如法兰克福）不支持。
- RAM 子账号只能操作已加入业务空间的知识库；主账号可操作全部空间。

**容量上限**

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆分） |
| 单次上传文件数 | 50 |
| 文档（doc/docx/ppt/pptx/pdf） | 150 MB 或 1000 页 |
| 纯文本 / 表格（文档搜索） | 建议 ≤ 10 MB，表格 ≤ 10 万行 |
| 数据表（数据查询） | ≤ 20 MB |
| 图片 | ≤ 20 MB，最短边 > 15px，长边 < 8192px，长宽比 < 50 |
| 音视频 | ≤ 512 MB；标准版知识库最多 10 个文件，旗舰版无限制 |
| 单服务绑定知识库数 | 15（须同一业务空间） |
| 知识库名称 / 描述 | 1–20 字 / 200 字 |
| 切片内容 / 标题 | 0–6000 字 / 0–50 字 |

**易踩坑点**

- 切片方式、最大分段长度、向量模型在创建/导入后**不可更改**，需重建知识库。
- 最大召回数量硬上限 20，单次问答最多 20 个切片进入模型；超长文档无法一次读全（影响自动打标等方案）。
- 多知识库联合检索/问答要求各库位于同一业务空间。
- 知识库路由与多轮智能检索会额外调用大模型，产生模型费用；Playground 问答同样计费。
- 多轮对话中服务端**无状态**，必须回传完整工具调用链路（`assistant.tool_calls` + `tool` 结果），否则会重复检索，见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)。
- 效果优化优先排查源文档排版（避免合并单元格、水印，优先 Markdown）、统一实体表述、启用 Query 改写与标签/Metadata 过滤，方法论见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)。

**可观测性**

检索调用日志可投递至日志服务 SLS（角色 `AliyunServiceRoleForSFMAccessSLS`），关键字段包括 `request_id`、`pipeline_id`（知识库 ID）、`workspace_id`、`path`、`latency`、`response_status_code`、`response_code`、`request_body`、`response_body`，可用于审计、慢查询分析与告警。关闭开关只停止新日志投递，历史日志仍按 SLS 计费，需删除 LogStore 才彻底停止。详见 [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)


