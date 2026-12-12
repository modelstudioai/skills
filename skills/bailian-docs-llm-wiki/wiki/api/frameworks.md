# frameworks

百炼提供面向主流应用开发框架的集成能力，目前覆盖 Python 侧的 **LlamaIndex** 和 Java 侧的 **Spring AI Alibaba**。通过这些集成，开发者可以在框架原有的抽象（LLM、Embedding、Reader、NodeParser、Retriever、Advisor 等）中直接使用百炼的模型服务、文档解析服务、云端知识库与已发布的应用。本页汇总各组件的安装方式、关键参数、典型用法与限制。

## 支持的框架与组件

### LlamaIndex（Python）

| 组件 | 安装包 | 用途 |
| --- | --- | --- |
| `OpenAILike` | `llama-index-llms-openai-like` | 通过 OpenAI 兼容模式调用百炼文本生成模型 |
| `DashScope` | `llama-index-llms-dashscope` | 通过 DashScope 原生方式调用文本生成模型（含已部署模型） |
| `DashScopeEmbedding` | `llama-index-embeddings-dashscope` | 文本向量化、构建本地向量索引 |
| `DashScopeParse` | `llama-index-readers-dashscope` | 上传文件并调用文档智能（Document Mind）解析 |
| `DashScopeJsonNodeParser` | `llama-index-node-parser-dashscope` | 对 `DashScopeParse` 结果做语义切分 |
| `DashScopeRerank` | `llama-index-postprocessor-dashscope-rerank` | GTE-Rerank 系列重排后处理 |
| `DashScopeCloudIndex` / `DashScopeCloudRetriever` | `llama-index-indices-managed-dashscope` | 云端知识库的创建、增删文档与检索 |

所有组件均依赖 `llama-index-core`。组件清单与入口见 [框架集成](../../raw/application-api-reference/frameworks.md)。

### Spring AI Alibaba（Java）

- `DashScopeAgent`：调用百炼**应用**，仅支持智能体应用（Agent 1.0）与工作流应用，详见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。
- `DashScopeDocumentRetriever` + `DocumentRetrievalAdvisor`：检索百炼**知识库**并拼接上下文生成回答。
- 依赖：`com.alibaba.cloud.ai:spring-ai-alibaba-starter-dashscope`。

## 环境准备

- 开通百炼、获取 API Key 并写入环境变量，避免硬编码。
- LlamaIndex 组件：Python **3.9 ~ 3.12**（`DashScopeParse`、`DashScopeJsonNodeParser`、`DashScopeRerank`、云端索引组件明确要求 `>=3.9,<=3.12`）。
- Spring AI Alibaba：**JDK 17+**、**Spring Boot 3.x**。
- 常用环境变量：

| 变量 | 使用场景 |
| --- | --- |
| `DASHSCOPE_API_KEY` | LlamaIndex 全部组件；Spring AI Alibaba 调用应用 |
| `DASHSCOPE_WORKSPACE_ID` | 操作子业务空间的云端知识库（云端索引示例中为必填） |
| `APP_ID` | Spring AI Alibaba 调用应用时的应用 ID |
| `AI_DASHSCOPE_API_KEY` / `AI_DASHSCOPE_WORKSPACE_ID` | 知识库检索示例工程 `bailian-rag-knowledge` |

> **注意**：环境变量命名在不同文档中不一致——应用集成用 `DASHSCOPE_API_KEY`/`WORKSPACE_ID`，知识库检索示例用 `AI_DASHSCOPE_API_KEY`/`AI_DASHSCOPE_WORKSPACE_ID`。请按对应示例的 `application.yml` 占位符配置，不要混用。

## 使用方式

### 1. 调用文本生成模型

两种封装可选，详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)：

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

- `OpenAILike`：仅覆盖 OpenAI 兼容模式支持的模型；参数名 `model`。
- `DashScope`：覆盖全部文本生成模型，包括自行部署的模型；参数名 `model_name`。

### 2. Embedding 与本地向量索引

```python
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.embeddings.dashscope import DashScopeEmbedding

Settings.embed_model = DashScopeEmbedding(model_name="text-embedding-v2")
documents = SimpleDirectoryReader("./docs").load_data()
index = VectorStoreIndex.from_documents(documents, embed_model=Settings.embed_model)
```

支持 `text-embedding-v1/v2/v3`，示例输出维度为 1536；批量向量化用 `get_text_embedding_batch()`。读取 `.docx` 需额外安装 `llama-index-readers-file`、`docx2txt`。模型对比与完整示例见 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

### 3. 文档解析与切分

```python
from llama_index.readers.dashscope.base import DashScopeParse
from llama_index.readers.dashscope.utils import ResultType

parse = DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND, category_id="cate_xxx")
documents = parse.load_data(file_path=["./docs/a.pdf", "./docs/b.docx"])
```

返回 `Document` 的 `text` 是 JSON 转义字符串，Python 侧可用 `json.loads(doc.text)` 还原。切分需配合 `DashScopeJsonNodeParser`：

```python
from llama_index.node_parser.dashscope import DashScopeJsonNodeParser
from llama_index.core.ingestion import IngestionPipeline

pipeline = IngestionPipeline(transformations=[
    DashScopeJsonNodeParser(chunk_size=100, overlap_size=0)
])
nodes = pipeline.run(documents=documents, show_progress=True)
```

参数与返回结构见 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 与 [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md)。

### 4. 云端知识库与检索

```python
from llama_index.indices.managed.dashscope import DashScopeCloudIndex

# 由本地文件创建（上传 → 解析 → 云端切分 → 云端索引）
index = DashScopeCloudIndex.from_documents(documents, name="my_first_index", verbose=True)
# 或复用已有知识库
index = DashScopeCloudIndex("my_first_index")

retriever = index.as_retriever(dense_similarity_top_k=100, enable_reranking=True)
nodes = retriever.retrieve("你的问题")
```

支持 `index._insert(documents)` 追加文档、`index.delete_ref_doc([doc_id])` 删除文档。完整流程见 [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)。

### 5. 端到端 RAG（云端知识库）

```python
query_engine = index.as_query_engine(
    similarity_top_k=5,
    node_postprocessors=[
        SimilarityPostprocessor(similarity_cutoff=0.4),
        DashScopeRerank(top_n=1, model="gte-rerank-v2"),
    ],
    response_mode="tree_summarize",
)
resp = query_engine.query(prompt)
```

该方案使用云端默认智能切分与官方向量模型，**不支持自定义切分方式或自定义嵌入模型**；需要本地灵活控制时改用本地知识库方案。示例工程与代码解析见 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)。

### 6. Spring AI Alibaba 调用应用

`application.yml`：

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      # workspace-id: ${WORKSPACE_ID}   # 子业务空间应用时必填
```

调用：

```java
ChatResponse response = agent.call(new Prompt(message,
        DashScopeAgentOptions.builder().withAppId(appId).build()));
String content = response.getResult().getOutput().getText();
// 元数据中可取 output.docReferences() / output.thoughts()
```

### 7. Spring AI Alibaba 检索知识库

两种入口，均支持 `_operator` 与嵌套 `_conditions` 过滤语法：

| 方式 | 检索路径 | 知识库参数 |
| --- | --- | --- |
| SAA DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | `DashScopeDocumentRetrieverOptions.indexName`（知识库名称） |
| RAG API HTTP 直调 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 请求体 `index_id`（知识库 ID） |

```java
DashScopeDocumentRetrieverOptions options = DashScopeDocumentRetrieverOptions.builder()
    .indexName("测试知识库")
    .searchFilters(List.of(Map.of(
        "_operator", "OR",
        "_conditions", List.of(
            Map.of("department", "Corporate"),
            Map.of("department", Map.of("like", "%Research%"))))))
    .build();
```

生成侧默认使用 `qwen-max`，可通过 `DashScopeChatOptions.builder().withModel("qwen-plus")` 覆盖。详见 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

> **注意**：不要把 RAG API 的完整检索 URL 配置为 `DashScopeApi` 的 `baseUrl`，SDK 会自行拼接 Pipeline 路径，两者不可互换。

## 关键参数

### DashScopeParse

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `result_type` | Enum | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | int | 4 | 并发请求 worker 数 |
| `check_interval` | int | 5 | 轮询解析状态间隔（秒） |
| `max_timeout` | int | 3600 | 解析超时（秒） |
| `workspace` | str | None | 业务空间 ID，可用环境变量 |
| `api_key` | str | None | API Key，可用环境变量 |
| `category_id` | str | default | 上传的目标类目 ID，不设置则用默认类目 |

### DashScopeJsonNodeParser

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `try_count_limit` | 10 | 最大重试次数 |
| `chunk_size` | 500 | 切分块大小 |
| `overlap_size` | 100 | 块间重叠 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n\|\\?\|\\!"` | 分隔符 |
| `language` | cn | `cn`/`en`/`any`，`any` 较慢 |

### DashScopeRerank

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | str | `gte-rerank` | 重排模型 |
| `top_n` | int | 3 | 返回文档数；大于候选数时返回全部 |
| `return_documents` | bool | False | 是否返回原文 |
| `api_key` | str | None | API Key |

调用方式：`postprocess_nodes(nodes, query_str="...")`。

### DashScopeCloudRetriever

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `index_name` | str | None | 云端知识库名称 |
| `dense_similarity_top_k` | int | 100 | 向量检索召回数 |
| `sparse_similarity_top_k` | int | 100 | 文本检索召回数 |
| `enable_reranking` | bool | True | 是否重排 |
| `rerank_model_name` | str | `gte-rerank-hybrid` | 可选 `gte-rerank-hybrid`、`gte-rerank` |
| `rerank_min_score` | float | 0.0 | 分数过滤阈值，仅 `enable_reranking=True` 生效 |
| `rerank_top_n` | int | 5 | 返回节点数 |
| `workspace_id` / `api_key` | str | None | 可用环境变量 |

参数明细见 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) 与 [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)。

## 限制和注意事项

**文件解析**

- 单文档上限 100 MB 或 1000 页；一次上传最多 200 个文件。
- 仅 PDF、DOC、DOCX 会走智能解析，其他格式原样上传。
- 云端知识库方案不支持自定义切分与自定义嵌入模型。

> **注意**：支持格式在不同文档中口径不一致。[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 只列出 `.doc/.docx/.pdf`，而云端索引文档列出 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX（其中仅前三类智能解析）。以"上传格式更宽、智能解析仅限 PDF/DOC/DOCX"理解更安全，实际以控制台与最新 API 返回为准。

**参数与示例代码的差异**

> **注意**：`DashScopeParse` 参数表使用 `category_id`，而云端索引示例代码写作 `category=`；`DashScopeRerank` 参数表默认/可选模型只列 `gte-rerank`，但 RAG 示例使用 `gte-rerank-v2`，`DashScopeCloudRetriever` 默认 `gte-rerank-hybrid`。使用前请以所安装版本的实际签名为准。

**版本与环境**

> **注意**：Spring AI Alibaba 版本要求随能力而异——应用集成示例使用 `1.0.0.2`，而知识库检索的嵌套 `SearchFilters` 示例在 `1.1.2.3` 验证。使用嵌套过滤条件时请升级到 1.1.2.3 及以上。

**其他**

- 云端索引操作要求 `DASHSCOPE_WORKSPACE_ID` 已设置，示例代码会显式校验并抛错；IDE/插件需自行注入环境变量。
- Spring AI Alibaba 应用集成仅支持智能体应用（Agent 1.0）与工作流应用，其他应用类型不适用。
- 文件上传、解析与回答生成均为异步耗时操作，需保证本地可访问公网，并合理设置 `max_timeout`、`check_interval`。
- 检索链路建议同时使用相似度阈值过滤（`SimilarityPostprocessor` / `rerank_min_score`）与重排，并在 Prompt 中约定"无法回答时的兜底文案"，避免模型编造答案。

## 来源文档

- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)


