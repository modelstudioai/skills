# 向量嵌入

向量嵌入（Vector Embedding）是将原始非结构化数据（如文本、图像、音频等）映射到高维连续语义空间中的稠密数值向量的过程。该向量保留了原始内容的语义特征，使得语义相似的内容在向量空间中距离更近，从而支撑检索、聚类、去重、RAG 等下游 AI 应用。

## 在百炼平台的不同场景中，这个概念如何使用

- **RAG 与知识库构建**：知识库导入时，系统自动调用指定的嵌入模型（如 `qwen3.7-text-embedding` 或 `text-embedding-v4`）对文档切片进行向量化，并构建向量索引；检索时通过计算查询向量与切片向量的余弦相似度完成语义召回。
- **多模态检索**：使用 `qwen3-vl-embedding` 等多模态嵌入模型，可对文本+图像/视频混合输入生成统一语义向量（启用 `enable_fusion=true`），支持跨模态语义对齐与联合检索。
- **框架集成开发**：在 LlamaIndex 或 Spring AI Alibaba 中，通过 `DashScopeEmbedding` 组件直接调用百炼嵌入服务，无缝接入本地 RAG 流程，无需自行管理模型部署与向量存储。
- **批量预处理任务**：对海量历史文档（如 10 万条日志、产品手册全文）使用异步批处理接口（`text-embedding-async-v2`）离线生成向量，提升知识库初始化效率。
- **自定义语义搜索应用**：开发者可独立调用 `/embeddings` 接口，为自有业务数据（如商品标题、用户评论、客服对话）生成向量，再结合 FAISS/Chroma 等本地向量库构建轻量级语义搜索服务。

## 关键参数和配置

| 参数 | 适用模型 | 说明 | 推荐值 |
|------|----------|------|--------|
| `model` | 全部 | 必填，指定嵌入模型名称，如 `"qwen3.7-text-embedding"`、`"text-embedding-v4"`、`"qwen3-vl-embedding"` | 生产环境优先选 `qwen3.7-text-embedding`（128K 上下文）或 `text-embedding-v4`（平衡精度与延迟） |
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v3/v4` | 指定向量维度（256–2560），影响存储开销与检索精度；低维适合边缘部署，高维适合高精度语义匹配 | 默认值即可；如需压缩，可设 `1024`（兼容性好）或 `768`（节省 40% 存储） |
| `encoding_format` | 同步文本嵌入模型 | 返回格式：`"float"`（默认，易调试）、`"base64"`（节省带宽，适合大 batch）；注意老网关强制返回 `float`，长请求可能降级 | 开发阶段用 `float`；生产高吞吐场景可尝试 `base64`（需客户端解码） |
| `text_type` | 异步文本嵌入（`text-embedding-async-v2`） | 区分 `"document"`（默认，用于知识库切片）或 `"query"`（用于优化查询向量，提升检索 Recall） | 检索任务中，建议对 query 单独标注 `text_type="query"` |
| `enable_fusion` | `qwen3-vl-embedding` | 是否将多模态输入（文本+图像）融合为单个向量；关闭则返回多个独立向量 | 多模态联合检索必开；仅需单模态向量时可关（但多数场景推荐开启） |

> ⚠️ 注意：  
> - `multimodal-embedding-v1` 等旧模型固定 1024 维，不支持 `dimensions`；  
> - `qwen2.5-vl-embedding` 仅支持融合模式，`enable_fusion` 不可配置；  
> - 所有嵌入接口均要求 `Authorization: Bearer <API-Key>`，且必须指定 `workspace_id` 构造 Endpoint。

## 面向开发者，简洁实用

- ✅ **快速上手**：用 OpenAI SDK 调用兼容接口，3 行代码完成嵌入：
  ```python
  from openai import OpenAI
  client = OpenAI(base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1", api_key="sk-xxx")
  resp = client.embeddings.create(model="qwen3.7-text-embedding", input=["用户投诉响应慢", "客服处理超时"])
  vectors = [item.embedding for item in resp.data]  # list of lists (n x dim)
  ```

- ✅ **生产就绪**：  
  - 单次同步请求最多支持 2048 token 输入（`qwen3.7-text-embedding` 支持 128K，但单条输入仍受此限）；  
  - 批量任务用异步接口，单文件 ≤200MB、≤100,000 行，支持公开 URL 直接拉取；  
  - 多模态输入需按 API 文档组织 JSON 结构（如 `{"text": "...", "image_url": "https://..."}`）。

- ✅ **避坑提示**：  
  - 不同模型的向量不可混用：`text-embedding-v2` 与 `v4` 的向量空间不兼容，重建索引前务必确认模型版本一致；  
  - 向量维度变更需全量重跑嵌入——知识库创建后无法修改嵌入模型或 `dimensions`；  
  - 控制台 Playground 中测试嵌入效果时，注意选择“向量检索”而非“关键词检索”，才能验证语义能力。

## 关联主题页

- [vector and sort](../api/vector-and-sort.md)
- [rag api](../api/rag-api.md)
- [knowledge base](../guides/knowledge-base.md)
- [frameworks](../api/frameworks.md)
- [use cases](../guides/use-cases.md)


