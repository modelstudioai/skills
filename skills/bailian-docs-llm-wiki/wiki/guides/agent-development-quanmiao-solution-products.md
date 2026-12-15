# agent development quanmiao solution products

全妙解决方案类产品正逐步向百炼平台原生能力迁移，开发者需根据具体业务场景（如搜索、视频理解、写作等）选择对应的替代模型或组件。本文档梳理了各模块的推荐替代方案、关键参数及迁移路径，旨在帮助开发者平滑过渡至基于通义千问系列模型的新架构。

### 1. 核心功能与替代方案映射

针对不同原全妙 API 的功能定位，百炼平台提供了以下主要替代组合：

*   **搜索 / RAG / 多模态 (`miaosou_postpaid`)**
    *   **推荐架构**：百炼知识库 + 通义千问模型。
    *   **关键组件**：使用 `text-embedding-v4` 进行文本向量化，`qwen3-vl-embedding` 处理图文混合检索；生成端推荐使用 `qwen3.7-plus` 或 `qwen3.6-plus`，支持 1M 上下文及 Function Call。
    *   **参考文档**：[全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)

*   **视频理解 (`video_postpaid`)**
    *   **通用场景**：直接调用 `qwen3.7-plus`（支持最长 2 小时/2GB 视频）或成本更低的 `qwen3.6-flash`。
    *   **音视频联合理解**：若需同时分析画面与人声/音效，使用 `qwen3.5-omni-plus` 或 `qwen3.5-omni-flash`。
    *   **长视频库检索**：结合百炼知识库的“音视频搜索”类型，通过 ASR 转写与帧提取实现片段召回。
    *   **参考文档**：[全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)

*   **公文助手与智能审校 (`documenttools_postpaid` / 智能审校)**
    *   **公文写作**：利用 `qwen3.7-plus` 配合系统 Prompt 锁定格式与术语。
    *   **内容审校**：采用“大模型自建 + 阿里云内容安全”组合。使用 `qwen3.7-plus` 进行语义级纠错与合规检查，串联阿里云内容安全（Green）处理涉政、暴恐等硬性安全指标。对于 PDF/图片稿件，先经 DocMind 解析再送入视觉模型或文本模型。
    *   **参考文档**：[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)

*   **其他模块**
    *   **新闻聚合**：建议使用 `qwen3.7-plus` 内置联网搜索工具抓取热点并生成摘要，或对接第三方数据源后由模型改写。
    *   **AIPPT**：推荐“阿里云 Vibe PPT 解决方案 + 百炼模型”，其中大纲由 `qwen3.6-plus` 生成，配图由 `wan2.7-image-pro` 生成，前端可使用 `pptxgenjs` 渲染。

### 2. 关键参数与技术限制

在迁移过程中，开发者需特别注意以下技术参数与计费逻辑：

| 功能模块 | 关键参数/限制 | 说明 |
| :--- | :--- | :--- |
| **向量嵌入** | `text-embedding-v4` | 默认 512 维，支持 8K Token，适合通用 RAG。 |
| **视频输入** | `qwen3.7-plus` | 单视频最长 2 小时 / 2GB，1M 上下文窗口。 |
| **Omni 模型** | `stream=True` | Qwen-Omni 系列要求必须开启流式输出。 |
| **计费模式** | 分离计费 | 视频中的视觉信息与音频信息分开计费，长视频需评估成本。 |
| **输出格式** | JSON Mode | 建议在 Prompt 中定义 Schema，确保返回结构化数据（如审校错误位置、PPT 大纲）。 |

> **注意**：原全妙 API 的部分固定输出格式（如特定标签、时间戳）在新接口中不再内置，需通过 Prompt Engineering 和 JSON Mode 自行复刻输出结构。

### 3. 使用方式与迁移路径

#### 短视频/单视频分析
直接调用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，传入视频 URL 与 Prompt。例如使用 `qwen3.7-plus` 进行内容总结或物体识别。

#### 长视频库检索
1.  将视频上传至 OSS。
2.  在百炼知识库创建“音视频搜索”类型知识库，配置 ASR 转写与向量模型。
3.  通过 `Retrieve` API 召回相关片段。
4.  将召回片段与问题一起发送给 `qwen3.7-plus` 生成最终答案。

#### 智能审校链路
1.  **预处理**：若输入为 PDF/图片，使用阿里云文档智能（DocMind）解析为 Markdown 或结构化文本。
2.  **基础审核**：调用阿里云内容安全（Green）API 过滤明显违规内容。
3.  **深度审校**：将清洗后的文本发送至 `qwen3.7-plus`，通过 System Prompt 定义审校维度（语法、政治敏感、企业规范），要求以 JSON 格式返回修改建议。

### 4. 注意事项与建议

*   **模型选型策略**：对于高并发且对延迟敏感的场景，优先选择 `qwen3.6-flash` 或 `qwen3.5-omni-flash`；对于复杂推理、长文档处理或创意写作，推荐使用 `qwen3.7-plus` 或 `qwen3.7-max`。
*   **生态兼容性**：除百炼原生能力外，同生态内可考虑阿里云 OpenSearch 检索增强版、Elasticsearch 托管集群以及 WPS AI、钉钉 AI 助理等产品作为补充方案。
*   **文档更新**：全妙产品的具体子模块（如妙笔、妙策、妙搜等）的详细开发文档可能分散在不同页面，建议定期查阅 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 获取最新链接指引。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


