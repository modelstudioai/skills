# agent development quanmiao solution products

全妙解决方案类产品正逐步向百炼平台的标准模型与组件迁移，开发者需根据具体业务场景（如搜索、视频理解、写作等）选择对应的替代方案。本文档梳理了各模块的推荐替代产品、关键参数及迁移路径，旨在帮助开发者平滑过渡至基于通义千问系列模型和百炼知识库的新架构。

### 1. 搜索与 RAG (原 `miaosou_postpaid`)

针对原有的搜索、RAG 及多模态 API 能力，建议采用“百炼知识库 + 通义千问模型”的组合方案。该方案通过解耦文档解析、向量检索、重排序与生成环节，提供更灵活的定制能力。

*   **核心组件替代**：
    *   **文档解析**：使用阿里云文档智能（DocMind）将 PDF/图片解析为结构化数据。
    *   **向量模型**：文本推荐使用 `text-embedding-v4`（默认 512 维，支持 8K Token）；图文混合检索推荐使用 `qwen3-vl-embedding` 或 `tongyi-embedding-vision-plus`。
    *   **重排序**：引入 `qwen3-rerank` 或 `gte-rerank-v2` 对召回结果精排以提升准确率。
    *   **生成模型**：最终答案生成推荐使用 `qwen3.7-plus` 或 `qwen3.6-plus`，支持 1M 上下文及 Function Call。
*   **其他方案**：同生态内可结合阿里云 OpenSearch 检索增强版或 Elasticsearch 托管集群自建链路。

详细迁移映射关系请参考 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 中的子文档指引。

### 2. 视频理解与分析 (原 `video_postpaid`)

视频理解服务已整合至百炼的多模态模型体系中，开发者可根据成本敏感度和输入类型选择合适的模型。

*   **模型选型建议**：
    *   **通用视频理解**：首选 `qwen3.7-plus`，支持文本+图像+视频输入，单视频最长 2 小时 / 2GB，具备 1M 上下文窗口。
    *   **成本优化型**：若对效果要求略低但需控制成本，可选择 `qwen3.6-flash`，同样支持长视频输入。
    *   **音视频联合理解**：需同时处理人声/音效时，使用 `qwen3.5-omni-plus` 或 `qwen3.5-omni-flash`，注意此类模型要求设置 `stream=True`。
*   **迁移路径**：
    1.  **短视频分析**：直接调用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，传入视频 URL 与 Prompt。
    2.  **长视频库检索**：上传视频至 OSS -> 在百炼创建“音视频搜索”知识库 -> 配置 ASR 与向量模型 -> 通过 `Retrieve` API 召回片段 -> 使用 `qwen3.7-plus` 生成答案。
    3.  **格式复刻**：若原接口有固定输出 Schema，可通过 Prompt Engineering + JSON Mode 在新接口上实现。

> **注意**：Qwen-Omni 系列模型的视频视觉信息与音频信息分开计费，调用前务必评估长视频的综合成本。此外，部分旧文档可能未提及 Omni 系列的[流式输出](../concepts/streaming-output.md)强制要求，请以最新开发文档为准，详见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

### 3. 文本生成与公文写作 (原 `documenttools_postpaid`, `miaobi`)

通用的文本生成、营销文案及公文写作能力，主要依赖通义千问大模型的原生能力配合 Prompt 工程实现。

*   **高性能场景**：对于长文创作、复杂推理及代码生成，推荐使用 `qwen3.7-plus` 或 `qwen3.7-max`。
*   **高并发/成本敏感场景**：推荐使用 `qwen3.6-plus` 或 `qwen3.6-flash`，以平衡效果与响应速度。
*   **公文特定需求**：通过系统 Prompt 锁定公文格式、风格与术语，即可替代原有的专用公文助手工具。

### 4. PPT 自动生成 (原 `pptgeneration_mixpaid`)

AIPPT 服务的迁移方案侧重于“内容生成 + 素材生成 + 前端渲染”的分层架构。

*   **大纲与文案**：使用 `qwen3.6-plus` 或 `qwen3.7-plus` 根据主题生成结构化大纲及每页文案。
*   **配图生成**：集成 `wan2.7-image-pro`（通义万相）根据页面语义生成贴合主题的图片素材。
*   **渲染实现**：若需完全自定义版式，建议使用前端库（如 `pptxgenjs`）或 Python 库（`python-pptx`）将模型输出的结构化数据渲染为 PPTX 文件。

### 5. 新闻聚合与智能审校

*   **新闻聚合 (原 `newshotlist_postpaid`)**：
    不再依赖固定的热榜接口，而是利用 `qwen3.7-plus` 的联网搜索内置工具抓取热点，或通过第三方 API（如微博、百度热搜）获取原始数据后，由大模型进行摘要聚合与播报单生成。开源方案可结合 RSS 聚合器与 Scrapy 爬虫框架。
*   **智能审校**：
    推荐组合使用“百炼智能审校 API”与“通义千问自建”。
    *   **基础纠错与合规**：使用 `qwen3.7-plus` 配合系统 Prompt 定义审校维度，通过 JSON Mode 返回错误位置与建议。
    *   **安全审核**：涉政、暴恐等严格合规场景，建议串联阿里云内容安全（Green）服务。
    *   **多模态稿件**：PDF/图片类稿件先经 DocMind 解析，再交由 `qwen3.5-omni-plus` 或视觉模型处理。

更多关于妙笔、妙策、审校以及妙搜、妙读的具体功能细节，请查阅 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 下的相关子章节。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


