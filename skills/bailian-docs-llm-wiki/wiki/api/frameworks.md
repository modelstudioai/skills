# frameworks

阿里云百炼平台深度集成了 LlamaIndex 和 Spring AI Alibaba 两大主流开发框架，旨在帮助开发者快速构建基于大模型的检索增强生成（RAG）应用及智能体工作流。通过官方提供的 SDK 与适配器，开发者可以无缝调用百炼的大模型服务、文档解析能力、向量嵌入及重排序功能，实现从数据预处理到知识检索的全链路自动化。本文档梳理了各框架的核心组件、关键参数配置及使用限制，为技术选型与集成提供指导。

## 1. LlamaIndex 集成方案

LlamaIndex 是构建 RAG 应用的首选 Python 框架之一，百炼提供了完整的插件支持，涵盖文档解析、索引构建、检索及模型调用等环节。

### 核心组件与功能

*   **DashScopeParse**：用于高效解析本地文件并上传至云端知识库。该模块底层依赖阿里云“文档智能（Document Mind）”服务，支持 `.pdf`、`.docx`、`.txt` 等格式。
    *   **限制**：单文件大小不超过 100MB，页数不超过 1000 页；一次最多上传 200 个文件。仅 PDF、DOC、DOCX 会进行智能化结构解析，其他格式原样上传 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)。
*   **DashScopeCloudIndex / DashScopeCloudRetriever**：用于管理云端知识库及执行混合检索（向量+文本）。支持配置 `dense_similarity_top_k`（向量召回数）、`sparse_similarity_top_k`（文本召回数）以及是否启用重排序 `enable_reranking`。
*   **DashScopeEmbedding**：提供 `text-embedding-v1/v2/v3` 系列模型，用于将文本转换为向量。其中 v3 版本在 CMTEB 评测中表现最优，适合高精度检索场景 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。
*   **DashScopeRerank**：集成 GTE-Rerank 系列模型，对初步检索结果进行语义重排序，提升最终回答的相关性。默认模型为 `gte-rerank`，可通过 `top_n` 控制返回结果数量 [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)。
*   **LLM 调用**：支持两种模式：
    1.  **OpenAI-like 模式**：通过 `OpenAILike` 类兼容 OpenAI API 协议，适用于已熟悉 OpenAI 接口的开发者。
    2.  **DashScope 原生模式**：通过 `DashScope` 类直接调用百炼所有文本生成模型（如 `qwen-max`, `qwen-plus`），支持更丰富的参数配置 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)。

### 典型 RAG 构建流程

1.  **环境准备**：安装 `llama-index-core` 及相关 dashscope 插件，配置 `DASHSCOPE_API_KEY` 环境变量。
2.  **数据入库**：使用 `DashScopeParse` 读取本地文件，通过 `DashScopeCloudIndex.from_documents()` 创建云端知识库。
3.  **检索引擎构建**：初始化 `DashScopeCloudRetriever`，设置相似度阈值及重排序策略。
4.  **问答交互**：结合 `Settings.llm` 指定的大模型，将检索到的上下文与用户问题合并后生成回答。

> **注意**：若使用云端知识库方案，默认采用官方的智能文档切分与向量模型，不支持自定义切分逻辑或替换嵌入模型。如需高度定制化的本地 RAG 流程，建议参考基于本地向量数据库的构建方案。

## 2. Spring AI Alibaba 集成方案

针对 Java 生态开发者，Spring AI Alibaba 提供了标准化的接口来集成百炼的大模型应用与知识库检索能力。

### 适用环境与依赖

*   **JDK**：17 或更高版本。
*   **Spring Boot**：3.x 版本。
*   **核心依赖**：`spring-ai-alibaba-starter-dashscope`。

### 主要应用场景

#### A. 调用百炼大模型应用（Agent/Workflow）
通过 `DashScopeAgent` 可以直接调用在百炼控制台创建的“智能体应用”或“工作流应用”。
*   **配置要求**：需在 `application.yml` 中配置 `app-id`（应用 ID）和 `api-key`。
*   **业务空间隔离**：若应用创建于子业务空间，必须额外配置 `workspace-id` [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

#### B. 检索百炼知识库（RAG）
利用 `DashScopeDocumentRetriever` 实现知识库检索，支持复杂的过滤条件。
*   **检索方式**：SDK 内部通过 `/api/v1/indices/pipeline/{pipeline_id}/retrieve` 路径发起请求。
*   **高级过滤**：支持 `searchFilters` 参数，允许使用 `_operator` (AND/OR) 和嵌套 `_conditions` 对元数据（如部门、文档类型）进行精确筛选 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。
*   **HTTP 直调替代方案**：开发者也可绕过 SDK，直接通过 HTTP 客户端调用 RAG API (`/api/v1/indices/rag/index/retrieve`)，此时需传入具体的 `index_id` 而非 pipeline ID。

## 3. 关键参数与最佳实践

| 组件 | 关键参数 | 说明与建议 |
| :--- | :--- | :--- |
| **Embedding** | `model_name` | 推荐 `text-embedding-v3` 以获得最佳中文检索效果；v2 为平衡性能与成本的折中选择。 |
| **Rerank** | `top_n` | 建议设置为 5-10，过大的值会增加延迟且可能引入噪声。 |
| **Retriever** | `similarity_cutoff` | 在 LlamaIndex 中，建议设置最低相似度阈值（如 0.4）以过滤无关片段。 |
| **Spring AI** | `searchFilters` | 务必确保过滤字段存在于知识库元数据中，否则可能导致检索结果为空。 |

## 4. 限制与注意事项

1.  **API Key 安全**：严禁在前端代码或硬编码中暴露 `DASHSCOPE_API_KEY`。推荐使用环境变量（如 `DASHSCOPE_API_KEY` 或 `AI_DASHSCOPE_API_KEY`）注入。
2.  **网络连通性**：云端知识库构建与检索均需访问公网。若在 IDE 或容器环境中运行，请确认代理设置正确。
3.  **版本兼容性**：
    *   LlamaIndex 插件通常要求 Python >= 3.9。
    *   Spring AI Alibaba 的某些高级特性（如嵌套 SearchFilters）已在特定版本（如 1.1.2.3+）验证，旧版本可能存在行为差异。
4.  **计费提示**：所有模型调用、文档解析及向量存储均会产生费用，具体单价请参考百炼平台的[选择模型](../../raw/model-user-guide/get-started-with-models/models.md)文档。

## 来源文档

- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


