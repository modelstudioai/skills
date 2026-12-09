# agent development quanmiao solution products

全妙解决方案类产品是百炼平台官方应用库中的一组预置能力，涵盖搜索/RAG、视频理解、写作、新闻聚合、PPT 生成与智能审校等场景。当前官方已发布[全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)，指导开发者将原全妙 API 迁移到百炼模型与配套产品组合上。本页汇总各能力的替代模型、关键参数与调用方式，供集成开发参考。

## 产品构成

根据[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)的目录，该类目包含四部分：

| 子文档 | 覆盖内容 |
| --- | --- |
| 全妙商品迁移方案建议 | 按商品类型给出替代产品与模型选型 |
| 妙笔、妙策和审校 | 文本生成、策略类写作与文稿审校 |
| 妙搜和妙读 | 搜索与阅读理解类能力 |
| 开发文档 | 接口与集成说明 |

> **注意**：目录页仍将妙笔、妙搜等作为在售官方应用列出，而迁移建议文档已为这些商品给出替代方案。集成前请以控制台实际上架状态与计费项为准，避免按已下线的 `*_postpaid` 商品编码开发。

## 能力与推荐模型映射

下表整理自[全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

| 原商品 / 编码 | 场景 | 推荐替代 |
| --- | --- | --- |
| 全妙 API `miaosou_postpaid` | 搜索 / RAG / 多模态检索 | 百炼知识库 + DocMind + `text-embedding-v4` + `qwen3-rerank` + `qwen3.7-plus` |
| 视频理解 `video_postpaid` | 视频分析与理解 | `qwen3.7-plus` / `qwen3.6-flash`；含音频用 `qwen3.5-omni-plus` |
| 公文助手 `documenttools_postpaid` | 公文写作 | `qwen3.7-plus` / `qwen3.6-plus` + Prompt 工程 |
| 新闻聚合 `newshotlist_postpaid` | 热点聚合与播报单 | `qwen3.7-plus` + 联网搜索内置工具 |
| 妙笔 `miaobi` | 通用文本生成 | `qwen3.7-plus` / `qwen3.7-max`；高并发用 `qwen3.6-flash` |
| AIPPT `pptgeneration_mixpaid` | PPT 自动生成 | Vibe PPT 方案：`qwen3.6-plus` 出大纲 + `wan2.7-image-pro` 配图 |
| 智能审校 | 文稿质量与合规审查 | `qwen3.7-plus` + JSON Mode，串联阿里云内容安全（Green） |

### RAG 链路组件选型

- **文档解析**：DocMind，将 PDF/图片/表格转为 Markdown 或结构化数据并输出语义分块。
- **文本向量**：`text-embedding-v4`，默认 512 维，支持 8K Token。
- **跨模态向量**：`qwen3-vl-embedding` 或 `tongyi-embedding-vision-plus`，用于图文混合检索。
- **重排序**：`qwen3-rerank` 或 `gte-rerank-v2`，对召回 Top-N 精排。
- **生成**：`qwen3.7-plus` / `qwen3.6-plus`，支持 Function Call 与 JSON 输出。

## 关键参数

| 参数 | 取值 | 适用模型 |
| --- | --- | --- |
| 上下文长度 | 1M Token | `qwen3.7-plus` / `qwen3.6-plus` |
| 单视频时长 / 体积上限 | 2 小时 / 2GB | `qwen3.7-plus`、`qwen3.6-flash` |
| 单视频时长上限 | 1 小时 | `qwen3.5-omni-plus` / `-flash` |
| 向量维度 | 512（默认） | `text-embedding-v4` |
| 向量输入长度 | 8K Token | `text-embedding-v4` |
| 流式要求 | `stream=True`（强制） | Qwen-Omni 系列 |

## 使用方式

### 直接调用模型

短视频分析、公文写作、文本生成、审校等场景可直接走 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，传入视频 URL / 文本与 Prompt。若原全妙接口封装了固定输出格式（标签、摘要、时间戳、错误位置等），在新接口上用系统 Prompt + JSON Mode 复刻输出 Schema 即可保持下游兼容。

### 长视频库检索

1. 视频上传至 OSS；
2. 在百炼知识库创建「音视频搜索」类型知识库；
3. 配置 ASR 转写与向量模型；
4. 通过 `Retrieve` API 做片段召回，再交由 `qwen3.7-plus` 生成答案。

### 自建组合链路

- **新闻聚合**：模型联网搜索抓取热点后摘要；也可用 OpenSearch / Elasticsearch 自建索引，或 RSS 聚合器（FreshRSS）+ Scrapy 抓取后交大模型改写。
- **PPT**：模型产出大纲与每页文案，万相生成配图，前端用 `pptxgenjs` 或 `python-pptx` 渲染为 PPTX。
- **审校**：PDF/图片稿件先经 DocMind 解析，再由模型审校；涉政、暴恐、色情等安全维度单独调用内容安全服务。

## 限制与注意事项

- Qwen-Omni 系列必须开启 `stream=True`，非流式调用会失败。
- 视频的视觉信息与音频信息**分开计费**，长视频调用前需评估成本。
- Omni 系列的视频时长上限（1 小时）低于纯视觉模型（2 小时），需要同时理解人声/音效时要权衡切分策略。
- 迁移后的能力多为「模型 + 自建编排」，原全妙 API 的托管式输出格式、频道分类、自定义词库/规则库/可信信源等配置需自行实现。
- 各场景均存在同生态替代（OpenSearch 检索增强版、通义效率、WPS AI、钉钉 AI 助理等）与开源方案，选型时按业务约束评估，不必强绑定单一链路。

更细的接口定义与商品级说明，参见[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)下的开发文档与各子产品页面。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


