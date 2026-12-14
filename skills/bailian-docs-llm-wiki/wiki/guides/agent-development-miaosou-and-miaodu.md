# agent development miaosou and miaodu

妙搜（Miaosou）和妙读（Miaodu）是阿里云百炼平台全妙解决方案中的核心组件，分别提供基于 Multi-Agent 架构的多模态智能搜索与文档深度解析能力。开发者可通过 API 或控制台接入，实现从多源异构数据检索、问答生成到文档信息抽取的全链路智能化处理。

## 1. 功能概述与支持模型

### 妙搜 (Miaosou)
妙搜是一款支持多模态（文本、图片、视频、音频）的搜索产品，主要包含两种模式：
*   **问答式搜索**：大模型自主决策筛选资料并总结答案，支持通用、深度、研究及自动四种搜索策略。
*   **纯搜索**：针对庞大媒资库进行检索，支持聚类、时间线总结、新闻要素抽取等后处理功能。

**支持的模型：**
在在线计费中，用户可选择以下模型进行推理：
*   `quanmiao-max`（思考/非思考）
*   `quanmiao-Plus`（思考/非思考）

### 妙读 (Miaodu)
妙读主要提供 PaaS 接口调用，用于文档信息的获取、生成、抽取和问答。
**支持的模型：**
通过 `ModelName` 字段指定：
*   `quanmiao-max`
*   `quanmiao-plus`

> **注意**：根据 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)，妙读目前线上仅提供 PaaS 接口调用，无独立 SaaS 控制台入口，需直接集成 API。

## 2. 关键参数与配置

### 搜索配置项
在调用妙搜 API 或通过控制台配置时，主要涉及以下参数：

| 参数类别 | 选项/说明 |
| :--- | :--- |
| **搜索类型** | 通用（默认）、深度、研究、自动 |
| **搜索范围** | 互联网搜索、方寸搜索、自定义数据源（可多选） |
| **回答形式** | 总结生成答案、用原文语句回答、按时间线总结 |
| **时间范围** | 最近7天、1个月、2个月、6个月、1年、自定义 |
| **回答模态** | 文档、图片、视频、音频（可多选） |
| **模型选择** | 全妙-max（默认）、全妙-plus |

### 数据源管理
妙搜支持四种方式引入数据源，详见 [妙搜使用指南](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)：
1.  **手动创建**：支持上传 HTML, PDF, Word, Excel, CSV, 图片, 音频, 视频。
2.  **授权 OSS 对接**：直接读取阿里云 OSS 中的数据。
3.  **视频理解 Agent 引入**：将影视传媒视频理解 Agent 的分析结果作为元数据导入。
4.  **API 引入**：通过外部 API 动态接入数据源。

**元数据与标签支持：**
*   所有数据源均支持维护 Meta 信息和标签，这些字段参与检索链路。
*   视频类数据额外支持 ASR 转录文本和视频理解解析结果作为 Meta 信息。

## 3. 使用方式

### 开通与访问
1.  **开通服务**：点击 [全妙智能检索生成应用后付费API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 页面，选择开通“妙搜”或“妙读”。
2.  **控制台入口**：前往阿里云百炼 [应用广场](https://bailian.console.aliyun.com/#/app-market/solution)，找到“全妙”应用卡片进入产详页，点击“妙搜”即可跳转至控制台。
3.  **API 调用**：
    *   妙搜接口参考：[妙搜-智能搜索](../ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search/api-aimiaobi-2023-08-01-runsearchgeneration.md)
    *   妙读接口参考：[获取文档信息](../ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class/api-aimiaobi-2023-08-01-getdocinfo.md)

### 最佳实践
建议参考官方提供的 [妙搜API最佳实践](../ai-quan-miao-development-document/miaobi-and-miaoce-best-practices/best-practices-for-miaosou-api.md) 和 [妙读最佳实践](../ai-quan-miao-development-document/miaobi-and-miaoce-best-practices/miaodu-best-practices.md) 进行集成开发。

## 4. 限制与注意事项

### 文件上传限制
妙搜对单个 UID 下的文档总数及单文件大小有严格限制，超出需联系产研调整：
*   **总数量**：每个 UID 不超过 100 万条文档。
*   **单文件大小上限**：
    *   HTML / Word / Excel: ≤ 20 MB
    *   PDF: ≤ 50 MB
    *   CSV: ≤ 15 MB
    *   图片: ≤ 40 MB
    *   音频: ≤ 100 MB
    *   视频: ≤ 2 GB

### 计费模式差异
*   **妙搜**：分为**在线**（Token 消耗）和**离线**（存储、索引构建、预处理）两部分计费。
    *   在线：`quanmiao-max` 0.06元/千Token；`quanmiao-Plus` 0.002元/千Token。
    *   离线：包括索引存储（性能优先/成本优先）、多模态文件存储、向量构建（`quanmiao-clip`）等费用。若仅使用文本且存于 OSS，可不选多模态文件存储；若涉及视频，必选该项以存储抽帧数据。
*   **妙读**：统一按接口调用消耗的 Token 计费，模型单价同妙搜在线部分。

> **注意**：关于“多模态文件存储”的选择，[计费说明](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) 明确指出：如果知识库仅含文本且存放在阿里云 OSS 或其他支持读取的云上，此项可不选；但如果知识库涉及视频，此项为**必选**，因为构建索引时会自动抽帧并存储于此产生费用。开发者在设计架构时需特别注意此隐性成本。

## 来源文档

- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


