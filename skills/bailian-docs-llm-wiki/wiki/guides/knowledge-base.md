# knowledge base

百炼 Knowledge（原 RAG）是托管式企业知识库与检索服务：文档上传后平台自动完成解析、切片、向量化与索引构建，再通过控制台或 DashScope API 提供多路召回检索与基于大模型的流式问答。开发者无需自建向量库和 Embedding 流水线，只需管理知识库内容、配置检索/问答服务，并通过 `agent_id` 或 `index_id` 调用接口。本页汇总知识库类型、可用模型、关键参数、接入方式与配额限制。

## 处理链路与核心实体

| 阶段 | 作用 |
| --- | --- |
| 解析 | 识别标题、段落、表格、图片、公式，结构化存储 |
| 切片（Chunking） | 拆分为最小检索单元，通常 256–4096 token |
| 向量化（Embedding） | 文本转向量，用于语义匹配 |
| 索引（Index） | 存储切片与向量 |
| 检索（Retrieval） | 向量 + 关键词多路召回 Top-K |
| 重排（Rerank） | 排序模型精排并过滤低分切片 |
| 生成（Generation） | 大模型基于召回内容生成回答 |

核心实体：**业务空间**（资源隔离）→ **知识库**（文档 + 切片 + 索引配置）→ **检索服务 / 问答服务**（对外调用入口，各自对应一个 `agent_id`）。详见 [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md)。

## 知识库类型与使用场景

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel / 图片 | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**类型需进一步选择使用场景：

- **基础文档问答**：召回切片后由模型生成答案（默认推荐）。
- **视觉理解（富文本文档）**：不切片，大模型直接理解视觉信息密集的文档。
- **极速问答**：面向高度结构化或简单文档的低延时问答。

版本选择：**标准版** 0.03 元/小时（共享算力，适合验证）；**旗舰版** 0.2 元/RCU/小时（可配置更高算力与检索 QPS，且只有旗舰版支持 Wiki）。首次登录控制台自动开通服务并发放 720 小时免费额度。配置细节见 [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md)。

> **注意**：控制台已下线"图文并茂回复"场景入口，但通过 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建知识库使用。

## 支持的模型

| 用途 | 可选模型 | 默认 |
| --- | --- | --- |
| 向量模型（Embedding） | `qwen3.7-text-embedding`、`text-embedding-v4` | `qwen3.7-text-embedding` |
| 排序 / 混排（Rerank） | `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`、不使用模型 | `qwen3.7-text-rerank` |
| 问答生成模型 | `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus`（均为多模态模型，以控制台下拉列表为准） | `qwen3.8-max` |
| 文档解析 | 电子文档解析、文档智能解析（版面 OCR）、大模型文档解析、Qwen-VL 解析、音视频解析 | 按文件类型自动选择 |

多模态知识库（图片问答等）的 rerank 需选 `qwen3-vl-rerank`；纯文本库使用 `qwen3.7-text-rerank` 或 `qwen3-rerank` 系列。向量模型与向量存储（平台存储 / 自购 ADB-PG）在创建知识库时选定，**创建后不可更改**。

## 关键参数

### 索引与切片（导入数据时配置）

| 参数 | 默认 | 范围 / 取值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 / 关键词 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |

切片选型建议（见 [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md)）：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

> **注意**：切片方式与最大分段长度在**导入数据**时配置且创建后不可更改；向量模型则在**创建知识库**时选定。两者时机不同，规划时需分别确认，避免导入后才发现策略不合适而必须重建。

### 检索参数

全局（对所有绑定知识库生效）：

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| 知识库路由 | 开/关 | 由大模型判定需查询哪些库，会产生模型调用费用 |
| 混排模型 / 模式 | 见上表；问答模式 / 相似模式 / 自定义高级模式 | 多库结果统一排序 |
| 最大召回数量 | 1–20（默认 5） | 混排后最终返回切片总数 |
| 知识库权重 | 0.5–2（默认 1） | 越大排序优先级越高 |

单知识库独立配置：

| 参数 | 取值 | 默认 |
| --- | --- | --- |
| Query 改写 | 开/关 | — |
| 初步向量检索 TopK | 1–200 | 100 |
| 初步关键词检索 TopK | 1–200 | 100 |
| 排序模型 / 模式 | 问答模式 / 相似模式 | `qwen3.7-text-rerank` |
| 相似度阈值 | 0.01–1.0 | — |
| 最大召回数量 | 1–20 | 5 |
| 标签过滤 | 字符串数组，API 参数 `tags` | — |

检索流程：Query 改写（可选）→ 向量 + 关键词双路召回 → Rerank 精排并过滤阈值 → 按加权分数返回。详见 [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md)。

### 问答生成控制

- **检索模式**：`极速`（单轮检索后直接生成，可开 Query 改写）/ `多轮智能检索`（Agentic 多轮规划，自动意图识别、改写与库路由，可配 ReAct 最大轮次）。
- **模型参数**：`temperature`、`enable_thinking`。
- **生成开关**：文件预解析（全文引用 / 切片检索）、拒答（自定义话术）、防泄漏、多模态回复、引用来源标注。
- **知识库优先级**：高 / 中 / 低（需开启优先级开关）。

完整说明见 [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md)。

> **注意**：问答提示词长度上限在不同文档中不一致——[容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) 记为 500 字符，而知识问答文档记为 50000 字符。以控制台实际校验为准。

## 使用方式

### 1. 控制台快速验证

创建知识库 → 上传文件 → 等待状态变为**解析完成 / 已就绪** → 在 **Playground** 切换"知识检索 / 知识问答"验证召回与回答，可切换模型对比效果。参见 [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md)。

### 2. REST API（DashScope）

服务地址：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头，按 Key 自动路由业务空间）。

| 接口 | 路径 | 关键参数 |
| --- | --- | --- |
| 知识搜索（应用级联合检索） | `POST /api/v1/indices/knowledge/search` | `query`、`agent_id` |
| 知识问答（SSE 流式） | `POST /api/v2/apps/knowledge/chat` | `message`、`agent_id` |
| 底层检索（单库） | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` |

```bash
# 应用级检索：策略由已发布的检索服务配置驱动
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -d '{"query": "如何配置切片策略？", "agent_id": "aid-xxxxxxxx"}'

# 单库底层检索：不做 Rerank
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -d '{"index_id": "<知识库ID>", "query": "如何配置切片策略？", "top_k": 5}'
```

返回 `data.nodes[]`，每项含 `score`、`text`、`metadata`（`doc_name`、`doc_id` 等）。**底层检索接口不做重排**，需要 Rerank 请走 `knowledge/search` + `agent_id`。渠道对比见 [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md)。

### 3. 知识库管理 OpenAPI

知识库/文档/切片的增删改查走阿里云 OpenAPI（`bailian 2023-12-29`）+ AccessKey 鉴权，与检索用的 DashScope API Key 是两套体系：

```bash
export ALIBABA_CLOUD_ACCESS_KEY_ID='...'
export ALIBABA_CLOUD_ACCESS_KEY_SECRET='...'
export WORKSPACE_ID='llm-xxxxxxxx'
```

RAM 子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间，且只能操作已加入空间的知识库。该指南**仅适用于文档搜索类知识库**，见 [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md)。

### 4. CLI / MCP / Agent Skill

```bash
bl knowledge search --query "如何配置切片策略？" --agent-id <检索服务ID>
bl knowledge chat  --message "如何配置切片策略？" --agent-id <问答服务ID>
```

初始化与同步：`bl knowledge init`、`bl knowledge doc sync`、`bl knowledge doc import`。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自百炼 CLI **2.5.0 起已移除**，旧示例需改为 `bl knowledge search --agent-id`。CLI 知识库能力目前仅对中国站账号开放。

Agent Skill 安装（Node.js ≥ 18，装完必须手动重启客户端）：

```bash
npx skills add aliyun/alibabacloud-aiops-skills \
  --skill alibabacloud-bailian-rag-knowledgebase \
  --agent claude-code -y --full-depth
```

支持 `claude-code` / `qoder` / `qwen-code` / `cursor` / `codex` / `gemini-cli` / `github-copilot` / `openclaw`。Key 读取优先级：`~/.aliyun/config.json` 的 `dashscope.api_key` → 环境变量 `DASHSCOPE_API_KEY` → 阿里云 CLI 自动创建。**`sk-sp-xxx`（Coding Plan Key）不支持知识库服务**；服务未开通时调用返回 `403 Forbidden`。详见 [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md)。

### 5. 第三方与框架集成

- **Dify**：外部知识库（External Knowledge），填 Endpoint + API Key + 知识库 ID。
- **Coze**：MCP 工具或自定义 API 插件。
- **n8n**：HTTP Request 节点 POST 检索接口。
- **LangChain**：自定义 Retriever 包装 `rag/index/retrieve`，把 `nodes[].text` 映射为 `page_content`。
- **AgentScope**：自定义中间件 `KnowledgeStudioRAGMiddleware`，`static` 模式挂 `on_system_prompt` 注入检索结果，`agentic` 模式挂 `list_tools` 暴露 `search_knowledge` 工具（示例基于 AgentScope 2.0.4，需 Python ≥ 3.11）。

参考 [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md) 与 [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md)。

### 6. 多轮对话必须回传工具调用历史

问答 Agent 是**无状态**服务，服务端不保存上下文。若下一轮只传 user/assistant 文本，模型看不到中间检索过程，会重复检索并可能给出不一致答案。正确做法是把 `assistant.tool_calls` 与对应的 `tool` 返回结果一并作为历史消息传入。见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md)。

## 数据接入与同步

数据集（原数据连接）分三种类型：**文件**、**表格**（平台托管，可存平台或自有 OSS）、**数据库**（流处理，MySQL / PostgreSQL / PolarDB-X 2.0，数据留在原库）。语雀、OSS、钉钉、飞书、SharePoint 不是独立类型，仅作为文件数据集的导入与同步来源。

导入知识库时可选：上传文件（单次 ≤ 50 个）、选择类目（整类目导入，支持自动同步）、选择文件。定时同步规则在文件数据集详情页的**定时同步**页签创建，周期可选一分钟 / 一小时（默认）/ 一天。

要点：
- 同步文件在百炼是**独立副本**，源文件删除后副本仍保留，需手动删除。
- OSS 同步基于服务关联角色，需给 Bucket 打 `bailian-datahub-access` 标签；PostgreSQL 需 `wal_level=logical`；语雀仅支持公网版本。
- 钉钉同步每次消耗开放平台 API 配额，一分钟周期会快速耗尽配额。

> **注意**：旧版数据连接需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector，新项目建议直接评估 Connector。见 [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md)。

## Wiki 与本体知识图谱（旗舰版）

开启后一次解析同时生成两类内容：**Wiki Page**（模型提取的摘要/实体/概念主题页面，构建**独立索引参与检索召回**，可阅读、修订、回滚并溯源到原文）与**本体知识图谱**（页面关联视图，**不参与检索**，仅用于浏览）。

关键配置：抽取模型、提取粒度（聚焦 / 标准 / 详尽）、Wiki 内容生成要求（≤ 4000 字）、Wiki 提取重点（≤ 4000 字）、更新方式（自动更新按 Token 计费）。前提：旗舰版 + 文档搜索 + 基础文档问答。

> **注意**：Wiki 内容由模型生成，**不能替代原文**。合同条款、错误码、精确数值等需严格核对的场景，必须同时使用切片检索并查看来源文档。详见 [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md)。

## 容量与限制

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单业务空间知识库数 | 无限制 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 知识库名称 / 描述 | 1–20 字（空间内唯一）/ 200 字 |
| 单次上传文件数 | 50 |
| 文档（doc/docx/ppt/pptx/pdf） | ≤ 150 MB 或 1000 页 |
| 纯文本（md/txt/html）、表格（xls/xlsx，文档搜索库） | 建议 ≤ 10 MB，表格 ≤ 10 万行 |
| 数据表（数据查询库） | ≤ 20 MB |
| 图片 | ≤ 20 MB，最短边 > 15px，长边 < 8192px，长宽比 < 50 |
| 音视频 | ≤ 512 MB，单次 50 个；标准版库内总数 ≤ 10 个，旗舰版无限制 |
| 单服务绑定知识库数 | 15（须同一业务空间） |
| 服务名称 / 描述 | 40 / 200 字符 |
| 切片内容 / 标题 | 0–6000 字 / 0–50 字 |
| 数据集名称 / 描述 | 20 / 200 字 |

**地域限制**：中国站仅**华北2（北京）**，国际站仅**新加坡**；法兰克福等其他地域不支持知识库功能。

> **注意**：以下配额在不同文档中口径不一致，接入前请以控制台实际校验为准：
> - 标签长度：容量与限制文档记为每个 32 字符；[文件自动打标](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) 与文档管理文档记为单个 64 字符、每篇最多 100 个，且仅支持中文、英文字母、数字、`_`、`-`（不支持冒号、空格）。
> - 文件数据集平台存储：容量与限制文档记为 100,000 文件 / 1 TB；数据集文档记为 200,000 文件 / 1 TB。

## 注意事项与效果优化

**不可逆配置**：知识库类型、使用场景、向量模型、切片方式与最大分段长度创建/导入后不可更改；切片删除立即从索引移除且不可恢复。

**召回上限影响下游方案**：单次问答最多 20 个切片进入模型，因此"用问答服务给整篇文档自动打标"只适用于切片数 ≤ 20 的文档，超出需拆分或分批。另外标签过滤只支持 `tags`，**不支持按文档 ID 过滤**，单文档定位需先给该文档打一个唯一标签。

**效果优化按三阶段诊断**（详见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md)）：

1. 先建评估基线：≥ 100 条覆盖事实型/比较型/教程型/分析型的用例，跑一遍记录召回与回答。
2. 检索不到 → 补齐内容、优化源文档排版（优先 Markdown、去水印、避免合并/跨页表格）、统一实体术语、与查询语言保持一致、开启 Query 改写。
3. 召回不相关 → 用标签过滤缩小范围、开启 Metadata 抽取按产品/作者/类目/日期筛选、调整相似度阈值与 rerank 模式（问答模式 vs 相似模式）。

**日志与监控**：在知识库列表页 **监控配置** 授权 `AliyunServiceRoleForSFMAccessSLS` 并创建 LogStore 后，检索调用实时投递到 SLS（topic `log_dispatch`），关键字段 `request_id`、`pipeline_id`（知识库 ID）、`workspace_id`、`latency`、`response_status_code`、`response_code`、`request_body`、`response_body`。关闭开关只停止新日志投递，历史日志仍按 SLS 计费，需删除 LogStore 才彻底停止。见 [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。

**计费提醒**：知识库按版本小时计费；知识库路由、rerank、问答生成、Wiki 抽取与自动更新均产生模型调用费用；Playground 问答同样消耗额度。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/knowledge-base/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [创建知识库](../../raw/application-user-guide/knowledge-base/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [知识库API指南](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [容量与限制](../../raw/application-user-guide/knowledge-base/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)
- [知识检索](../../raw/application-user-guide/knowledge-base/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [参考](../../raw/application-user-guide/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [应用集成](../../raw/application-user-guide/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [服务渠道](../../raw/application-user-guide/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [快速配置到 Agent](../../raw/application-user-guide/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [第三方平台接入](../../raw/application-user-guide/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [最佳实践](../../raw/application-user-guide/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [使用 CLI](../../raw/application-user-guide/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [知识服务](../../raw/application-user-guide/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [接入 AgentScope](../../raw/application-user-guide/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [知识问答](../../raw/application-user-guide/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [数据集](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [数据接入](../../raw/application-user-guide/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [文档管理与解析](../../raw/application-user-guide/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [知识库定时数据同步指南](../../raw/application-user-guide/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [切片与向量化](../../raw/application-user-guide/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [快速开始](../../raw/application-user-guide/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [开始使用](../../raw/application-user-guide/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [Playground](../../raw/application-user-guide/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [核心概念](../../raw/application-user-guide/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)


