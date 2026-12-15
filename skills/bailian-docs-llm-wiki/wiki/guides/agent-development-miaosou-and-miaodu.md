# agent development miaosou and miaodu

妙搜（Miaosou）和妙读（Miaodu）是全妙解决方案中的核心组件，分别提供基于 Multi-Agent 架构的多模态智能搜索与文档深度解析能力。开发者可通过 API 或控制台接入，实现从多源异构数据检索、问答生成到文档信息抽取的全链路智能化处理。本文档汇总了这两款产品的功能特性、计费模式及关键使用限制。

## 核心功能与支持模型

### 妙搜 (Miaosou)
妙搜是一款支持多模态（文本、图片、视频、音频）的搜索产品，主要包含两种搜索模式：
*   **问答式搜索**：大模型自主决策筛选资料并总结答案，支持通用、深度、研究及自动四种策略。
*   **纯搜索**：针对庞大媒资库进行检索，支持聚类、时间线总结、新闻要素抽取等后处理。

**支持的模型：**
在在线计费中，用户可选择以下模型进行推理：
*   `quanmiao-max`（思考/非思考）
*   `quanmiao-Plus`（思考/非思考）

### 妙读 (Miaodu)
妙读主要提供 PaaS 接口调用，用于文档信息的获取、生成、抽取和问答。
**支持的模型：**
通过 `ModelName` 字段指定，目前支持：
*   `quanmiao-max`
*   `quanmiao-plus`

> **注意**：根据 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)，妙读线上仅提供 PaaS 接口调用，而妙搜同时提供 SaaS 控制台和 API 两种使用方式。

## 计费模式与关键参数

两款产品的计费逻辑存在显著差异，开发者需根据业务场景选择合适的计费项。

### 1. 妙搜计费结构
妙搜分为**在线**和**离线**两部分计费：

| 类型 | 计费项 | 价格参考 | 说明 |
| :--- | :--- | :--- | :--- |
| **在线** | Token 消耗 | Max: 0.06元/千Token<br>Plus: 0.002元/千Token | 基于问答式搜索或纯搜索消耗的输入输出总 Token 数。 |
| **离线** | 索引存储 | 性能优先: 0.0118元/小时*GB<br>成本优先: 0.0066元/小时*GB | **必选**。知识库体量≥1TB或高并发建议选性能优先；<1TB且低并发建议选成本优先。 |
| **离线** | 向量构建 | 0.0004元/千Token | **必选**。对文本及多模态文件进行 Embedding 处理。 |
| **离线** | 多模态文件存储 | 0.0003元/小时*GB | **可选**。若仅文本且存于 OSS 可不选；涉及视频抽帧则必选。 |
| **离线** | 格式转换与处理 | 1.20元/小时 | **可选**。若需对音视频做 ASR 转写并参与检索则需选择。 |

详细计费规则请参见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

### 2. 妙读计费结构
妙读统一按接口调用消耗的 Token 计费，无独立的离线存储费用（依赖底层资源）。
*   `quanmiao-max`: 0.06元/千Token
*   `quanmiao-Plus`: 0.002元/千Token

## 使用方式与数据源管理

### 开通与入口
1.  **开通服务**：访问阿里云百炼平台，点击[全妙智能检索生成应用后付费API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn)开通妙搜或妙读。
2.  **控制台入口**：前往百炼[应用广场](https://bailian.console.aliyun.com/#/app-market/solution)，进入全妙产详页，点击“妙搜”卡片即可进入控制台。

### 数据源配置（妙搜）
妙搜支持四种方式引入数据源，详见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)：
1.  **手动创建**：直接上传文件至控制台。
2.  **授权 OSS**：对接阿里云 OSS 存储桶。
3.  **视频理解 Agent**：导入经过深度解析的视频元数据。
4.  **API 引入**：通过自定义 API 接入外部数据源。

**元数据管理**：
支持为不同模态的数据维护标签（Tag）和元数据（Meta）。
*   文本/图片：支持 Key-Value Meta。
*   音频：支持 Key-Value Meta 及 ASR 结果。
*   视频：支持 Key-Value Meta、ASR 及视频理解解析结果。

## 限制与注意事项

在使用妙搜和妙读时，请务必关注以下技术限制，以避免调用失败或产生意外费用。

### 文件上传限制（妙搜）
每个 UID 可上传文档总数不得超过 **100万条**。单文件大小限制如下：
*   HTML / Word / Excel: ≤ 20 MB
*   PDF: ≤ 50 MB
*   CSV: ≤ 15 MB
*   图片: ≤ 40 MB
*   音频: ≤ 100 MB
*   视频: ≤ 2 GB

> **注意**：上述限制为当前线上环境默认值。若业务需求超出此范围，需联系产研团队协助调整。具体限制详情可参考 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) 中的常见问题部分。

### 最佳实践
*   **妙搜**：建议参考官方提供的 [妙搜API最佳实践](../ai-quan-miao-development-document/miaobi-and-miaoce-best-practices/best-practices-for-miaosou-api.md) 进行集成。
*   **妙读**：建议参考 [妙读最佳实践](../ai-quan-miao-development-document/miaobi-and-miaoce-best-practices/miaodu-best-practices.md) 优化文档解析流程。

### 账单查询
所有计费均以后付费形式结算，开发者可通过阿里云控制台的 [账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail) 页面实时监控 Token 消耗及存储费用。

## 来源文档

- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)
- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)


