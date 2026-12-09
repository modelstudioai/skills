# frameworks

百炼平台提供与主流 AI 开发框架的集成能力，目前支持 **LlamaIndex**（Python）和 **Spring AI Alibaba**（Java）两大框架。开发者可以通过这些框架调用百炼的大模型服务、Embedding 模型、文档解析、文本重排序以及云端知识库检索等功能，快速构建 RAG 应用和智能体应用。本文汇总各框架的核心组件、关键参数和使用方式。

---

## 支持的框架与功能概览

| 框架 | 语言 | 核心能力 |
|------|------|----------|
| LlamaIndex | Python ≥3.9, ≤3.12 | LLM 调用、Embedding、文档解析、文本切分、重排序、云端知识库管理与检索 |
| Spring AI Alibaba | Java (JDK ≥17, Spring Boot 3.x) | 大模型应用调用（智能体/工作流）、知识库检索与 RAG 问答 |

完整的框架集成入口参见 [框架集成](../../raw/application-api-reference/frameworks.md)。

---

## LlamaIndex 集成

### LLM 调用

LlamaIndex 提供两种方式调用百炼大模型，详见 [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)：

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

适用于百炼 OpenAI 兼容模式支持的文本生成模型。

**方式二：DashScope 原生封装**

```bash
pip install llama-index-core llama-index-llms-dashscope
```

```python
from llama_index.llms.dashscope import DashScope
import os

llm = DashScope(model_name="qwen-plus", api_key=os.getenv("DASHSCOPE_API_KEY"))
response = llm.complete("你好")
```

支持百炼所有文本生成模型，包括用户自行部署的模型。

> **注意**：OpenAI-Like 方式仅支持兼容模式覆盖的模型列表；DashScope 方式支持全部文本生成模型及部署后的模型。选择时需确认目标模型是否在对应列表中。

### Embedding 模型

通过 `DashScopeEmbedding` 在 LlamaIndex 中构建向量索引，详见 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。

```bash
pip install llama-index-core llama-index-embeddings-dashscope
```

支持的模型及评测指标：

| 模型 | MTEB | CMTEB | CMTEB (Retrieval) |
|------|------|-------|--------------------|
| text-embedding-v1 | 58.30 | 59.84 | 56.59 |
| text-embedding-v2 | 60.13 | 62.17 | 62.78 |
| text-embedding-v3 | 63.39 | 68.92 | 73.23 |

输出向量维度为 **1536**。可通过 `Settings.embed_model` 全局设置或在 `VectorStoreIndex.from_documents()` 中指定。

### 文档解析（DashScopeParse）

基于阿里云"文档智能（Document Mind）"服务，将本地文件上传并解析为结构化 Document 对象。详见 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)。

```bash
pip install llama-index-core llama-index-readers-dashscope
```

**关键参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `result_type` | `ResultType.DASHSCOPE_DOCMIND` | 解析结果类型 |
| `num_workers` | 4 | 并发请求数 |
| `check_interval` | 5 | 轮询解析状态间隔（秒） |
| `max_timeout` | 3600 | 解析超时时间（秒） |
| `category_id` | `"default"` | 上传的目标类目 ID |

**文件格式与限制：**

> **注意**：[DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) 文档声明仅支持 `.doc`、`.docx`、`.pdf`；而 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) 声明支持 PDF、DOC、DOCX、TXT、MD、PPT、PPTX、XLS、XLSX，但**只有 PDF、DOC、DOCX 会进行智能化解析**，其他格式原样上传不解析。以实际 API 行为为准。单文档最大 100MB 或 1000 页，单次上传最多 200 个文件。

### 文本切分（DashScopeJsonNodeParser）

配合 DashScopeParse 的解析结果进行智能文档切分。

```bash
pip install llama-index-core llama-index-node-parser-dashscope
```

**关键参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `chunk_size` | 500 | 每个文本块大小 |
| `overlap_size` | 100 | 相邻块重叠大小 |
| `separator` | `" \|,\|，\|。\|？\|！\|\n..."` | 分割符正则 |
| `language` | `"cn"` | 词法分析语言：`cn`/`en`/`any` |
| `try_count_limit` | 10 | 最大重试次数 |

### 文本重排序（DashScopeRerank）

使用通义实验室 GTE-Rerank 系列模型对检索结果进行语义重排序。

```bash
pip install llama-index-core llama-index-postprocessor-dashscope-rerank
```

**关键参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `model` | `"gte-rerank"` | 重排序模型名称 |
| `top_n` | 3 | 返回的最相关文档数量 |
| `return_documents` | False | 是否返回文档原文 |

> **注意**：[DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) 文档中 `model` 参数仅列出 `gte-rerank`，但 [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 示例代码使用了 `gte-rerank-v2`，[DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) 还支持 `gte-rerank-hybrid`。建议以最新模型列表为准。

### 云端知识库（DashScopeCloudIndex / DashScopeCloudRetriever）

通过 LlamaIndex 管理百炼云端知识库的创建、文档增删和检索，详见 [DashScopeCloudIndex 文档](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)。

```bash
pip install llama-index-readers-dashscope llama-index-indices-managed-dashscope
```

**环境变量要求：** 必须同时配置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

**两种使用模式：**

1. **从本地文件构建云端知识库**：`DashScopeParse` 上传解析 → `DashScopeCloudIndex.from_documents()` 创建索引
2. **直接使用已有云端知识库**：`DashScopeCloudIndex("index_name")` 加载已有索引

**DashScopeCloudRetriever 关键参数：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dense_similarity_top_k` | 100 | 向量检索召回数量 |
| `sparse_similarity_top_k` | 100 | 文本检索召回数量 |
| `enable_reranking` | True | 是否启用重排序 |
| `rerank_model_name` | `"gte-rerank-hybrid"` | 重排序模型 |
| `rerank_min_score` | 0.0 | 分数过滤阈值（需启用 reranking） |
| `rerank_top_n` | 5 | 最终返回节点数 |

### 端到端 RAG 示例

[通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) 提供了完整的云端 RAG 方案，流程为：

1. 读取本地文件 → DashScopeParse 解析上传 → DashScopeCloudIndex 构建云端知识库
2. 构建 QueryEngine，配置 `similarity_top_k`、`SimilarityPostprocessor`（相似度阈值过滤）、`DashScopeRerank`（重排序）
3. 用户提问 → 检索 → 合并上下文 → LLM 生成回答

该方案使用云端默认的智能文档切分与官方向量模型，**不支持自定义切分方式或嵌入模型**。如需灵活控制，应使用本地知识库方案。

---

## Spring AI Alibaba 集成

### 调用百炼大模型应用

通过 `DashScopeAgent` 调用百炼平台上已创建的智能体应用（Agent 1.0）或工作流应用，详见 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。

**环境要求：** JDK ≥17，Spring Boot 3.x

**Maven 依赖：**

```xml
<dependency>
    <groupId>com.alibaba.cloud.ai</groupId>
    <artifactId>spring-ai-alibaba-starter-dashscope</artifactId>
    <version>1.0.0.2</version>
</dependency>
```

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

**调用方式：** 支持非流式和流式调用，通过 `DashScopeAgent.call(new Prompt(...))` 发起请求，响应中包含文本回答、文档引用（`docReferences`）和推理过程（`thoughts`）。

### 检索百炼知识库

通过 `DashScopeDocumentRetriever` 检索云端知识库并结合 `ChatClient` 生成回答，详见 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

**两种调用方式：**

| 方式 | 检索入口 | 适用场景 |
|------|----------|----------|
| SAA SDK 检索器 | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 接入 Advisor 问答流程 |
| RAG API HTTP 直调 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 自行控制请求和结果处理 |

> **注意**：不要将 RAG API 的完整 URL 配置为 `DashScopeApi` 的 `baseUrl`，SDK 会自行拼接 Pipeline 路径，两者不可互换。

**SearchFilters 支持：** 两种方式均支持 `_operator` 与嵌套 `_conditions` 进行条件过滤（如 OR 组合多字段匹配），嵌套 SearchFilters 示例已在 Spring AI Alibaba **1.1.2.3** 版本验证。

**环境变量：** 使用 `AI_DASHSCOPE_API_KEY`（注意与应用调用文档中的 `DASHSCOPE_API_KEY` 命名不同），子业务空间需配置 `AI_DASHSCOPE_WORKSPACE_ID`。

> **注意**：应用调用文档推荐环境变量名为 `DASHSCOPE_API_KEY`，知识库检索文档使用 `AI_DASHSCOPE_API_KEY`，请根据实际使用的 starter 版本确认正确的变量名。

---

## 通用前提条件

1. 开通阿里云百炼服务并获取 API Key
2. 将 API Key 配置到环境变量（避免硬编码）
3. 涉及云端知识库操作时，需额外配置 `DASHSCOPE_WORKSPACE_ID`（业务空间 ID）
4. LlamaIndex 组件要求 Python ≥3.9 且 ≤3.12；Spring AI Alibaba 要求 JDK ≥17 + Spring Boot 3.x

## 来源文档

- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/llamaindex)
- [框架集成](../../raw/application-api-reference/frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/frameworks)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopellm-in-llamaindex)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeembedding-in-llamaindex)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopeparse)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopererank)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopejsonnodeparser)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudindex-and-dashscopecloudretriever)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscopecloudretriever)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-llm-application)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/spring-ai-alibaba-integrate-knowledge-base)


