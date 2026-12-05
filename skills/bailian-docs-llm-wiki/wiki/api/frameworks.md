# frameworks

百炼平台提供与主流 AI 开发框架的集成能力，目前支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）两大框架。开发者可以通过这些框架调用百炼的大模型服务、构建云端知识库、实现 [RAG 检索增强生成](../concepts/rag-retrieval-augmented-generation.md)等能力，无需从零对接底层 API。本文汇总各框架的核心组件、关键参数和使用方式。

---

## 支持的框架与功能概览

| 框架 | 语言 | 核心能力 |
|------|------|----------|
| LlamaIndex | Python ≥3.9, ≤3.12 | 大模型调用、Embedding 向量化、文档解析、文档切分、云端知识库管理、检索与重排序 |
| Spring AI Alibaba | Java (JDK ≥17) | 百炼应用调用（智能体/工作流）、知识库检索、RAG 问答 |

详见 [框架集成](../../raw/application-api-reference/frameworks.md) 总览页。

---

## LlamaIndex 集成

### 大模型调用

百炼支持两种 LlamaIndex 调用方式，详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)：

**方式一：OpenAI-Like 兼容模式**

```bash
pip install llama-index-core llama-index-llms-openai-like
```

```python
from llama_index.llms.openai_like import OpenAILike
import os

llm = OpenAILike(
    model="qwen-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    is_chat_model=True
)
response = llm.complete("你好")
```

**方式二：DashScope 原生封装**

```bash
pip install llama-index-core llama-index-llms-dashscope
```

```python
from llama_index.llms.dashscope import DashScope

llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")
```

两种方式均支持百炼全部文本生成模型（如 `qwen-max`、`qwen-plus` 等），也支持部署后的自定义模型。可通过 `Settings.llm` 设置全局默认模型。

### Embedding 模型

通过 `DashScopeEmbedding` 在 LlamaIndex 中构建向量索引，详见 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

```bash
pip install llama-index-core llama-index-embeddings-dashscope
```

支持的模型及评估指标：

| 模型 | MTEB | CMTEB | CMTEB (Retrieval) |
|------|------|-------|--------------------|
| text-embedding-v1 | 58.30 | 59.84 | 56.59 |
| text-embedding-v2 | 60.13 | 62.17 | 62.78 |
| text-embedding-v3 | 63.39 | 68.92 | 73.23 |

输出向量维度为 **1536**。使用示例：

```python
from llama_index.embeddings.dashscope import DashScopeEmbedding

embedder = DashScopeEmbedding(model_name="text-embedding-v3")
embeddings = embedder.get_text_embedding_batch(["待向量化的文本"])
```

可结合 `VectorStoreIndex.from_documents()` 对本地文档进行切片并建立向量化索引。

### 文档解析（DashScopeParse）

基于阿里云"文档智能（Document Mind）"服务，将文件上传至云端并进行智能解析。详见 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)。

```bash
pip install llama-index-core llama-index-readers-dashscope
```

**支持的文件格式：** PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX。

> **注意**：只有 PDF、DOC、DOCX 文件会进行智能化解析，其他类型文件仅原样上传到云端，不进行解析。[DashScopeParse 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 中提到仅支持 `.doc`、`.docx`、`.pdf`，而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 中列出了更多格式（含 TXT、MD、PPT 等），以后者的完整列表为准。

**限制：** 单文档最大 100MB 或 1000 页，一次上传最多 200 个文件。

关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `check_interval` | 5 | 查询解析状态间隔（秒） |
| `max_timeout` | 3600 | 解析超时时间（秒） |
| `category_id` | `"default"` | 上传的目标类目 ID |

环境变量要求：`DASHSCOPE_API_KEY`（必须）、`DASHSCOPE_WORKSPACE_ID`（子业务空间时需要）。

### 文档切分（DashScopeJsonNodeParser）

配合 DashScopeParse 的解析结果进行智能文档切分，详见 [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md)。

```bash
pip install llama-index-core llama-index-node-parser-dashscope
```

关键参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 每个切分块的大小 |
| `overlap_size` | 100 | 连续块之间的重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n\|\\?\|\\!"` | 分割文本的分隔符 |
| `language` | `"cn"` | 词法分析语言，支持 `cn`/`en`/`any`（`any` 较慢） |
| `try_count_limit` | 10 | 最大重试次数 |

### 云端知识库（DashScopeCloudIndex / DashScopeCloudRetriever）

通过 LlamaIndex 管理百炼云端知识库并构建检索器。详见 [通过 DashScopeCloudIndex 构建云端知识库](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)。

```bash
pip install llama-index-readers-dashscope llama-index-indices-managed-dashscope
```

**典型流程：**

1. 使用 `DashScopeParse` 上传并解析本地文件
2. 调用 `DashScopeCloudIndex.from_documents()` 创建云端知识库（自动完成智能切分和索引）
3. 通过 `index.as_retriever()` 获取 `DashScopeCloudRetriever` 进行检索

也可直接引用已有知识库：`DashScopeCloudIndex("已有知识库名称")`。

**DashScopeCloudRetriever 关键参数**（详见 [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)）：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数量 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数量 |
| `enable_reranking` | True | 是否启用重排序 |
| `rerank_model_name` | `"gte-rerank-hybrid"` | 排序模型，支持 `gte-rerank-hybrid`、`gte-rerank` |
| `rerank_min_score` | 0.0 | 分数过滤阈值（仅 reranking 开启时生效） |
| `rerank_top_n` | 5 | 最终返回的节点数量 |

### 重排序（DashScopeRerank）

独立的文本重排序后处理器，可在任意检索流程中使用。详见 [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)。

```bash
pip install llama-index-core llama-index-postprocessor-dashscope-rerank
```

```python
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank

reranker = DashScopeRerank(top_n=5, model="gte-rerank")
results = reranker.postprocess_nodes(nodes, query_str="用户问题")
```

> **注意**：DashScopeRerank 文档中 `model` 参数默认值为 `gte-rerank`，且支持列表仅列出 `gte-rerank`；而 DashScopeCloudRetriever 中默认使用 `gte-rerank-hybrid` 并同时支持两个模型。在 RAG 示例代码中还出现了 `gte-rerank-v2`。建议根据实际场景选择合适的模型版本。

### 端到端 RAG 示例

[通过 LlamaIndex API 构建 RAG 应用](../../raw/application-api-reference/frameworks/llamaindex/llamaindex.md) 提供了完整的端到端示例，包含：

- 读取本地 `.txt`/`.docx`/`.pdf` 文件 → 上传构建云端知识库
- 配置检索引擎（`similarity_top_k`、`similarity_cutoff`、`DashScopeRerank`）
- 交互式问答界面

该方案将知识库部署在云端，使用默认的智能文档切分与官方向量模型，**不支持自定义文档切分方式或自定义嵌入模型**。如需本地灵活控制，应使用 `DashScopeEmbedding` + `VectorStoreIndex` 构建本地索引。

---

## Spring AI Alibaba 集成

### 环境要求

- JDK 17+
- Spring Boot 3.x GA+
- Maven 依赖：`spring-ai-alibaba-starter-dashscope`

### 调用百炼应用（智能体/工作流）

通过 `DashScopeAgent` 调用已在百炼控制台创建的应用，详见 [使用 Spring AI Alibaba 集成百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

**仅支持智能体应用（Agent 1.0）和工作流应用。**

配置示例（`application.yml`）：

```yaml
spring:
  ai:
    dashscope:
      agent:
        app-id: ${APP_ID}
      api-key: ${DASHSCOPE_API_KEY}
      # workspace-id: ${WORKSPACE_ID}  # 子业务空间时需要
```

核心调用方式：

```java
DashScopeAgent agent = new DashScopeAgent(dashscopeAgentApi);
ChatResponse response = agent.call(
    new Prompt(message, DashScopeAgentOptions.builder().withAppId(appId).build())
);
String content = response.getResult().getOutput().getText();
```

支持流式和非流式调用，响应中可获取 `docReferences`（引用文档）和 `thoughts`（推理过程）。

### 检索百炼知识库

通过 `DashScopeDocumentRetriever` 检索云端知识库并结合 `ChatClient` 生成回答，详见 [通过 Spring AI Alibaba 检索百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

**两种调用方式：**

| 方式 | 入口 | 适用场景 |
|------|------|----------|
| SAA SDK 检索器 | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 接入 Advisor 问答流程 |
| HTTP 直调 RAG API | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 自行控制请求和结果处理 |

> **注意**：不要将 RAG API 的完整 URL 配置为 `DashScopeApi` 的 `baseUrl`，SDK 会自行拼接 Pipeline 路径，两者不可互换。

SDK 方式支持 `searchFilters`，可使用 `_operator` 和嵌套 `_conditions` 实现复杂过滤条件（如 OR 组合）。默认使用 `qwen-max` 模型生成回答，可通过 `DashScopeChatOptions` 切换。

环境变量：`AI_DASHSCOPE_API_KEY`（必须）、`AI_DASHSCOPE_WORKSPACE_ID`（子业务空间时需要）。

---

## 通用前提条件

1. **开通百炼服务**并获取 API Key
2. **配置环境变量**：LlamaIndex 使用 `DASHSCOPE_API_KEY`；Spring AI Alibaba 应用调用使用 `DASHSCOPE_API_KEY`，知识库检索使用 `AI_DASHSCOPE_API_KEY`
3. 如需操作子业务空间资源，需额外配置对应的 Workspace ID 环境变量
4. LlamaIndex 组件要求 **Python 3.9–3.12**；Spring AI Alibaba 要求 **JDK 17+**

## 限制与注意事项

- **云端知识库方案**（DashScopeCloudIndex）使用平台默认的智能切分和向量模型，不支持自定义切分策略或嵌入模型。需要灵活控制时，应使用本地 `VectorStoreIndex` + `DashScopeEmbedding` 方案。
- **DashScopeParse 文件限制**：单文件 ≤100MB 且 ≤1000 页，单次上传 ≤200 个文件。仅 PDF/DOC/DOCX 进行智能解析。
- **Spring AI Alibaba 应用集成**仅支持 Agent 1.0 和工作流应用，不支持其他应用类型。
- 各 LlamaIndex 组件为独立 pip 包，按需安装，避免引入不必要的依赖。

## 来源文档

- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)



