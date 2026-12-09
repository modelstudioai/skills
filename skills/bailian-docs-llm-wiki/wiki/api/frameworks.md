# frameworks

百炼平台提供与主流 AI 开发框架的集成能力，目前支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）两大框架。开发者可以通过这些框架调用百炼的大模型服务、构建云端知识库、实现 RAG 检索增强生成等功能，无需从零对接底层 API。本文汇总各框架组件的功能、关键参数和使用方式。

---

## LlamaIndex 集成

LlamaIndex 是 Python 生态中广泛使用的 RAG 框架。百炼通过多个专用组件与 LlamaIndex 深度集成，覆盖大模型调用、文档解析、文本切分、Embedding、重排序和云端知识库管理的完整链路。详细方案可参考 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)。

### 环境要求

- Python ≥ 3.9，≤ 3.12
- 已开通百炼服务并获取 API Key，配置到环境变量 `DASHSCOPE_API_KEY`
- 使用云端知识库相关组件时，还需配置 `DASHSCOPE_WORKSPACE_ID`

### 大模型调用（DashScopeLLM）

支持两种调用方式，详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)：

| 方式 | 安装包 | 适用场景 |
|------|--------|----------|
| **OpenAI-like** | `llama-index-llms-openai-like` | 兼容 OpenAI 接口的模型，需设置 `api_base` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| **DashScope 原生** | `llama-index-llms-dashscope` | 支持百炼所有文本生成模型，包括部署后的自定义模型 |

```python
# DashScope 原生方式
from llama_index.llms.dashscope import DashScope
llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")

# OpenAI-like 方式
from llama_index.llms.openai_like import OpenAILike
llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True
)
```

可通过 `Settings.llm = ...` 修改全局默认模型。

### Embedding 模型（DashScopeEmbedding）

安装包：`llama-index-embeddings-dashscope`

支持的模型及性能指标：

| 模型 | MTEB | CMTEB | 向量维度 |
|------|------|-------|----------|
| text-embedding-v1 | 58.30 | 59.84 | 1536 |
| text-embedding-v2 | 60.13 | 62.17 | 1536 |
| text-embedding-v3 | 63.39 | 68.92 | — |

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding
embedder = DashScopeEmbedding(model_name="text-embedding-v2")
embeddings = embedder.get_text_embedding_batch(["文本1", "文本2"])
```

可配合 `VectorStoreIndex.from_documents()` 构建本地向量索引，也可通过 `Settings.embed_model` 设为全局默认。

### 文档解析（DashScopeParse）

基于阿里云"文档智能（Document Mind）"服务，将文件上传至云端进行智能解析。安装包：`llama-index-readers-dashscope`。

**支持的文件格式：** PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX。单文档最大 100MB 或 1000 页，单次上传最多 200 个文件。

> **注意**：[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 文档中声明仅支持 `.doc`、`.docx`、`.pdf`，而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 中列出了更多格式（TXT、MD、PPT 等）。实际上只有 PDF、DOC、DOCX 会进行智能化解析，其他格式仅原样上传到云端不做解析处理。请以实际行为为准。

关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `check_interval` | 5 | 查询解析状态间隔（秒） |
| `max_timeout` | 3600 | 解析超时时间（秒） |
| `category_id` | `"default"` | 上传的目标类目 ID |

### 文本切分（DashScopeJsonNodeParser）

对 DashScopeParse 的解析结果进行智能切分。安装包：`llama-index-node-parser-dashscope`。

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 每个文本块大小 |
| `overlap_size` | 100 | 相邻块重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n\|\\?\|\\!"` | 分割符正则 |
| `language` | `"cn"` | 语言：`cn`（中文）、`en`（英文）、`any`（任意，较慢） |

该组件主要配合 DashScopeParse 使用，不适用于普通文本的直接切分。

### 重排序（DashScopeRerank）

基于通义实验室 GTE-Rerank 系列模型，对检索结果进行语义重排序。安装包：`llama-index-postprocessor-dashscope-rerank`。

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `model` | `"gte-rerank"` | 排序模型名称 |
| `top_n` | 3 | 返回的最相关文档数量 |
| `return_documents` | False | 是否返回文档原文 |

> **注意**：[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 参数表中仅列出 `gte-rerank` 一个模型，但 RAG 示例代码中使用了 `gte-rerank-v2`，而 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) 还支持 `gte-rerank-hybrid`。实际可用模型可能已扩展，建议以最新模型列表为准。

### 云端知识库（DashScopeCloudIndex / DashScopeCloudRetriever）

提供云端知识库的创建、管理和检索能力。安装包：`llama-index-indices-managed-dashscope`。

**两种使用模式：**

1. **从本地文件构建云端知识库**：通过 DashScopeParse 上传文件 → `DashScopeCloudIndex.from_documents()` 创建索引
2. **直接使用已有云端知识库**：`DashScopeCloudIndex("知识库名称")` 读取已存在的知识库

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

# 读取已有知识库
index = DashScopeCloudIndex("my_first_index")
retriever = index.as_retriever(
    dense_similarity_top_k=100,
    sparse_similarity_top_k=100,
    enable_reranking=True
)
nodes = retriever.retrieve("查询问题")
```

**DashScopeCloudRetriever 关键参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数量 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数量 |
| `enable_reranking` | True | 是否启用重排序 |
| `rerank_model_name` | `"gte-rerank-hybrid"` | 重排序模型 |
| `rerank_min_score` | 0.0 | 分数过滤阈值（仅重排序启用时生效） |
| `rerank_top_n` | 5 | 最终返回节点数 |

云端知识库方案使用默认的智能文档切分与官方向量模型，**不支持自定义切分方式或自定义嵌入模型**。如需灵活控制，应使用本地知识库方案。

---

## Spring AI Alibaba 集成

Spring AI Alibaba 是面向 Java/Spring 生态的 AI 框架，百炼通过该框架提供大模型应用调用和知识库检索两大能力。

### 环境要求

- JDK ≥ 17
- Spring Boot 3.x（GA 或更高版本）
- Maven 依赖：`com.alibaba.cloud.ai:spring-ai-alibaba-starter-dashscope`

### 调用百炼大模型应用

通过 `DashScopeAgent` 调用百炼平台上已创建的应用，详见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

**仅支持集成以下应用类型：**
- 智能体应用（Agent 1.0）
- 工作流应用

配置示例（`application.yml`）：

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      #workspace-id: ${WORKSPACE_ID}  # 子业务空间时需要
```

核心调用代码：

```java
DashScopeAgent agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(
    new Prompt(message, DashScopeAgentOptions.builder().withAppId(appId).build())
);
String content = response.getResult().getOutput().getText();
```

支持非流式和流式（SSE）两种调用方式。响应中可获取文档引用（`docReferences`）和推理过程（`thoughts`）等元数据。

### 检索百炼知识库

通过 `DashScopeDocumentRetriever` 检索云端知识库，结合 `DocumentRetrievalAdvisor` 实现 RAG 问答，详见 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

**两种调用方式：**

| 方式 | 检索入口 | 适用场景 |
|------|----------|----------|
| SAA DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 使用现成检索器接入 Advisor 问答流程 |
| RAG API（HTTP 直调） | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 自行控制 HTTP 请求和结果处理 |

> **注意**：不要将 RAG API 的完整检索 URL 配置为 `DashScopeApi` 的 `baseUrl`，SDK 会自行拼接 Pipeline 路径，两者不可直接互换。

SDK 方式核心代码：

```java
DashScopeDocumentRetrieverOptions options = DashScopeDocumentRetrieverOptions.builder()
    .indexName("知识库名称")
    .searchFilters(List.of(filterMap))  // 可选，支持嵌套 OR/AND 条件
    .build();
DocumentRetriever retriever = new DashScopeDocumentRetriever(dashscopeApi, options);

ChatClient chatClient = builder
    .defaultAdvisors(new DocumentRetrievalAdvisor(retriever, systemPromptTemplate))
    .build();
// 默认使用 qwen-max，可通过 DashScopeChatOptions 切换模型
```

`searchFilters` 支持 `_operator`（OR/AND）与嵌套 `_conditions`，可实现复杂的多字段过滤逻辑。

> **注意**：Spring AI Alibaba 不同功能文档中推荐的 API Key 环境变量名不一致——应用调用使用 `DASHSCOPE_API_KEY`，知识库检索使用 `AI_DASHSCOPE_API_KEY`。请根据实际使用的 starter 版本和配置确认变量名。

---

## 限制和注意事项

1. **Python 版本限制**：LlamaIndex 相关组件要求 Python 3.9–3.12，不支持 3.13+。
2. **云端知识库的约束**：使用 DashScopeCloudIndex 时，文档切分和 Embedding 模型由平台托管，无法自定义。需要灵活控制时应选择本地知识库方案。
3. **文件解析限制**：DashScopeParse 单文件上限 100MB / 1000 页，单次上传上限 200 个文件；仅 PDF/DOC/DOCX 进行智能解析。
4. **Spring AI Alibaba 应用类型限制**：仅支持 Agent 1.0 和工作流应用，不支持其他应用类型。
5. **业务空间隔离**：操作子业务空间的资源时，必须正确配置 `DASHSCOPE_WORKSPACE_ID`（LlamaIndex）或对应的 workspace-id（Spring AI Alibaba），否则默认使用主账号空间。
6. **网络要求**：所有组件均需访问公网以调用百炼云端服务。

## 来源文档

- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


