# frameworks

百炼平台支持通过主流开发框架集成其大模型服务、知识库检索和应用调用能力。目前官方提供 LlamaIndex（Python）和 Spring AI Alibaba（Java）两套框架集成方案，开发者可在熟悉的框架生态中直接调用百炼的文本生成、Embedding、Rerank、文档解析及云端知识库等能力。

---

## 支持的框架与功能概览

| 框架 | 语言 | 核心能力 |
|------|------|----------|
| **LlamaIndex** | Python ≥3.9, ≤3.12 | LLM 调用、Embedding、文档解析、文本切分、Rerank、云端知识库构建与检索、端到端 RAG |
| **Spring AI Alibaba** | Java (JDK ≥17, Spring Boot 3.x) | 百炼应用调用（智能体/工作流）、知识库检索 + ChatClient 问答 |

详细入口参见 [框架集成](../../raw/application-api-reference/frameworks.md)。

---

## LlamaIndex 集成

### 模块一览

| 模块 | pip 包名 | 用途 |
|------|----------|------|
| DashScope LLM / OpenAILike | `llama-index-llms-dashscope` / `llama-index-llms-openai-like` | 调用百炼文本生成模型 |
| DashScopeEmbedding | `llama-index-embeddings-dashscope` | 文本向量化 |
| DashScopeParse | `llama-index-readers-dashscope` | 文档上传与智能解析 |
| DashScopeJsonNodeParser | `llama-index-node-parser-dashscope` | 对解析结果进行文本切分 |
| DashScopeRerank | `llama-index-postprocessor-dashscope-rerank` | 检索结果重排序 |
| DashScopeCloudIndex / CloudRetriever | `llama-index-indices-managed-dashscope` | 云端知识库管理与检索 |

所有模块均需安装 `llama-index-core`。

### LLM 调用

支持两种接入方式（详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)）：

**DashScope 原生方式** — 支持百炼所有文本生成模型（含私有部署模型）：

```python
from llama_index.llms.dashscope import DashScope
llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")
```

**OpenAI-Like 方式** — 兼容 OpenAI SDK 接口，适用于已使用 OpenAI 封装的项目：

```python
from llama_index.llms.openai_like import OpenAILike
llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True
)
```

可通过 `Settings.llm = ...` 替换全局默认模型。

### Embedding 模型

支持 `text-embedding-v1`、`text-embedding-v2`、`text-embedding-v3`，输出维度均为 1536。v3 在 MTEB Retrieval 任务上得分 55.41，CMTEB Retrieval 得分 73.23，推荐优先使用。

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding
embedder = DashScopeEmbedding(model_name="text-embedding-v3")
vectors = embedder.get_text_embedding_batch(["文本1", "文本2"])
```

可结合 `VectorStoreIndex.from_documents(documents, embed_model=embedder)` 构建本地向量索引。

### 文档解析（DashScopeParse）

基于阿里云"文档智能（Document Mind）"服务，将文件上传至云端并返回结构化解析结果。

关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `max_timeout` | 3600 | 解析超时（秒） |
| `category_id` | `"default"` | 上传目标类目 ID |

> **注意**：[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 文档标注仅支持 `.doc`、`.docx`、`.pdf`；而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 明确列出支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX，但只有 PDF/DOC/DOCX 会进行智能化解析，其余格式原样上传。以较新的 CloudIndex 文档为准。

限制：单文件 ≤100MB 且 ≤1000 页，单次上传最多 200 个文件。

### 文本切分（DashScopeJsonNodeParser）

配合 DashScopeParse 使用，对解析后的 JSON 结构进行语义切分：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 块大小 |
| `overlap_size` | 100 | 块间重叠 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n"` | 分隔符正则 |
| `language` | `"cn"` | 语言（cn/en/any） |

### Rerank（DashScopeRerank）

使用 GTE-Rerank 系列模型对检索结果重排序：

```python
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank
reranker = DashScopeRerank(top_n=3, model="gte-rerank")
results = reranker.postprocess_nodes(nodes, query_str="用户问题")
```

> **注意**：[DashScopeRerank 参数文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 中 `model` 仅列出 `gte-rerank`，但 RAG 示例代码中使用了 `gte-rerank-v2`，CloudRetriever 还支持 `gte-rerank-hybrid`。实际可用模型请以平台最新列表为准。

### 云端知识库（DashScopeCloudIndex / CloudRetriever）

提供端到端的云端知识库管理：上传 → 解析 → 切分 → 索引 → 检索，全部在百炼云端完成。

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

# 创建知识库
index = DashScopeCloudIndex.from_documents(documents, name="my_index")

# 或读取已有知识库
index = DashScopeCloudIndex("my_index")

# 构建检索器
retriever = index.as_retriever(
    dense_similarity_top_k=100,
    sparse_similarity_top_k=100,
    enable_reranking=True
)
nodes = retriever.retrieve("查询问题")
```

CloudRetriever 关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数 |
| `enable_reranking` | True | 是否启用重排 |
| `rerank_model_name` | `gte-rerank-hybrid` | 重排模型 |
| `rerank_min_score` | 0.0 | 分数过滤阈值 |
| `rerank_top_n` | 5 | 最终返回节点数 |

必须配置环境变量 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

### 端到端 RAG 示例

完整流程参见 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)，核心步骤：

1. 使用 `DashScopeParse` + `SimpleDirectoryReader` 读取并上传本地文件
2. 通过 `DashScopeCloudIndex.from_documents()` 构建云端知识库
3. 调用 `index.as_query_engine()` 构建检索引擎，配置 `similarity_top_k`、`SimilarityPostprocessor`、`DashScopeRerank` 等后处理器
4. 执行 `query_engine.query()` 获取回答

该方案使用云端默认智能切分与官方向量模型，不支持自定义切分方式或嵌入模型。如需本地灵活控制，应使用 `VectorStoreIndex` + `DashScopeEmbedding` + `DashScopeJsonNodeParser` 组合。

---

## Spring AI Alibaba 集成

### 环境要求

- JDK ≥17，Spring Boot 3.x
- Maven 依赖：`com.alibaba.cloud.ai:spring-ai-alibaba-starter-dashscope`

### 调用百炼应用

通过 `DashScopeAgent` 调用已创建的智能体应用（Agent 1.0）或工作流应用：

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
```

```java
DashScopeAgent agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(new Prompt(message,
    DashScopeAgentOptions.builder().withAppId(appId).build()));
```

支持非流式和流式调用，返回结果包含 `docReferences`（引用文档）和 `thoughts`（推理过程）。

### 检索百炼知识库

通过 `DashScopeDocumentRetriever` 检索云端知识库，结合 `DocumentRetrievalAdvisor` 实现 RAG 问答：

```java
DashScopeDocumentRetrieverOptions options = DashScopeDocumentRetrieverOptions.builder()
    .indexName("知识库名称")
    .searchFilters(List.of(filterGroup))  // 可选，支持嵌套 OR/AND 条件
    .build();
DocumentRetriever retriever = new DashScopeDocumentRetriever(dashscopeApi, options);
```

也支持通过 HTTP 直调 RAG API（路径 `/api/v1/indices/rag/index/retrieve`），两者检索入口不同但过滤语法一致。

> **注意**：SDK 检索路径为 `/api/v1/indices/pipeline/{pipeline_id}/retrieve`，不要将 RAG API 的完整 URL 配置为 `DashScopeApi` 的 `baseUrl`，二者不可互换。

---

## 通用前提条件

1. 开通百炼服务并获取 API Key
2. 将 `DASHSCOPE_API_KEY` 配置到环境变量（避免硬编码）
3. 如使用子业务空间，需额外配置 `DASHSCOPE_WORKSPACE_ID`
4. Python 框架要求 3.9–3.12；Java 框架要求 JDK ≥17

---

## 限制与注意事项

- **云端知识库方案**不支持自定义文档切分策略和嵌入模型，如需灵活控制请使用本地索引方案。
- DashScopeParse 智能解析仅覆盖 PDF/DOC/DOCX，其他格式原样存储不做结构化处理。
- 单文件上传限制 100MB / 1000 页，批量上传上限 200 文件。
- Spring AI Alibaba 应用调用仅支持 Agent 1.0 和工作流应用，不支持新版 Agent。
- 各模块的 `api_key` 和 `workspace_id` 参数均可通过构造函数传入，但推荐统一使用环境变量管理。

## 来源文档

- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)
- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)


