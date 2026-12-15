# frameworks

阿里云百炼平台深度集成主流 AI 开发框架，目前主要支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）。通过官方提供的 SDK 与适配器，开发者可以便捷地将百炼的大模型能力、云端知识库检索服务及文档解析功能嵌入到现有的应用架构中，实现从数据预处理、向量索引构建到 RAG 问答的全链路闭环。

## LlamaIndex 集成方案

LlamaIndex 是百炼在 Python 生态中的核心集成框架，提供了从底层模型调用到上层 RAG 应用构建的完整组件支持。

### 1. 大模型调用 (LLM)
百炼支持两种主要的 LLM 接入方式，均兼容 LlamaIndex 的标准接口：

*   **DashScope 原生方式**：使用 `llama-index-llms-dashscope` 包，直接对接百炼 API。支持所有文本生成模型及部署后的自定义模型。
    ```python
    from llama_index.llms.dashscope import DashScope
    llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
    ```
*   **OpenAI-like 兼容方式**：使用 `llama-index-llms-openai-like` 包，通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用。需配置 `api_base` 为百炼兼容模式地址。
    > **注意**：OpenAI-like 方式仅支持部分文本生成模型，具体列表请参考 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)。若需使用全量模型或特定部署模型，建议优先使用 DashScope 原生方式。

### 2. Embedding 模型
通过 `llama-index-embeddings-dashscope` 包集成百炼的向量模型。目前支持 `text-embedding-v1/v2/v3` 系列。
*   **推荐模型**：`text-embedding-v3` 在 MTEB 和 CMTEB 评测中表现最优，适合高精度检索场景。
*   **维度说明**：默认输出维度为 1536（v2/v3），具体取决于模型版本。
*   详细参数与性能对比可参考 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

### 3. 云端知识库与检索 (RAG)
百炼提供托管式的云端知识库服务，开发者无需自行维护向量数据库，即可通过以下组件构建 RAG 应用：

*   **文档解析 (`DashScopeParse`)**：
    *   基于阿里云“文档智能”服务，支持 PDF、DOCX、TXT 等格式。
    *   **限制**：单文件大小不超过 100MB，页数不超过 1000 页。仅对 PDF/DOC/DOCX 进行智能化结构解析，其他格式原样上传。
    *   详见 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)。
*   **文档切分 (`DashScopeJsonNodeParser`)**：
    *   配合 `DashScopeParse` 使用，提供基于语义的智能切分能力。
    *   支持自定义 `chunk_size`、`overlap_size` 及分隔符。
    *   详见 [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md)。
*   **云端索引管理 (`DashScopeCloudIndex`)**：
    *   一键将本地文件上传至百炼控制台并构建云端索引。
    *   支持后续追加文档或删除特定文档 ID。
    *   详见 [通过 DashScopeCloudIndex 构建云端知识库](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)。
*   **检索器 (`DashScopeCloudRetriever`)**：
    *   内置混合检索（向量+关键词）及重排序（Rerank）能力。
    *   关键参数包括 `dense_similarity_top_k`、`enable_reranking` 及 `rerank_model_name`（如 `gte-rerank-hybrid`）。
    *   详见 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)。
*   **重排序 (`DashScopeRerank`)**：
    *   作为后处理节点，利用 GTE-Rerank 模型提升检索结果的相关性。
    *   详见 [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)。

### 4. 快速构建示例
对于希望快速上手的开发者，百炼提供了完整的云端 RAG 示例代码，涵盖从文件上传、索引创建到查询引擎构建的全过程。该方案默认使用云端存储和官方向量模型，不支持自定义切分策略。如需更灵活的本地控制，请参考 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)。

## Spring AI Alibaba 集成方案

针对 Java 开发者，百炼通过 **Spring AI Alibaba** 提供标准化的集成支持，要求环境为 JDK 17+ 和 Spring Boot 3.x。

### 1. 调用百炼大模型应用
Spring AI Alibaba 允许直接调用在百炼控制台创建的“智能体应用”或“工作流应用”。
*   **依赖引入**：添加 `spring-ai-alibaba-starter-dashscope`。
*   **配置项**：需在 `application.yml` 中配置 `app-id`（应用ID）、`api-key` 以及可选的 `workspace-id`。
*   **调用方式**：使用 `DashScopeAgent` 类发起请求，支持非流式和流式响应。
*   详细步骤参见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

### 2. 检索百炼知识库
Spring AI Alibaba 提供了两种检索知识库的方式：
*   **SDK 方式**：使用 `DashScopeDocumentRetriever`，通过 Pipeline ID 自动路由检索请求。适合集成到标准的 Advisor 问答流程中。
*   **HTTP 直调方式**：直接调用 RAG API (`/api/v1/indices/rag/index/retrieve`)。适合需要精细控制 HTTP 请求头或自定义重试逻辑的场景。
*   **过滤条件**：两种方式均支持复杂的 `searchFilters`，包括嵌套的 `_operator` (AND/OR) 和 `_conditions`，可实现基于元数据的精准检索。
*   注意事项：不要将 RAG API 的完整 URL 误配为 SDK 的 `baseUrl`，两者路径拼接逻辑不同。详见 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

## 通用限制与注意事项

1.  **API Key 安全**：严禁在代码中硬编码 API Key。务必通过环境变量（如 `DASHSCOPE_API_KEY`）注入密钥。
2.  **网络连通性**：使用云端知识库功能时，确保运行环境具备公网访问权限，以便上传文件和调用远程推理服务。
3.  **版本兼容性**：
    *   LlamaIndex 相关包通常要求 Python >= 3.9。
    *   Spring AI Alibaba 强依赖 Spring Boot 3.x 和 JDK 17+，不兼容旧版 Spring Framework。
4.  **知识库部署模式**：
    *   **云端模式**：通过 LlamaIndex/Spring AI 集成的云端知识库，默认使用百炼平台的智能切分和向量化服务，用户无法自定义 Embedding 模型或切分算法。
    *   **本地模式**：若需完全掌控文档切分和向量存储，应放弃云端索引服务，转而使用 LlamaIndex 的本地向量存储组件配合百炼的 Embedding API 自行构建。

## 来源文档

- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


