# frameworks

百炼平台提供面向主流 AI 开发框架的原生集成支持，当前重点覆盖 LlamaIndex 和 Spring AI Alibaba 两大生态。通过官方适配的 SDK 和插件，开发者可快速将百炼的大模型服务、Embedding 模型、文档智能解析、云端知识库检索与重排等能力嵌入现有应用流程，无需自行封装 HTTP 请求或管理底层协议兼容性。

## 支持的模型与功能

百炼在 LlamaIndex 生态中提供完整的组件链支持：
- **大语言模型（LLM）**：支持 `qwen-plus`、`qwen-max` 等全系列文本生成模型，可通过 [OpenAI 兼容模式](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) 或原生 `DashScope` 封装调用；
- **Embedding 模型**：提供 `text-embedding-v1`、`v2`、`v3` 三代向量模型，其中 `v3` 在 MTEB 和 CMTEB 检索任务上表现最优（CMTEB Retrieval 达 73.23）[原文标题](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)；
- **文档解析（DashScopeParse）**：基于“文档智能（Document Mind）”服务，支持 PDF/DOCX/DOC 格式智能化解析（非结构化内容提取），其他格式仅原样上传；
- **文本切分（DashScopeJsonNodeParser）**：专为 DashScopeParse 输出设计，支持按中文标点与换行符进行语义感知切分；
- **重排模型（DashScopeRerank）**：提供 `gte-rerank` 和 `gte-rerank-hybrid`，用于对初检结果进行语义精排；
- **云端知识库（DashScopeCloudIndex / DashScopeCloudRetriever）**：支持一键上传本地文件、云端智能切分与索引构建，并提供稠密/稀疏混合检索及可配置重排能力。

Spring AI Alibaba 方面，支持两类核心集成：
- 调用百炼**大模型应用**（Agent 1.0 或工作流应用），需配置 `APP_ID` 和 `DASHSCOPE_API_KEY`；
- 检索百炼**知识库**，支持 SDK 封装调用（`DashScopeDocumentRetriever`）或直接 HTTP 调用 RAG API，均支持 `searchFilters` 多条件组合过滤 [原文标题](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

> **注意**：文档 8 中声明 DashScopeParse “支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX 格式”，但文档 5 明确指出“**只有 PDF、DOC、DOCX 文件会进行智能化解析，其他类型的文件只原样上传到云端，不进行解析**”。该矛盾以文档 5 的限定为准，TXT/MD/PPT 等格式不触发智能解析能力。

## 关键参数

| 组件 | 关键参数 | 默认值 | 说明 |
|--------|-----------|---------|------|
| `DashScopeEmbedding` | `model_name` | — | 必填，取值如 `"text-embedding-v2"`；详见 [Embedding 模型支持列表](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) |
| `DashScopeRerank` | `model`, `top_n` | `"gte-rerank"`, `3` | `model` 可选 `"gte-rerank"` 或 `"gte-rerank-hybrid"`；`top_n` 控制返回节点数 |
| `DashScopeCloudRetriever` | `dense_similarity_top_k`, `sparse_similarity_top_k`, `enable_reranking`, `rerank_model_name` | `100`, `100`, `True`, `"gte-rerank-hybrid"` | 分别控制向量/关键词召回数量、是否启用重排及所用重排模型 [原文标题](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) |
| `DashScopeJsonNodeParser` | `chunk_size`, `overlap_size`, `separator` | `500`, `100`, `" \|,\|，\|。\|？\|！\|\\n\|\\?\|\\!"` | `separator` 为中文友好正则分隔符集，建议保留默认值 |
| Spring AI Alibaba `DashScopeDocumentRetrieverOptions` | `indexName`, `searchFilters` | — | `indexName` 为知识库名称（非 ID）；`searchFilters` 支持嵌套 `_operator: "OR"` 条件组 |

## 使用方式

### LlamaIndex 集成
1. **安装依赖**：按需安装对应组件包，例如：
   ```bash
   pip install llama-index-llms-dashscope          # LLM
   pip install llama-index-embeddings-dashscope    # Embedding
   pip install llama-index-readers-dashscope       # DashScopeParse
   pip install llama-index-node-parser-dashscope   # JsonNodeParser
   pip install llama-index-indices-managed-dashscope # CloudIndex/Retriever
   ```
2. **环境准备**：设置 `DASHSCOPE_API_KEY`（必需），`DASHSCOPE_WORKSPACE_ID`（使用子业务空间时必需）；
3. **代码集成**：
   - LLM/Embedding：通过 `Settings.llm` / `Settings.embed_model` 全局设置，或实例化后传入；
   - 文档处理：`DashScopeParse` → `DashScopeJsonNodeParser` → `VectorStoreIndex`（本地）或 `DashScopeCloudIndex.from_documents()`（云端）；
   - 检索：`DashScopeCloudIndex.as_retriever()` 返回 `DashScopeCloudRetriever` 实例，直接调用 `.retrieve(query)`。

### Spring AI Alibaba 集成
1. **添加 Maven 依赖**：引入 `spring-ai-alibaba-starter-dashscope`（版本 `1.0.0.2` 或更高）；
2. **配置参数**：在 `application.yml` 中设置 `spring.ai.dashscope.api-key` 和 `spring.ai.dashscope.agent.app-id`（调用应用时）或 `spring.ai.dashscope.workspace-id`（跨空间检索时）；
3. **调用方式**：
   - 调用应用：注入 `DashScopeAgent`，使用 `agent.call(new Prompt(...))`；
   - 检索知识库：构造 `DashScopeDocumentRetriever` 并注入 `DocumentRetrievalAdvisor`，由 `ChatClient` 自动完成检索+生成闭环。

## 限制和注意事项

- **文件解析限制**：DashScopeParse 仅对 PDF/DOC/DOCX 进行智能解析；单文件 ≤100MB 且 ≤1000 页；一次上传 ≤200 个文件；
- **业务空间依赖**：所有云端组件（`DashScopeCloudIndex`、`DashScopeCloudRetriever`、Spring AI Alibaba 的知识库检索）均强依赖 `DASHSCOPE_WORKSPACE_ID` 环境变量，未配置将报错；
- **模型兼容性**：OpenAI 兼容模式仅支持百炼的文本生成类模型（如 `qwen-plus`），不支持 Embedding 或重排模型；
- **API Key 配置差异**：Spring AI Alibaba 文档 10 推荐使用 `DASHSCOPE_API_KEY`，而文档 11 要求使用 `AI_DASHSCOPE_API_KEY`；实际使用时需统一环境变量名，避免因命名不一致导致认证失败；
- **重排模型选择**：`DashScopeRerank` 默认模型为 `gte-rerank`，但 `DashScopeCloudRetriever` 默认启用 `gte-rerank-hybrid`；若需行为一致，应在 `DashScopeCloudRetriever` 初始化时显式指定 `rerank_model_name="gte-rerank"`。

## 来源文档

- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)


