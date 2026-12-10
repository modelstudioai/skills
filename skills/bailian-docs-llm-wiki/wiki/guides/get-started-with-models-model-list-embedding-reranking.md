# get started with models model list embedding reranking

百炼平台提供文本向量（Embedding）、多模态向量与重排序（Rerank）三类模型，用于语义检索、RAG、聚类分类、跨模态搜索等场景。本页汇总 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) 目录下 17 个模型的能力、上下文限制、计费与限流数据，并给出选型与迁移建议。所有模型的推理服务供应商均为阿里云百炼，价格与限流按地域（华北2-北京 / 新加坡 / 中国香港）分别定义。

## 一、模型清单与能力

### 1. 文本向量模型

| 模型 | 底座 | 自定义维度 | 最大输入长度 | 说明 |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | Qwen3.7 | 256~2560 | 131072 | 多语言统一向量，相比 v4 在 MTEB 多语言/中英/Code 检索上提升约 20% |
| qwen3.7-text-embedding-flash | Qwen3.7 | 256/512/768/1024（默认 1024） | 131072 | 轻量版，201 语种、128K 长文本、支持 Sparse Embedding |
| text-embedding-v4 | Qwen3 | 64~2048 | — | 相比 v3 评测提升 15%~40% |
| text-embedding-v3 | LLM 底座 | — | — | 多语言通用文本向量 |
| text-embedding-v2 / v1 | LLM 底座 | — | — | 早期版本，价格高于 v3/v4 |

细节见 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)、[qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) 与 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md)。

### 2. 多模态向量模型

| 模型 | 输入模态 | 最大输入长度 | 典型场景 |
| --- | --- | --- | --- |
| qwen3-vl-embedding | 文本 / 图片 / 视频，可混合 | 32000 | 跨模态检索、图搜、视频检索、图像聚类、打标 |
| qwen2.5-vl-embedding | 文本 / 图片 / 视频，可混合 | — | 同上（上一代底座） |
| tongyi-embedding-vision-plus | 文本 / 图像 / 视频 | — | 以图搜图、以文搜图/视频，电商、安防、图库、自驾等领域优化 |
| tongyi-embedding-vision-flash | 文本 / 图像 / 视频 | — | plus 的轻量版，视觉向量化性价比最高 |
| multimodal-embedding-v1 | 文本 / 图片 / 视频 | 512 | 图片搜索、文搜图、视频搜索、图片分类、内容审核 |

qwen3-vl 系列输出**统一表征向量**（文本与图像落在同一向量空间），可直接做跨模态相似度计算，参见 [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md)。

### 3. 重排序模型

| 模型 | 类型 | 最大输入长度 | 说明 |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 文本 | 32768 | 相比 qwen3-rerank 在 Web 检索、代码检索、指令遵循、Agentic/Memory 检索上提升，websearch 相对提升约 35% |
| qwen3-rerank | 文本 | 30000 | 100+ 语种，效果对齐开源 Qwen3-Rerank 系列 |
| gte-rerank-v2 | 文本 | 30000 | 多语言统一排序模型，语义检索/RAG 常用基线 |
| qwen3-vl-rerank | 文本 / 图片 / 视频 | 120000 | 对跨模态召回结果做二次排序 |

Rerank 的输入为 Query + 候选 Documents，输出按语义相关性从高到低的排序结果（最大输出长度标注为 0，即不产生生成式文本），见 [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) 与 [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)。

### 4. 异步批处理向量模型

`text-embedding-async-v1` / `text-embedding-async-v2`：一次性提交大批量文本，计算完成后结果写入结果文件供下载解析。两者北京价格均为 0.7 元/百万 tokens，RPM 均为 60，无 TPM 限制项。适合离线建库，不适合在线查询链路。参见 [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md)。

## 二、关键参数

### 上下文与维度

- **长文本**：qwen3.7 文本向量系列上下文 131072（128K），是目前文本向量中最长的；qwen3.7-text-rerank 为 32768，qwen3-rerank / gte-rerank-v2 为 30000。
- **多模态**：qwen3-vl-rerank 最大输入 120000，qwen3-vl-embedding 为 32000，multimodal-embedding-v1 仅 512。
- **向量维度**：仅 qwen3.7 系列与 text-embedding-v4 在文档中明确支持自定义维度；维度越小存储与检索成本越低，但需在建库与查询端保持一致。

### 价格（华北2-北京，元/百万 tokens，原价）

| 模型 | 文本输入 | 图片输入 | Batch File |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 0.5 | — | 0.25 |
| qwen3.7-text-embedding-flash | 0.125 | — | — |
| text-embedding-v4 / v3 | 0.5 | — | 0.25 |
| text-embedding-v2 / v1 | 0.7 | — | 0.35 |
| text-embedding-async-v1 / v2 | 0.7 | — | — |
| qwen3-vl-embedding / qwen2.5-vl-embedding | 0.7 | 1.8 | — |
| tongyi-embedding-vision-plus | 0.5 | 0.5 | — |
| tongyi-embedding-vision-flash | 0.15 | 0.15 | — |
| multimodal-embedding-v1 | 0.7 | 0.9 | — |
| qwen3.7-text-rerank / qwen3-rerank | 0.5 | — | — |
| gte-rerank-v2 | 0.8 | — | — |
| qwen3-vl-rerank | 0.5 | 0.5 | — |

海外地域价格普遍更高，例如 qwen3.7-text-embedding 新加坡国际部署 0.525、全球部署 0.5；text-embedding-v4/v3 新加坡 0.514；qwen3-rerank 新加坡 0.749。

### 限流（华北2-北京）

| 模型 | RPM | TPM |
| --- | --- | --- |
| qwen3.7-text-embedding / -flash | 24000 | 1,000,000 |
| text-embedding-v4 / v3 / v2 / v1 | 1800 | 1,200,000 |
| text-embedding-async-v1 / v2 | 60 | — |
| qwen3-vl-embedding | 2400 | 1,200,000 |
| qwen2.5-vl-embedding | 1200 | 600,000 |
| tongyi-embedding-vision-plus / -flash | 600 | 200,000 |
| tongyi-embedding-vision-*-2026-03-06（快照） | 1200 | 9,600,000 |
| multimodal-embedding-v1 | 120 | 1,000,000 |
| qwen3.7-text-rerank | 3000 | 9,000,000 |
| qwen3-rerank | 5400 | 5,000,000,000 |
| gte-rerank-v2 | 5040 | 4,980,000,000 |
| qwen3-vl-rerank | 600 | 9,000,000 |

> **注意**：qwen3-rerank 与 gte-rerank-v2 的 TPM 标注为 50 亿 / 49.8 亿量级，与其他模型（百万量级）差异达三个数量级，疑为文档口径不一致或笔误。做容量规划时请以百炼控制台的实际配额为准，不要直接按该数值设计并发。

> **注意**：tongyi-embedding-vision-flash 新加坡地域图片输入 0.2、文本输入 0.6，与北京地域「图片/文本同价 0.15」的口径不一致；plus 版本新加坡则为图片/文本同价 0.6。跨地域部署前请核对控制台价格。

## 三、使用方式

1. **在线检索链路（RAG 典型组合）**
   - 建库：文本切分 → Embedding（如 qwen3.7-text-embedding / text-embedding-v4）→ 写入向量库。
   - 查询：同一模型、同一维度对 Query 编码 → 向量召回 Top-K。
   - 精排：将 Query 与 Top-K 候选送入 Rerank（如 qwen3.7-text-rerank / gte-rerank-v2）→ 取 Top-N 送入 LLM。
2. **跨模态检索**：文档侧用 qwen3-vl-embedding 或 tongyi-embedding-vision-* 对图片/视频编码，查询侧用同一模型对文本编码，在同一向量空间检索；需要更高精度时叠加 qwen3-vl-rerank 做二次排序。
3. **离线批量建库**
   - 支持 Batch File 计费的模型（qwen3.7-text-embedding、text-embedding-v4/v3/v2/v1）可享约 5 折价格（0.25 / 0.35）。
   - 超大批量、可接受异步的场景使用 text-embedding-async-v1/v2，提交任务后下载结果文件解析。
4. **地域与部署范围**：新加坡地域区分「国际」与「全球」部署范围，价格与限流不同；text-embedding-v4 另提供中国香港地域限流配置。选择地域时需同时确认模型在该地域是否上架。

> **注意**：qwen3.7-text-embedding 在华北2（北京）支持批量推理，在新加坡**不支持**批量推理；qwen3.7-text-embedding-flash、qwen3-vl 系列等文档中未列出海外地域，默认仅北京可用。

## 四、限制与注意事项

### 向量兼容性与索引迁移

依据 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 的常见问题：

- 仅将 Base URL 从 DashScope 共享域名切换到**同地域**的业务空间专属域名时，只要模型、向量维度、输入预处理方式与用途参数不变，**已有向量与索引可直接沿用**。建议用目标业务空间的 API Key 生成一条查询向量，核对维度并在原索引中试查。
- 若同时更换模型或调整维度，必须**重建索引**：用同一模型与参数重新生成文档向量和查询向量，验证检索效果后再切流，期间保留旧索引以便回退。
- 不同模型（哪怕维度相同）产生的向量空间不兼容，禁止混用。

### 选型建议

- 新建文本检索项目优先 qwen3.7-text-embedding（效果最优、128K 长文本）或 qwen3.7-text-embedding-flash（0.125 元/百万 tokens，成本敏感、高吞吐）。
- text-embedding-v1/v2 价格（0.7）高于 v3/v4（0.5）且效果更弱，属于历史版本，仅建议存量系统维持使用。
- 多模态成本敏感场景选 tongyi-embedding-vision-flash；需要混合模态统一表征与更强跨模态能力选 qwen3-vl-embedding。
- multimodal-embedding-v1 最大输入仅 512、RPM 120，不适合长文本或高并发在线服务。

### 文档缺失项

> **注意**：多数模型（text-embedding-v1~v4、qwen2.5-vl-embedding、tongyi-embedding-vision-* 等）的「最大输入长度 / 上下文长度」在原文中标注为 `—`，并非无限制。实际截断长度、单次批量条数上限、维度枚举值请以对应 API 参考文档与控制台为准。

> **注意**：tongyi-embedding-vision-plus/flash 的 `2026-03-06` 快照版本基于 Qwen3 底座，新增多分辨率模式、多向量维度、多语言与融合向量能力，且限流（1200 RPM / 9,600,000 TPM）显著高于稳定版（600 RPM / 200,000 TPM），价格相同。若依赖新能力或更高吞吐，需显式指定快照版本名；快照版本与稳定版的向量不保证兼容，切换时按上文流程重建索引。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)


