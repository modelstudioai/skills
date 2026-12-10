# get started with models model list embedding reranking

百炼平台提供文本向量（Embedding）、多模态向量和重排序（Rerank）三类模型，覆盖语义检索、RAG、跨模态搜索等场景。本页汇总各模型的上下文限制、向量维度、计费与限流参数，帮助开发者快速选型并接入。所有模型的推理服务供应商均为阿里云百炼，主要部署在华北2（北京），部分模型同时提供新加坡区域。

## 模型总览

完整模型清单见 [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md)，按用途可分为四组：

| 类别 | 模型 |
| --- | --- |
| 文本向量（同步） | `qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v4` / `v3` / `v2` / `v1` |
| 文本向量（异步批处理） | `text-embedding-async-v2`、`text-embedding-async-v1` |
| 多模态向量 | `qwen3-vl-embedding`、`qwen2.5-vl-embedding`、`multimodal-embedding-v1`、`tongyi-embedding-vision-plus`、`tongyi-embedding-vision-flash` |
| 重排序 | `qwen3.7-text-rerank`、`qwen3-rerank`、`gte-rerank-v2`、`qwen3-vl-rerank` |

典型链路：先用 Embedding 模型把文档和查询转成向量做粗召回，再用 Rerank 模型对候选集做二次精排。文本场景用 text 系列，图文/视频混合场景用 VL 或 vision 系列。

## 文本向量模型

### 关键参数对比（华北2·北京）

| 模型 | 最大输入长度 | 自定义维度 | 文本单价（元/百万 tokens） | Batch File 单价 | RPM | TPM |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 131072 | 256~2560 | 0.5 | 0.25 | 24000 | 1,000,000 |
| qwen3.7-text-embedding-flash | 131072 | 256 / 512 / 768 / 1024（默认 1024） | 0.125 | — | 24000 | 1,000,000 |
| text-embedding-v4 | 未标注 | 64~2048 | 0.5 | 0.25 | 1800 | 1,200,000 |
| text-embedding-v3 | 未标注 | 未标注 | 0.5 | 0.25 | 1800 | 1,200,000 |
| text-embedding-v2 | 未标注 | 未标注 | 0.7 | 0.35 | 1800 | 1,200,000 |
| text-embedding-v1 | 未标注 | 未标注 | 0.7 | 0.35 | 1800 | 1,200,000 |

选型要点：

- **效果优先**：[qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) 基于 Qwen3.7 训练，相较 v4 在 MTEB 多语言、中英、Code 检索评测上提升约 20%，支持批量推理（仅北京）。
- **成本/吞吐优先**：[qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) 单价仅为标准版的 1/4，多语言覆盖从 100 种扩展到 201 种，长文本从 32K 提升到 128K，并支持 Sparse Embedding；整体检索效果与 v4 基本持平（AIRBench-zh 约 +3%）。
- **存量兼容**：v1~v4 保留用于已有索引的兼容维护，新项目建议直接用 qwen3.7 系列。

> **注意**：flash 版描述中称 text-embedding-v4 的多语言覆盖为 100 种、长文本上限 32K，但 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 自身的上下文限制表中「最大输入长度」为空（—）。两处口径不一致，实际截断行为请以 API 返回和最新官方说明为准。

### 异步批处理接口

[text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) 与 `text-embedding-async-v1` 用于一次性提交大批量文本，计算完成后结果写入结果文件供下载解析，适合离线建库。两者单价均为 0.7 元/百万 tokens，RPM 仅 60，且不提供 TPM 指标。

> **注意**：异步接口单价（0.7）高于同步 v3/v4（0.5），也高于同步接口的 Batch File 计费（0.25）。若只是大批量离线向量化，优先评估同步模型的 Batch File 方式，不要默认「异步 = 更便宜」。

## 多模态向量模型

支持文本、图片、视频的单模态或混合模态输入，输出统一表征向量，可用于以文搜图、以图搜图、视频检索、图像聚类和打标。

| 模型 | 最大输入长度 | 图片单价 | 文本单价 | RPM | TPM |
| --- | --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 32000 | 1.8 | 0.7 | 2400 | 1,200,000 |
| qwen2.5-vl-embedding | 未标注 | 1.8 | 0.7 | 1200 | 600,000 |
| multimodal-embedding-v1 | 512 | 0.9 | 0.7 | 120 | 1,000,000 |
| tongyi-embedding-vision-plus | 未标注 | 0.5 | 0.5 | 600 | 200,000 |
| tongyi-embedding-vision-flash | 未标注 | 0.15 | 0.15 | 600 | 200,000 |

（单价单位：元/百万 tokens，华北2·北京）

- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) 基于 Qwen3-VL 底座，是当前多模态统一向量的主推版本；`qwen2.5-vl-embedding` 为其上一代，价格相同但限流更低。
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) 面向电商、安防、相册/图库、自驾等视觉为中心的场景，性价比最高；`plus` 为效果更强的版本。
- `multimodal-embedding-v1` 输入上限仅 512，RPM 120，属于早期模型，不建议用于新项目。

### 快照版本

`tongyi-embedding-vision-flash-2026-03-06` 和 `tongyi-embedding-vision-plus-2026-03-06` 基于 Qwen3 底座升级，新增多分辨率模式、多向量维度、多语言能力和融合向量支持，价格与主版本一致，但限流显著放宽（RPM 1200、TPM 9,600,000）。需要稳定行为的业务可锁定快照版本号调用。

> **注意**：vision 系列主版本 TPM 为 200,000，而 2026-03-06 快照版本为 9,600,000，相差 48 倍。若使用不带日期后缀的模型名遇到限流，可先确认实际路由到的版本，或直接指定快照版本。

## 重排序模型

输入 Query 与候选 Documents，输出按语义相关性从高到低的排序结果，通常接在向量召回之后。

| 模型 | 最大输入长度 | 文本单价 | 图片单价 | RPM | TPM |
| --- | --- | --- | --- | --- | --- |
| qwen3.7-text-rerank | 32768 | 0.5 | — | 3000 | 9,000,000 |
| qwen3-rerank | 30000 | 0.5 | — | 5400 | 5,000,000,000 |
| gte-rerank-v2 | 30000 | 0.8 | — | 5040 | 4,980,000,000 |
| qwen3-vl-rerank | 120000 | 0.5 | 0.5 | 600 | 9,000,000 |

（单价单位：元/百万 tokens，华北2·北京）

- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md)：相较 `qwen3-rerank`，在通用与 Web 检索、代码检索、指令遵循、Agentic 与 Memory 检索上大幅提升，websearch 评测相对提升约 35%，是文本精排的默认选择。
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md)：支持 100+ 语种和长文本，效果对齐开源 Qwen3-Rerank 系列，便于线上线下效果对齐。
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md)：多语言统一排序模型，单价 0.8 高于 qwen3 系列，新项目建议优先评估 qwen3.7-text-rerank。
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md)：唯一支持文本/图片/视频跨模态精排的模型，输入上限 120000，配合 `qwen3-vl-embedding` 使用可提升图搜、视频检索准确率。

> **注意**：`qwen3-rerank` 与 `gte-rerank-v2` 的 TPM 标注为 50 亿 / 49.8 亿量级，而同代的 `qwen3.7-text-rerank` 仅为 900 万，数量级差异极大，疑为历史配额口径不同或文档笔误。做容量规划时不要直接依赖该数值，建议以控制台实际配额和小流量压测结果为准。

## 使用方式

1. **开通与鉴权**：在百炼控制台开通对应模型，获取 API Key，通过 DashScope SDK 或 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用。
2. **地域与 Base URL**：模型默认部署在华北2（北京）；`qwen3.7-text-embedding`、`text-embedding-v4` / `v3`、`qwen3-rerank`、`tongyi-embedding-vision-*` 另提供新加坡区域，`text-embedding-v4` 还支持中国香港。切换地域需同步更换 Base URL 和该地域的 API Key。
3. **向量维度**：qwen3.7 与 v4 系列支持自定义输出维度，建库和查询必须使用同一模型、同一维度、同一预处理方式。
4. **批量推理**：`qwen3.7-text-embedding`（北京）、`text-embedding-v1`~`v4` 支持 Batch File 计费，单价约为实时调用的 50%；超大批量离线任务也可用 async 接口。
5. **精排接入**：召回后取 Top-N 候选传入 Rerank 模型，注意候选总长度受「最大输入长度」约束，超长需分片或截断。

### 迁移与索引复用

根据 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 的常见问题说明：

- 仅把 Base URL 从 DashScope 共享域名改为**同地域**的业务空间专属域名时，只要模型、向量维度、输入预处理和用途参数不变，已有向量和索引可以直接沿用。建议用目标业务空间的 API Key 生成一条查询向量，核对维度并在原索引中试查。
- 若同时更换模型或调整维度，必须重建索引：用同一套模型和参数重新生成文档向量与查询向量，验证检索效果后再切换，期间保留旧索引以便回退。

## 限制与注意事项

- **国际区域价格更高**：例如 `qwen3.7-text-embedding` 新加坡国际部署为 0.525（全球部署 0.5），`text-embedding-v4` / `v3` 新加坡为 0.514，`qwen3-rerank` 新加坡为 0.749，`tongyi-embedding-vision-flash` 新加坡文本 0.6 / 图片 0.2。跨境部署前先核算成本。
- **区域能力不对等**：`qwen3.7-text-embedding` 在北京支持批量推理，新加坡不支持；新加坡 RPM 为 2000，远低于北京的 24000。
- **同名模型不同区域限流不同**：`text-embedding-v3` 北京 RPM 1800 / TPM 1,200,000，新加坡 RPM 6000 / TPM 24,000,000；`text-embedding-v4` 新加坡 TPM 为 1,000,000 而北京为 1,200,000。压测请针对目标区域进行。
- **上下文字段缺失**：v1~v3、async 系列、qwen2.5-vl-embedding、vision 系列的「最大输入长度」在文档中为「—」，不代表无限制，超长输入的实际行为需实测确认。
- **价格口径**：以上均为调用原价，不含限时优惠，实际计费以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 展示为准。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)


