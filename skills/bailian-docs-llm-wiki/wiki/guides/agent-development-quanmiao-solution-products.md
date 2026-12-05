# agent development quanmiao solution products

全妙解决方案类产品是百炼平台官方应用库中的一组预置 Agent 能力，涵盖搜索/RAG、视频理解、公文写作、新闻聚合、文本生成（妙笔）、PPT 生成和智能审校等场景。随着平台模型能力升级，部分全妙 API 已提供基于通义千问系列模型的替代迁移方案，开发者可根据业务需求选择直接使用官方应用或自建链路。

## 产品矩阵概览

根据 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)，全妙解决方案包含以下子产品：

| 产品 | API 标识 | 核心能力 |
|------|----------|----------|
| 妙搜 / 妙读 | `miaosou_postpaid` | 搜索、RAG、多模态检索 |
| 视频理解 | `video_postpaid` | 视频分析与理解 |
| 公文助手 | `documenttools_postpaid` | 公文写作辅助 |
| 新闻聚合 | `newshotlist_postpaid` | 热点聚合与播报单生成 |
| 妙笔 | `miaobi` | 通用文本生成与创意写作 |
| AIPPT | `pptgeneration_mixpaid` | AI 自动生成 PPT |
| 智能审校 | — | 文稿内容审查校对 |

此外还有妙策等产品，详见 [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) 及 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md)。

## 推荐替代模型与组件

根据 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)，各场景推荐的模型选型如下：

### 搜索 / RAG 场景

| 组件 | 推荐模型/产品 | 关键参数 |
|------|--------------|----------|
| 文档解析 | 阿里云文档智能（DocMind） | PDF/图片/表格 → Markdown/结构化数据 |
| 文本向量 | `text-embedding-v4` | 512 维，8K Token |
| 多模态向量 | `qwen3-vl-embedding` / `tongyi-embedding-vision-plus` | 图文混合检索 |
| 重排序 | `qwen3-rerank` / `gte-rerank-v2` | Top-N 精排 |
| 生成模型 | `qwen3.7-plus` / `qwen3.6-plus` | 1M 上下文，Function Call，JSON 输出 |
| 知识库托管 | 百炼知识库（RAG Knowledge Base） | — |

### 视频理解场景

| 场景 | 推荐模型 | 限制 |
|------|----------|------|
| 通用视频理解 | `qwen3.7-plus` | 单视频最长 2 小时 / 2GB，1M 上下文 |
| 成本敏感型 | `qwen3.6-flash` | 同上，效果略降 |
| 视频+音频同时理解 | `qwen3.5-omni-plus` / `qwen3.5-omni-flash` | 最长 1 小时视频 |
| 长视频检索/问答 | 百炼知识库（音视频搜索） | ASR + 帧提取 + 向量化检索 |

### 文本生成 / 写作场景

- **高质量**：`qwen3.7-plus` / `qwen3.7-max`，适合长文、创意、复杂推理
- **高并发/成本优化**：`qwen3.6-plus` / `qwen3.6-flash`

### PPT 生成场景

- 大纲生成：`qwen3.6-plus` / `qwen3.7-plus`
- 配图生成：`wan2.7-image-pro`（通义万相）
- 渲染：`pptxgenjs`（前端）/ `python-pptx`（后端）

### 智能审校场景

- 文本纠错/合规：`qwen3.7-plus` + Prompt 工程 + JSON Mode
- 安全合规审核：阿里云内容安全（Green）
- 文档/图片输入：DocMind + `qwen3.5-omni-plus`

## 使用方式

### 直接调用模型（OpenAI 兼容接口）

短视频分析、公文写作、新闻聚合等场景可直接通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用通义千问模型，传入对应 Prompt 即可。示例流程：

1. 构造系统 Prompt 锁定输出格式（如公文风格、审校维度）
2. 启用 JSON Mode 获取结构化输出
3. 对于视频场景，传入视频 URL 作为多模态输入

### 长视频库检索链路

1. 将视频上传至 OSS
2. 在百炼知识库创建"音视频搜索"类型知识库
3. 配置 ASR 转写与向量模型
4. 通过 `Retrieve` API 做片段召回
5. 用 `qwen3.7-plus` 生成最终答案

### 自建 RAG 链路

可配合阿里云 OpenSearch 检索增强版或 Elasticsearch 托管集群，搭配 `text-embedding-v4` + `qwen3-rerank` + 生成模型构建完整检索增强链路。

## 限制与注意事项

> **注意**：Qwen-Omni 系列（`qwen3.5-omni-plus` / `qwen3.5-omni-flash`）要求必须设置 `stream=True`，不支持非流式调用。

- **视频时长差异**：`qwen3.7-plus` / `qwen3.6-flash` 支持最长 2 小时视频，而 Omni 系列仅支持 1 小时，选型时需注意。
- **计费**：视频中视觉信息与音频信息分开计费，长视频调用前需评估成本。
- **输出格式复刻**：若原全妙接口封装了固定输出格式（标签、摘要、时间戳等），迁移后需通过 Prompt + JSON Mode 自行定义输出 Schema。
- **安全合规**：智能审校场景中，涉政/暴恐/色情等硬合规审核建议串联阿里云内容安全服务，不要仅依赖大模型判断。

## 开发文档入口

完整的 API 接入与开发指南参见 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md)。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)


