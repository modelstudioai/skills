# agent context knowledge base

百炼 Knowledge（原 RAG）为 Agent 提供企业级知识上下文：上传文档后平台自动完成解析、切片、向量化与索引，再通过检索服务或问答服务对外提供多路召回与带引用的流式回答。开发者可通过 REST API、MCP Server、CLI 或 Agent Skill 将私有知识接入自有应用与智能体框架。本文汇总知识库类型、关键参数、调用方式与容量限制。

## 核心概念与处理链路

RAG 的完整链路为：**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**。切片是最小检索单元，通常 256–4096 token；Top-K 常用 3–10；相关性分数范围 0–1。详见 [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md)。

关键实体关系：

- **数据集**：外部数据源接入通道（文件 / 表格 / 数据库），支持 OSS、飞书、钉钉、语雀、SharePoint 定时同步。
- **知识库**：一组文档的逻辑集合，共享切片、嵌入与索引配置。
- **检索服务 / 问答服务**：对外调用入口，可绑定多个知识库（最多 15 个），发布后获得 `agent_id`。
- **业务空间**：资源隔离单元，API Key、知识库与服务须属于同一空间。

### 知识库类型

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索类型需进一步选择使用场景：**基础文档问答**、**视觉理解（富文本文档）**、**极速问答**。版本上分标准版（0.03 元/小时，共享算力）与旗舰版（0.2 元/RCU/小时，更高 QPS）。配置细节见 [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。

> **注意**：控制台已下线"图文并茂回复"场景入口，但 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建时使用。

### Wiki 与本体知识图谱（仅旗舰版）

旗舰版文档知识库可开启 Wiki，由大模型从文档提取摘要、实体、概念，生成主题化的 Wiki Page 并构建**独立索引**参与检索召回；本体知识图谱基于 Page 关联生成关系视图，**图谱数据本身不参与检索**。Wiki 不替代切片索引——合同条款、错误码、精确数值等需核对原文的场景应同时保留切片检索。详见 [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md)。

## 关键参数

### 索引设置（创建时确定，之后不可更改）

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | 另可选 text-embedding-v4 |
| Metadata 抽取 | 关 | 最多 5 个字段，取值方法：常量 / 变量 / 大模型 / 正则 / 关键词 |

切片选型建议：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。参见 [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。

### 检索参数（服务级，可随时调整）

| 参数 | 范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开/关 | 结合会话历史补全查询 |
| 初步向量 / 关键词检索 TopK | 1–200（默认 100） | 各路初步召回数量 |
| 排序模型 | qwen3.7-text-rerank（默认）/ qwen3-rerank 系列 / qwen3-vl-rerank / 不使用 | 多模态库选 vl-rerank |
| 相似度阈值 | 0.01–1.0 | 过滤低分切片 |
| 最大召回数量 | 1–20 | 最终返回切片数 |
| 知识库权重 | 0.5–2（默认 1） | 多库联合检索时的排序优先级 |
| 标签过滤 | — | 按文档标签缩小检索范围 |

全局层面还可开启**知识库路由**（大模型判断查哪些库，产生模型调用费用）与**混排模型**。完整说明见 [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)。

### 问答服务参数

- **生成模型**：qwen3.8-max（默认）、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus，均为多模态模型，以控制台下拉列表为准；可配 `temperature`、`enable_thinking`。
- **检索模式**：极速（单轮）/ 多轮智能检索（Agentic，自动意图识别、Query 改写、库路由，可配 ReAct 最大轮次）。
- **生成控制**：文件预解析（全文引用 / 切片检索）、拒答、防泄漏、多模态回复、引用标注。

> **注意**：[知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) 中提示词上限为 **50000 字符**，而 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 写的是 **500 字符**，两处不一致，实际以控制台校验为准。

> **注意**：标签长度限制存在冲突——容量与限制页写"每个最多 32 字符"，而 [文件自动打标](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) 实践写"单个最多 64 字符、每篇文档最多 100 个"。标签仅支持中文、英文字母、数字、`_`、`-`，不支持冒号和空格。

## 使用方式

### 快速上手（3 步）

1. 控制台 **知识管理 → 创建**，选标准版 + 文档搜索 + 基础文档问答，上传文件，等待状态"已就绪"。
2. 在 Playground 切换"知识问答"验证召回与回答质量（会消耗额度）。
3. 通过 API 接入应用。首次开通赠送 720 小时免费额度。详见 [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md)。

### REST API

服务地址 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`（`sk-` 开头；`sk-sp-` 开头的 Coding Plan Key **不支持**知识库服务）。

| 接口 | 路径 | 关键参数 | 说明 |
| --- | --- | --- | --- |
| 知识搜索 | `POST /api/v1/indices/knowledge/search` | `agent_id`、`query` | 应用级联合检索，策略由检索服务配置驱动（推荐） |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | `agent_id`、消息历史 | SSE 流式问答 |
| 底层检索 | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` | 单库直接召回，**不做重排** |

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "<检索服务ID>", "query": "如何配置切片策略？"}'
```

知识库管理类接口（创建索引、导入文档等）走阿里云 OpenAPI（bailian 2023-12-29）+ AccessKey 鉴权，子账号需 `AliyunBailianDataFullAccess` 策略并加入业务空间，见 [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

### 多轮对话：必须传递工具调用历史

Knowledge Agent 是**无状态服务**，服务端不保存上下文。多轮追问时若只传 user/assistant 文本历史，模型看不到中间检索过程，会重复检索。正确做法是把完整的 `assistant.tool_calls` + `tool` 返回结果一并放入历史消息。端到端示例见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md)。

### CLI / MCP / Skill / 第三方

- **CLI**：`bl knowledge search --agent-id <检索服务ID> --query "..."`、`bl knowledge chat --agent-id <问答服务ID> --message "..."`。仅中国站账号可用。
- **MCP Server**：供 Qoder / Claude Code / Codex 等 MCP 客户端直接调用，接入信息在控制台"服务渠道"页获取。
- **Agent Skill**：`npx skills add aliyun/alibabacloud-aiops-skills --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code -y --full-depth`，需 Node.js ≥18，装完**必须重启 Agent 客户端**。详见 [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md)。
- **第三方平台**：Dify（外部知识库）、Coze（MCP / API 插件）、n8n（HTTP Request 节点）、LangChain（自定义 Retriever），均基于 DashScope API，见 [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md)。
- **AgentScope**：通过自定义中间件调用知识检索 API，支持 static（注入 system prompt）与 agentic（暴露 `search_knowledge` 工具）两种模式，见 [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md)。

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）已从 CLI **2.5.0** 起移除，请改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`。旧文档中的该命令已过时。

> **注意**：旧版"数据连接"需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector，见 [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md)。

## 限制和注意事项

### 容量上限

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 单次上传文件数 | 50 |
| 文档单文件 | 150 MB 或 1000 页（PDF/DOCX/PPTX 等） |
| 图片 | ≤ 20 MB，最短边 > 15px，长边 < 8192px，长宽比 < 50 |
| 音视频单文件 | ≤ 512 MB；标准版音视频库最多 10 个文件，旗舰版无限制 |
| 单服务绑定知识库数 | 15（须同一业务空间） |
| 平台托管文件数据集 | 1 TB 存储（限时免费） |
| 批量删除切片 | 单次 10 个 |

> **注意**：平台托管文件数据集的文件数上限在不同文档中不一致——[数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) 写 200,000 个，容量与限制页写 100,000 个，请以控制台实际配额为准。

### 地域与不可变配置

- 知识库功能中国站仅支持**华北2（北京）**，国际站仅支持**新加坡**，其他地域不可用。
- **切片方式、最大分段长度、嵌入模型创建后不可更改**，导入前务必确认；调优只能重建索引。
- 多知识库联合检索/问答要求各库位于同一业务空间。

### 效果与运维要点

- 单次问答最多 20 个切片进入模型（最大召回上限），超长文档无法一次完整读取，自动打标等场景需拆分或分批。
- 检索效果优化遵循"建立评估基线（≥100 条评测集）→ 诊断 → 改进"流程：补充内容、统一术语、启用 Query 改写、标签过滤、Metadata 抽取，详见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md)。
- 定时同步的文件是**独立副本**，源文件删除后平台副本仍保留，需手动清理；钉钉同步消耗开放平台 API 配额，高频周期需评估配额。
- 检索日志可投递到 SLS 做审计与告警（字段含 `request_id`、`pipeline_id`、`latency`、`response_code` 等）；关闭开关只停止新投递，历史日志仍按 SLS 计费，彻底停止需删除 LogStore。见 [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [应用集成](../../raw/application-user-guide/agent-context/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)
- [参考](../../raw/application-user-guide/agent-context/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)


