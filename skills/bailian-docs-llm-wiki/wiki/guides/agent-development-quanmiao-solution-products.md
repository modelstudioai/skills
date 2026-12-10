# agent development quanmiao solution products

全妙（Quanmiao）解决方案类产品是百炼应用广场中的一组官方场景化应用，覆盖搜索/RAG、视频理解、公文写作、新闻聚合、文本创作、AI PPT 与智能审校等能力。当前官方指引以"按商品类型迁移到百炼基础模型 + 平台组件"为主线，开发者可用通义千问系列模型、百炼知识库、DocMind 等自行组装等价链路。本页汇总各商品的替代方案、关键参数与调用注意事项，便于评估迁移成本。

## 产品清单与文档入口

[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 给出的子文档结构如下：

| 子文档 | 覆盖内容 |
| --- | --- |
| 全妙商品迁移方案建议 | 各计费商品到百炼模型/组件的替代映射 |
| 妙笔、妙策和审校 | 写作、策划、审校类应用使用说明 |
| 妙搜和妙读 | 搜索与阅读类应用使用说明 |
| 开发文档 | 全妙 API 接入说明 |

> **注意**：目录页仍将妙笔、妙搜、妙读等作为在售官方应用列出，而 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) 已按"原能力定位 + 推荐替代"的口径描述这些商品，暗示其处于收敛/迁移阶段。接入前请以控制台商品上下架状态与计费页为准，不要基于目录页直接选型。

## 商品到替代方案的映射

下表整理自迁移建议文档，商品 code 为原计费项标识。

| 原商品（code） | 推荐替代 | 备选 |
| --- | --- | --- |
| 全妙 API（`miaosou_postpaid`）搜索/RAG/多模态 | 百炼知识库 + 通义千问模型 | OpenSearch 检索增强版、Elasticsearch 托管集群自建检索链路 |
| 视频理解（`video_postpaid`） | qwen3.7-plus / qwen3.6-flash；音视频同理解用 qwen3.5-omni-plus/flash；长视频用知识库"音视频搜索" | 视觉智能开放平台视频分析 |
| 公文助手（`documenttools_postpaid`） | qwen3.7-plus / qwen3.6-plus + 系统 Prompt 锁定格式与术语 | WPS AI 公文、钉钉 AI 助理、通义效率 |
| 新闻聚合（`newshotlist_postpaid`） | qwen3.7-plus / qwen3.6-plus + 联网搜索内置工具 | 第三方热榜 API、RSS 聚合器（FreshRSS）+ Scrapy + 大模型摘要 |
| 妙笔（`miaobi`） | qwen3.7-plus / qwen3.7-max；成本优化用 qwen3.6-plus / qwen3.6-flash | 通义效率、钉钉 AI 助理、WPS AI |
| AIPPT（`pptgeneration_mixpaid`） | Vibe PPT 方案：qwen3.6-plus/3.7-plus 生成大纲 + wan2.7-image-pro 配图 | pptxgenjs / python-pptx 自渲染；通义效率 PPT、WPS AI PPT |
| 智能审校 | qwen3.7-plus / qwen3.6-plus + Prompt/JSON Mode；合规串联阿里云内容安全（Green） | pycorrector、ERNIE-CSC、MacBERT-CSC 做错别字层，再由大模型做语义审核 |

> **注意**：迁移文档未覆盖目录页中的"妙策"与"妙读"两个商品的替代映射，这部分能力需自行用通用文本生成（qwen3.7-plus）或知识库 RAG 链路复刻。

## RAG 链路组件与关键参数

搜索/RAG 场景的推荐组件拆分（详见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) 第 1 节）：

| 环节 | 组件/模型 | 关键参数 |
| --- | --- | --- |
| 文档解析 | 阿里云文档智能 DocMind | PDF/图片/表格 → Markdown/结构化数据，输出语义分块 |
| 文本向量 | text-embedding-v4 | 默认 512 维，支持 8K Token |
| 图文/多模态向量 | qwen3-vl-embedding / tongyi-embedding-vision-plus | 图文混合检索、跨模态搜索 |
| 重排序 | qwen3-rerank / gte-rerank-v2 | 对向量召回 Top-N 精排 |
| 生成 | qwen3.7-plus / qwen3.6-plus | 1M 上下文，支持 Function Call、JSON 输出 |
| 托管 | 百炼知识库（RAG Knowledge Base） | 文档/音视频类型知识库 |

视频理解相关约束：

- qwen3.7-plus / qwen3.6-flash：单视频最长 **2 小时 / 2GB**，1M 上下文。
- qwen3.5-omni-plus / qwen3.5-omni-flash：支持文本+图片+音频+视频组合输入，视频最长 **1 小时**。

## 使用方式

**单视频分析**：直接调用 qwen3.7-plus 或 qwen3.6-flash 的 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，在消息中传入视频 URL 与 Prompt。

**长视频库检索**：
1. 视频上传至 OSS；
2. 在百炼知识库创建"音视频搜索"类型知识库；
3. 配置 ASR 转写与向量模型（平台自动做帧提取、剧情解析）；
4. 调用 `Retrieve` API 召回片段，再交给 qwen3.7-plus 生成答案。

**输出格式复刻**：原全妙接口若封装了固定输出（标签、摘要、时间戳、审校错误位置等），在新链路上用系统 Prompt + JSON Mode 定义并约束同一 Schema。智能审校建议返回 `错误位置 / 原文 / 建议修改 / 依据` 四元组。

**审校分层**：文本纠错与语义合规交给大模型；涉政、暴恐、色情、违禁、隐私等硬性合规判定单独调用内容安全（Green），或与大模型串联；PDF/图片稿件先用 DocMind 解析，图片内容可直接走视觉模型或内容安全。

## 限制与注意事项

- **Qwen-Omni 系列必须 `stream=True`**，非流式调用会失败。
- 视频的视觉信息与音频信息**分开计费**，长视频调用前先估算成本；成本敏感场景优先 qwen3.6-flash。
- 原全妙商品的自定义词库、规则库、可信信源等配置能力，在"模型 + Prompt"自建方案中没有等价托管项，需自行实现规则前置/后置过滤。
- 联网搜索、内容安全、DocMind、OSS 等均为独立计费产品，迁移后的总成本不等于单一模型调用成本。
- 表中模型版本号（如 qwen3.7-plus、wan2.7-image-pro）随平台迭代变化，实际可用型号与限流以百炼控制台模型列表为准。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


