# get started with models model list embedding reranking

百炼平台的「向量与重排序」模型族包含文本向量（Embedding）、多模态向量（文本/图片/视频统一表征）和重排序（Rerank）三类模型，全部由阿里云百炼提供推理服务。本页汇总各模型的能力边界、上下文限制、计费与限流参数，帮助开发者在 RAG、跨模态检索、聚类等场景中完成选型与容量规划。完整模型清单见 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md)。

## 模型分类与选型

| 类别 | 模型 | 典型用途 |
| --- | --- | --- |
| 文本向量（旗舰） | `qwen3.7-text-embedding`、`text-embedding-v4` | 文本检索、RAG、聚类、分类、代码检索 |
| 文本向量（低成本/高吞吐） | `qwen3.7-text-embedding-flash` | 成本与吞吐敏感的大规模向量化 |
| 文本向量（历史版本） | `text-embedding-v3` / `v2` / `v1` | 存量索引兼容 |
| 批处理向量 | `text-embedding-async-v2` / `async-v1` | 一次性提交大批量文本，结果落文件后下载 |
| 多模态向量 | `qwen3-vl-embedding`、`qwen2.5-vl-embedding`、`tongyi-embedding-vision-plus` / `-flash`、`multimodal-embedding-v1` | 以图搜图、文搜图、视频检索、图像聚类、打标 |
| 文本重排序 | `qwen3.7-text-rerank`、`qwen3-rerank`、`gte-rerank-v2` | 召回后二次排序，提升检索/RAG 精度 |
| 多模态重排序 | `qwen3-vl-rerank` | 跨模态候选结果二次排序 |

典型链路：Embedding 生成向量 → 向量库召回 Top-K → Rerank 对 Query 与候选 Docs 做相关性排序 → 交给下游 LLM。

## 文本向量模型

| 模型 | 最大输入长度 | 自定义维度 | 文本输入价（北京，元/百万 tokens） | Batch File 价 | RPM / TPM（北京） |
| --- | --- | --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 131072 | 256~2560 | 0.5 | 0.25 | 24000 / 1,000,000 |
| `qwen3.7-text-embedding-flash` | 131072 | 256/512/768/1024（默认 1024） | 0.125 | — | 24000 / 1,000,000 |
| `text-embedding-v4` | 文档未列出 | 64~2048 | 0.5 | 0.25 | 1800 / 1,200,000 |
| `text-embedding-v3` | 文档未列出 | 文档未列出 | 0.5 | 0.25 | 1800 / 1,200,000 |
| `text-embedding-v2` / `v1` | 文档未列出 | 文档未列出 | 0.7 | 0.35 | 1800 / 1,200,000 |

要点：

- `qwen3.7-text-embedding` 基于 Qwen3.7 训练，相较 v4 在 MTEB 多语言、中英、Code 检索等评测上提升约 20%；北京地域支持批量推理，新加坡地域**不支持**批量推理。详见 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)。
- `qwen3.7-text-embedding-flash` 面向成本/吞吐敏感场景，支持 201 种语言、128K 长文本与 Sparse Embedding，语义/跨语言/代码检索效果与 v4 基本持平（AIRBench-zh 约 +3%），单价仅为 v4 的 1/4。详见 [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)。
- `text-embedding-v4` 基于 Qwen3 训练，相较 v3 在 MTEB 系列评测提升 15%~40%，是当前存量索引最常见的模型。

> **注意**：`qwen3.7-text-embedding-flash` 文档以「100→201 种语言、32K→128K」描述相对 `text-embedding-v4` 的升级，但 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 页面的上下文限制字段为空（`—`），且其维度范围为 64~2048，与 flash 的 256/512/768/1024 并非包含关系。若需精确的 v4 单条输入上限与语种覆盖，请以 API 参考文档或实测为准，不要直接套用 flash 页面的对比数值。

### 批处理（异步）接口

`text-embedding-async-v2` 与 `text-embedding-async-v1` 用于一次性提交大批量文本向量请求，计算完成后平台将结果写入结果文件供下载解析。二者北京地域文本输入均为 0.7 元/百万 tokens，**RPM 仅 60，且未公布 TPM**，不适用于在线实时链路。

另有「向量输入（Batch File）」计费项（v3/v4 为 0.25，v1/v2 为 0.35，`qwen3.7-text-embedding` 为 0.25），价格约为同步文本输入的一半，适合离线建库。

## 多模态向量模型

| 模型 | 支持模态 | 最大输入长度 | 图片价 / 文本价（北京） | RPM / TPM（北京） |
| --- | --- | --- | --- | --- |
| `qwen3-vl-embedding` | 文本 / 图片 / 视频，可混合 | 32000 | 1.8 / 0.7 | 2400 / 1,200,000 |
| `qwen2.5-vl-embedding` | 文本 / 图片 / 视频，可混合 | 文档未列出 | 1.8 / 0.7 | 1200 / 600,000 |
| `tongyi-embedding-vision-plus` | 文本 / 图像 / 视频 | 文档未列出 | 0.5 / 0.5 | 600 / 200,000 |
| `tongyi-embedding-vision-flash` | 文本 / 图像 / 视频 | 文档未列出 | 0.15 / 0.15 | 600 / 200,000 |
| `multimodal-embedding-v1` | 文本 / 图片 / 视频 | 512 | 0.9 / 0.7 | 120 / 1,000,000 |

- Qwen-VL 系列（`qwen3-vl-embedding`、`qwen2.5-vl-embedding`）输出**统一表征向量**，支持单模态与混合模态输入，适合复杂多模态信息检索与打标；`qwen3-vl-embedding` 的 RPM/TPM 是 2.5 版本的 2 倍。参见 [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md)。
- Embedding-Vision 系列以视觉为中心，在电商、安防、相册/图库、自驾等领域表现较好，`flash` 为轻量版，视觉向量化性价比最高。
- `multimodal-embedding-v1` 为早期版本，最大输入仅 512、RPM 120，新项目建议优先选择 Qwen-VL 或 Embedding-Vision 系列。

### 快照版本

`tongyi-embedding-vision-plus` 与 `tongyi-embedding-vision-flash` 均提供 `*-2026-03-06` 快照：基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言与融合向量能力，价格与稳定版一致（plus 0.5/0.5，flash 0.15/0.15），但限流显著放宽至 **RPM 1200 / TPM 9,600,000**（稳定版为 600 / 200,000）。

> **注意**：快照版本的 TPM 比同名稳定版高约 48 倍。若吞吐是瓶颈，可显式指定快照版本（如 `tongyi-embedding-vision-flash-2026-03-06`）；但快照版本行为固定、稳定版会随升级变化，切换前需确认向量兼容性并重建索引。另外 [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) 中新加坡地域图片输入 0.2、文本输入 0.6，与北京地域「图文同价」的规律不一致，跨地域成本估算请按实际表格取值。

## 重排序模型

| 模型 | 模态 | 最大输入 / 上下文 | 文本价 / 图片价（北京） | RPM / TPM（北京） |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | Text | 32768 / 32768 | 0.5 / — | 3000 / 9,000,000 |
| `qwen3-rerank` | Text | 30000 / 30000 | 0.5 / — | 5400 / 5,000,000,000 |
| `gte-rerank-v2` | Text | 30000 / 30000 | 0.8 / — | 5040 / 4,980,000,000 |
| `qwen3-vl-rerank` | Text / 图片 / 视频 | 120000 / — | 0.5 / 0.5 | 600 / 9,000,000 |

- `qwen3.7-text-rerank` 基于 Qwen3.7，相较 `qwen3-rerank` 在通用与 Web 检索、代码检索、指令遵循、Agentic 与 Memory 检索上大幅提升，websearch 相对提升约 35%，是文本重排的默认推荐。参见 [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)。
- `qwen3-rerank` 支持 100+ 语种与长文本，效果对齐开源 Qwen3-Rerank 系列，且在新加坡（国际部署）可用，单价 0.749 元/百万 tokens。
- `gte-rerank-v2` 为多语言统一排序模型，价格最高（0.8），新项目可优先评估 Qwen3 系列。
- `qwen3-vl-rerank` 用于多模态候选集的二次排序，输入上限 120000，但 RPM 仅 600，需控制并发。参见 [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md)。

> **注意**：`qwen3-rerank` 与 `gte-rerank-v2` 公布的 TPM 为 50 亿 / 49.8 亿量级，而更新的 `qwen3.7-text-rerank` 仅 900 万，两者相差约三个数量级，疑为口径不同或历史数据未更新。做容量规划时不要直接以该 TPM 推算吞吐，建议以 RPM 与实际压测结果为准。

## 关键参数

- **向量维度（dimensions）**：`qwen3.7-text-embedding` 支持 256~2560；`text-embedding-v4` 支持 64~2048；`qwen3.7-text-embedding-flash` 仅支持 256/512/768/1024，默认 1024。维度越低存储与检索成本越低，但需在同一索引内保持一致。
- **输入长度**：Qwen3.7 文本向量系列上下文为 131072；文本 rerank 为 30000~32768；`qwen3-vl-rerank` 为 120000；`multimodal-embedding-v1` 仅 512。超限需自行切分。
- **模态**：文本向量模型输入/输出模态均为 Text；VL 系列支持文本、图片、视频的单模态或混合输入。
- **批量推理**：`qwen3.7-text-embedding` 在北京支持、在新加坡不支持；异步接口另有 `text-embedding-async-*`。
- **地域与部署范围**：多数模型仅在华北 2（北京）提供；`qwen3.7-text-embedding`、`qwen3-rerank`、`text-embedding-v3/v4`、`tongyi-embedding-vision-*` 另有新加坡（国际，部分含全球）部署，`text-embedding-v4` 还有中国香港部署。不同地域价格与限流不同。

## 使用方式与迁移建议

1. 选定模型与地域，确认该地域是否提供该模型及所需能力（如批量推理）。
2. 建库阶段：离线大批量优先使用 Batch File 计费或 `text-embedding-async-*`；在线增量使用同步接口，并按 RPM/TPM 做客户端限流与重试。
3. 检索阶段：查询向量必须与文档向量使用**同一模型、同一维度、同一预处理与用途参数**。
4. 精排阶段：将召回的 Top-K 作为 documents 传入 rerank 模型，按相关性分数重排。

关于域名迁移，[text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 的常见问题给出明确结论：

- 仅将 Base URL 从 DashScope 共享域名改为**同地域**业务空间专属域名时，只要模型、向量维度、输入预处理与用途参数不变，可沿用已有向量与索引；建议用目标业务空间 API Key 生成一条查询向量，核对维度并在原索引中试查。
- 若同时更换模型或调整维度，必须先构建新索引，用同一模型与参数重新生成文档向量与查询向量，验证检索效果后再切换，期间保留旧索引以便回退。

## 限制与注意事项

- **限流是硬约束**：RPM/TPM 按地域独立计算。高吞吐场景优先考虑 `qwen3.7-text-embedding-flash`（24000 RPM）或 Embedding-Vision 快照版本；`multimodal-embedding-v1`（120 RPM）、`text-embedding-async-*`（60 RPM）不适合在线链路。
- **价格口径**：本页价格均为调用原价，不含限时优惠，实际以百炼控制台模型市场为准。
- **上下文字段缺失**：`text-embedding-v1/v2/v3/v4`、`qwen2.5-vl-embedding`、`tongyi-embedding-vision-*` 的上下文限制在原文中为 `—`，不代表无限制，需查阅对应 API 参考。
- **版本混用风险**：不同模型（甚至同模型不同维度）产生的向量不可在同一索引中混用；升级模型时按上文迁移流程重建索引。
- **新旧模型取舍**：`text-embedding-v1/v2`、`gte-rerank-v2`、`multimodal-embedding-v1` 单价更高且能力弱于新一代模型，除兼容存量索引外不建议新接入。

## 来源文档

- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)


