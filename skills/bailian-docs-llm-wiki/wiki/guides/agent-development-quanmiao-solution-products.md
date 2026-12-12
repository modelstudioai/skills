# agent development quanmiao solution products

全妙解决方案类产品是百炼应用广场中的一组官方轻应用/API（搜索、视频理解、公文写作、新闻聚合、妙笔、AIPPT、智能审校），面向已有业务集成场景提供开箱即用的能力。对于需要自定义链路或原商品不再满足需求的场景，官方给出了以百炼知识库 + 通义千问模型为核心的替代与迁移方案。本页汇总各商品对应的替代模型、关键参数、调用方式与限制，供开发者做技术选型与迁移评估。

## 文档结构

应用目录页 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 下包含四篇子文档：

| 子文档 | 内容 |
| --- | --- |
| 全妙商品迁移方案建议 | 按商品类型给出替代产品/模型与迁移路径 |
| 妙笔、妙策和审校 | 写作与审校类应用说明 |
| 妙搜和妙读 | 搜索与阅读类应用说明 |
| 开发文档 | 全妙系列 API 开发接入说明 |

> **注意**：迁移文档将「妙笔」「智能审校」按待迁移商品处理，但目录页仍保留 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 中的「妙笔、妙策和审校」子文档；同时迁移文档未覆盖「妙策」「妙读」。选型前请以对应子文档中的商品状态为准，避免按已过时的下线假设做迁移。

## 商品与替代模型对照

以下映射来自 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

| 原商品 / 计费标识 | 能力 | 推荐替代 |
| --- | --- | --- |
| 全妙 API `miaosou_postpaid` | 搜索 / RAG / 多模态检索 | 百炼知识库 + DocMind + Embedding/Rerank + 千问生成模型 |
| 视频理解 `video_postpaid` | 视频分析与理解 | qwen3.7-plus / qwen3.6-flash / qwen3.5-omni 系列 / 知识库音视频搜索 |
| 公文助手 `documenttools_postpaid` | 公文写作辅助 | qwen3.7-plus / qwen3.6-plus + 系统 Prompt 锁定格式与术语 |
| 新闻聚合 `newshotlist_postpaid` | 热点聚合、热榜播报单 | qwen3.7-plus / qwen3.6-plus + 联网搜索内置工具 |
| 妙笔 `miaobi` | 通用文本生成与写作 | qwen3.7-plus / qwen3.7-max（效果优先）；qwen3.6-plus / qwen3.6-flash（成本优先） |
| AIPPT `pptgeneration_mixpaid` | 主题/大纲生成 PPT | 千问生成大纲 + wan2.7-image-pro 配图 + pptxgenjs / python-pptx 渲染 |
| 智能审校 | 质量、合规、政敏、专业知识、图片审核 | 千问 + Prompt/JSON Mode；阿里云内容安全（Green）；DocMind + qwen3.5-omni-plus |

### RAG 链路组件

| 环节 | 模型 / 产品 | 说明 |
| --- | --- | --- |
| 文档解析 | 阿里云文档智能 DocMind | PDF/图片/表格 → Markdown/结构化数据，输出语义分块 |
| 文本向量 | text-embedding-v4 | 默认 512 维，支持 8K Token |
| 多模态向量 | qwen3-vl-embedding / tongyi-embedding-vision-plus | 图文混合检索、跨模态搜索 |
| 重排序 | qwen3-rerank / gte-rerank-v2 | 对向量召回 Top-N 精排 |
| 生成 | qwen3.7-plus / qwen3.6-plus | 1M 上下文，支持 Function Call、JSON 输出 |
| 托管 | 百炼知识库（RAG Knowledge Base） | 索引与检索托管 |

同生态替代：OpenSearch 检索增强版、阿里云 Elasticsearch 托管集群 + 千问自建检索链路。

## 关键参数与限制

| 项 | 取值 / 约束 |
| --- | --- |
| text-embedding-v4 维度 | 默认 512 维 |
| text-embedding-v4 输入长度 | 8K Token |
| qwen3.7-plus / qwen3.6-plus 上下文 | 1M |
| 单视频输入（qwen3.7-plus / qwen3.6-flash） | 最长 2 小时 / 2GB |
| 单视频输入（qwen3.5-omni-plus / -flash） | 最长 1 小时 |
| Qwen-Omni 调用方式 | 必须 `stream=True` |
| 视频计费 | 视觉信息与音频信息分开计费 |
| 结构化输出 | JSON Mode（审校、视频标签/摘要/时间戳等固定 Schema 复刻） |

> **注意**：同为「视频理解」场景，qwen3.7-plus/qwen3.6-flash 支持 2 小时视频，而支持音频理解的 qwen3.5-omni 系列上限为 1 小时。若业务同时需要人声/音效理解与超长视频，需先做切片或走知识库音视频检索链路，不能直接按 2 小时上限设计。

## 使用方式

### 1. 搜索 / RAG 迁移

1. 用 DocMind 解析原始文档为 Markdown/结构化分块；
2. 写入百炼知识库，文本用 text-embedding-v4，图文场景用多模态向量模型；
3. 检索后接 qwen3-rerank / gte-rerank-v2 精排；
4. 将召回片段交给 qwen3.7-plus / qwen3.6-plus 生成答案。

### 2. 视频理解迁移

- **短视频 / 单视频分析**：直接调用 qwen3.7-plus 或 qwen3.6-flash 的 OpenAI 兼容接口，传入视频 URL 与 Prompt。
- **长视频库检索**：视频上传 OSS → 在百炼知识库创建「音视频搜索」类型知识库 → 配置 ASR 转写与向量模型 → 通过 `Retrieve` API 做片段召回 → 用 qwen3.7-plus 生成答案。
- **固定输出格式**：原接口若返回标签、摘要、时间戳等固定结构，用 Prompt + JSON Mode 在新接口上复刻 Schema。

### 3. 写作 / 审校 / PPT

- 公文与妙笔类：系统 Prompt 约束体裁、格式、术语，直接调用千问模型；高并发场景改用 qwen3.6-plus / qwen3.6-flash。
- 智能审校：系统 Prompt 定义审校维度，JSON Mode 返回错误位置、原文、建议修改与依据；涉政/暴恐/色情等安全维度串联阿里云内容安全（Green）；PDF/图片稿件先用 DocMind 解析，图片审核走视觉模型或内容安全。
- AIPPT：千问生成大纲与每页文案 → wan2.7-image-pro 生成配图 → 前端 pptxgenjs 或 python-pptx 渲染为 PPTX（需完全自定义版式时）。
- 新闻聚合：千问 + 联网搜索内置工具抓取热点并摘要；或自建爬虫 + 索引（OpenSearch/ES、FreshRSS + Scrapy）+ 大模型改写。

## 注意事项

- 迁移不是等价替换：原轻应用内置的排版、词库、规则库、可信信源等配置需在自建链路中用 Prompt、知识库或外部规则引擎补齐。详见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) 中各商品的「其他可选方案」。
- 长视频调用前务必按视觉/音频分别计费估算成本，成本敏感场景优先 qwen3.6-flash 或先做 ASR + 检索再生成。
- 模型版本号（qwen3.7 / qwen3.6 / qwen3.5-omni、wan2.7-image-pro 等）随平台迭代变化，接入前请在模型列表确认当前可用版本与计费标识。
- 具体 API 入参、鉴权与轻应用调用细节以目录页中的「开发文档」子文档为准，本页仅覆盖选型与迁移路径。

## 来源文档

- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)
- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)


