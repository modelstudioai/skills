# frameworks

百炼平台提供与主流 AI 开发框架的集成能力，目前支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）两大框架。开发者可以通过这些框架调用百炼的大模型服务、Embedding 模型、文档解析、文本重排序以及云端知识库检索等能力，快速构建 RAG 应用和智能体应用。本文汇总各框架的核心组件、关键参数和使用方式。

---

## LlamaIndex 集成

LlamaIndex 是 Python 生态中广泛使用的 RAG 框架。百炼通过多个专用模块与 LlamaIndex 深度集成，覆盖从文档解析到检索生成的完整链路。详细用法参见 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)。

### 支持的组件与模型

| 组件 | pip 包名 | 功能 | 支持的模型 |
|------|----------|------|-----------|
| DashScope LLM | `llama-index-llms-dashscope` | 文本生成 | 百炼所有文本生成模型（如 qwen-plus、qwen-max），也支持部署后的模型 |
| OpenAI-Like LLM | `llama-index-llms-openai-like` | 通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用 | 百炼 OpenAI 兼容模式支持的模型 |
| DashScope Embedding | `llama-index-embeddings-dashscope` | 文本向量化 | text-embedding-v1 / v2 / v3 |
| DashScope Rerank | `llama-index-postprocessor-dashscope-rerank` | 检索结果重排序 | gte-rerank |
| DashScope Parse | `llama-index-readers-dashscope` | 文档解析（基于文档智能服务） | — |
| DashScope JsonNodeParser | `llama-index-node-parser-dashscope` | 文档切分 | — |
| DashScope CloudIndex | `llama-index-indices-managed-dashscope` | 云端知识库管理与检索 | — |

> **注意**：[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 的参数说明中仅列出 `gte-rerank` 模型，但 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 的示例代码使用了 `gte-rerank-v2`，而 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) 还支持 `gte-rerank-hybrid`。实际可用模型请以最新官方文档为准。

### 环境要求

- Python ≥ 3.9，≤ 3.12
- 已开通百炼服务并获取 API Key
- 将 `DASHSCOPE_API_KEY` 配置到环境变量；使用云端知识库时还需配置 `DASHSCOPE_WORKSPACE_ID`

### 大模型调用

百炼提供两种调用方式，详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)：

**方式一：DashScope 原生封装**

```python
from llama_index.llms.dashscope import DashScope

llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")
```

**方式二：OpenAI-Like 兼容封装**

```python
from llama_index.llms.openai_like import OpenAILike

llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True
)
```

两种方式均可通过 `Settings.llm = ...` 替换 LlamaIndex 的全局默认模型。

### Embedding 模型

通过 `DashScopeEmbedding` 进行文本向量化，详见 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding

embedder = DashScopeEmbedding(model_name="text-embedding-v2")
embeddings = embedder.get_text_embedding_batch(["文本1", "文本2"])
```

各模型性能对比（数值越高越好）：

| 模型 | MTEB | CMTEB | CMTEB (Retrieval) |
|------|------|-------|--------------------|
| text-embedding-v1 | 58.30 | 59.84 | 56.59 |
| text-embedding-v2 | 60.13 | 62.17 | 62.78 |
| text-embedding-v3 | 63.39 | 68.92 | 73.23 |

输出向量维度为 1536。可配合 `VectorStoreIndex.from_documents()` 构建本地向量索引。

### 文档解析与切分

**DashScopeParse** 基于阿里云文档智能服务解析文件，返回 `Document` 对象。关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `max_timeout` | 3600 | 解析超时（秒） |
| `category_id` | `"default"` | 上传的目标类目 ID |

> **注意**：[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 文档声明仅支持 `.doc`、`.docx`、`.pdf`，但 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 指出实际支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX 格式，其中**只有 PDF、DOC、DOCX 会进行智能化解析**，其他格式原样上传。单文档限制 100MB 或 1000 页，单次上传最多 200 个文件。

**DashScopeJsonNodeParser** 用于对 DashScopeParse 的解析结果进行切分，关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 切分块大小 |
| `overlap_size` | 100 | 块间重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n"` | 分隔符正则 |
| `language` | `"cn"` | 语言（cn/en/any） |

### 云端知识库与检索

通过 `DashScopeCloudIndex` 管理云端知识库，通过 `DashScopeCloudRetriever` 执行检索。

**构建知识库：**

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

index = DashScopeCloudIndex.from_documents(documents, name="my_index")
```

**检索器关键参数（DashScopeCloudRetriever）：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数量 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数量 |
| `enable_reranking` | True | 是否启用重排序 |
| `rerank_model_name` | `"gte-rerank-hybrid"` | 重排序模型 |
| `rerank_min_score` | 0.0 | 分数过滤阈值 |
| `rerank_top_n` | 5 | 最终返回节点数 |

**DashScopeRerank 后处理器参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `model` | `"gte-rerank"` | 排序模型 |
| `top_n` | 3 | 返回 top 文档数 |
| `return_documents` | False | 是否返回原文 |

### 构建 RAG 应用的典型流程

1. 使用 `DashScopeParse` 解析本地文件并上传至百炼数据集
2. 使用 `DashScopeCloudIndex.from_documents()` 构建云端知识库（自动完成智能切分和索引）
3. 通过 `index.as_query_engine()` 构建查询引擎，配置 `similarity_top_k`、`SimilarityPostprocessor`、`DashScopeRerank` 等后处理器
4. 调用 `query_engine.query()` 执行端到端问答

> **注意**：云端知识库方案使用默认的智能文档切分与官方向量模型，**不支持自定义切分方式或自定义嵌入模型**。如需灵活控制，应使用本地知识库方案。

---

## Spring AI Alibaba 集成

Spring AI Alibaba 是面向 Java/Spring Boot 生态的 AI 框架，百炼通过该框架提供大模型应用调用和知识库检索能力。入口参见 [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md)。

### 环境要求

- JDK ≥ 17
- Spring Boot 3.x（HTTP 直调 RAG API 需 ≥ 3.2）
- Maven 依赖：`com.alibaba.cloud.ai:spring-ai-alibaba-starter-dashscope`

### 调用百炼大模型应用

通过 `DashScopeAgent` 调用百炼平台上已创建的应用，**仅支持智能体应用（Agent 1.0）和工作流应用**。详见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

**配置（application.yml）：**

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      #workspace-id: ${WORKSPACE_ID}  # 子业务空间时需要
```

**核心调用方式：**

```java
DashScopeAgent agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(
    new Prompt(message, DashScopeAgentOptions.builder().withAppId(appId).build())
);
String content = response.getResult().getOutput().getText();
```

支持非流式（`agent.call()`）和流式（`agent.stream()`）两种调用模式。响应中可获取 `docReferences`（引用文档）和 `thoughts`（推理过程）等元数据。

### 检索百炼知识库

提供两种检索方式，详见 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)：

| 方式 | 检索入口 | 适用场景 |
|------|----------|----------|
| SAA SDK 检索器 | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 接入 Advisor 问答流程 |
| HTTP 直调 RAG API | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 自行控制请求和结果处理 |

**SDK 方式核心代码：**

```java
DashScopeDocumentRetrieverOptions options = DashScopeDocumentRetrieverOptions.builder()
    .indexName("知识库名称")
    .searchFilters(List.of(filterGroup))  // 可选，支持嵌套 OR/AND 条件
    .build();
DocumentRetriever retriever = new DashScopeDocumentRetriever(dashscopeApi, options);

ChatClient chatClient = builder
    .defaultAdvisors(new DocumentRetrievalAdvisor(retriever, promptTemplate))
    .build();
// 默认使用 qwen-max，可通过 DashScopeChatOptions 切换模型
```

**SearchFilters** 支持 `_operator`（OR/AND）和嵌套 `_conditions`，可实现复杂的多字段过滤逻辑。

> **注意**：不要将 RAG API 的完整检索 URL 配置为 `DashScopeApi` 的 `baseUrl`——SDK 会自行拼接 Pipeline 路径，两者不可直接互换。HTTP 直调必须指定业务空间 ID，即使使用默认业务空间。

---

## 限制与注意事项

1. **Python 版本**：LlamaIndex 相关组件要求 Python 3.9–3.12，超出此范围可能存在兼容性问题。
2. **API Key 安全**：所有框架均推荐通过环境变量配置 API Key，避免硬编码泄露。LlamaIndex 使用 `DASHSCOPE_API_KEY`，Spring AI Alibaba 的 Agent 调用使用 `DASHSCOPE_API_KEY`，知识库检索使用 `AI_DASHSCOPE_API_KEY`（注意变量名不同）。
3. **云端 vs 本地知识库**：云端方案（DashScopeCloudIndex）开箱即用但不支持自定义切分和嵌入模型；需要灵活控制时应选择本地向量索引方案（DashScopeEmbedding + VectorStoreIndex）。
4. **Spring AI Alibaba 应用类型限制**：仅支持集成智能体应用（Agent 1.0）和工作流应用，不支持其他应用类型。
5. **文档解析限制**：单文档最大 100MB 或 1000 页，单次上传最多 200 个文件。仅 PDF/DOC/DOCX 进行智能解析。

## 来源文档

- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


