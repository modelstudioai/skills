# frameworks

百炼支持通过主流开发框架接入模型与应用能力，目前官方文档覆盖 **LlamaIndex**（Python）与 **Spring AI Alibaba**（Java）两条路径。LlamaIndex 侧提供 LLM、Embedding、文档解析、切分、重排、云端知识库索引与检索等组件；Spring AI Alibaba 侧提供百炼应用（智能体/工作流）调用与知识库检索。本页汇总各组件的安装方式、关键参数与已知限制，便于快速选型与集成。

## 能力总览

| 框架 | 组件 / 入口 | 作用 | 文档 |
| --- | --- | --- | --- |
| LlamaIndex | `DashScope` / `OpenAILike` | 调用百炼文本生成模型 | [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) |
| LlamaIndex | `DashScopeEmbedding` | 文本向量化、构建本地向量索引 | [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) |
| LlamaIndex | `DashScopeParse` | 上传并解析文档（文档智能 Document Mind） | [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) |
| LlamaIndex | `DashScopeJsonNodeParser` | 对解析结果做文本切分 | [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) |
| LlamaIndex | `DashScopeRerank` | GTE-Rerank 文本重排 | [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) |
| LlamaIndex | `DashScopeCloudIndex` / `DashScopeCloudRetriever` | 云端知识库构建与检索 | [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) |
| Spring AI Alibaba | `DashScopeAgent` | 调用百炼智能体应用（Agent 1.0）/ 工作流应用 | [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) |
| Spring AI Alibaba | `DashScopeDocumentRetriever` | 检索百炼知识库并接入 Advisor 问答链路 | [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) |

框架入口页见 [框架集成](../../raw/application-api-reference/frameworks.md)。

## 通用前提

- 开通百炼服务并获取 API Key，配置到环境变量（LlamaIndex 与 Spring AI 应用调用使用 `DASHSCOPE_API_KEY`）。
- 操作云端知识库、指定业务空间时，需额外配置业务空间 ID（LlamaIndex 使用 `DASHSCOPE_WORKSPACE_ID`）。默认业务空间可不设置。
- LlamaIndex 相关组件要求 **Python ≥ 3.9 且 ≤ 3.12**；Spring AI Alibaba 要求 **JDK 17+、Spring Boot 3.x**。

> **注意**：环境变量命名在不同文档中不一致——[使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) 使用 `DASHSCOPE_API_KEY` / `WORKSPACE_ID`，而 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) 使用 `AI_DASHSCOPE_API_KEY` / `AI_DASHSCOPE_WORKSPACE_ID`。以各自示例工程的 `application.yml` 占位符为准。

## LlamaIndex 集成

### 1. 调用大模型

两种封装可选：

```bash
# 方式一：DashScope 原生封装，支持全部文本生成模型（含部署后的模型）
pip install llama-index-core llama-index-llms-dashscope

# 方式二：OpenAI-like 封装，仅支持 OpenAI 兼容模式覆盖的模型
pip install llama-index-core llama-index-llms-openai-like
```

```python
import os
from llama_index.core import Settings
from llama_index.llms.dashscope import DashScope
from llama_index.llms.openai_like import OpenAILike

# DashScope 方式
Settings.llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))

# OpenAI-like 方式
Settings.llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True,   # 必须显式声明为 chat 模型
)

print(Settings.llm.complete("帮我推荐一下江浙沪5天的旅游攻略。"))
```

选型建议：需要覆盖全部文本生成模型或调用已部署模型时用 `DashScope`；已有 OpenAI 生态代码时用 `OpenAILike`。详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)。

### 2. Embedding 与本地向量索引

```bash
pip install llama-index-core llama-index-embeddings-dashscope llama-index-readers-file docx2txt
```

```python
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.embeddings.dashscope import DashScopeEmbedding

Settings.embed_model = DashScopeEmbedding(model_name="text-embedding-v2")

documents = SimpleDirectoryReader("./docs").load_data()
index = VectorStoreIndex.from_documents(
    documents, embed_model=DashScopeEmbedding(model_name="text-embedding-v2")
)
```

支持 `text-embedding-v1/v2/v3`，输出维度 1536（v1/v2 示例）。评测分数（数值越大越好）：

| 模型 | MTEB | MTEB(Retrieval) | CMTEB | CMTEB(Retrieval) |
| --- | --- | --- | --- | --- |
| text-embedding-v1 | 58.30 | 45.47 | 59.84 | 56.59 |
| text-embedding-v2 | 60.13 | 49.49 | 62.17 | 62.78 |
| text-embedding-v3 | 63.39 | 55.41 | 68.92 | 73.23 |

`from_documents` 会同时完成切分与建索引；批量向量化可用 `get_text_embedding_batch(texts)`。参见 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

### 3. 文档解析与切分

```bash
pip install llama-index-core llama-index-readers-dashscope llama-index-node-parser-dashscope
```

```python
from llama_index.readers.dashscope.base import DashScopeParse
from llama_index.readers.dashscope.utils import ResultType
from llama_index.node_parser.dashscope import DashScopeJsonNodeParser
from llama_index.core.ingestion import IngestionPipeline

parse = DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND, category_id="<category id>")
documents = parse.load_data(file_path=["aiayn.pdf"])

node_parser = DashScopeJsonNodeParser(chunk_size=100, overlap_size=0)
nodes = IngestionPipeline(transformations=[node_parser]).run(documents=documents, show_progress=True)
```

- `DashScopeParse` 返回 `Document`，`text` 为 JSON 转义字符串，可用 `json.loads(doc.text)` 还原；`metadata.parse_fmt_type` 标识解析格式。
- `DashScopeJsonNodeParser` 需配合 `DashScopeParse` 的解析结果使用，不适用于任意原始文本。
- 不指定 `category_id` 时上传到「应用数据 - 文件」的默认类目。

**DashScopeParse 参数**

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `result_type` | Enum | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | int | 4 | 并发请求 worker 数 |
| `check_interval` | int | 5 | 轮询解析状态间隔（秒） |
| `max_timeout` | int | 3600 | 解析超时（秒） |
| `workspace` | str | None | 业务空间 ID |
| `api_key` | str | None | API Key |
| `category_id` | str | default | 上传类目 ID |

**DashScopeJsonNodeParser 参数**

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `try_count_limit` | 10 | 最大重试次数 |
| `chunk_size` | 500 | 切分块大小 |
| `overlap_size` | 100 | 块间重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n\|\\?\|\\!"` | 分隔符 |
| `language` | cn | `cn` / `en` / `any`（`any` 较慢） |

> **注意**：文件格式支持范围两处描述不一致。[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 称仅支持 `.doc/.docx/.pdf`；[通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 则说明支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX，但**只有 PDF/DOC/DOCX 会做智能解析**，其余原样上传。以后者（较新）为准。

> **注意**：类目参数名在示例中不统一——参数表为 `category_id`，云端知识库文档示例写作 `category=`。集成时请以实际安装版本的 SDK 签名为准。

### 4. 重排（DashScopeRerank）

```bash
pip install llama-index-core llama-index-postprocessor-dashscope-rerank
```

```python
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank

rerank = DashScopeRerank(top_n=5, model="gte-rerank")
results = rerank.postprocess_nodes(nodes, query_str="<user query>")
```

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | str | `gte-rerank` | 排序模型 |
| `top_n` | int | 3 | 返回文档数；大于候选数时返回全部 |
| `return_documents` | bool | False | 是否返回原文 |
| `api_key` | str | None | API Key |

> **注意**：[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 的模型列表仅列出 `gte-rerank`，但 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 的示例使用 `gte-rerank-v2`，`DashScopeCloudRetriever` 默认使用 `gte-rerank-hybrid`。参数表可能滞后，实际可用模型请以模型列表文档为准。

### 5. 云端知识库与检索

```bash
pip install llama-index-readers-dashscope llama-index-indices-managed-dashscope
```

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

# A. 由本地文件构建云端知识库
documents = DashScopeParse(category_id="cate_xxx").load_data(file_path=file_list)
index = DashScopeCloudIndex.from_documents(documents, name="my_first_index")
# index._insert(documents)                 # 追加文档
# index.delete_ref_doc([documents.doc_id]) # 删除文档

# B. 复用已存在的云端知识库（同名知识库需已创建）
index = DashScopeCloudIndex("my_first_index")

retriever = index.as_retriever()   # 返回 DashScopeCloudRetriever
nodes = retriever.retrieve("你知道的阿里云百炼手机是什么吗？")
```

**DashScopeCloudRetriever 参数**

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `index_name` | str | None | 知识库名称 |
| `dense_similarity_top_k` | int | 100 | 向量检索召回数 |
| `sparse_similarity_top_k` | int | 100 | 文本检索召回数 |
| `enable_reranking` | bool | True | 是否重排 |
| `rerank_model_name` | str | `gte-rerank-hybrid` | 可选 `gte-rerank-hybrid` / `gte-rerank` |
| `rerank_min_score` | float | 0.0 | 分数过滤阈值，仅 `enable_reranking=True` 时生效 |
| `rerank_top_n` | int | 5 | 返回节点数 |
| `workspace_id` / `api_key` | str | None | 可由环境变量提供 |

单独使用检索器：`DashScopeCloudRetriever("your index name").retrieve("test query")`，详见 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)。

### 6. 端到端 RAG 示例

[通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 提供可下载示例工程（`create_cloud_index.py` 建库 + `rag.py` 问答），核心查询引擎配置：

```python
Settings.llm = DashScope(model_name="qwen-max")
query_engine = DashScopeCloudIndex("my_first_index").as_query_engine(
    similarity_top_k=5,
    node_postprocessors=[
        SimilarityPostprocessor(similarity_cutoff=0.4),
        DashScopeRerank(top_n=1, model="gte-rerank-v2"),
    ],
    response_mode="tree_summarize",
)
```

配合提示词模板，在检索为空或无法回答时返回兜底文案。

> **注意**：云端知识库方案使用**默认智能切分与官方向量模型**，不支持自定义切分方式或自定义嵌入模型。若需自定义，请改用本地知识库方案（`DashScopeParse` + `DashScopeJsonNodeParser` + `DashScopeEmbedding` + `VectorStoreIndex`）。

## Spring AI Alibaba 集成

### 1. 调用百炼应用

仅支持**智能体应用（Agent 1.0）**与**工作流应用**。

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
      # workspace-id: ${WORKSPACE_ID}   # 子业务空间应用才需要
```

```java
DashScopeAgent agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(new Prompt(message,
        DashScopeAgentOptions.builder().withAppId(appId).build()));
String content = response.getResult().getOutput().getText();
// 元数据 output 中可取 docReferences（引用文档）与 thoughts（思考过程）
```

支持非流式与流式调用，完整示例见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

### 2. 检索百炼知识库

两种调用入口，不可混用：

| 方式 | 检索入口 | 知识库参数 | 适用场景 |
| --- | --- | --- | --- |
| SAA DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | `DashScopeDocumentRetrieverOptions.indexName`，SDK 自行解析检索路径 | 接入 Advisor 问答流程 |
| RAG API（HTTP 直调） | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 请求体传 `index_id` | 自行控制请求与结果处理 |

```java
Map<String, Object> orGroup = Map.of(
    "_operator", "OR",
    "_conditions", List.of(
        Map.of("department", "Corporate"),
        Map.of("department", Map.of("like", "%Research%")),
        Map.of("document_type", Map.of("like", "%Policy%"))
    )
);
DocumentRetriever retriever = new DashScopeDocumentRetriever(dashscopeApi,
    DashScopeDocumentRetrieverOptions.builder()
        .indexName(INDEX_NAME)
        .searchFilters(List.of(orGroup))   // 不需要过滤时可省略
        .build());

ChatClient client = builder
    .defaultAdvisors(new DocumentRetrievalAdvisor(retriever, new SystemPromptTemplate(template)))
    // 默认模型 qwen-max，可改：
    // .defaultOptions(DashScopeChatOptions.builder().withModel("qwen-plus").build())
    .build();
```

- 两种入口均支持 `_operator` 与嵌套 `_conditions` 表达同字段多 OR 条件。
- **不要**把 RAG API 的完整检索 URL 配成 `DashScopeApi` 的 `baseUrl`：SDK 会自行拼接 Pipeline 路径。
- HTTP 直调仍可继续使用 SAA 的 `ChatClient` 生成回答。

> **注意**：版本要求不一致——应用集成文档示例依赖 `1.0.0.2`，而 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) 的嵌套 `SearchFilters` 示例在 `1.1.2.3` 验证。使用嵌套过滤条件时请升级到 1.1.2.3 及以上。

## 限制与注意事项

- **Python 版本**：LlamaIndex 的 DashScope 系列组件要求 `python>=3.9,<=3.12`。
- **文件限制**：单文档 ≤ 100MB 或 ≤ 1000 页，单次上传最多 200 个文件；仅 PDF/DOC/DOCX 走智能解析。
- **网络**：解析、上传、云端检索均需公网访问；解析为异步过程，受 `check_interval` / `max_timeout` 控制。
- **云端知识库**：切分策略与嵌入模型固定，不可自定义；`DashScopeCloudIndex("name")` 要求同名知识库已存在于对应业务空间。
- **业务空间**：使用 IDE 或开发插件时，需自行把 `DASHSCOPE_API_KEY`、`DASHSCOPE_WORKSPACE_ID` 注入运行环境，否则云端索引操作会失败。
- **应用类型**：Spring AI Alibaba 的 `DashScopeAgent` 不支持 Agent 1.0 与工作流之外的应用形态。
- **安全**：所有示例均建议通过环境变量注入 API Key，避免硬编码泄露。

## 来源文档

- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


