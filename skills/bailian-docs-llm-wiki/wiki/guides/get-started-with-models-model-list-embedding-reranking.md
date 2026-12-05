# get started with models model list embedding reranking

百炼平台提供文本向量（Embedding）、多模态向量和重排序（Rerank）三类模型，用于语义检索、RAG、聚类、分类和跨模态搜索等场景。所有模型的推理服务均由阿里云百炼提供，按输入 token 计费。完整模型清单见 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md)。

## 支持的模型

### 文本向量模型

| 模型 | 底座 | 最大输入长度 | 自定义维度 | 特点 |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | Qwen3.7 | 131072 | 256~2560 | 最新旗舰版，MTEB 多语言/中英/Code 检索较 v4 提升约 20% |
| qwen3.7-text-embedding-flash | Qwen3.7 | 131072 | 256/512/768/1024（默认 1024） | 轻量版，覆盖 201 种语言，支持 Sparse Embedding，成本敏感场景首选 |
| text-embedding-v4 | Qwen3 | — | 64~2048 | 较 v3 在 MTEB 评测提升 15%~40% |
| text-embedding-v3 / v2 / v1 | LLM 底座 | — | — | 早期版本，多语言通用向量 |
| text-embedding-async-v2 / v1 | — | — | — | 异步批处理接口，提交大批量请求后从结果文件下载 |

选型建议：新项目优先使用 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)；对吞吐和成本敏感、且效果要求接近 v4 的场景使用 [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)（价格仅为旗舰版的 1/4）。

### 多模态向量模型

均支持文本、图片、视频的单模态或混合模态输入，输出统一表征向量，适用于以图搜图、文搜图、视频检索、图像聚类和打标。

| 模型 | 底座 | 最大输入长度 | 说明 |
| --- | --- | --- | --- |
| qwen3-vl-embedding | Qwen3-VL | 32000 | 最新多模态向量模型 |
| qwen2.5-vl-embedding | Qwen2.5-VL | — | 上一代 VL 底座版本 |
| tongyi-embedding-vision-plus | LLM 底座 | — | 视觉为中心，电商/安防/图库/自驾等领域优化 |
| tongyi-embedding-vision-flash | LLM 底座 | — | plus 的轻量化版本，视觉向量化性价比最高 |
| multimodal-embedding-v1 | 预训练多模态大模型 | 512 | 早期版本，输入长度受限 |

`tongyi-embedding-vision-plus` 和 `tongyi-embedding-vision-flash` 均提供 `2026-03-06` 快照版本，基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言和融合向量能力，且限流额度显著高于主版本（RPM 1200 vs 600，TPM 9,600,000 vs 200,000），详见 [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md)。

### 重排序模型

对 Query 与候选文档做相关性二次排序，通常接在向量召回之后提升检索精度。

| 模型 | 模态 | 最大输入长度 | 说明 |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 文本 | 32768 | 最新版，websearch 评测较 qwen3-rerank 相对提升约 35%，强化代码检索、指令遵循、Agentic/Memory 检索 |
| qwen3-rerank | 文本 | 30000 | 支持 100+ 语种，效果对齐开源 Qwen3-Rerank 系列 |
| gte-rerank-v2 | 文本 | 30000 | 通义实验室多语言排序模型 |
| qwen3-vl-rerank | 文本/图片/视频 | 120000 | 跨模态重排，配合多模态向量模型使用 |

## 关键参数与价格

以下均为华北2（北京）地域原价，单位：元/百万 tokens。活动优惠请查看百炼控制台。

| 模型 | 文本输入 | 图片输入 | Batch File | RPM | TPM |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 0.5 | — | 0.25 | 24000 | 1,000,000 |
| qwen3.7-text-embedding-flash | 0.125 | — | — | 24000 | 1,000,000 |
| text-embedding-v4 / v3 | 0.5 | — | 0.25 | 1800 | 1,200,000 |
| text-embedding-v2 / v1 | 0.7 | — | 0.35 | 1800 | 1,200,000 |
| text-embedding-async-v2 / v1 | 0.7 | — | — | 60 | — |
| qwen3-vl-embedding | 0.7 | 1.8 | — | 2400 | 1,200,000 |
| qwen2.5-vl-embedding | 0.7 | 1.8 | — | 1200 | 600,000 |
| tongyi-embedding-vision-plus | 0.5 | 0.5 | — | 600 | 200,000 |
| tongyi-embedding-vision-flash | 0.15 | 0.15 | — | 600 | 200,000 |
| multimodal-embedding-v1 | 0.7 | 0.9 | — | 120 | 1,000,000 |
| qwen3.7-text-rerank | 0.5 | — | — | 3000 | 9,000,000 |
| qwen3-rerank | 0.5 | — | — | 5400 | 5,000,000,000 |
| gte-rerank-v2 | 0.8 | — | — | 5040 | 4,980,000,000 |
| qwen3-vl-rerank | 0.5 | 0.5 | — | 600 | 9,000,000 |

> **注意**：qwen3-rerank 与 gte-rerank-v2 文档中标注的 TPM（约 50 亿/分钟）与其他 rerank 模型（百万级）相差三个数量级，疑似原始文档数据异常，实际配额请以控制台为准。

## 使用方式

- **同步调用**：文本和多模态向量模型、rerank 模型均通过百炼 API 同步调用，输入文本/图片/视频，返回向量或相关性排序结果。
- **批量推理（Batch File）**：qwen3.7-text-embedding、text-embedding-v4/v3/v2/v1 支持批量推理，价格为实时调用的 50%（如 v4 为 0.25 元/百万 tokens），适合离线大规模向量化。
- **异步批处理接口**：[text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) 和 async-v1 一次性提交大批量文本，计算完成后从结果文件下载解析，RPM 仅 60，注意提交频率。
- **典型 RAG 流水线**：向量模型召回 → rerank 模型精排。文本场景推荐 qwen3.7-text-embedding + [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)；跨模态场景推荐 qwen3-vl-embedding + qwen3-vl-rerank。

## 限制和注意事项

- **地域差异**：多数模型仅部署在华北2（北京）。qwen3.7-text-embedding、text-embedding-v4/v3、qwen3-rerank、tongyi-embedding-vision 系列另在新加坡（国际）可用，价格略高（如 qwen3.7-text-embedding 新加坡 0.525 元/百万 tokens）；text-embedding-v4 还支持中国香港地域。
- **批量推理地域限制**：qwen3.7-text-embedding 的批量推理仅北京支持，新加坡不支持，且新加坡 RPM 降至 2000。
- **上下文长度**：部分模型（text-embedding-v1~v4、qwen2.5-vl-embedding、tongyi-embedding-vision 系列等）文档未标注最大输入长度，长文本场景建议选用明确支持 128K 的 qwen3.7 系列。multimodal-embedding-v1 最大输入仅 512，不适合长文本。
- **自定义维度**：仅 qwen3.7-text-embedding（256~2560）、qwen3.7-text-embedding-flash（256/512/768/1024）、text-embedding-v4（64~2048）支持自定义向量维度，其余模型维度固定。
- **快照版本**：需要功能确定性时可锁定 `tongyi-embedding-vision-*-2026-03-06` 快照版本，其能力和限流与主版本不同。

> **注意**：tongyi-embedding-vision-flash 新加坡地域的图片输入（0.2）与文本输入（0.6）价格不一致，而北京地域两者均为 0.15，接入国际站时请按模态分别核算成本。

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


