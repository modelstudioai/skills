# agent context knowledge base

百炼 Knowledge（原 RAG）是 Agent Context 下的企业知识库与检索服务：文档上传后平台自动完成解析、切片、向量化与索引，再通过控制台或 API 提供多路召回检索与基于大模型的流式问答。开发者既可以直接对单个知识库做底层检索，也可以创建「知识检索服务 / 知识问答服务」，用一个 `agent_id` 驱动多库联合检索与带引用的回答。本文汇总知识库类型、模型选择、关键参数、接入方式与容量限制。

## 能力与知识库类型

处理链路为：解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成。各阶段职责与术语见 [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md)。

创建知识库时需选择类型，类型决定数据形态与检索方式：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | 自然语言转 SQL（NL2SQL） |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding，以图搜图、图文问答 |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**类型需进一步选择使用场景：基础文档问答、视觉理解（富文本文档，不切片）、极速问答。

版本分为**标准版**（0.03 元/小时，共享计算资源）与**旗舰版**（0.2 元/RCU/小时，可配置更高算力与检索 QPS）。旗舰版文档知识库可开启 **Wiki 与本体知识图谱**：由大模型抽取摘要、实体、概念生成 Wiki Page 并构建独立索引参与召回；图谱仅用于关系展示，本身不参与检索。Wiki 不替代切片索引，配置与端到端流程见 [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) 与 [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md)。

> **注意**：控制台已下线「图文并茂回复」场景入口，但通过 API 创建知识库时 `knowledgeScene` 仍接受 `visual_document_qa`，不建议新建知识库使用（见 [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)）。

## 支持的模型

| 用途 | 可选模型 | 默认 |
| --- | --- | --- |
| 向量模型（创建知识库时选） | `qwen3.7-text-embedding`、`text-embedding-v4` | `qwen3.7-text-embedding` |
| 排序 / 混排模型 | `qwen3.7-text-rerank`、`qwen3-rerank` 系列、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`、不使用模型 | `qwen3.7-text-rerank`（纯文本库） |
| 问答生成模型 | `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus` | `qwen3.8-max` |
| 文档解析 | 电子文档解析、文档智能解析、大模型文档解析、Qwen-VL 解析、音视频解析 | 按文件类型自动选择 |

问答服务**仅支持多模态模型**，实际可选列表以控制台下拉框为准；多模态知识库的排序需选 `qwen3-vl-rerank`。向量模型与切片策略在创建/导入后不可更改。

## 关键参数

### 索引与切片

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值方法：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 |
| Excel 表头拼装 | 关 | 开 / 关 |

选型经验：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。详见 [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。

### 检索参数（检索服务 / 问答服务通用）

全局参数：知识库路由（开关，依赖大模型判定，产生模型调用费用）、混排模型及其模式（问答 / 相似 / 自定义高级）、最大召回数量（1–20）、单库权重（0.5–2，默认 1，仅检索服务）。

单库独立参数：

| 参数 | 范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开 / 关 | 极速模式手动开关；多轮智能检索由 Agent 自动改写 |
| 初步向量检索 TopK | 1–200 | 新建知识库默认 100 |
| 初步关键词检索 TopK | 1–200 | 新建知识库默认 100 |
| 排序模型模式 | 问答 / 相似 | 仅排序模型开启时可用 |
| 相似度阈值 | 0.01–1.0 | 过滤精排后低分切片 |
| 最大召回数量 | 1–20 | 单库精排后返回数量 |
| 标签过滤 | — | 按文档标签缩小检索范围，API 中对应 `tags` |

检索模式分**极速**（单轮直检，延迟最低）与**多轮智能检索**（Agentic 多轮规划，自动意图识别、Query 改写、知识库路由，可配 ReAct 最大轮次）。图片问答类型不展示 Query 改写与 TopK 参数。

### 生成控制参数（问答服务）

文件预解析（全文引用 / 切片检索两种模式，开启后调试窗口可传附件）、拒答（自定义话术）、防泄漏（自定义防护回复）、多模态回复、引用标注；模型侧可配 `temperature` 与 `enable_thinking`。完整说明见 [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。

## 使用方式

### 控制台三步走

1. **创建知识库并导入**：Agent → Knowledge → 知识管理 → 创建，选版本/类型/场景，导入数据（上传文件 / 选择类目 / 选择文件），配置解析与索引，等待状态变为**已就绪**、文档状态变为**解析完成**。
2. **Playground 验证**：切换「知识检索」（只返回切片）与「知识问答」（生成带引用回答），核对召回质量后再上线，见 [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md)。
3. **创建并发布服务**：知识服务 → 知识检索 / 知识问答，绑定知识库（最多 15 个，须同一业务空间），调参后**发布**，方可通过 API 调用。

### REST API

服务地址 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`。

| 接口 | 路径 | 关键参数 |
| --- | --- | --- |
| 知识搜索（应用级联合检索） | `POST /api/v1/indices/knowledge/search` | `query`、`agent_id` |
| 知识问答（SSE 流式） | `POST /api/v2/apps/knowledge/chat` | `agent_id`、消息体 |
| 底层检索（单知识库） | `POST /api/v1/indices/rag/index/retrieve` | `index_id`、`query`、`top_k` |

```bash
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -d '{"query": "如何配置切片策略？", "agent_id": "aid-xxxxxxxx"}'
```

检索策略（多库权重、路由、混排）由 `agent_id` 对应的服务配置驱动，调用方无需重复传参；底层检索接口**不做重排**，需要 Rerank 请走知识搜索接口。返回 `data.nodes[]` 含 `score`、`text`、`metadata`。渠道对比与示例见 [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md)。

知识库/文档/切片的管理类接口走阿里云 OpenAPI（bailian 2023-12-29）+ AccessKey 鉴权，子账号需 `AliyunBailianDataFullAccess` 并加入业务空间，参见 [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

### CLI / MCP / Skill

```bash
bl knowledge search --query "如何配置切片策略？" --agent-id <检索服务ID>
bl knowledge chat  --message "如何配置切片策略？" --agent-id <问答服务ID>
```

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）自百炼 CLI **2.5.0 起已移除**，请改用 `bl knowledge search` 并传入已发布检索服务的 `--agent-id`（见 [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md)）。CLI 能力目前仅对中国站账号开放。

面向编码 Agent 可安装 Skill（需 Node.js ≥ 18、已开通知识库服务、DashScope API Key）：

```bash
npx skills add aliyun/alibabacloud-aiops-skills \
  --skill alibabacloud-bailian-rag-knowledgebase --agent claude-code -y --full-depth
```

支持 Claude Code、Qoder、Qwen Code、Codex、Gemini CLI、GitHub Copilot 等；**安装后必须手动重启客户端**才会加载。`sk-sp-xxx`（Coding Plan Key）不支持知识库服务，未开通服务调用返回 `403 Forbidden`。详见 [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md)。

### 第三方与框架集成

- **Dify**：外部知识库，填 Endpoint / API Key / 知识库 ID。
- **Coze**：MCP 工具或自定义 API 插件。
- **n8n**：HTTP Request 节点 POST 检索接口。
- **LangChain**：自定义 Retriever 包装底层检索接口。
- **AgentScope**：自定义中间件 `KnowledgeStudioRAGMiddleware`，`static` 模式经 `on_system_prompt` 注入检索结果，`agentic` 模式经 `list_tools` 暴露 `search_knowledge` 工具（示例基于 AgentScope 2.0.4，需 Python ≥ 3.11）。

多轮对话时服务端**无状态**，必须把 `assistant.tool_calls` 与 `tool` 返回结果一并传入历史，否则模型会重复检索，参见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md)。

## 限制与注意事项

### 容量上限

| 项目 | 上限 |
| --- | --- |
| 单账号业务空间数 | 30 |
| 单知识库文档数 | 100,000（超出建议拆库） |
| 知识库名称 / 描述 | 1–20 字（空间内唯一）/ 200 字 |
| 单次上传文件数 | 50 |
| 文档（doc/docx/ppt/pptx/pdf） | ≤ 150 MB 或 1000 页 |
| 图片 | ≤ 20 MB，最短边 > 15px，长边 < 8192px，长宽比 < 50 |
| 音视频 | 单文件 ≤ 512 MB；音视频知识库标准版最多 10 个文件，旗舰版无限制 |
| 单服务绑定知识库数 | 15 |
| 服务名称 / 描述 | 40 / 200 字符 |
| 手动新增切片内容 / 标题 | 0–6000 字 / 0–50 字 |

完整清单见 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md)。

### 地域与开通

知识库功能中国站仅支持**华北2（北京）**，国际站仅支持**新加坡**，其他地域不可用。首次登录控制台自动开通并发放 720 小时免费额度；Playground 知识问答会消耗额度或产生按量费用。

### 文档间不一致点

> **注意**：问答提示词长度上限在 [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) 中为 **50000 字符**，而 [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 中记为 **500 字符**，以控制台实际校验为准。

> **注意**：标签长度限制不一致——「容量与限制」记为每个最多 **32 字符**，「文档管理与解析」与 [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) 记为 **64 字符**（后者另说明每篇文档最多 100 个标签）。标签仅支持中文、英文字母、数字、`_`、`-`，建议用 `字段名_值` 形式表达语义。

> **注意**：文件数据集平台托管容量在「数据集」页描述为最大 **200,000 个文件**，「容量与限制」记为 **100,000 个文件 / 1 TB**，上线前请以控制台配额为准。

> **注意**：旧版数据连接（数据集）需在 **2026 年 9 月 30 日**前迁移到面向 Agent 的新版 Connector，新项目建议直接使用 Connector。

### 其他实践约束

- 切片方式、最大分段长度、向量模型在导入/创建后**不可更改**，需重建知识库或重新导入。
- 问答最大召回数量上限为 20，单次问答最多 20 个切片进入模型；自动打标等需要「读全文」的场景须拆分文档或分批处理。
- 标签过滤按 `tags` 生效，**不支持按文档 ID 过滤**；定位单文档需为其添加唯一标签。
- Wiki Page 由模型生成，合同条款、错误码、精确数值等务必同时使用切片检索并核对来源文档。
- 定时同步的文件是**独立副本**，源文件删除后平台副本仍保留，需手动删除；钉钉同步会消耗开放平台 API 配额，慎用「一分钟」周期。
- 效果优化按「建立评估基线（≥100 条用例）→ 诊断 → 改进」推进，常见手段包括规范源文档排版、统一实体表述、开启 Query 改写、标签过滤与 Metadata 抽取。

### 日志与监控

在知识库列表页「监控配置」中授权 SLS 角色并创建 LogStore 后，检索调用会秒级投递到日志服务，按 SLS 存储与流量计费。关键字段：`request_id`、`pipeline_id`（知识库 ID）、`workspace_id`、`path`、`latency`、`response_status_code`、`response_code`、`request_body`、`response_body`。关闭开关只停止新日志投递，历史日志仍保留并计费，需到 SLS 删除 LogStore 才彻底停止。详见 [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。

## 来源文档

- [Knowledge 简介（原RAG 简介）](../../raw/application-user-guide/agent-context/knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge-base)
- [快速开始](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/quickstart)
- [开始使用](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-start-using)
- [Playground](../../raw/application-user-guide/agent-context/knowledge-base/playground.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/playground)
- [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/concepts)
- [数据接入](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection-overview)
- [创建知识库](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base)
- [Wiki 与本体知识图谱](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-wiki)
- [数据集](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/data-connection)
- [文档管理与解析](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/documents)
- [知识库定时数据同步指南](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/data-sync-guide)
- [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/chunking)
- [知识服务](../../raw/application-user-guide/agent-context/knowledge-base/service.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/service)
- [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-qa)
- [知识检索](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval)
- [最佳实践](../../raw/application-user-guide/agent-context/knowledge-base/best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/best-practices)
- [Wiki 最佳实践：从资料到可复用的知识](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/wiki-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/wiki-best-practice)
- [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-optimization)
- [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/multi-turn-chat)
- [文件自动打标：用大模型生成文档标签](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/auto-tag)
- [接入 AgentScope](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/knowledge-as-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/knowledge-as-memory)
- [应用集成](../../raw/application-user-guide/agent-context/knowledge-base/integration.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/integration)
- [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/agent-cli)
- [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/channels)
- [第三方平台接入](../../raw/application-user-guide/agent-context/knowledge-base/integration/third-party.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/third-party)
- [知识库API指南](../../raw/application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-api-guide)
- [使用 CLI](../../raw/application-user-guide/agent-context/knowledge-base/integration/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/cli)
- [参考](../../raw/application-user-guide/agent-context/knowledge-base/reference.md) · [官网](https://help.aliyun.com/zh/model-studio/rag/reference)
- [容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications)
- [知识库日志与监控](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-knowledge-base-log-monitoring)


