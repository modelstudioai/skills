# get started with models model list embedding reranking

百炼平台提供文本向量（Embedding）、多模态向量和重排序（Rerank）三类模型，覆盖语义检索、RAG、跨模态搜索等场景。本页汇总各模型的上下文限制、向量维度、价格与限流参数，帮助开发者快速选型和接入。完整模型目录见 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md)。

## 文本向量模型

### 推荐模型

| 模型 | 底座 | 最大输入长度 | 可选向量维度 | 文本价格（元/百万tokens） | RPM | TPM |
|---|---|---|---|---|---|---|
| qwen3.7-text-embedding | Qwen3.7 | 131,072 | 256~2560（自定义） | 0.5 | 24,000 | 1,000,000 |
| qwen3.7-text-embedding-flash | Qwen3.7 | 131,072 | 256/512/768/1024（默认1024） | 0.125 | 24,000 | 1,000,000 |
| text-embedding-v4 | Qwen3 | — | 64~2048（自定义） | 0.5 | 1,800 | 1,200,000 |

**qwen3.7-text-embedding** 是当前效果最优的文本向量模型，在 MTEB 多语言、中英、Code 检索评测上较 v4 提升约 20%，支持批量推理（Batch File 价格 0.25 元/百万tokens）。详见 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)。

**qwen3.7-text-embedding-flash** 面向成本和吞吐敏感场景，价格仅为标准版的 1/4，支持 201 种语言和 Sparse Embedding，长文本处理能力从 32K 提升至 128K。详见 [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)。

### 历史版本

| 模型 | 文本价格（元/百万tokens） | Batch File 价格 | RPM | TPM |
|---|---|---|---|---|
| text-embedding-v3 | 0.5 | 0.25 | 1,800 | 1,200,000 |
| text-embedding-v2 | 0.7 | 0.35 | 1,800 | 1,200,000 |
| text-embedding-v1 | 0.7 | 0.35 | 1,800 | 1,200,000 |

> **注意**：text-embedding-v1/v2/v3 的上下文长度在原始文档中均未明确标注。新项目建议直接使用 qwen3.7 系列或 text-embedding-v4。

### 异步批处理模型

`text-embedding-async-v2` 和 `text-embedding-async-v1` 提供异步批处理接口，一次性提交大批量文本，计算完成后下载结果文件。两者价格均为 0.7 元/百万tokens，RPM 限制为 60。适合离线大规模向量化任务。

## 多模态向量模型

支持文本、图片、视频的单模态或混合模态输入，输出统一表征向量，适用于以图搜图、以文搜图、视频检索等场景。

| 模型 | 底座 | 最大输入长度 | 图片价格 | 文本价格 | RPM | TPM |
|---|---|---|---|---|---|---|
| qwen3-vl-embedding | Qwen3-VL | 32,000 | 1.8 | 0.7 | 2,400 | 1,200,000 |
| qwen2.5-vl-embedding | Qwen2.5-VL | — | 1.8 | 0.7 | 1,200 | 600,000 |
| tongyi-embedding-vision-plus | LLM | — | 0.5 | 0.5 | 600 | 200,000 |
| tongyi-embedding-vision-flash | LLM | — | 0.15 | 0.15 | 600 | 200,000 |
| multimodal-embedding-v1 | 预训练多模态 | 512 | 0.9 | 0.7 | 120 | 1,000,000 |

*价格单位：元/百万tokens，华北2（北京）区域。*

**选型建议**：
- 需要最强跨模态理解能力 → `qwen3-vl-embedding`
- 视觉领域（电商、安防等）高性价比 → `tongyi-embedding-vision-flash`（0.15 元/百万tokens）
- `multimodal-embedding-v1` 最大输入仅 512 tokens，RPM 仅 120，属于早期模型，不建议新项目使用

> **注意**：`tongyi-embedding-vision-flash` 和 `tongyi-embedding-vision-plus` 均有 `2026-03-06` 快照版本，基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言和融合向量能力，且快照版本的 RPM 提升至 1,200、TPM 提升至 9,600,000，远高于默认版本。如需更高吞吐，可指定快照版本调用。详见 [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md)。

## 重排序模型（Rerank）

对 Query 与候选 Documents 进行相关性排序，通常用于初步检索后的二次精排，提升 RAG 和搜索准确率。

### 文本重排序

| 模型 | 最大输入长度 | 文本价格（元/百万tokens） | RPM | TPM |
|---|---|---|---|---|
| qwen3.7-text-rerank | 32,768 | 0.5 | 3,000 | 9,000,000 |
| qwen3-rerank | 30,000 | 0.5 | 5,400 | 5,000,000,000 |
| gte-rerank-v2 | 30,000 | 0.8 | 5,040 | 4,980,000,000 |

**qwen3.7-text-rerank** 是当前效果最优的文本重排模型，相较 qwen3-rerank 在 websearch 评测上提升约 35%，支持代码检索、指令遵循、Agentic 与 Memory 检索等场景。详见 [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)。

**qwen3-rerank** 支持 100+ 语种，效果对齐开源 Qwen3-Rerank 系列，TPM 配额极高（50 亿），适合大规模排序场景。

### 多模态重排序

| 模型 | 最大输入长度 | 图片/文本价格 | RPM | TPM |
|---|---|---|---|---|
| qwen3-vl-rerank | 120,000 | 均 0.5 元/百万tokens | 600 | 9,000,000 |

`qwen3-vl-rerank` 支持文本、图片、视频的跨模态重排序，适用于图搜和视频检索的精排环节。

## 区域部署与价格差异

大部分模型部署在**华北2（北京）**，部分模型同时支持**新加坡**区域（国际/全球部署）。新加坡区域价格通常略高于北京，例如：

- `qwen3.7-text-embedding`：北京 0.5 → 新加坡国际 0.525 元/百万tokens
- `qwen3-rerank`：北京 0.5 → 新加坡国际 0.749 元/百万tokens
- `text-embedding-v4`：北京 0.5 → 新加坡国际 0.514 元/百万tokens

> **注意**：`qwen3.7-text-embedding` 在新加坡区域不支持批量推理，且 RPM 降至 2,000（北京为 24,000）。`qwen3.7-text-embedding-flash` 目前仅在北京区域可用。

## 关键限制与注意事项

1. **上下文长度**：qwen3.7 系列文本向量模型支持 128K tokens 输入；多模态模型中 `qwen3-vl-embedding` 限制 32K，`multimodal-embedding-v1` 仅 512 tokens。
2. **向量维度**：qwen3.7-text-embedding 支持 256~2560 维连续自定义；flash 版仅支持 256/512/768/1024 四档；text-embedding-v4 支持 64~2048 维。维度越高精度越好但存储和计算成本越大，按场景选择。
3. **限流差异大**：同为文本向量模型，qwen3.7 系列 RPM 为 24,000，而 v1~v4 仅 1,800。高并发场景优先选用 qwen3.7 系列。
4. **批量推理**：qwen3.7-text-embedding、text-embedding-v3/v4 支持 Batch File 方式，价格为实时调用的 50%~70%，适合离线任务。
5. **所有模型的推理服务供应商均为阿里云百炼**，通过百炼 API 统一调用。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)


