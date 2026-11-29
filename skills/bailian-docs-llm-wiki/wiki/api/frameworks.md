# frameworks

百炼平台提供对主流 AI 开发框架的原生支持，重点覆盖 LlamaIndex 和 Spring AI Alibaba 两大生态，帮助开发者快速集成大模型能力、构建 RAG 应用与智能体工作流。所有集成均通过标准化 SDK 封装，统一使用 DashScope API Key 进行鉴权，并深度适配百炼云端知识库、嵌入模型、重排模型及文档解析服务。

## 支持的模型/功能

- **大模型（LLM）**：支持 `qwen-max`、`qwen-plus`、`qwen-turbo` 等全部百炼文本生成模型，可通过 `DashScope` 或 `OpenAILike` 两种方式接入 LlamaIndex；Spring AI Alibaba 使用 `DashScopeAgent` 调用智能体/工作流应用 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)。
- **Embedding 模型**：支持 `text-embedding-v1`、`v2`、`v3`，其中 `v3` 在 MTEB（Retrieval task）和 CMTEB（Retrieval task）指标上分别达 55.41 和 73.23，为当前最优 [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)。
- **重排（Rerank）模型**：支持 `gte-rerank` 和 `gte-rerank-hybrid`，后者为默认启用的混合重排模型，显著提升检索相关性 [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)。
- **文档解析与切分**：`DashScopeParse` 提供 PDF/DOCX/TXT 的智能解析（基于 Document Mind），`DashScopeJsonNodeParser` 基于通义文本切分模型进行语义分块，二者需配合使用 [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)。
- **云端知识库服务**：`DashScopeCloudIndex` 封装百炼云端索引全生命周期管理（上传、解析、切分、建索引、检索），`DashScopeCloudRetriever` 提供向量+稀疏+重排三阶段检索能力 [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)。

> **注意**：文档 1 明确指出“本方案……不支持自定义文档切分方式或自定义嵌入模型”，而文档 3 和文档 6 分别提供了 `DashScopeEmbedding` 和 `DashScopeJsonNodeParser` 的本地化配置能力。这意味着：**云端知识库（DashScopeCloudIndex）强制使用百炼默认切分与嵌入，而本地索引（VectorStoreIndex）可自由组合 DashScopeEmbedding + DashScopeJsonNodeParser 实现完全自定义**。

## 关键参数

| 组件 | 参数名 | 类型 | 默认值 | 说明 |
|--------|---------|------|---------|------|
| `DashScopeLLM` | `model_name` | str | — | 必填，如 `"qwen-plus"`；完整列表见 [选择模型](../../model-user-guide/get-started-with-models/models.md) |
| `DashScopeEmbedding` | `model_name` | str | `"text-embedding-v2"` | 推荐显式指定，`v3` 效果更优 |
| `DashScopeRerank` | `model`, `top_n` | str, int | `"gte-rerank"`, `3` | `top_n` 控制返回结果数；`model` 可选 `gte-rerank-hybrid`（推荐） |
| `DashScopeCloudRetriever` | `dense_similarity_top_k`, `sparse_similarity_top_k`, `enable_reranking`, `rerank_model_name` | int, int, bool, str | `100`, `100`, `True`, `"gte-rerank-hybrid"` | 启用重排后，`rerank_min_score`（float，默认 `0.0`）和 `rerank_top_n`（int，默认 `5`）生效 |
| `DashScopeParse` | `result_type`, `workspace`, `category_id` | enum, str, str | `DASHSCOPE_DOCMIND`, `None`, `"default"` | `category_id` 需在控制台获取，未设置则使用默认类目 |

## 使用方式

1. **安装依赖**（按需组合）：
   ```bash
   # 基础
   pip install llama-index-core
   # LLM：二选一
   pip install llama-index-llms-dashscope          # DashScope 方式（推荐）
   pip install llama-index-llms-openai-like       # OpenAI 兼容方式
   # Embedding
   pip install llama-index-embeddings-dashscope
   # 文档解析与切分
   pip install llama-index-readers-dashscope
   pip install llama-index-node-parser-dashscope
   # 云端知识库
   pip install llama-index-indices-managed-dashscope
   # 重排
   pip install llama-index-postprocessor-dashscope-rerank
   ```

2. **环境准备**：
   - 设置 `DASHSCOPE_API_KEY`（必需）
   - 若使用子业务空间，必须设置 `DASHSCOPE_WORKSPACE_ID`（文档 7、8、10 均强调此为硬性要求）

3. **典型调用链**（LlamaIndex）：
   ```python
   from llama_index.core import Settings
   from llama_index.llms.dashscope import DashScope
   from llama_index.embeddings.dashscope import DashScopeEmbedding
   from llama_index.postprocessor.dashscope_rerank import DashScopeRerank
   from llama_index.indices.managed.dashscope import DashScopeCloudIndex

   # 全局配置（可选）
   Settings.llm = DashScope(model_name="qwen-plus")
   Settings.embed_model = DashScopeEmbedding(model_name="text-embedding-v3")

   # 构建云端知识库（自动解析+切分+索引）
   index = DashScopeCloudIndex.from_documents(documents, name="my_kb")

   # 构建带重排的检索引擎
   query_engine = index.as_query_engine(
       node_postprocessors=[DashScopeRerank(top_n=3, model="gte-rerank-hybrid")]
   )
   ```

4. **Spring AI Alibaba**：
   - 使用 `DashScopeAgent` 调用已部署的智能体/工作流应用 [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)；
   - 使用 `DashScopeDocumentRetriever` 检索云端知识库，支持 `searchFilters` 字段级条件过滤 [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)。

## 限制和注意事项

- **文件限制**：`DashScopeParse` 仅支持 `.pdf`、`.docx`、`.doc`、`.txt`、`.md`、`.pptx`、`.xls` 等格式，单文件 ≤100MB 或 ≤1000页；**仅 PDF/DOCX/DOC 支持智能解析，其余格式仅原样上传**（文档 7 明确说明）。
- **云端知识库约束**：`DashScopeCloudIndex` 强制使用百炼默认的智能文档切分与官方向量模型，**不支持自定义切分逻辑或替换嵌入模型**（文档 1 直接声明）。
- **业务空间强依赖**：所有云端组件（`DashScopeCloudIndex`、`DashScopeCloudRetriever`、`DashScopeParse`）均要求 `DASHSCOPE_WORKSPACE_ID` 环境变量，且该 ID 必须与知识库/类目所属空间一致；Spring AI Alibaba 对应环境变量为 `AI_DASHSCOPE_WORKSPACE_ID`（文档 7、10）。
- **版本兼容性**：Spring AI Alibaba 要求 JDK 17+、Spring Boot 3.x；LlamaIndex 各组件要求 Python 3.9–3.12（文档 4、5、6、7、8 均标注）。
- **API Key 配置**：务必通过环境变量（如 `DASHSCOPE_API_KEY`）而非代码硬编码配置密钥，避免安全风险（文档 2、11 强调）。

## 来源文档

- [通过LlamaIndex API构建RAG应用](../../raw/application-api-reference/frameworks/llamaindex.md)
- [使用百炼大模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopellm-in-llamaindex.md)
- [使用 Embedding 模型](../../raw/application-api-reference/frameworks/llamaindex/dashscopeembedding-in-llamaindex.md)
- [DashScopeRerank](../../raw/application-api-reference/frameworks/llamaindex/dashscopererank.md)
- [DashScopeParse](../../raw/application-api-reference/frameworks/llamaindex/dashscopeparse.md)
- [DashScopeJsonNodeParser](../../raw/application-api-reference/frameworks/llamaindex/dashscopejsonnodeparser.md)
- [通过 DashScopeCloudIndex（DashScopeCloudRetriever）构建阿里云百炼云端知识库并使用云端知识索引服务](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudindex-and-dashscopecloudretriever.md)
- [DashScopeCloudRetriever](../../raw/application-api-reference/frameworks/llamaindex/dashscopecloudretriever.md)
- [Spring AI Alibaba](../../raw/application-api-reference/frameworks/spring-ai-alibaba.md)
- [通过Spring AI Alibaba检索阿里云百炼知识库](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md)
- [使用Spring AI Alibaba集成阿里云百炼大模型应用](../../raw/application-api-reference/frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-llm-application.md)


