# frameworks

百炼支持通过第三方开发框架接入模型服务与应用能力，目前官方文档覆盖 **LlamaIndex**（Python）与 **Spring AI Alibaba**（Java）两条集成路径。LlamaIndex 侧提供 LLM、Embedding、文档解析、切分、重排、云端知识库索引与检索器等组件；Spring AI Alibaba 侧提供百炼应用（智能体/工作流）调用与知识库检索能力。本页汇总各组件的支持范围、关键参数、接入方式与已知限制。

## 组件与支持范围

| 框架 | 组件 / 入口 | 能力 | 参考文档 |
| --- | --- | --- | --- |
| LlamaIndex | `OpenAILike` / `DashScope` LLM | 调用百炼文本生成模型 | [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) |
| LlamaIndex | `DashScopeEmbedding` | 文本向量化、构建本地向量索引 | [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) |
| LlamaIndex | `DashScopeParse` | 文档智能解析（文档智能 Document Mind）并上传云端 | [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) |
| LlamaIndex | `DashScopeJsonNodeParser` | 对解析结果做文本切分 | [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) |
| LlamaIndex | `DashScopeCloudIndex` / `DashScopeCloudRetriever` | 云端知识库构建、管理与检索 | [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) |
| LlamaIndex | `DashScopeRerank` | GTE-Rerank 文本重排 | [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) |
| Spring AI Alibaba | `DashScopeAgent` | 调用百炼智能体应用（Agent 1.0）、工作流应用 | [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) |
| Spring AI Alibaba | `DashScopeDocumentRetriever` / RAG API | 检索百炼知识库并接入 `ChatClient` | [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) |

框架入口索引见 [框架集成](../../raw/application-api-reference/frameworks.md) 与 [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md)。

## 环境准备

- **通用**：开通百炼、获取 API Key 并配置到环境变量，避免硬编码。
- **LlamaIndex**：Python 3.9 ~ 3.12（`DashScopeParse`、`DashScopeJsonNodeParser`、`DashScopeRerank`、`DashScopeCloudRetriever` 均标注该区间；RAG 示例文档要求 Python ≥ 3.9）。操作云端知识库时还需配置 `DASHSCOPE_WORKSPACE_ID`（业务空间 ID）。
- **Spring AI Alibaba**：JDK 17+、Spring Boot 3.x。调用应用时使用 `DASHSCOPE_API_KEY` / `APP_ID` / `WORKSPACE_ID`；知识库检索示例使用 `AI_DASHSCOPE_API_KEY` / `AI_DASHSCOPE_WORKSPACE_ID`。

> **注意**：不同文档使用的环境变量名不一致（`DASHSCOPE_API_KEY` vs `AI_DASHSCOPE_API_KEY`，`WORKSPACE_ID` vs `AI_DASHSCOPE_WORKSPACE_ID` vs `DASHSCOPE_WORKSPACE_ID`）。请按所用示例的 `application.yml` / 代码读取的变量名配置；使用 IDE 或开发插件时需自行注入到运行环境。

## LlamaIndex 集成

### 1. 调用大模型

两种封装方式，二选一：

```bash
# 方式 A：OpenAI 兼容
pip install llama-index-core llama-index-llms-openai-like
# 方式 B：DashScope 原生（支持全部文本生成模型，含已部署模型）
pip install llama-index-core llama-index-llms-dashscope
```

```python
import os
from llama_index.core import Settings
from llama_index.llms.openai_like import OpenAILike

Settings.llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True,   # 必须显式声明为 chat 模型
)
```

```python
from llama_index.llms.dashscope import DashScope
Settings.llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
```

- OpenAI-like 方式仅覆盖 OpenAI 兼容模式支持的模型；DashScope 方式覆盖百炼全部文本生成模型及部署后的模型。
- 未设置 `Settings.llm` 时 LlamaIndex 会使用其默认（OpenAI）模型，需显式替换。

### 2. Embedding

```bash
pip install llama-index-core llama-index-embeddings-dashscope llama-index-readers-file docx2txt
```

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex

Settings.embed_model = DashScopeEmbedding(model_name="text-embedding-v2")
docs = SimpleDirectoryReader("./docs").load_data()
index = VectorStoreIndex.from_documents(docs, embed_model=Settings.embed_model)
```

支持模型与评测分数（数值越高越好）：

| 模型 | MTEB | MTEB(Retrieval) | CMTEB | CMTEB(Retrieval) |
| --- | --- | --- | --- | --- |
| text-embedding-v1 | 58.30 | 45.47 | 59.84 | 56.59 |
| text-embedding-v2 | 60.13 | 49.49 | 62.17 | 62.78 |
| text-embedding-v3 | 63.39 | 55.41 | 68.92 | 73.23 |

`text-embedding-v2` 输出维度为 1536；批量向量化使用 `get_text_embedding_batch()`。`VectorStoreIndex.from_documents()` 内部包含切分与建索引两步，属于**本地**知识库方案。

### 3. 文档解析与切分

```bash
pip install llama-index-core llama-index-readers-dashscope llama-index-node-parser-dashscope
```

```python
from llama_index.readers.dashscope.base import DashScopeParse
from llama_index.readers.dashscope.utils import ResultType

parse = DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND, category_id="<category id>")
documents = parse.load_data(file_path=["aiayn.pdf"])
```

`DashScopeParse` 关键参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求 worker 数 |
| `check_interval` | 5 | 轮询解析状态间隔（秒） |
| `max_timeout` | 3600 | 解析超时（秒） |
| `workspace` | None | 业务空间 ID |
| `category_id` | default | 上传的目标类目 ID，不设置则使用「应用数据-文件」默认类目 |

返回 `Document` 列表，`text` 为 JSON 转义字符串（Python 可 `json.loads(text)`），`metadata.parse_fmt_type` 标识解析格式。

`DashScopeJsonNodeParser` 用于对上述解析结果做切分，通常配合 `IngestionPipeline` 使用：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `chunk_size` | 500 | 块大小 |
| `overlap_size` | 100 | 块间重叠 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n\|\\?\|\\!"` | 分隔符正则 |
| `language` | cn | `cn` / `en` / `any`（`any` 较慢） |
| `try_count_limit` | 10 | 最大重试次数 |

> **注意**：文件格式支持范围在不同文档中不一致。[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 声明「只支持 .doc/.docx/.pdf」；而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 声明支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX 上传，但**只有 PDF/DOC/DOCX 会做智能解析**，其余格式原样上传。以「智能解析仅覆盖 PDF/DOC/DOCX」为准。

> **注意**：类目参数名在示例中不一致：`DashScopeParse` 参数表为 `category_id`，云端知识库示例中写作 `category`。请以实际安装版本的 SDK 签名为准。

### 4. 云端知识库与检索

```bash
pip install llama-index-readers-dashscope llama-index-indices-managed-dashscope
```

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

# 新建：上传解析结果 -> 云端智能切分 + 索引
index = DashScopeCloudIndex.from_documents(documents, name="my_first_index")
# 复用已有知识库（需在同一业务空间下）
index = DashScopeCloudIndex("my_first_index")

retriever = index.as_retriever()          # DashScopeCloudRetriever
nodes = retriever.retrieve("你的问题")
```

也支持增量维护：`index._insert(documents)`、`index.delete_ref_doc([doc_id])`。

`DashScopeCloudRetriever` 参数（见 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `index_name` | None | 知识库名称 |
| `dense_similarity_top_k` | 100 | 向量检索召回数 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数 |
| `enable_reranking` | True | 是否重排 |
| `rerank_model_name` | gte-rerank-hybrid | 可选 `gte-rerank-hybrid`、`gte-rerank` |
| `rerank_min_score` | 0.0 | 分数过滤阈值，仅 `enable_reranking=True` 时生效 |
| `rerank_top_n` | 5 | 返回节点数，超过候选数则全返回 |
| `workspace_id` / `api_key` | None | 可由环境变量提供 |

### 5. 重排（DashScopeRerank）

```bash
pip install llama-index-core llama-index-postprocessor-dashscope-rerank
```

```python
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank
rerank = DashScopeRerank(top_n=5)
results = rerank.postprocess_nodes(nodes, query_str="<user query>")
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `model` | gte-rerank | 文档列出的支持模型仅 `gte-rerank` |
| `top_n` | 3 | 返回文档数；未指定或大于候选数时返回全部 |
| `return_documents` | False | 是否返回原文 |
| `api_key` | None | 可由环境变量提供 |

> **注意**：重排模型列表存在版本差异。[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 仅列出 `gte-rerank`，但 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex/llamaindex.md) 的示例使用了 `gte-rerank-v2`，`DashScopeCloudRetriever` 默认使用 `gte-rerank-hybrid`。参数表可能滞后于实际可用模型，建议以控制台模型列表为准。

### 6. 端到端云端 RAG 示例

参考 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex/llamaindex.md) 的示例包 `llamaindex_cloud_rag.zip`：

- `create_cloud_index.py`：`SimpleDirectoryReader` + `DashScopeParse` 读取 `docs/`，`DashScopeCloudIndex.from_documents()` 建云端知识库。
- `rag.py`：读取云端知识库并构建 query engine：

```python
query_engine = index.as_query_engine(
    similarity_top_k=5,
    node_postprocessors=[
        SimilarityPostprocessor(similarity_cutoff=0.4),
        DashScopeRerank(top_n=1, model="gte-rerank-v2"),
    ],
    response_mode="tree_summarize",
)
```

该方案将知识库托管在云端，使用默认智能切分与官方向量模型，**不支持自定义切分方式或自定义嵌入模型**；需要自定义时请改用本地知识库方案（`DashScopeEmbedding` + `VectorStoreIndex`）。

## Spring AI Alibaba 集成

### 1. 调用百炼应用

仅支持集成**智能体应用（Agent 1.0）**与**工作流应用**。依赖：

```xml
<dependency>
  <groupId>com.alibaba.cloud.ai</groupId>
  <artifactId>spring-ai-alibaba-starter-dashscope</artifactId>
  <version>1.0.0.2</version>
</dependency>
```

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      # workspace-id: ${WORKSPACE_ID}   # 子业务空间应用时必填
```

```java
this.agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(
    new Prompt(message, DashScopeAgentOptions.builder().withAppId(appId).build()));
String content = response.getResult().getOutput().getText();
// 元数据 output 中可取 docReferences（引用文档）与 thoughts（思考过程）
```

同时提供流式调用方式；官方示例工程为 `bailian-agent.zip`。

### 2. 检索百炼知识库

两种调用入口，均支持 `_operator` 与嵌套 `_conditions` 过滤：

| 方式 | 检索入口 | 知识库参数 |
| --- | --- | --- |
| SAA DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | `DashScopeDocumentRetrieverOptions.indexName`，SDK 解析检索路径 |
| RAG API（HTTP 直调） | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 请求体 `index_id` |

SDK 方式核心代码：

```java
DashScopeDocumentRetrieverOptions options = DashScopeDocumentRetrieverOptions.builder()
    .indexName("测试知识库")
    .searchFilters(List.of(Map.of(
        "_operator", "OR",
        "_conditions", List.of(
            Map.of("department", "Corporate"),
            Map.of("department", Map.of("like", "%Research%")),
            Map.of("document_type", Map.of("like", "%Policy%"))))))
    .build();

DocumentRetriever retriever = new DashScopeDocumentRetriever(dashscopeApi, options);
ChatClient client = builder
    .defaultAdvisors(new DocumentRetrievalAdvisor(retriever, new SystemPromptTemplate(template)))
    // .defaultOptions(DashScopeChatOptions.builder().withModel("qwen-plus").build())
    .build();
```

生成模型默认 `qwen-max`，可通过 `DashScopeChatOptions` 覆盖；不需要过滤时省略 `searchFilters`。示例工程为 GitHub `spring-ai-alibaba/examples` 下的 `bailian-rag-knowledge`（需下载整个 `examples` 目录以保证依赖完整）。

> **注意**：不要把 RAG API 的完整检索 URL 配置为 `DashScopeApi` 的 `baseUrl`——SDK 会自行拼接 Pipeline 路径，两者不可互换。HTTP 直调仍可复用 SAA 的 `ChatClient` 生成回答。

> **注意**：Spring AI Alibaba 版本要求不一致：应用集成文档示例使用 `1.0.0.2`，知识库检索文档的嵌套 `SearchFilters` 示例在 `1.1.2.3` 验证。使用嵌套过滤条件时请升级到较新版本。

## 限制与注意事项汇总

- **文件限制**：单文档 ≤ 100 MB 且 ≤ 1000 页；一次上传最多 200 个文件；智能解析仅覆盖 PDF/DOC/DOCX。
- **云端 vs 本地知识库**：云端方案（`DashScopeCloudIndex`）不可自定义切分与嵌入模型；本地方案（`VectorStoreIndex` + `DashScopeEmbedding`）灵活但需自行管理存储。
- **业务空间**：操作子业务空间的知识库/应用必须显式提供 workspace id，否则默认走主账号空间；`DashScopeCloudIndex` 在缺失 `DASHSCOPE_WORKSPACE_ID` 时会直接抛错。
- **网络**：文档上传与模型调用均需可访问公网，解析与生成耗时较长，注意 `max_timeout` 与轮询间隔设置。
- **应用类型**：Spring AI Alibaba 的 `DashScopeAgent` 不支持 Agent 1.0 与工作流之外的应用类型。
- **版本兼容**：LlamaIndex 相关组件标注 Python 3.9–3.12；Spring AI Alibaba 需 JDK 17+ / Spring Boot 3.x。各组件包需按需单独安装（`llama-index-llms-*`、`llama-index-embeddings-dashscope`、`llama-index-readers-dashscope`、`llama-index-indices-managed-dashscope`、`llama-index-node-parser-dashscope`、`llama-index-postprocessor-dashscope-rerank`）。

## 来源文档

- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


