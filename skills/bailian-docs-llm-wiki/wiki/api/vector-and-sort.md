# vector and sort

`vector and sort` 是百炼平台提供的向量嵌入（embedding）与重排序（reranking）能力集合，用于支持语义检索、相似度计算和结果精排等典型 RAG 场景。该能力由多个专用模型组成，覆盖文本单模态、多模态输入及跨文档相关性打分等需求。所有接口均通过统一的 `/v1/embeddings` 和 `/v1/rerank` 路径调用。

## 支持的模型/功能

- **文本向量模型**：支持通用文本嵌入（如 `text-embedding-v1`），适用于长文本、短查询、关键词等多种输入格式，输出 1024 维稠密向量；详情见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。
- **多模态向量模型**：支持图像-文本联合嵌入（如 `multimodal-embedding-v1`），可对图片 URL 或 base64 编码图像生成与文本对齐的向量；该能力在 [向量与排序](../../raw/model-api-reference/vector-and-sort.md) 的子页面中有完整说明。
- **排序模型（Rerank）**：提供基于交叉编码器的重排序服务（如 `rerank-v1`），接收 query + 文档列表，返回归一化相关性分数；其设计目标与使用约束详见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型 ID，例如 `"text-embedding-v1"`、`"rerank-v1"`；必须与请求路径匹配（`/v1/embeddings` 仅接受 embedding 模型） |
| `input` | string / string[] / object[] | 是 | embedding 接口支持单字符串或字符串数组；rerank 接口要求为 `{ "query": "...", "documents": ["...", "..."] }` 对象 |
| `encoding_format` | string | 否 | 可选 `"float"`（默认）或 `"base64"`；影响向量数值的序列化方式 |

> **注意**：`text-embedding-v1` 当前最大输入长度为 8192 token，但 [向量与排序](../../raw/model-api-reference/vector-and-sort.md) 中部分旧示例仍标注为 4096，以实际 API 响应的 `max_tokens` 字段为准。

## 使用方式

1. **获取文本向量**（POST `/v1/embeddings`）：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/embeddings \
     -H "Authorization: Bearer $API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"model": "text-embedding-v1", "input": ["hello", "world"]}'
   ```

2. **执行重排序**（POST `/v1/rerank`）：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/rerank \
     -H "Authorization: Bearer $API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
           "model": "rerank-v1",
           "query": "人工智能开源框架",
           "documents": ["PyTorch 是一个深度学习框架", "Linux 是操作系统"]
         }'
   ```

## 限制和注意事项

- 单次 embedding 请求最多支持 2048 个 input 元素（字符串数组长度），超出将返回 `400 Bad Request`；
- rerank 接口单次最多处理 100 个 documents，且 total token 数（query + 所有 documents）不得超过 32768；
- 多模态向量模型暂不支持批量图像输入，每次请求仅接受单张图像（参见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)）；
- 所有向量模型输出未做 L2 归一化，如需余弦相似度，请自行归一化后再计算。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md)


