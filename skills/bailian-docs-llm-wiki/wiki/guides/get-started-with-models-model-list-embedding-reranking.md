# get started with models model list embedding reranking

百炼平台的向量（Embedding）与重排序（Rerank）模型均由阿里云百炼提供推理服务，覆盖纯文本、多模态（文本/图片/视频）两类输入，以及同步调用、批量推理（Batch File）和异步批处理三种使用形态。本页汇总 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) 目录下 17 个模型的能力、上下文限制、限流与价格，供选型和工程实现时查阅。所有价格为调用原价（不含限时优惠），实际以百炼控制台为准。

## 一、模型清单与能力

### 1. 文本向量模型

| 模型 | 底座 / 特点 | 自定义向量维度 | 最大输入长度 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | Qwen3.7，多语言统一向量，MTEB 多语言/中英/Code 检索较 v4 提升约 20% | 256~2560 | 131072 |
| `qwen3.7-text-embedding-flash` | Qwen3.7 轻量版，201 语种、128K 长文本、支持 Sparse Embedding | 256 / 512 / 768 / 1024（默认 1024） | 131072 |
| `text-embedding-v4` | Qwen3，较 V3 在 MTEB 等评测提升 15%~40% | 64~2048 | 未标注 |
| `text-embedding-v3` | LLM 底座，多语言通用向量 | 未标注 | 未标注 |
| `text-embedding-v2` / `v1` | 早期通用文本向量版本 | 未标注 | 未标注 |
| `text-embedding-async-v2` / `v1` | 异步批处理接口，一次性提交大批量文本，结果写入结果文件供下载 | 未标注 | 未标注 |

详见 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md)、[qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)、[text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md)。

### 2. 多模态向量模型

| 模型 | 输入模态 | 典型场景 | 最大输入长度 |
| --- | --- | --- | --- |
| `qwen3-vl-embedding` | 文本 / 图片 / 视频，支持单模态与混合模态，输出统一表征 | 跨模态检索、图搜、视频检索、图像聚类、打标 | 32000 |
| `qwen2.5-vl-embedding` | 同上（Qwen2.5-VL 底座） | 同上 | 未标注 |
| `tongyi-embedding-vision-plus` | 文本 / 图像 / 视频，视觉为中心，电商、安防、图库、自驾等领域表现好 | 以图搜图、以文搜图、以文搜视频、以视频搜视频 | 未标注 |
| `tongyi-embedding-vision-flash` | 同上，轻量化高性价比版本 | 同上 | 未标注 |
| `multimodal-embedding-v1` | 文本 / 图片 / 视频 | 图片搜索、文搜图、视频搜索、图片分类、视频内容审核 | 512 |

`tongyi-embedding-vision-plus/flash` 均提供 `2026-03-06` 快照版本：基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言与融合向量能力，并扩展了以文搜文、以文搜图文场景，参见 [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) 与 [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md)。

### 3. 重排序模型

| 模型 | 输入 | 说明 | 最大输入长度 |
| --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 文本 | 多语言通用重排；较 `qwen3-rerank` 在 Web 检索、代码检索、指令遵循、Agentic/Memory 检索上提升，websearch 相对提升约 35% | 32768 |
| `qwen3-rerank` | 文本 | 100+ 语种、长文本，效果对齐开源 Qwen3-Rerank 系列 | 30000 |
| `gte-rerank-v2` | 文本 | 多语言统一排序，按 Query 与候选文档语义相关性降序排列 | 30000 |
| `qwen3-vl-rerank` | 文本 / 图片 / 视频 | 对初检候选做跨模态二次排序，提升图搜、视频检索精度 | 120000 |

重排模型的“最大输出长度”为 0，即只返回相关性分数/排序结果，不生成文本。

## 二、关键参数与限制

### 上下文与维度

- 长文本检索优先 `qwen3.7-text-embedding` / `-flash`（131072 tokens）；`qwen3-vl-embedding` 为 32000，`multimodal-embedding-v1` 仅 512。
- 向量维度可自定义的模型：`qwen3.7-text-embedding`（256~2560）、`qwen3.7-text-embedding-flash`（256/512/768/1024，默认 1024）、`text-embedding-v4`（64~2048）。维度越低，存储与检索成本越低。
- 文档向量与查询向量必须使用**同一模型、同一维度、同一输入预处理与用途参数**，否则不可比。

### 限流（华北2·北京）

| 模型 | RPM | TPM |
| --- | --- | --- |
| `qwen3.7-text-embedding` / `-flash` | 24000 | 1,000,000 |
| `text-embedding-v4` / `v3` / `v2` / `v1` | 1800 | 1,200,000 |
| `text-embedding-async-v2` / `v1` | 60 | — |
| `qwen3-vl-embedding` | 2400 | 1,200,000 |
| `qwen2.5-vl-embedding` | 1200 | 600,000 |
| `multimodal-embedding-v1` | 120 | 1,000,000 |
| `tongyi-embedding-vision-plus` / `flash`（主版本） | 600 | 200,000 |
| `tongyi-embedding-vision-*-2026-03-06`（快照） | 1200 | 9,600,000 |
| `qwen3.7-text-rerank` | 3000 | 9,000,000 |
| `qwen3-rerank` | 5400 | 5,000,000,000 |
| `gte-rerank-v2` | 5040 | 4,980,000,000 |
| `qwen3-vl-rerank` | 600 | 9,000,000 |

> **注意**：`tongyi-embedding-vision-plus/flash` 主版本与其 `2026-03-06` 快照的限流差异极大（600 RPM / 200K TPM vs 1200 RPM / 9.6M TPM）。高吞吐场景请显式指定快照版本名，不要依赖不带日期的模型名。

> **注意**：`qwen3-rerank`（5e9 TPM）与 `gte-rerank-v2`（4.98e9 TPM）的 TPM 数值远高于同目录其他模型，疑为口径或数据录入问题，容量规划时请以控制台实际配额为准，不要按此数值设计并发。

### 地域差异

- `qwen3.7-text-embedding`：北京支持批量推理，新加坡（国际/全球）**不支持**批量推理；新加坡 RPM 仅 2000（北京 24000）。
- `text-embedding-v4`：北京 TPM 1,200,000，新加坡（国际）1,000,000；另提供中国香港部署（1800 RPM / 1,200,000 TPM）。
- `text-embedding-v3`：新加坡（国际）为 6000 RPM / 24,000,000 TPM，显著高于北京的 1800 / 1,200,000。
- `qwen3-rerank`、`tongyi-embedding-vision-plus/flash` 提供新加坡（国际）部署；`qwen3.7-text-embedding-flash`、`qwen3.7-text-rerank`、`qwen3-vl-*`、`gte-rerank-v2`、`multimodal-embedding-v1`、`text-embedding-v1/v2`、异步接口仅在文档中列出北京地域。

## 三、使用方式

1. **同步向量化**：传入文本（多模态模型可传图片/视频或混合模态），按需指定向量维度与用途参数，返回向量用于写入向量库。
2. **批量推理（Batch File）**：`qwen3.7-text-embedding`、`text-embedding-v4/v3/v2/v1` 支持，单价约为同步调用的 50%~70%（如 v4：0.25 vs 0.5 元/百万 tokens），适合离线建库。
3. **异步批处理**：`text-embedding-async-v2` / `text-embedding-async-v1` 一次性提交大批量文本，计算完成后从结果文件下载解析；RPM 仅 60，按“提交任务”而非“逐条请求”设计调用节奏，参见 [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md)。
4. **检索链路**：Embedding 召回 → Rerank 精排。纯文本 RAG 用 `qwen3.7-text-rerank`（或 `qwen3-rerank` / `gte-rerank-v2`）；图文/视频混合召回用 `qwen3-vl-embedding` + `qwen3-vl-rerank`，参见 [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md)。
5. **域名迁移**：仅将 Base URL 从 DashScope 共享域名切换为**同地域**业务空间专属域名时，只要模型、向量维度、输入预处理与用途参数不变，已有向量与索引可继续沿用；建议用目标业务空间 API Key 生成一条查询向量，核对维度并在原索引试查。若同时更换模型或维度，必须先建新索引并验证效果，期间保留旧索引以便回退（见 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 常见问题）。

## 四、价格（华北2·北京，元/百万 tokens）

| 模型 | 文本输入 | 图片输入 | 向量输入（Batch File） |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 0.5 | — | 0.25 |
| `qwen3.7-text-embedding-flash` | 0.125 | — | — |
| `text-embedding-v4` / `v3` | 0.5 | — | 0.25 |
| `text-embedding-v2` / `v1` | 0.7 | — | 0.35 |
| `text-embedding-async-v2` / `v1` | 0.7 | — | — |
| `qwen3-vl-embedding` / `qwen2.5-vl-embedding` | 0.7 | 1.8 | — |
| `multimodal-embedding-v1` | 0.7 | 0.9 | — |
| `tongyi-embedding-vision-plus` | 0.5 | 0.5 | — |
| `tongyi-embedding-vision-flash` | 0.15 | 0.15 | — |
| `qwen3.7-text-rerank` / `qwen3-rerank` | 0.5 | — | — |
| `gte-rerank-v2` | 0.8 | — | — |
| `qwen3-vl-rerank` | 0.5 | 0.5 | — |

海外域价格示例：`qwen3.7-text-embedding` 新加坡国际 0.525、全球 0.5；`text-embedding-v4/v3` 新加坡国际 0.514；`qwen3-rerank` 新加坡国际 0.749；`tongyi-embedding-vision-plus` 新加坡国际 0.6/0.6；`tongyi-embedding-vision-flash` 新加坡国际文本 0.6、图片 0.2。

## 五、选型建议与注意事项

- **成本敏感的文本检索**：`qwen3.7-text-embedding-flash`（0.125 元/百万 tokens，约为 v4 的 1/4），语义/跨语言/代码检索效果与 v4 基本持平，AIRBench-zh 约 +3%。
- **效果优先**：`qwen3.7-text-embedding` + `qwen3.7-text-rerank`；注意 flash 的维度上限为 1024，若已有 2048 维索引不能直接平迁。
- **老版本迁移**：`text-embedding-v1/v2` 单价（0.7）高于 `v3/v4`（0.5）且能力更弱，`gte-rerank-v2`（0.8）高于 `qwen3-rerank`/`qwen3.7-text-rerank`（0.5），存量业务建议评估迁移。
- **多模态选型**：通用跨模态检索用 `qwen3-vl-embedding`；视觉为中心且量大用 `tongyi-embedding-vision-flash`；`multimodal-embedding-v1` 输入上限仅 512 且 RPM 120，不适合长文本或高并发场景。

> **注意**：`qwen3.7-text-embedding-flash` 的介绍中给出 `text-embedding-v4` 的对比基线（100 语种、32K 长文本），但 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 与 [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) 页面的“上下文限制”均为“—”，未给出可核对的数值。以 32K 作为 v4 输入上限属于间接推断，长文本切分策略请实测验证。

> **注意**：`qwen2.5-vl-embedding`、`text-embedding-v1~v4`、`tongyi-embedding-vision-*`、异步接口等页面的上下文限制字段为空（`multimodal-embedding-v1` 的上下文长度标为 0），这些空缺不代表“无限制”，仅表示文档未公布；生产接入前需通过接口实测或咨询确认。

> **注意**：更换向量模型或向量维度会使既有索引失效，必须重建全量文档向量后再切换；仅更换 Base URL（同地域、同模型、同参数）则无需重算。

## 来源文档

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
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)


