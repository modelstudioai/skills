# agent development quanmiao solution products

全妙解决方案类产品是百炼「官方应用」中的一组场景化 API（搜索/RAG、视频理解、公文写作、新闻聚合、文本生成、PPT 生成、智能审校）。当前官方文档已给出按商品类型逐项迁移到百炼基础模型与平台能力的建议方案，开发者应优先按迁移路径自建链路，而非继续依赖原封装 API。本页汇总各商品对应的替代模型、关键参数、调用方式与限制。

## 产品清单与文档入口

[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 中列出的子文档包括：

- 全妙商品迁移方案建议
- 妙笔、妙策和审校
- 妙搜和妙读
- 开发文档（AI 全妙开发文档）

> **注意**：目录页仍将妙笔、妙搜、妙读等作为在售官方应用列出，但 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) 已对全部商品给出「推荐替代」方案，说明这些封装 API 处于迁移/收敛阶段。新项目建议直接基于百炼模型与知识库自建，存量项目按迁移表改造。

## 商品类型与替代方案映射

| 原商品 / 计费标识 | 能力 | 推荐替代 |
| --- | --- | --- |
| 全妙 API `miaosou_postpaid` | 搜索 / RAG / 多模态检索 | 百炼知识库 + DocMind + Embedding/Rerank + 千问生成模型 |
| 视频理解 `video_postpaid` | 视频分析与理解 | qwen3.7-plus / qwen3.6-flash / qwen3.5-omni 系列；长视频用知识库音视频搜索 |
| 公文助手 `documenttools_postpaid` | 公文写作辅助 | qwen3.7-plus / qwen3.6-plus + 系统 Prompt 锁定格式与术语 |
| 新闻聚合 `newshotlist_postpaid` | 热点聚合、热榜播报单 | qwen3.7-plus / qwen3.6-plus + 联网搜索内置工具 |
| 妙笔 `miaobi` | 通用文本生成与写作 | qwen3.7-plus / qwen3.7-max（效果优先）；qwen3.6-plus / qwen3.6-flash（成本优先） |
| AIPPT `pptgeneration_mixpaid` | 主题/大纲生成 PPT | Vibe PPT 方案：千问生成大纲 + wan2.7-image-pro 配图 + pptxgenjs / python-pptx 渲染 |
| 智能审校 | 质量、合规、政敏、图片审核 | 千问 + Prompt/JSON Mode；安全合规串联阿里云内容安全（Green）；DocMind 解析文档 |

## 关键模型与参数

### 检索链路（RAG）

| 环节 | 模型/产品 | 关键参数 |
| --- | --- | --- |
| 文档解析 | 阿里云文档智能 DocMind | PDF/图片/表格 → Markdown/结构化数据，输出语义分块 |
| 文本向量 | text-embedding-v4 | 文档标注默认 512 维，支持 8K Token |
| 多模态向量 | qwen3-vl-embedding / tongyi-embedding-vision-plus | 图文混合检索、跨模态搜索 |
| 重排序 | qwen3-rerank / gte-rerank-v2 | 对向量召回 Top-N 精排 |
| 生成 | qwen3.7-plus / qwen3.6-plus | 1M 上下文，支持 Function Call、JSON 输出 |
| 托管 | 百炼知识库（RAG Knowledge Base） | 分块、索引、召回托管 |

> **注意**：迁移文档标注 text-embedding-v4「默认 512 维」，与常见默认维度配置不一致，接入前请以模型详情页/实际 API 返回的向量长度为准，并保证入库与查询维度一致。

### 视频理解

| 场景 | 模型 | 上限 |
| --- | --- | --- |
| 通用视频理解 | qwen3.7-plus | 单视频 ≤ 2 小时 / 2GB，1M 上下文，支持文本+图像+视频 |
| 成本敏感 | qwen3.6-flash | 同为 2 小时 / 2GB，效果略降 |
| 视频+音频 | qwen3.5-omni-plus / qwen3.5-omni-flash | 文本/图片/音频/视频组合输入，视频 ≤ 1 小时 |
| 长视频库检索 | 百炼知识库（音视频搜索） | ASR + 帧提取 + 剧情解析后向量化 |

> **注意**：2 小时上限仅适用于 qwen3.7-plus / qwen3.6-flash 的纯视觉理解；需要理解人声/音效而选用 Omni 系列时上限降为 1 小时，超过需切片或改走知识库音视频检索。

## 使用方式

### 1. 单视频分析

直接调用 qwen3.7-plus 或 qwen3.6-flash 的 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，在消息中传入视频 URL 与 Prompt。若原 `video_postpaid` 接口返回固定结构（标签、摘要、时间戳），用 Prompt + JSON Mode 复刻同一 Schema，减少下游改造。

### 2. 长视频库检索

1. 视频上传至 OSS；
2. 在百炼知识库创建「音视频搜索」类型知识库；
3. 配置 ASR 转写与向量模型；
4. 调用 `Retrieve` API 召回片段；
5. 将片段交给 qwen3.7-plus 生成答案。

### 3. 写作 / 公文 / 新闻聚合

- 公文与审校：用系统 Prompt 固化格式、风格、术语与审校维度，输出走 JSON Mode（错误位置、原文、建议修改、依据）。
- 新闻聚合：开启模型联网搜索内置工具抓取热点，再做摘要与播报单生成；对数据源可控性要求高时，改用 OpenSearch / Elasticsearch 自建索引，或 RSS（FreshRSS）+ Scrapy 抓取后交由模型改写。

### 4. PPT 生成

千问生成大纲与每页文案 → wan2.7-image-pro 生成配图 → 前端/服务端用 pptxgenjs 或 python-pptx 渲染为 PPTX，版式完全自定义。

### 5. 审校合规链路

文本纠错与语义审核由千问承担；涉政、暴恐、色情、违禁、侮辱、隐私等交由阿里云内容安全（Green）单独调用或与模型串联。PDF/图片稿件先用 DocMind 解析为文本，图片内容可直接走视觉模型或内容安全。

## 限制与注意事项

- **Omni 强制流式**：Qwen-Omni 系列要求 `stream=True`，非流式调用会失败。
- **视频计费拆分**：视频的视觉信息与音频信息分开计费，长视频调用前需先估算成本。
- **上下文与文件大小**：1M 上下文不等于可无限输入视频，仍受 2 小时 / 2GB（Omni 为 1 小时）约束。
- **输出契约迁移**：原封装 API 的固定字段需自行用 Prompt + JSON Mode 重建，建议加 Schema 校验与重试。
- **合规不可仅靠模型**：政敏与安全合规审核建议叠加内容安全（Green），不要只依赖 Prompt。
- **可选替代**：各场景均允许选用其他产品或开源方案，如 OpenSearch 检索增强版、Elasticsearch 托管集群、视觉智能开放平台视频分析，以及 pycorrector / ERNIE-CSC / MacBERT-CSC 等中文纠错工具配合大模型做语义级审核。

迁移逐项细节与「其他可选方案」清单见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)；官方应用入口与妙笔/妙策/审校、妙搜/妙读的子文档索引见 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


