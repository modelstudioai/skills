# agent context knowledge base

百炼 Knowledge（原 RAG）为 Agent 提供企业级知识上下文：文档上传后平台自动完成解析、切片、向量化与索引，再通过检索服务与问答服务对外提供多路召回和流式生成。开发者可通过 REST API、MCP Server、CLI 或 Agent Skill 将知识库接入自有应用，也可在 AgentScope 等框架中作为智能体的长期记忆体使用。

## 核心架构与处理链路

整体流程为：**数据接入 → 解析 → 切片 → 向量化 → 索引 → 检索 → 重排 → 生成**。详见 [核心概念](../../raw/application-user-guide/agent-context/knowledge-base/rag-start-using/concepts.md)。

### 知识库类型

| 类型 | 适用数据 | 检索方式 |
|------|----------|----------|
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索类型进一步区分使用场景：**基础文档问答**、**视觉理解（富文本文档）**、**极速问答**。

### 版本选择

- **标准版**：0.03 元/小时，共享计算资源，适合快速验证。
- **旗舰版**：0.2 元/RCU/小时，支持更高 QPS 与 Wiki 知识组织能力。

## 关键参数

### 索引配置（创建时确定，不可更改）

| 参数 | 默认值 | 范围 |
|------|--------|------|
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | 另可选 text-embedding-v4 |

参见 [切片与向量化](../../raw/application-user-guide/agent-context/knowledge-base/data-connection-overview/chunking.md)。

### 检索服务参数

| 参数 | 范围 | 说明 |
|------|------|------|
| 初步向量检索 TopK | 1–200（默认 100） | 向量阶段召回数 |
| 初步关键词检索 TopK | 1–200（默认 100） | 关键词阶段召回数 |
| 排序模型 | qwen3.7-text-rerank / qwen3-rerank 系列 / qwen3-vl-rerank | 精排 |
| 相似度阈值 | 0.01–1.0 | 过滤低分切片 |
| 最大召回数量 | 1–20（默认 5） | 最终返回切片数 |
| 单服务绑定知识库数 | 最多 15 | 需同一业务空间 |

### 问答服务额外参数

- **生成模型**：qwen3.8-max（默认）、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus
- **检索模式**：极速（单轮）/ 多轮智能检索（Agentic，可配 ReAct 最大轮次）
- **生成控制**：拒答、防泄漏、引用、文件预解析、多模态回复

> **注意**：[容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 中记载问答提示词上限为 500 字符，而 [知识问答](../../raw/application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md) 中标注为 50000 字符，以控制台实际限制为准。

## 使用方式

### 1. REST API

服务地址：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，鉴权 `Authorization: Bearer <API-Key>`。

| 接口 | 路径 | 用途 |
|------|------|------|
| 知识搜索 | `/api/v1/indices/knowledge/search` | 应用级联合检索，传 `query` + `agent_id` |
| 知识问答 | `/api/v2/apps/knowledge/chat` | 流式 SSE 问答 |
| 底层检索 | `/api/v1/indices/rag/index/retrieve` | 单库检索，传 `index_id` + `query` + `top_k` |

```bash
curl -X POST https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "如何配置切片策略？", "agent_id": "<检索服务ID>"}'
```

详见 [服务渠道](../../raw/application-user-guide/agent-context/knowledge-base/integration/channels.md)。

### 2. MCP Server

支持 Qoder、Claude Code、Codex 等 MCP 客户端直接调用知识库检索能力，从控制台服务渠道页获取 MCP Server URL。

### 3. CLI

```bash
bl knowledge search --query "查询内容" --agent-id <检索服务ID>
bl knowledge chat --message "问题" --agent-id <问答服务ID>
```

> **注意**：`bl knowledge retrieve`（按知识库 ID 直接检索）已从 CLI 2.5.0 起移除，请改用 `bl knowledge search`。

### 4. Agent Skill

通过 `npx skills add` 安装到 Claude Code / Qoder / Qwen Code 等 AI 编码工具，重启后自然语言即可触发知识库检索。详见 [快速配置到 Agent](../../raw/application-user-guide/agent-context/knowledge-base/integration/agent-cli.md)。

### 5. AgentScope 中间件

编写自定义 `KnowledgeStudioRAGMiddleware`，支持两种模式：
- **static**：每次推理前检索，注入 system prompt（`on_system_prompt` hook）
- **agentic**：暴露 `search_knowledge` 工具，模型自主调用（`list_tools` hook）

### 6. 第三方平台

Dify（外部知识库）、Coze（MCP / API 插件）、n8n（HTTP Request 节点）、LangChain（自定义 Retriever）均可通过 DashScope API 接入。

## 多轮对话注意事项

Knowledge Agent 是**无状态服务**，服务端不保存对话上下文。多轮调用时必须将完整的工具调用链路（`assistant.tool_calls` + `tool` 返回结果）作为历史消息传入，否则模型会重复检索同一问题。详见 [多轮对话：正确传递工具调用历史](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/multi-turn-chat.md)。

## Wiki 与本体知识图谱（旗舰版）

开启后系统用大模型从文档提取摘要、实体和概念，生成 Wiki Page 并构建独立索引参与检索。Wiki 不替代切片索引，两者互补：

- **切片检索**：精确条款、原文定位、局部事实
- **Wiki 检索**：主题理解、实体查询、概念解释

> **注意**：对于合同条款、错误码、精确数值等需严格核对原文的场景，不要仅依赖 Wiki 生成内容，应同时使用切片检索并查看来源文档。

## 限制与约束

| 项目 | 限制 |
|------|------|
| 地域 | 中国站仅华北2（北京），国际站仅新加坡 |
| 单知识库文档数 | 100,000 |
| 单文件上传 | 文档 ≤150 MB / 1000 页；音视频 ≤512 MB |
| 单次上传文件数 | 50 |
| 切片配置 | 创建后不可更改 |
| 向量模型 | 创建后不可更改 |
| 标签字符 | 仅中文、英文、数字、下划线、中划线，单个最多 64 字符 |
| 数据集平台托管存储 | 100,000 文件 / 1 TB（限时免费） |
| 旧版数据连接迁移截止 | 2026 年 9 月 30 日 |

> **注意**：[容量与限制](../../raw/application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md) 中标签长度记为 32 字符，而 [文件自动打标](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/auto-tag.md) 中明确为 64 字符，存在不一致，建议以实际 API 校验为准。

## 效果优化要点

1. **建立评估基线**：至少 100 条测试用例，覆盖事实型、比较型、教程型、分析型。
2. **源文档优化**：标题层次分明、移除水印、避免复杂合并表格，优先 Markdown 格式。
3. **启用 Query 改写**：补全多轮对话中的省略与指代。
4. **标签过滤 + Metadata 抽取**：缩小候选范围，消除跨文档混淆。
5. **调整切片策略**：FAQ 用 256 token 按长度切分，长篇报告用 2048 token 智能切分。

详见 [Knowledge（原RAG）效果优化](../../raw/application-user-guide/agent-context/knowledge-base/best-practices/rag-optimization.md)。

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


