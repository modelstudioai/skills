# get started with models model list embedding reranking

百炼平台提供文本向量（Embedding）、多模态向量和重排序（Rerank）三类模型，覆盖语义检索、RAG、跨模态搜索等场景。本页汇总各模型的上下文限制、价格、限流及关键差异，帮助开发者快速选型和接入。

## 模型总览

根据 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) 目录，当前可用模型分为以下几类：

### 文本 Embedding 模型

| 模型 | 底座 | 最大输入长度 | 自定义维度 | 文本价格（元/百万tokens） | Batch File 价格 |
|------|------|-------------|-----------|--------------------------|----------------|
| qwen3.7-text-embedding | Qwen3.7 | 131,072 | 256~2560 | 0.5 | 0.25 |
| qwen3.7-text-embedding-flash | Qwen3.7 | 131,072 | 256/512/768/1024（默认1024） | 0.125 | — |
| text-embedding-v4 | Qwen3 | 未公开 | 64~2048 | 0.5 | 0.25 |
| text-embedding-v3 | LLM | 未公开 | — | 0.5 | 0.25 |
| text-embedding-v2 | LLM | 未公开 | — | 0.7 | 0.35 |
| text-embedding-v1 | LLM | 未公开 | — | 0.7 | 0.35 |

> **注意**：text-embedding-v1/v2/v3/v4 的原始文档中"最大输入长度"字段均标注为"—"（未公开），而 qwen3.7 系列明确标注为 131,072 tokens。实际使用时请以 API 返回或控制台说明为准。

### 异步批处理 Embedding 模型

| 模型 | 文本价格（元/百万tokens） | RPM |
|------|--------------------------|-----|
| text-embedding-async-v2 | 0.7 | 60 |
| text-embedding-async-v1 | 0.7 | 60 |

这两个模型通过文件提交大批量请求，计算完成后下载结果文件，适合离线大规模向量化任务。详见 [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md)。

### 多模态 Embedding 模型

| 模型 | 支持模态 | 最大输入长度 | 图片价格 | 文本价格 |
|------|---------|-------------|---------|---------|
| qwen3-vl-embedding | 文本/图片/视频 | 32,000 | 1.8 | 0.7 |
| qwen2.5-vl-embedding | 文本/图片/视频 | 未公开 | 1.8 | 0.7 |
| tongyi-embedding-vision-plus | 文本/图片/视频 | 未公开 | 0.5 | 0.5 |
| tongyi-embedding-vision-flash | 文本/图片/视频 | 未公开 | 0.15 | 0.15 |
| multimodal-embedding-v1 | 文本/图片/视频 | 512 | 0.9 | 0.7 |

> **注意**：multimodal-embedding-v1 的最大输入长度仅 512 tokens，远低于其他多模态模型，属于早期版本。新项目建议优先使用 qwen3-vl-embedding 或 tongyi-embedding-vision 系列。

tongyi-embedding-vision-plus 和 flash 均有 `2026-03-06` 快照版本，基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、融合向量等能力，且快照版本的限流更高（RPM 1200，TPM 9,600,000）。

### Rerank 模型

| 模型 | 类型 | 最大输入长度 | 文本价格 | 图片价格 |
|------|------|-------------|---------|---------|
| qwen3.7-text-rerank | 纯文本 | 32,768 | 0.5 | — |
| qwen3-rerank | 纯文本 | 30,000 | 0.5 | — |
| gte-rerank-v2 | 纯文本 | 30,000 | 0.8 | — |
| qwen3-vl-rerank | 多模态 | 120,000 | 0.5 | 0.5 |

## 关键参数与选型建议

### 向量维度

- **qwen3.7-text-embedding**：支持 256~2560 维连续自定义，灵活度最高。据 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) 描述，相较 v4 在 MTEB 多语言、中英、Code 检索评测上效果提升约 20%。
- **qwen3.7-text-embedding-flash**：仅支持 256/512/768/1024 四档，默认 1024 维。价格仅为标准版的 1/4（0.125 vs 0.5），适合成本敏感场景。
- **text-embedding-v4**：支持 64~2048 维自定义。

### 多语言能力

- qwen3.7-text-embedding-flash 覆盖 201 种语言（v4 为 100 种）。
- qwen3-rerank 支持 100+ 语种。
- qwen3.7-text-rerank 在 websearch 评测上相对 qwen3-rerank 提升约 35%，详见 [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)。

### Sparse Embedding

qwen3.7-text-embedding-flash 明确支持 Sparse Embedding 输出，适合混合检索（稠密+稀疏）场景。其他模型文档中未提及此能力。

## 限流对比（华北2-北京）

| 模型 | RPM | TPM |
|------|-----|-----|
| qwen3.7-text-embedding | 24,000 | 1,000,000 |
| qwen3.7-text-embedding-flash | 24,000 | 1,000,000 |
| text-embedding-v4 / v3 | 1,800 | 1,200,000 |
| text-embedding-v2 / v1 | 1,800 | 1,200,000 |
| qwen3-vl-embedding | 2,400 | 1,200,000 |
| qwen2.5-vl-embedding | 1,200 | 600,000 |
| tongyi-embedding-vision-plus/flash | 600 | 200,000 |
| multimodal-embedding-v1 | 120 | 1,000,000 |
| qwen3.7-text-rerank | 3,000 | 9,000,000 |
| qwen3-rerank | 5,400 | 5,000,000,000 |
| gte-rerank-v2 | 5,040 | 4,980,000,000 |
| qwen3-vl-rerank | 600 | 9,000,000 |
| text-embedding-async-v1/v2 | 60 | — |

> **注意**：qwen3-rerank 和 gte-rerank-v2 的 TPM 值高达数十亿级别，与其他模型差异极大，可能反映了不同的计量口径或共享配额池策略，接入前建议在控制台确认实际可用额度。

## 地域部署与价格差异

部分模型在新加坡（国际）区域有独立部署，价格略高于北京：

| 模型 | 北京文本价格 | 新加坡文本价格 |
|------|------------|--------------|
| qwen3.7-text-embedding | 0.5 | 0.525 |
| text-embedding-v4 / v3 | 0.5 | 0.514 |
| qwen3-rerank | 0.5 | 0.749 |
| tongyi-embedding-vision-plus | 0.5 | 0.6 |
| tongyi-embedding-vision-flash | 0.15 | 文本 0.6 / 图片 0.2 |

> **注意**：tongyi-embedding-vision-flash 新加坡区域的文本价格（0.6）远高于北京（0.15），且与图片价格（0.2）不一致，这与北京区域文本/图片同价的模式不同，使用时需留意计费差异。

新加坡区域的限流也普遍低于北京，例如 qwen3.7-text-embedding 新加坡 RPM 仅 2,000（北京 24,000）。text-embedding-v4 还在中国香港区域有部署。

## 使用方式

所有模型的推理服务供应商均为阿里云百炼，通过百炼 API 统一调用：

1. **同步调用**：适用于实时检索场景，直接发送文本/图片获取向量或排序分数。
2. **Batch File 批量推理**：qwen3.7-text-embedding、text-embedding-v3/v4 等支持批量文件输入，价格为同步调用的 50%。qwen3.7-text-embedding 在北京区域支持批量推理，新加坡不支持。
3. **异步批处理**：text-embedding-async-v1/v2 通过提交文件 → 等待计算 → 下载结果的流程处理大规模数据，RPM 限制为 60。

## 限制和注意事项

- **上下文截断**：超出最大输入长度的文本会被截断，请确保分块策略与模型限制匹配。qwen3.7 系列支持 128K 长文本，multimodal-embedding-v1 仅支持 512 tokens。
- **Rerank 无文本输出**：所有 Rerank 模型的"最大输出长度"为 0，它们只返回相关性分数，不生成文本。
- **版本迭代**：text-embedding-v1/v2 为早期版本，价格和性能均不如 v3/v4 及 qwen3.7 系列，新项目不建议使用。
- **快照版本锁定**：tongyi-embedding-vision 系列的 `2026-03-06` 快照版本可用于锁定模型行为，避免主线版本更新带来的效果波动。
- **价格以控制台为准**：以上价格均为原价，实际可能存在限时优惠，请前往百炼控制台确认。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)


