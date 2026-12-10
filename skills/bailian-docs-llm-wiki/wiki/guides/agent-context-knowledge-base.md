# agent context knowledge base

百炼 Knowledge（原 RAG）为 Agent 提供企业级知识上下文：文档上传后平台自动完成解析、切片、向量化与索引，再通过检索服务或问答服务对外提供多路召回与带引用的流式回答。开发者既可以在控制台配置知识库与检索策略，也可以直接调用 DashScope API、MCP Server、CLI 或 Skill 把私有知识接入自有应用与 Agent 框架。本文汇总知识库类型、关键参数、接入方式与容量限制，便于快速定位实现细节。

## 核心链路与概念

处理链路固定为：**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**。其中切片决定检索的最小单元，向量化决定语义匹配精度，两者在导入数据时配置且**创建后不可更改**，详见 [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。

关键实体关系：

| 实体 | 作用 |
| --- | --- |
| 业务空间（workspace） | 资源隔离顶层容器，API Key、知识库、服务须属于同一空间 |
| 数据集（Connector） | 外部数据源接入通道（文件 / 表格 / 数据库） |
| 知识库（index_id） | 一组文档 + 共享的切片、嵌入、索引配置 |
| 检索服务 / 问答服务（agent_id） | 对外调用入口，可绑定多个知识库并独立调参 |

完整术语见 [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md)。

## 支持的知识库类型与模型

### 知识库类型

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**需要进一步选择使用场景：`基础文档问答`、`视觉理解（富文本文档）`、`极速问答`。版本上分标准版（0.03 元/小时，共享算力）与旗舰版（0.2 元/RCU/小时，可配更高 QPS），Wiki 与本体知识图谱仅旗舰版可用。配置项详见 [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。

> **注意**：控制台已下线"图文并茂回复"场景入口，但 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，新建知识库不建议使用该取值。

### 模型清单

| 用途 | 可选模型 | 默认 |
| --- | --- | --- |
| 文本向量 | qwen3.7-text-embedding、text-embedding-v4 | qwen3.7-text-embedding |
| 排序 / 混排 | qwen3.7-text-rerank、qwen3-rerank、qwen3-rerank-hybrid、qwen3-vl-rerank、不使用模型 | qwen3.7-text-rerank |
| 问答生成 | qwen3.8-max、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus | qwen3.8-max |
| 文档解析 | 电子文档解析、文档智能解析、大模型文档解析、Qwen-VL 解析、音视频解析 | 按文件类型自动选择 |

问答服务当前仅提供多模态生成模型，实际可选列表以控制台下拉框为准，参见 [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。向量模型与切片策略同样在创建后锁定，更换需重建知识库。

## 关键参数

### 索引侧（导入数据时配置）

| 参数 | 默认 | 范围 / 说明 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值支持常量、变量（`file_name`/`cat_name`）、大模型、正则 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |
| 向量存储 | 平台存储 | 可选自购 ADB-PG |

选型经验：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

### 检索侧（服务配置）

全局参数：知识库路由（开关，依赖大模型判定，产生模型费用）、混排模型及其模式（问答 / 相似 / 自定义高级）、最大召回数量 1–20。单服务最多绑定 **15 个知识库**，每库权重 0.5–2（默认 1）。

单库独立参数：

| 参数 | 默认 | 范围 |
| --- | --- | --- |
| Query 改写 | 关 | 开 / 关（多轮智能模式下由 Agent 自动改写） |
| 初步向量检索 TopK | 100 | 1–200 |
| 初步关键词检索 TopK | 100 | 1–200 |
| 相似度阈值 | — | 0.01–1.0 |
| 最大召回数量 | 5 | 1–20 |
| 标签过滤 | — | 按文档标签缩小检索范围 |

检索流程为 Query 改写 → 向量 + 关键词双路召回 → Rerank 精排并过滤低分 → 加权分数倒序返回，详见 [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)。

### 生成侧（问答服务）

- 检索模式：`极速`（单轮直答）/ `多轮智能检索`（Agentic 多轮规划，可配 ReAct 最大轮次）。
- 模型参数：`temperature`、`enable_thinking`。
- 生成控制：文件预解析（全文引用 / 切片检索）、拒答话术、防泄漏、多模态回复、引用标注。

> **注意**：问答提示词长度上限在不同文档中不一致——[知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) 写"最多 50000 个字符"，而 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 写"最多 500 字符"。标签长度同样存在冲突（自动打标实践为单个 64 字符、每文档 100 个；容量页为每个 32 字符）。以控制台校验与实际 API 报错为准，长提示词建议先做小样本验证。

## 使用方式

### 1. 控制台三步走

创建知识库并上传文件 → 等待状态变为**已就绪 / 解析完成** → 在 Playground 切换"知识检索 / 知识问答"验证召回与引用 → 创建并发布检索或问答服务。上手流程见 [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md)。首次登录自动开通服务并发放 720 小时免费额度。

### 2. REST API

服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权头 `Authorization: Bearer <API-Key>`（`sk-` 开头）。

| 接口 | 路径 | 关键参数 |
| --- | --- | --- |
| 知识搜索（推荐） | `POST /api/v1/indices/knowledge/search` | `query`、`agent_id` |
| 知识问答（SSE 流式） | `POST /api/v2/apps/knowledge/chat` | `agent_id`、消息历史 |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` |

```bash
curl -X POST 'https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search' \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d '{"query": "如何配置切片策略？", "agent_id": "aid-xxxxxxxx"}'
```

应用级接口的检索策略（多库权重、路由、混排）由 `agent_id` 对应的服务配置驱动，调用方无需重复传参；底层检索接口直接返回向量 + 关键词召回结果，**不做重排**。渠道对比与示例见 [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md)。

知识库管理类接口（创建索引、上传导入等）走阿里云 OpenAPI `bailian 2023-12-29` + AccessKey 鉴权，子账号需 `AliyunBailianDataFullAccess` 并加入业务空间，参见 [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

### 3. CLI / Skill / MCP

```bash
bl knowledge search --query "如何配置切片策略？" --agent-id <检索服务ID>
bl knowledge chat  --message "如何配置切片策略？" --agent-id <问答服务ID>
```

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自 CLI **2.5.0** 起移除，旧脚本需迁移到 `bl knowledge search --agent-id`。CLI 知识库能力目前仅对中国站账号开放，见 [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md)。

AI 编码工具可通过 Skill 一键接入（Node.js ≥ 18）：

```bash
npx skills add aliyun/alibabacloud-aiops-skills \
  --skill alibabacloud-bailian-rag-knowledgebase \
  --agent claude-code -y --full-depth
```

支持 Claude Code、Qoder、Qwen Code、Codex、Gemini CLI、GitHub Copilot 等；安装后**必须重启客户端**才会加载。凭证优先读 `~/.aliyun/config.json` 的 `dashscope.api_key`，其次读环境变量 `DASHSCOPE_API_KEY`。注意 `sk-sp-xxx`（Coding Plan Key）不支持知识库服务，未开通服务会返回 `403 Forbidden`，详见 [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md)。

### 4. 框架与第三方集成

- **AgentScope**：自定义中间件调用知识检索 API，`static` 模式在 `on_system_prompt` 注入检索结果，`agentic` 模式通过 `list_tools` 暴露 `search_knowledge` 工具由模型自主调用（示例基于 AgentScope 2.0.4，需 Python ≥ 3.11），见 [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md)。
- **Dify / Coze / n8n / LangChain**：分别通过外部知识库、MCP 或自定义插件、HTTP Request 节点、自定义 Retriever 接入，见 [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md)。

### 5. 多轮对话必须回传工具调用历史

问答服务是**无状态**的，服务端不保存上下文。若下一轮只传 user/assistant 文本，模型看不到中间的检索过程，会重复检索并可能给出不一致答案。正确做法是把 `assistant.tool_calls` 与对应的 `tool` 返回结果一并作为历史消息传入，完整示例见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md)。

## Wiki 与本体知识图谱

旗舰版文档知识库（场景为基础文档问答）可开启 Wiki，由大模型从文档提取摘要、实体、概念，生成主题化的 Wiki Page 并构建**独立索引**参与召回；本体知识图谱基于 Page 关联生成关系视图，**图谱数据本身不参与检索**。

关键配置：抽取模型、提取粒度（聚焦 / 标准 / 详尽）、Wiki 内容生成要求（≤4000 字）、Wiki 提取重点（≤4000 字）、更新方式（自动更新按 Token 计费）。

Wiki 与切片检索互补而非替代：Wiki 适合主题理解、实体查询、概念解释；合同条款、错误码、精确数值等需逐字核对的场景，必须同时使用切片检索并查看来源文档。配置与端到端流程见 [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) 与 [Wiki 最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md)。

## 数据接入与同步

数据集分**平台托管**（文件、表格）与**流处理**（数据库：MySQL、PostgreSQL、PolarDB-X 2.0，数据留在原库实时访问）。语雀、OSS、钉钉、飞书、SharePoint 不是独立数据集类型，仅作为文件数据集的导入与同步来源。

定时同步规则位于文件数据集详情页的**定时同步**页签，周期可选一分钟 / 一小时（默认）/ 一天。同步文件以**独立副本**存储，源文件删除后平台副本仍保留，需手动清理。钉钉同步每次消耗开放平台 API 配额，高频周期需提前评估；OSS 通过服务关联角色访问，需为 Bucket 添加 `bailian-datahub-access` 标签。规则细节见 [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md)。

> **注意**：Knowledge 旧版数据连接需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector，新项目建议直接使用新版，见 [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md)。

## 限制与注意事项

### 容量上限

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 单次上传文件数 | 50 |
| 文档（doc/docx/ppt/pptx/pdf） | ≤150 MB 或 1000 页 |
| 纯文本（md/txt/html） | 建议 ≤10 MB |
| 表格（文档搜索 / 数据查询） | 建议 ≤10 MB、10 万行 / ≤20 MB |
| 图片 | ≤20 MB，最短边 >15px，长边 <8192px，长宽比 <50 |
| 音视频 | ≤512 MB；标准版知识库最多 10 个文件，旗舰版无限制 |
| 单服务绑定知识库数 | 15 |
| 文件数据集平台托管存储 | 100,000 个文件 / 1 TB |

完整清单见 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md)。

### 开发注意事项

1. **地域限制**：知识库功能中国站仅支持华北2（北京），国际站仅支持新加坡，其他地域不可用。
2. **不可变配置**：切片方式、最大分段长度、向量模型在创建/导入后不可更改，调整需重建索引。
3. **召回天花板**：单次问答最多 20 个切片进入模型。文档切片数超过 20 时无法一次读全，自动打标等"全文覆盖"类方案需拆分文档或分批处理，见 [文件自动打标](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md)。
4. **标签约束**：标签是字符串数组，无字段类型概念，仅支持中文、英文字母、数字、`_`、`-`，不支持冒号与空格；建议用 `字段名_值` 形式表达语义。标签过滤按 `tags` 生效，**不支持按文档 ID 过滤**。
5. **额外计费点**：知识库路由、Query 改写、Rerank、Wiki 生成均会调用大模型并按 Token 计费；Playground 问答同样消耗额度。
6. **效果优化顺序**：先建 ≥100 条评测集跑基线，再按"检索无效 / 召回不相关 / 生成不准"分类诊断，常用手段为统一术语、启用 Query 改写、标签过滤、Metadata 抽取，方法论见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md)。
7. **可观测性**：在知识库列表页开启"监控配置 → 检索日志"后，调用日志秒级投递到 SLS，可按 `request_id`、`pipeline_id`、`latency`、`response_code` 排查。关闭开关只停止新日志投递，历史日志仍按 SLS 计费，需删除 LogStore 才彻底停止，见 [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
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


