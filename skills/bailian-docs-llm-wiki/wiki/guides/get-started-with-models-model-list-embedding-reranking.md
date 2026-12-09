# get started with models model list embedding reranking

百炼平台提供 17 个向量（Embedding）与重排序（Rerank）模型，覆盖纯文本、多模态（文本/图片/视频）以及异步批处理三类场景。这些模型是构建语义检索、RAG、跨模态搜索等应用的基础组件：Embedding 模型将输入转换为高维向量用于召回，Rerank 模型对候选结果进行二次精排以提升相关性。本文汇总各模型的能力边界、关键参数、计费与限流信息，帮助开发者快速选型。

## 模型总览

完整模型清单见 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md)，按用途可分为四类：

| 类别 | 模型 | 说明 |
| --- | --- | --- |
| 文本 Embedding | `qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v4` / `v3` / `v2` / `v1` | 多语言文本向量化，Qwen3.7 系列为最新一代 |
| 多模态 Embedding | `qwen3-vl-embedding`、`qwen2.5-vl-embedding`、`multimodal-embedding-v1`、`tongyi-embedding-vision-plus` / `flash` | 支持文本、图片、视频的统一表征 |
| 文本 Rerank | `qwen3.7-text-rerank`、`qwen3-rerank`、`gte-rerank-v2` | Query-Documents 相关性排序 |
| 多模态 Rerank | `qwen3-vl-rerank` | 跨模态候选结果二次排序 |
| 异步批处理 | `text-embedding-async-v2` / `v1` | 大批量离线向量计算，结果写入文件供下载 |

所有模型的推理服务供应商均为阿里云百炼。

## 文本 Embedding 模型

### 代际演进与选型

- **[qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)**：基于 Qwen3.7 的最新旗舰版本，相较 v4 在 MTEB 多语言、中英、Code 检索评测上效果提升约 20%，支持 **256~2560 维**自定义向量维度，上下文长度 131072 tokens。追求最佳检索效果时首选。
- **[qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)**：轻量版，面向成本和吞吐敏感场景。多语言覆盖从 100 种扩展到 201 种，长文本从 32K 提升到 128K，并支持 Sparse Embedding；效果与 v4 基本持平，价格仅为 v4 的 1/4（0.125 元/百万 tokens）。支持 256 / 512 / 768 / 1024 维，默认 1024 维。
- **[text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md)**：基于 Qwen3 训练，相较 v3 评测效果提升 15%~40%，支持 **64~2048 维**自定义维度。已有 v4 存量索引的项目可继续使用。
- **text-embedding-v3 / v2 / v1**：历史版本，能力描述相同但价格与批次折扣不同（v3 文本输入 0.5 元/百万 tokens，v2/v1 为 0.7 元）。新项目建议直接使用 Qwen3.7 系列或 v4。

> **注意**：多个旧版模型（v1/v2/v3/v4、qwen2.5-vl-embedding、tongyi-embedding-vision 系列）的官方文档中"最大输入长度/上下文长度"字段为空（—），而 flash 版描述中提到 v4 长文本上限为 32K。实际调用时请以 API 文档或控制台为准，不要假设旧版模型支持 128K 输入。

### 关键参数对比（华北2-北京）

| 模型 | 上下文长度 | 向量维度 | 文本单价（元/百万tokens） | Batch File 单价 | RPM | TPM |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 131072 | 256~2560 自定义 | 0.5 | 0.25 | 24000 | 1,000,000 |
| qwen3.7-text-embedding-flash | 131072 | 256/512/768/1024 | 0.125 | — | 24000 | 1,000,000 |
| text-embedding-v4 | — | 64~2048 自定义 | 0.5 | 0.25 | 1800 | 1,200,000 |
| text-embedding-v3 | — | — | 0.5 | 0.25 | 1800 | 1,200,000 |
| text-embedding-v2 / v1 | — | — | 0.7 | 0.35 | 1800 | 1,200,000 |

## 多模态 Embedding 模型

- **[qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md)**：基于 Qwen3-VL 底座，支持文本、图片、视频的单模态/混合模态输入，输出统一表征向量。最大输入长度 32000，适用于跨模态检索、图搜、视频检索、图像聚类和打标。
- **qwen2.5-vl-embedding**：上一代 VL 底座版本，能力范围相同，限流更低（RPM 1200 / TPM 600,000，qwen3 版为 2400 / 1,200,000），价格一致。
- **tongyi-embedding-vision-plus / flash**：以视觉为中心的多模态表征模型，在电商、安防、相册/图库、自驾等垂直领域表现突出。flash 为高性价比轻量版（图片/文本均 0.15 元/百万 tokens），plus 为 0.5 元。两者均提供 `2026-03-06` 快照版本，基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言与融合向量能力，且快照版限流更高（RPM 1200 / TPM 9,600,000，主版本仅 600 / 200,000）。
- **multimodal-embedding-v1**：早期多模态向量模型，最大输入长度仅 **512**，RPM 120，适合小规模存量场景，新项目建议使用 VL 系列或 vision 系列。

| 模型 | 最大输入 | 图片单价 | 文本单价 | RPM | TPM |
| --- | --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 32000 | 1.8 | 0.7 | 2400 | 1,200,000 |
| qwen2.5-vl-embedding | — | 1.8 | 0.7 | 1200 | 600,000 |
| tongyi-embedding-vision-plus | — | 0.5 | 0.5 | 600 | 200,000 |
| tongyi-embedding-vision-flash | — | 0.15 | 0.15 | 600 | 200,000 |
| multimodal-embedding-v1 | 512 | 0.9 | 0.7 | 120 | 1,000,000 |

（单位：元/百万 tokens，华北2-北京地域）

## Rerank 模型

Rerank 模型接收一个 Query 和一组候选 Documents，按语义相关性从高到低输出排序，通常接在向量召回之后作为精排层，可显著提升 RAG 与检索质量。

- **[qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)**：最新文本重排模型，相较 qwen3-rerank 在通用/Web 检索、代码检索、指令遵循、Agentic 与 Memory 检索方面大幅提升，websearch 评测相对提升约 35%。上下文长度 32768。
- **qwen3-rerank**：支持 100+ 语种和长文本，效果对齐开源 Qwen3-Rerank 系列，上下文长度 30000。如需与自部署开源模型行为一致，可选此版本。
- **gte-rerank-v2**：通义实验室多语言排序模型，上下文长度 30000，单价 0.8 元/百万 tokens（高于 Qwen 系列的 0.5 元）。
- **[qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md)**：多模态重排模型，可理解文本、图片、视频信息，对跨模态检索候选做二次排序。最大输入长度 120000，是本类目中输入上限最高的模型。

| 模型 | 上下文长度 | 单价（元/百万tokens） | RPM | TPM |
| --- | --- | --- | --- | --- |
| qwen3.7-text-rerank | 32768 | 0.5（文本） | 3000 | 9,000,000 |
| qwen3-rerank | 30000 | 0.5（文本） | 5400 | 5,000,000,000 |
| gte-rerank-v2 | 30000 | 0.8（文本） | 5040 | 4,980,000,000 |
| qwen3-vl-rerank | 120000（最大输入） | 0.5（文本/图片） | 600 | 9,000,000 |

> **注意**：qwen3-rerank 与 gte-rerank-v2 的 TPM 标称值高达约 50 亿，与其他模型（百万级）差异悬殊，疑为文档口径不一致或笔误。做容量规划时建议以实际压测和控制台配额为准。

## 异步批处理接口

[text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) 与 async-v1 提供离线批量向量计算：一次性提交大批量文本请求，系统完成计算后将结果写入结果文件供下载解析。两者定价均为 0.7 元/百万 tokens，RPM 仅 60，且不设 TPM 限制，适合建库、全量索引重建等非实时任务。

此外，同步模型中带 "向量输入（Batch File）" 计费项的（qwen3.7-text-embedding、v4/v3/v2/v1）支持批量推理文件方式调用，单价约为实时调用的 50%~70%，是降低大规模建库成本的推荐路径。

> **注意**：qwen3.7-text-embedding 的批量推理能力仅在华北2（北京）支持，新加坡地域明确标注"不支持"；async 系列也仅有北京地域定价。跨地域部署前请确认批处理能力可用性。

## 地域与部署范围

- **华北2（北京）**：全部模型可用，价格最低，限流额度普遍最高。
- **新加坡**：仅部分模型可用（qwen3.7-text-embedding、qwen3-rerank、text-embedding-v4/v3、tongyi-embedding-vision 系列），区分"国际"与"全球"部署范围，价格略有上浮（如 qwen3.7-text-embedding 国际部署 0.525 元 vs 全球部署 0.5 元），且 RPM 通常显著低于北京（如 qwen3.7-text-embedding 新加坡 RPM 仅 2000，北京为 24000）。
- text-embedding-v4 的限流表还列出了中国香港地域（RPM 1800 / TPM 1,200,000）。

## 使用方式与迁移注意事项

1. **典型 RAG 流水线**：文档切分 → Embedding 模型建库 → 向量召回 Top-K → Rerank 模型精排 → 送入 LLM。文本场景推荐 `qwen3.7-text-embedding-flash`（成本优先）或 `qwen3.7-text-embedding`（效果优先）搭配 `qwen3.7-text-rerank`；跨模态场景推荐 `qwen3-vl-embedding` + `qwen3-vl-rerank`。
2. **向量维度必须全程一致**：文档向量与查询向量必须使用同一模型、同一维度、同一预处理方式生成，否则检索结果无意义。
3. **域名切换不必重算向量**：根据 text-embedding-v4 文档的 FAQ，仅将 Base URL 从 DashScope 共享域名切换到同地域业务空间专属域名时，只要模型、维度、预处理和用途参数不变，已有向量和索引可直接沿用。建议用目标业务空间的 API Key 生成一个查询向量核对维度并在原索引中试查验证。
4. **更换模型或维度需重建索引**：先构建新索引并验证检索效果后再切换，期间保留旧索引以便回退。
5. **价格以控制台为准**：本文所列均为调用原价，限时优惠等活动信息请查看百炼控制台模型市场。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)


