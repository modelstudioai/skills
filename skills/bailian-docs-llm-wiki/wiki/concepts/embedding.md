# 向量化（Embedding）

向量化（Embedding）是将原始非结构化数据（如文本、图像、视频等）映射到低维稠密实数向量空间的过程，使语义相近的内容在向量空间中距离更近。该向量表示捕获了数据的深层语义特征，是构建语义搜索、RAG、跨模态检索等AI应用的核心基础能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **语义搜索与RAG**：在RAG应用中，知识库文档和用户查询均通过向量化模型转为向量，再通过向量相似度（如余弦相似度）进行高效召回；百炼托管知识库默认调用 `text-embedding-v3` 或 `qwen3.7-text-embedding` 完成自动切片与向量化。
- **多模态联合检索**：使用 `qwen3-vl-embedding` 等多模态向量模型，可对图文混合输入（如“一张穿红裙的女性在咖啡馆”的图片+文字描述）生成统一融合向量，或分别生成独立文本/图像向量，支持跨模态语义对齐与检索。
- **批量预处理**：对海量历史文档（如10万条FAQ、百万级产品说明书），使用异步向量化模型（如 `text-embedding-async-v2`）进行离线批处理，显著降低在线服务延迟与资源开销。
- **端到端检索增强流水线**：常与排序（Rerank）模型协同使用——先用向量化模型快速召回Top-K候选，再用 `qwen3.7-text-rerank` 等模型进行精细化相关性重排，提升最终结果准确率。

## 关键参数和配置

| 参数 | 适用模型 | 说明 | 推荐实践 |
|------|----------|------|-----------|
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v3/v4`, `qwen3-vl-embedding` | 指定向量维度（如 `1024`, `2048`）。维度越高表征能力越强，但存储与计算开销增大。 | 默认使用模型推荐维度（如 `text-embedding-v3` 默认2048）；仅当需与现有向量库兼容时显式指定。 |
| `enable_fusion` | `qwen3-vl-embedding` | 设为 `true` 时输出单个融合向量（文本+图像联合表征）；设为 `false` 时分别输出文本向量和图像向量。 | 多模态检索首选 `true`；需分别分析文本/图像特征时设为 `false`。 |
| `text_type` | 异步模型（`text-embedding-async-v2`） | 可选 `document`（默认，优化长文本表征）或 `query`（优化短查询语义），影响向量分布对齐效果。 | 知识库文档向量化用 `document`；用户实时查询向量化用 `query`（需单独调用同步接口）。 |
| `input` | 所有向量化模型 | 接收字符串数组（文本）或对象数组（多模态），支持单次最多 2048 个 token 的文本，或单张 ≤1568×1568 像素图像。 | 避免超长文本截断——预处理时按段落切分（如512 token/段），再批量向量化。 |

> ⚠️ 注意事项：
> - `encoding_format`（`base64`/`float`）在同步接口中**实际不可用**，所有响应均为 `float` 格式，无需设置；
> - `max_tokens` 对向量化模型**无意义且被忽略**，向量长度由模型固定，输入长度仅影响计算耗时；
> - 向量化请求统一使用 `/v1/embeddings` 端点（非 `/v1/chat/completions`），否则返回 `ModelNotSupported` 错误；
> - 地域限制严格：模型部署在哪个地域（如 `cn-beijing`），就必须使用对应地域的 endpoint，跨地域调用失败。

## 面向开发者：快速上手示例

```python
# 同步调用（推荐用于在线查询）
from openai import OpenAI
client = OpenAI(
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY")
)

# 文本向量化（单次最多2048 token）
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input=["什么是量子计算？", "Explain quantum computing in simple terms"],
    dimensions=2048  # 可选，不填则用模型默认维度
)
vectors = [item.embedding for item in resp.data]  # list of length-2048 lists

# 多模态向量化（图文混合）
resp = client.embeddings.create(
    model="qwen3-vl-embedding",
    input=[
        {"type": "text", "text": "一只橘猫坐在窗台上"},
        {"type": "image_url", "image_url": {"url": "https://example.com/cat.jpg"}}
    ],
    enable_fusion=True
)
fusion_vector = resp.data[0].embedding  # 单个融合向量
```

```bash
# 异步调用（适用于批量文档）
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'X-DashScope-Async: enable' \
  -d '{
        "model": "text-embedding-async-v2",
        "input": {
          "file_url": "https://your-bucket.oss-cn-beijing.aliyuncs.com/docs.csv",
          "text_type": "document"
        }
      }'
# 返回 task_id，后续轮询 GET /api/v1/tasks/{task_id} 获取结果
```

## 关联主题页

- [vector and sort](../api/vector-and-sort.md)
- [model experience](../guides/model-experience.md)
- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)


