# agent context knowledge base

Knowledge（原 RAG）是百炼平台面向 Agent 的企业级知识库与检索服务：文档上传后自动完成解析、切片、向量化与索引构建，再通过控制台或 API 提供多路召回检索与基于大模型的流式问答。开发者既可以用它做单库底层检索，也可以把多个知识库组合成检索服务 / 问答服务，供自有后端、MCP 客户端、CLI 与第三方 Agent 平台调用。本页汇总模型选型、关键参数、调用方式与容量限制，细节以各原始文档为准（入口见 [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md)）。

## 支持的功能与模型

### 知识库类型与版本

| 类型（控制台名称） | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | 自然语言转 SQL（NL2SQL） |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding，以图搜图 |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索类型还需选择使用场景：**基础文档问答**、**视觉理解（富文本文档）**、**极速问答**；其他类型无场景选项。版本分 **标准版**（0.03 元/小时，共享计算资源）与 **旗舰版**（0.2 元/RCU/小时，可配置更高算力与检索 QPS）。配置流程见 [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) 中使用的是旧称"文档知识库 / 数据知识库 / 图片知识库 / 音视频知识库"，与控制台的"文档搜索 / 数据查询 / 图片问答 / 音视频搜索"为同一组类型，以控制台名称为准。另，控制台已下线"图文并茂回复"场景入口，但 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建时使用。

### 模型选型

| 环节 | 可选模型 | 默认 |
| --- | --- | --- |
| 向量化（Embedding） | `qwen3.7-text-embedding`、`text-embedding-v4` | `qwen3.7-text-embedding` |
| 单库排序 / 多库混排（Rerank） | `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`、不使用模型 | `qwen3.7-text-rerank` |
| 问答生成 | `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus`（均为多模态模型） | `qwen3.8-max` |
| 文档解析 | 电子文档解析 / 文档智能解析 / 大模型文档解析 / Qwen-VL 解析 / 音视频解析 | 按文件类型自动选择 |

纯文本知识库选 `qwen3.7-text-rerank` 或 `qwen3-rerank` 系列；多模态知识库选 `qwen3-vl-rerank`。生成模型可配置 `temperature` 与 `enable_thinking`。

### Wiki 与本体知识图谱（仅旗舰版）

开启后，系统用大模型从文档抽取摘要、实体、概念，生成主题化的 **Wiki Page** 并构建**独立索引**参与召回；同时基于 Page 关联生成**本体知识图谱**（仅用于浏览展示，**不参与检索**）。关键配置：抽取模型、提取粒度（聚焦 / 标准 / 详尽）、Wiki 内容生成要求（≤4000 字）、Wiki 提取重点（≤4000 字）、更新方式。Wiki 生成按实际输入/输出 Token 计费。详见 [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) 与 [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md)。

> **注意**：Wiki 不替代切片与向量索引。合同条款、错误码、精确数值等需逐字核对的问题，必须同时使用切片检索并查看来源文档，不要仅依赖模型生成内容。

## 关键参数

### 索引与切片（导入时配置，创建后不可更改）

| 参数 | 默认 | 范围 / 取值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 |
| Excel 表头拼装 | 关 | 开 / 关 |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |

选型建议：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。见 [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。

### 检索参数

全局（对所有绑定知识库生效）：

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| 知识库路由 | 开 / 关 | 由大模型判定需查询哪些库，产生模型调用费用 |
| 混排模型 / 模式 | 见上表；问答 / 相似 / 自定义高级模式 | 关闭则各库独立排序 |
| 最大召回数量 | 1–20 | 混排后最终返回切片总数 |

单库独立配置：

| 参数 | 取值 | 默认 |
| --- | --- | --- |
| Query 改写 | 开 / 关 | — |
| 初步向量检索 TopK | 1–200 | 100 |
| 初步关键词检索 TopK | 1–200 | 100 |
| 排序模型 / 模式 | 问答 / 相似 | `qwen3.7-text-rerank` |
| 相似度阈值 | 0.01–1.0 | — |
| 最大召回数量 | 1–20 | 5 |
| 标签过滤 | 文档标签 | — |
| 知识库权重（检索服务） | 0.5–2 | 1 |

检索链路：Query 改写 → 向量 + 关键词双路召回 → Rerank 精排与阈值过滤 → 加权分数倒序返回。详见 [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)。

### 问答生成控制

- **检索模式**：极速（单轮，可开关 Query 改写）/ 多轮智能检索（Agentic 多轮规划，自动意图识别、改写、路由，可配 ReAct 最大轮次）。
- **文件预解析**：允许调试窗口上传附件，模式为全文引用或切片检索。
- **拒答 / 防泄漏**：检索不足时返回自定义拒答话术；检测到原文泄漏风险时返回防护回复。
- **多模态回复 / 引用**：回答中携带图片等多模态内容、标注引用来源。
- **优先级**：开启后每个知识库可设高/中/低。

完整说明见 [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。

## 使用方式

### 1. 控制台快速验证

创建知识库（文档搜索 + 基础文档问答）→ 上传文件 → 等待状态 **已就绪 / 解析完成** → 在 Playground 切换"知识检索 / 知识问答"验证召回与引用。`index_id` 在知识管理页点击知识库复制，`workspace_id` 在业务空间管理获取。流程见 [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md)。

### 2. REST API

服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头）。

| 接口 | 路径 | 关键参数 |
| --- | --- | --- |
| 知识搜索（推荐） | `POST /api/v1/indices/knowledge/search` | `query`、`agent_id`（已发布的检索服务 ID） |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | `agent_id`（问答服务 ID），SSE 流式返回 |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` |

```bash
curl -X POST 'https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -d '{"query": "如何配置切片策略？", "agent_id": "aid-xxxxxxxx"}'
```

底层检索直接返回向量 + 关键词召回结果，**不做重排**；需要 Rerank 精排请走知识搜索接口。返回 `data.nodes[]` 含 `score`、`text`、`metadata`（`doc_name`、`doc_id`）。渠道对比与示例见 [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md)。

知识库/文档/切片的**管理类**接口走阿里云 OpenAPI（`bailian 2023-12-29`）+ AccessKey 鉴权，子账号需 `AliyunBailianDataFullAccess` 并加入业务空间；检索类接口走 DashScope + API Key。两套鉴权不要混用，见 [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

### 3. CLI / MCP / Skill

```bash
bl knowledge search --query "如何配置切片策略？" --agent-id <检索服务ID>
bl knowledge chat  --message "如何配置切片策略？" --agent-id <问答服务ID>
```

初始化与同步用 `bl knowledge init`、`bl knowledge doc sync`、`bl knowledge doc import`。CLI 能力目前仅对中国站账号开放，见 [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md)。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自百炼 CLI **2.5.0** 起已移除，旧示例需改为 `bl knowledge search --agent-id`。

面向 AI 编码工具可安装 Skill（Node.js ≥18，需先开通知识库服务，否则返回 `403 Forbidden`）：

```bash
npx skills add aliyun/alibabacloud-aiops-skills \
  --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code -y --full-depth
```

支持 `claude-code`、`qoder`、`qwen-code`、`cursor`、`codex`、`gemini-cli`、`github-copilot`、`openclaw`；安装后**必须重启客户端**。Key 读取优先级：阿里云 CLI profile 的 `dashscope.api_key` → 环境变量 `DASHSCOPE_API_KEY` → CLI 自动创建。注意 `sk-sp-xxx`（Coding Plan Key）不支持知识库服务。详见 [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md)。

### 4. 第三方与框架集成

- **Dify**：外部知识库，填 Endpoint / API Key / 知识库 ID。
- **Coze**：MCP 工具或自定义 API 插件。
- **n8n**：HTTP Request 节点，推荐应用级 `knowledge/search`。
- **LangChain**：自定义 Retriever 包装 `rag/index/retrieve`。
- **AgentScope**：自定义中间件 `KnowledgeStudioRAGMiddleware`，`static` 模式经 `on_system_prompt` 注入检索结果，`agentic` 模式经 `list_tools` 暴露 `search_knowledge` 工具（示例基于 AgentScope 2.0.4，需 Python ≥3.11）。

参考 [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) 与 [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md)。

### 5. 多轮对话：必须回传工具调用历史

Knowledge Agent 是**无状态**服务，服务端不保存上下文。若下一轮只传 user/assistant 文本，模型看不到中间检索过程，会重复检索并可能给出不一致答案。正确做法是把 `assistant.tool_calls` 与 `tool` 返回结果一并作为历史消息传入。见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md)。

### 6. 数据接入与同步

数据集类型分**文件**、**表格**（平台托管）与**数据库**（流处理，MySQL / PostgreSQL / PolarDB-X 2.0，仅 DMS 导入方式支持执行 SQL）。语雀、OSS、钉钉、飞书、SharePoint 不是独立类型，只作为文件数据集的导入与同步来源。同步周期可选一分钟 / 一小时（默认）/ 一天；同步文件为**独立副本**，源文件删除后副本仍保留，需手动删除。OSS 走服务关联角色，需给 Bucket 打 `bailian-datahub-access` 标签；钉钉每次同步消耗开放平台 API 配额。见 [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md)。

> **注意**：面向 Agent 场景的新版 Connector 已上线，旧版数据连接需在 **2026 年 9 月 30 日**前完成迁移，新项目建议直接使用 Connector。

## 限制与注意事项

### 容量上限

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 单次上传文件数 | 50 |
| 文档（doc/docx/ppt/pptx/pdf） | ≤150 MB 或 1000 页 |
| 表格（文档搜索库 xls/xlsx） | 建议 ≤10 MB、10 万行；数据查询库 ≤20 MB |
| 图片 | ≤20 MB，最短边 >15px，长边 <8192px，长宽比 <50 |
| 音视频 | 单文件 ≤512 MB，单次 50 个；音视频库文件总数标准版 10 个、旗舰版无限制 |
| 单服务绑定知识库数 | 15（须同一业务空间） |
| 服务名称 / 描述 | 40 / 200 字符 |
| 知识库名称 / 描述 | 1–20 字（空间内唯一）/ 200 字 |
| 手动切片内容 / 标题 | 0–6000 字 / 0–50 字 |

完整清单见 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md)。

### 文档间不一致点

> **注意**：问答提示词长度存在冲突——[知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) 写"最多 50000 个字符"，而 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 写"最多 500 字符"。以控制台实际校验为准，长提示词上线前先做验证。

> **注意**：标签长度限制不一致——容量与限制页写"每个最多 32 字符"，[文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) 与 [文件自动打标](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) 写"单个最多 64 字符、每篇文档最多 100 个"。建议按 32 字符保守设计标签命名。

> **注意**：文件数据集平台托管容量，[数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) 提到"最大 200,000 个文件"，容量与限制页为"100,000 个文件 / 1 TB（限时免费）"，以控制台配额面板为准。

### 其他要点

- **地域**：知识库功能中国站仅支持**华北2（北京）**，国际站仅支持**新加坡**；其他地域（如法兰克福）不可用。
- **不可变更项**：切片方式、最大分段长度、嵌入模型在导入/创建时确定，**创建后不可更改**，改动需重新导入。
- **标签约束**：字符串数组，无字段类型概念；仅支持中文、英文字母、数字、`_`、`-`，不支持冒号与空格。建议用 `字段名_值` 形式（如 `产品_阿里云百炼`），多值拆成多个标签。标签过滤按 `tags` 生效，**不支持按文档 ID 过滤**。
- **单次问答最多 20 个切片进入模型**：自动打标等需要"读全文"的场景，文档切片数超过 20 时必须拆分或分批处理。
- **计费**：知识库按版本小时计费；问答、Query 路由、Wiki 生成均产生模型 Token 费用；首次登录自动开通并发放 720 小时免费额度。
- **可观测性**：检索调用可投递到 SLS（角色 `AliyunServiceRoleForSFMAccessSLS`），关键字段 `request_id`、`pipeline_id`（知识库 ID）、`workspace_id`、`path`、`latency`、`response_code`、`response_body`。关闭开关只停止新日志投递，历史日志仍按 SLS 计费，需删除 LogStore 才彻底停止。见 [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。
- **效果优化顺序**：先建 ≥100 条评测集跑基线，再按"检索无效 / 召回不相关 / 生成不准"分类定位；常用手段为统一术语、优化源文档排版（优先 Markdown）、启用 Query 改写、标签过滤与 Metadata 抽取。见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [应用集成](../../raw/application-user-guide/agent-context/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/agent-context/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)


