# frameworks

百炼平台提供与主流 AI 开发框架的集成能力，目前支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）两大框架。开发者可以通过这些框架调用百炼的大模型服务、构建云端知识库、实现 [RAG 检索增强生成](../concepts/rag-retrieval-augmented-generation.md)等能力，无需从零对接底层 API。本文汇总各框架组件的功能、关键参数和使用方式。

---

## 支持的框架与组件总览

根据 [框架集成](../../raw/application-api-reference/frameworks.md) 文档，百炼当前支持以下两个框架：

| 框架 | 语言 | 核心能力 |
|------|------|----------|
| **LlamaIndex** | Python ≥ 3.9, ≤ 3.12 | LLM 调用、Embedding、文档解析、文本切分、云端知识库、检索重排 |
| **Spring AI Alibaba** | Java (JDK 17+) / Spring Boot 3.x | 大模型应用调用（Agent/工作流）、知识库检索 |

### LlamaIndex 组件一览

| 组件 | pip 包名 | 用途 |
|------|----------|------|
| DashScope LLM | `llama-index-llms-dashscope` | 调用百炼文本生成模型 |
| OpenAI Like LLM | `llama-index-llms-openai-like` | 通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用百炼模型 |
| DashScopeEmbedding | `llama-index-embeddings-dashscope` | 文本向量化 |
| DashScopeParse | `llama-index-readers-dashscope` | 文档智能解析（基于 Document Mind） |
| DashScopeJsonNodeParser | `llama-index-node-parser-dashscope` | 对解析结果进行文本切分 |
| DashScopeCloudIndex | `llama-index-indices-managed-dashscope` | 云端知识库构建与管理 |
| DashScopeCloudRetriever | `llama-index-indices-managed-dashscope` | 云端知识库检索 |
| DashScopeRerank | `llama-index-postprocessor-dashscope-rerank` | 检索结果重排序 |

---

## LlamaIndex 集成

### 前提条件

- 开通百炼服务并获取 API Key，配置到环境变量 `DASHSCOPE_API_KEY`。
- 使用云端知识库相关组件时，还需配置 `DASHSCOPE_WORKSPACE_ID`（业务空间 ID）。
- Python 版本要求：**≥ 3.9，≤ 3.12**。

### LLM 调用

根据 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)，有两种调用方式：

**方式一：DashScope 原生封装**（支持所有百炼文本生成模型，包括部署后的模型）

```python
from llama_index.llms.dashscope import DashScope

llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")
```

**方式二：OpenAI Like 封装**（仅支持 OpenAI 兼容模式的模型列表）

```python
from llama_index.llms.openai_like import OpenAILike

llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True
)
```

两种方式均可通过 `Settings.llm = ...` 设置为全局默认 LLM。

### Embedding 模型

根据 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)，支持以下模型：

| 模型 | CMTEB (Retrieval) | 向量维度 |
|------|-------------------|----------|
| text-embedding-v1 | 56.59 | 1536 |
| text-embedding-v2 | 62.78 | 1536 |
| text-embedding-v3 | 73.23 | — |

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding

embedder = DashScopeEmbedding(model_name="text-embedding-v2")
embeddings = embedder.get_text_embedding_batch(["文本1", "文本2"])
```

可通过 `Settings.embed_model = ...` 设置全局默认 Embedding 模型，也可在 `VectorStoreIndex.from_documents()` 中通过 `embed_model` 参数指定。

### 文档解析（DashScopeParse）

基于阿里云"文档智能（Document Mind）"服务，将本地文件上传并在云端进行智能解析。

> **注意**：[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 文档声明仅支持 `.doc`、`.docx`、`.pdf`；而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 声明支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX，但**只有 PDF、DOC、DOCX 会进行智能化解析**，其他格式原样上传不解析。以 CloudIndex 文档为准，DashScopeParse 页面可能未及时更新。

**限制**：单文档最大 100MB 或 1000 页，一次上传最多 200 个文件。

**关键参数**：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `max_timeout` | 3600 | 解析超时（秒） |
| `category_id` | `"default"` | 上传的目标类目 ID |

### 文本切分（DashScopeJsonNodeParser）

配合 DashScopeParse 使用，对解析结果进行智能切分。

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 切分块大小 |
| `overlap_size` | 100 | 块间重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n..."` | 分隔符正则 |
| `language` | `"cn"` | 语言：`cn`/`en`/`any`（`any` 较慢） |

### 云端知识库（DashScopeCloudIndex + DashScopeCloudRetriever）

通过 [DashScopeCloudIndex](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 可完成从本地文件上传到云端知识库构建的全流程：

```python
from llama_index.readers.dashscope import DashScopeParse
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

documents = DashScopeParse(category="cate_xxx").load_data(file_path=file_list)
index = DashScopeCloudIndex.from_documents(documents, name="my_first_index")
retriever = index.as_retriever()
nodes = retriever.retrieve("查询问题")
```

也可直接引用已有知识库：`index = DashScopeCloudIndex("已有知识库名称")`。

**DashScopeCloudRetriever 关键参数**：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数量 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数量 |
| `enable_reranking` | True | 是否启用重排序 |
| `rerank_model_name` | `"gte-rerank-hybrid"` | 重排模型（可选 `gte-rerank`） |
| `rerank_min_score` | 0.0 | 分数过滤阈值（仅 reranking 开启时生效） |
| `rerank_top_n` | 5 | 最终返回节点数 |

> **注意**：云端知识库方案使用默认的智能文档切分与官方向量模型，**不支持自定义切分方式或自定义嵌入模型**。如需灵活控制，应使用本地知识库方案。

### 检索重排（DashScopeRerank）

独立的后处理组件，可对任意检索结果进行重排序：

```python
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank

reranker = DashScopeRerank(top_n=5, model="gte-rerank")
results = reranker.postprocess_nodes(nodes, query_str="用户问题")
```

> **注意**：[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 参数表中仅列出 `gte-rerank` 一个模型，但 RAG 示例代码中使用了 `gte-rerank-v2`，DashScopeCloudRetriever 还支持 `gte-rerank-hybrid`。实际可用模型请以平台最新支持列表为准。

### 端到端 RAG 示例

[通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 提供了完整的云端 RAG 示例，核心流程：

1. 使用 `DashScopeParse` + `SimpleDirectoryReader` 读取并上传本地文件
2. 使用 `DashScopeCloudIndex.from_documents()` 构建云端知识库
3. 通过 `index.as_query_engine()` 构建检索引擎，配置后处理器（相似度过滤 + 重排序）
4. 调用 `query_engine.query()` 进行问答

关键可调参数：`similarity_top_k`（召回数）、`similarity_cutoff`（最低相似度阈值）、`top_n`（重排后返回数）、`response_mode`（如 `"tree_summarize"`）。

---

## Spring AI Alibaba 集成

### 环境要求

- JDK 17+，Spring Boot 3.x
- Maven 依赖：`spring-ai-alibaba-starter-dashscope`（示例版本 `1.0.0.2`）

### 调用百炼大模型应用

根据 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)，通过 `DashScopeAgent` 调用百炼应用，**仅支持智能体应用（Agent 1.0）和工作流应用**。

配置 `application.yml`：

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      # workspace-id: ${WORKSPACE_ID}  # 子业务空间时需要
```

支持非流式和流式调用，响应中可获取 `docReferences`（文档引用）和 `thoughts`（思考过程）。

### 检索百炼知识库

根据 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)，有两种检索方式：

| 方式 | 入口 | 适用场景 |
|------|------|----------|
| SDK 检索器 (`DashScopeDocumentRetriever`) | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 接入 Advisor 问答流程 |
| HTTP 直调 RAG API | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 自行控制请求和结果处理 |

> **注意**：不要将 RAG API 的完整 URL 配置为 `DashScopeApi` 的 `baseUrl`，SDK 会自行拼接 Pipeline 路径，两者不可互换。

SDK 方式支持 `searchFilters`，可使用 `_operator` 和嵌套 `_conditions` 表达复杂过滤条件（如 OR 组合）。环境变量名为 `AI_DASHSCOPE_API_KEY`（区别于 LlamaIndex 使用的 `DASHSCOPE_API_KEY`）。

---

## 限制与注意事项

1. **Python 版本**：LlamaIndex 相关组件要求 Python ≥ 3.9 且 ≤ 3.12。
2. **环境变量命名差异**：LlamaIndex 使用 `DASHSCOPE_API_KEY`；Spring AI Alibaba 知识库检索使用 `AI_DASHSCOPE_API_KEY`，应用调用使用 `DASHSCOPE_API_KEY`，注意区分。
3. **云端 vs 本地知识库**：云端方案（DashScopeCloudIndex）不支持自定义切分和嵌入模型；需要灵活控制时应选择本地知识库方案。
4. **文件解析限制**：智能解析仅对 PDF/DOC/DOCX 生效，单文件 ≤ 100MB / 1000 页，单次上传 ≤ 200 文件。
5. **Spring AI Alibaba 应用类型**：仅支持 Agent 1.0 和工作流应用，不支持其他应用类型。

## 来源文档

- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)



