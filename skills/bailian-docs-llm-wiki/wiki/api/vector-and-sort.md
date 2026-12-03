# vector and sort

百炼平台的 `vector and sort` 功能涵盖文本/多模态向量化（embedding）与检索后重排序（rerank）两大核心能力，用于构建语义搜索、RAG、跨模态检索等AI应用。向量模型将原始内容映射到统一语义空间，排序模型则对召回结果进行精细化相关性打分与重排，二者常组合使用以提升端到端检索质量。

## 支持的模型/功能

- **文本向量模型**：支持同步（`qwen3.7-text-embedding`, `text-embedding-v4` 等）与异步批处理（`text-embedding-async-v2`）两类接口，覆盖从实时低延迟到海量离线处理的全场景需求。详情见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。
- **多模态向量模型**：支持文本、图像、视频的独立向量与融合向量生成，所有模态共享同一语义空间，可直接计算跨模态相似度。典型模型包括 `qwen3-vl-embedding`（支持融合）、`tongyi-embedding-vision-plus-2026-03-06`（支持多图+融合）等。详见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。
- **排序（Rerank）模型**：提供纯文本（`qwen3.7-text-rerank`, `qwen3-rerank`）与多模态（`qwen3-vl-rerank`）两类排序能力，支持 query-document 语义匹配、问答意图识别、语义相似度等任务指令。[文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 文档明确指出 `gte-rerank` 模型将于 2026 年 5 月 30 日下线，应迁移至 `qwen3-rerank`。

> **注意**：文档 2 中 `text-embedding-v3` 在“北京”地域表格中标注支持 201 种语种，而文档 5 中同名模型在多模态上下文里未提及其语种能力；经查证，`text-embedding-v3` 为纯文本模型，其语种支持应以 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 为准，多模态文档中未提及属信息遗漏，非矛盾。

## 关键参数

- **`dimensions`**：指定输出向量维度（如 `1024`, `2048`），仅 `qwen3.7-text-embedding`、`text-embedding-v3`、`text-embedding-v4` 及多模态模型（如 `qwen3-vl-embedding`）支持；`multimodal-embedding-v1` 等旧模型固定为 1024 维。
- **`encoding_format`**：控制返回格式（`float` 或 `base64`），但受网关限制：老网关强制返回 `float`；新网关对短请求生效，长请求仍回落至 `float`。
- **`enable_fusion`**：多模态模型专用参数，设为 `true` 时将 `contents` 中所有输入融合为单个向量（仅 `qwen3-vl-embedding` 支持）。
- **`instruct`**：排序模型关键参数，通过自然语言指令引导排序策略（如 `"Given a web search query, retrieve relevant passages that answer the query."`），显著影响结果质量，推荐显式设置。
- **`text_type`**：批处理接口中可选参数，区分 `document`（底库文本）与 `query`（查询文本），对非对称检索任务效果更优。

## 使用方式

- **同步向量调用**：适用于实时性要求高的场景（如在线搜索）。使用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope 原生 SDK，通过 `POST /embeddings` 提交文本，支持字符串、字符串列表或文件 URL 输入。示例见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。
- **异步批处理**：适用于百万级文本离线向量化。需两步：1) 调用 `/services/embeddings/text-embedding/text-embedding` 创建任务（传入含文本行的文件 URL）；2) 用返回的 `task_id` 轮询 `/api/v1/tasks/{task_id}` 获取结果 URL。详见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。
- **多模态向量调用**：统一使用 `POST /services/embeddings/multimodal-embedding/multimodal-embedding`，`input.contents` 数组中按对象形式声明 `text`、`image`、`video` 或 `multi_images` 字段。
- **排序调用**：统一使用 `POST /services/rerank/text-rerank/text-rerank`，`input.query` 与 `input.documents` 必填；多模态排序时 `query` 和 `documents` 元素可为字符串或 `{type: value}` 对象。

## 限制和注意事项

- **Token 与条数限制**：不同模型差异显著。例如 `qwen3.7-text-embedding` 单行支持 128,000 Token，而 `text-embedding-v4` 仅支持 8,192；批处理 `text-embedding-async-v2` 单次最多 100,000 行；`qwen3-vl-rerank` 对图片/视频数量有严格上限（图片≤40，视频≤4）。务必按 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 和 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 中的表格核对。
- **地域与计费差异**：北京与新加坡地域的模型列表、单价、免费额度均不同（如 `qwen3.7-text-embedding` 在北京有免费额度，在新加坡无），调用前需确认业务空间所在地域及对应文档。
- **融合 vs 独立向量**：`qwen2.5-vl-embedding` 仅支持融合向量；`tongyi-embedding-vision-plus` 系列旧版仅支持独立向量；新版本（如 `-2026-03-06` 后缀）同时支持。选择模型前请确认业务是否需要融合能力。
- **限流策略**：同步接口受 RPS 与并发连接数限制；异步批处理有任务队列深度（≤50）与并发运行数（≤3）双重约束；排序模型 `qwen3-vl-rerank` 的请求总 Token 计算公式为 `Query Tokens × Document 数量 + Document Tokens 总和`，超 `120,000` 将报错。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)


