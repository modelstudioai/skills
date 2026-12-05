# agent development quanmiao solution products

全妙解决方案类产品是百炼平台官方应用库中的一组预置智能体服务，涵盖搜索/RAG、视频理解、公文写作、新闻聚合、PPT 生成和智能审校等场景。本文档汇总各产品的能力定位、推荐替代模型与迁移路径，帮助开发者快速完成技术选型与接口对接。

---

## 产品总览

根据 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)，当前全妙系列包含以下子产品：

| 产品 | API 标识 | 核心能力 |
|------|----------|----------|
| 妙搜 / 妙读 | `miaosou_postpaid` | 搜索 / RAG / 多模态检索 |
| 视频理解 | `video_postpaid` | 视频分析与理解 |
| 公文助手 | `documenttools_postpaid` | 公文写作辅助 |
| 新闻聚合 | `newshotlist_postpaid` | 热点聚合与播报单生成 |
| 妙笔 | `miaobi` | 通用文本生成（营销、办公、创意） |
| AIPPT | `pptgeneration_mixpaid` | AI 自动生成 PPT |
| 智能审校 | — | 文稿质量审查、安全合规校对 |

> **注意**：[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 的目录页将"妙笔、妙策和审校"归为一组，但 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) 中未单独列出"妙策"的迁移方案，开发者如需该能力请查阅对应子文档确认最新状态。

---

## 各场景推荐模型与关键参数

### 1. 搜索 / RAG / 多模态（原妙搜）

推荐组合：**百炼知识库 + 通义千问模型**。

| 组件 | 推荐模型 | 关键参数 |
|------|----------|----------|
| 文档解析 | 阿里云文档智能（DocMind） | 输出 Markdown / 结构化语义分块 |
| 文本向量 | `text-embedding-v4` | 512 维，8K Token |
| 图文向量 | `qwen3-vl-embedding` / `tongyi-embedding-vision-plus` | 跨模态检索 |
| 重排序 | `qwen3-rerank` / `gte-rerank-v2` | Top-N 精排 |
| 生成 | `qwen3.7-plus` / `qwen3.6-plus` | 1M 上下文，支持 Function Call、JSON Mode |

备选：阿里云 OpenSearch 检索增强版或 Elasticsearch 托管集群自建检索链路。

### 2. 视频理解

| 场景 | 推荐模型 | 限制 |
|------|----------|------|
| 通用视频理解 | `qwen3.7-plus` | 单视频 ≤ 2h / 2GB，1M 上下文 |
| 成本敏感 | `qwen3.6-flash` | 同上，效果略降 |
| 视频+音频联合理解 | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | 最长 1h 视频 |
| 长视频库检索 | 百炼知识库（音视频搜索类型） | ASR + 帧提取 + 向量化 |

**调用要点：**
- Qwen-Omni 系列必须设置 `stream=True`。
- 视觉信息与音频信息分开计费，长视频需提前评估成本。

### 3. 公文写作 / 妙笔（通用文本生成）

直接调用 `qwen3.7-plus` / `qwen3.7-max`（最强能力）或 `qwen3.6-plus` / `qwen3.6-flash`（高并发成本优化），通过系统 Prompt 锁定格式、风格与术语。

### 4. 新闻聚合

使用 `qwen3.7-plus` / `qwen3.6-plus` 的**联网搜索内置工具**抓取热点并做摘要聚合。也可自建爬虫 + 索引 + 大模型摘要链路（OpenSearch / Elasticsearch / RSS + Scrapy）。

### 5. AIPPT

| 环节 | 推荐方案 |
|------|----------|
| 大纲与文案 | `qwen3.6-plus` / `qwen3.7-plus` |
| 配图 | `wan2.7-image-pro`（通义万相） |
| 渲染 | `pptxgenjs`（前端）/ `python-pptx`（后端） |

### 6. 智能审校

- **文本纠错 / 合规**：`qwen3.7-plus` + Prompt 工程，JSON Mode 返回错误位置、原文、建议修改与依据。
- **安全合规**：串联阿里云内容安全（Green）。
- **文档/图片输入**：DocMind 解析 → `qwen3.5-omni-plus` 审校。
- 开源补充：pycorrector / ERNIE-CSC / MacBERT-CSC 做错别字检查，再由大模型做语义级审核。

---

## 迁移路径（以视频理解为例）

根据 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)，典型迁移步骤如下：

1. **短视频 / 单视频分析**：调用 `qwen3.7-plus` 或 `qwen3.6-flash` 的 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，传入视频 URL + Prompt。
2. **长视频库检索**：
   - 视频上传至 OSS；
   - 在百炼知识库创建"音视频搜索"类型知识库；
   - 配置 ASR 转写与向量模型；
   - 通过 `Retrieve` API 做片段召回，再用生成模型输出答案。
3. **输出格式兼容**：若原接口有固定 Schema（标签、摘要、时间戳），在新接口上通过 Prompt + JSON Mode 复刻。

其他场景（搜索、写作、审校等）的迁移思路类似：用百炼模型原生能力 + Prompt 工程替代原有封装 API，按需叠加知识库或内容安全等组件。

---

## 限制与注意事项

- **Omni 模型强制流式**：`qwen3.5-omni-*` 系列要求 `stream=True`，非流式调用会报错。
- **视频时长差异**：通用视觉模型支持 2h，Omni 系列仅支持 1h，选型时注意区分。
- **计费粒度**：视频的视觉帧与音频分别计费，长视频场景务必预估 token 消耗。
- **模型版本迭代**：文中推荐的模型版本号（如 qwen3.7-plus）可能随平台更新变化，请以百炼控制台实际可用模型列表为准。
- **自定义词库 / 规则库**：智能审校场景支持自定义词库、规则库与可信信源配置，迁移时需重新配置这些业务规则。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


