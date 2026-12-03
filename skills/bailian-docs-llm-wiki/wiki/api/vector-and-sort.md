# vector and sort

百炼平台提供文本向量（Embedding）、多模态向量（Multimodal Embedding）和文本排序（Rerank）三大核心能力，覆盖语义检索、RAG、跨模态搜索等典型AI应用链路。所有能力均支持同步/异步调用、OpenAI兼容接口及SDK集成，适用于从单次小批量处理到千万级文档批量向量化的全场景需求。

## 支持的模型与功能

- **文本向量**：支持通用文本嵌入，包括 `qwen3.7-text-embedding`（高精度长上下文）、`text-embedding-v4`（Qwen3-Embedding系列，支持64–2048维灵活配置）及轻量版 `qwen3.7-text-embedding-flash`；还提供专用于批处理的异步模型 `text-embedding-async-v1/v2`，单次支持最多100,000行文本。详情见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。
- **多模态向量**：支持文本、图像、视频统一语义空间表征，模型包括 `qwen3-vl-embedding`（支持独立/融合向量）、`tongyi-embedding-vision-plus-2026-03-06`（30+语言、多图融合）等。`qwen2.5-vl-embedding` 仅支持融合向量，而 `tongyi-embedding-vision-plus` 系列旧版仅支持独立向量——该差异在 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) 中有明确说明。
- **文本排序（Rerank）**：提供多层级排序能力：`qwen3.7-text-rerank`（纯文本，最高支持500文档）、`qwen3-rerank`（平衡精度与速度）、`qwen3-vl-rerank`（支持文本/图片/视频混合排序），以及即将下线的 `gte-rerank-v2`（2026年05月30日停服）。> **注意**：文档7中明确提示 `gte-rerank` 模型已进入下线倒计时，新项目应优先选用 `qwen3-rerank` 或 `qwen3.7-text-rerank`，避免技术债务。

## 关键参数

| 参数 | 适用场景 | 说明 |
|------|----------|------|
| `dimensions` | 文本向量同步接口（`qwen3.7-text-embedding`、`text-embedding-v3/v4`） | 指定向量维度（如 `1024`, `2048`, `64`），默认 `1024`；`text-embedding-v1/v2` 和异步模型不支持此参数。 |
| `encoding_format` | 文本向量同步接口 | 可选 `float`（默认）或 `base64`；但[同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)指出：老网关强制返回 `float`，长请求亦会降级至老网关，实际 `base64` 支持受限。 |
| `enable_fusion` | 多模态向量（`qwen3-vl-embedding`） | 设为 `true` 启用融合向量模式，将 contents 中所有模态输入压缩为单个向量；未设置则返回独立向量。 |
| `instruct` | Rerank 模型（`qwen3.7-text-rerank`/`qwen3-rerank`/`qwen3-vl-rerank`） | 控制排序任务类型（如 `"Given a web search query..."` 或 `"Retrieve semantically similar text."`），显著影响相关性判断逻辑。 |
| `top_n` | 所有 Rerank 模型 | 返回排序后前 N 个结果；若大于文档总数，则返回全部。 |

## 使用方式

- **同步向量化（文本）**：使用 `/compatible-mode/v1/embeddings`（OpenAI兼容）或 `/api/v1/services/embeddings/text-embedding/text-embedding`（DashScope原生）端点。支持字符串、字符串数组或文件URL输入；`qwen3.7-text-embedding` 单行最长支持 128,000 Token，而 `text-embedding-v4` 限 8,192 Token。
- **异步批量向量化（文本）**：调用 `/api/v1/services/embeddings/text-embedding/text-embedding`（需带 `X-DashScope-Async: enable` 头），上传含文本的公开URL文件，最大 100,000 行、200 MB；结果通过 `GET /api/v1/tasks/{task_id}` 查询。
- **多模态向量化**：统一使用 `/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding` 端点，`contents` 字段支持混合 `text`/`image`/`video`/`multi_images` 对象；`qwen3-vl-embedding` 通过 `enable_fusion=true` 实现融合。
- **排序（Rerank）**：调用 `/api/v1/services/rerank/text-rerank/text-rerank`，`input.query` 和 `input.documents` 支持纯文本或模态对象（如 `{ "image": "url" }`）；`qwen3-vl-rerank` 还支持 `fps` 参数控制视频抽帧密度。

## 限制和注意事项

- **地域与限流**：北京/新加坡等不同地域的模型单价、免费额度、Token上限存在差异（如 `qwen3.7-text-embedding` 在北京有100万Token免费额度，在新加坡则无），具体以各模型概览表格为准；所有模型均受全局[限流](../../../model-user-guide/get-started-with-models/rate-limit.md#953ddcd76495l)约束。
- **输入长度硬限制**：`text-embedding-v1/v2` 单行仅支持 2,048 Token，超长将直接报错（HTTP 400），**不会截断**；同理，`qwen3-rerank` 单条文档上限为 4,000 Token，`qwen3-vl-rerank` 视频单次最多处理 4 个。
- **融合向量兼容性**：`qwen2.5-vl-embedding` 强制融合且不支持 `dimensions` 参数；`multimodal-embedding-v1` 固定 1024 维；而 `tongyi-embedding-vision-plus` 系列旧版（非 `-2026-03-06` 后缀）**不支持融合向量**——该关键区别已在 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) 的“模型能力对照”表中结构化列出。
- **异步任务生命周期**：批处理任务 ID 有效期仅 24 小时，结果 URL 也仅保留 24 小时，务必及时下载；并发运行中任务数上限为 3 个，排队中任务总数不超过 50 个。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)


