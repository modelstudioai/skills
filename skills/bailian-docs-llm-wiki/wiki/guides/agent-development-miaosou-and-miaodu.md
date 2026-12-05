# agent development miaosou and miaodu

妙搜和妙读是百炼平台全妙解决方案中的两个核心产品。妙搜是基于 multi-agent 架构的多模态搜索产品，支持问答式搜索和纯搜索两种模式；妙读则提供文档生成、抽取和问答能力，通过 PaaS 接口调用。两者均按模型 Token 消耗计费，支持 `quanmiao-max` 和 `quanmiao-plus` 两档模型。

## 支持的模型与功能

### 模型选择

| 模型 | 标识 | 单价 |
|------|------|------|
| 全妙-max（思考/非思考） | `quanmiao-max` | 0.06 元/千 Token |
| 全妙-Plus（思考/非思考） | `quanmiao-Plus` | 0.002 元/千 Token |

妙搜的问答式搜索支持上述两档模型及其对应的思考模型；纯搜索仅支持 `quanmiao-max` 和 `quanmiao-plus`（不含思考模型）。妙读通过接口的 `ModelName` 字段指定模型。详见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

### 妙搜功能概览

- **问答式搜索**：大模型自主决策筛选相关资料并总结，支持深度追问。搜索类型包括通用（默认）、深度、研究、自动四种模式。
- **纯搜索**：面向大规模媒资库的检索，检索后可对结果进行聚类、原文回答、时间线总结、新闻要素抽取等加工。
- **多模态支持**：回答模态覆盖文档、图片、视频、音频，支持多选。
- **数据源接入**：支持手动上传、OSS 授权对接、视频理解 Agent 引入、API 引入四种方式。

详细配置说明参见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)。

### 妙读功能概览

妙读线上仅提供 PaaS 接口调用，涵盖生成类、抽取类、问答类三种接口类型。入口为"获取文档信息"API。

## 关键参数

### 妙搜问答式搜索配置项

| 参数 | 可选值 | 说明 |
|------|--------|------|
| 搜索类型 | 通用 / 深度 / 研究 / 自动 | 控制 query 改写与召回策略 |
| 搜索范围 | 互联网搜索、方寸搜索、自定义数据源 | 可多选 |
| 回答形式 | 总结生成答案 / 用原文语句回答 / 按时间线总结 | — |
| 时间范围 | 最近 7 天 / 1 月 / 2 月 / 6 月 / 1 年 / 自定义 | — |
| 模型选择 | quanmiao-max（默认）/ quanmiao-plus 及思考模型 | — |
| 回答模态 | 文档 / 图片 / 视频 / 音频 | 可多选 |

### 妙搜离线计费项

| 计费项 | 单价 | 是否必选 |
|--------|------|----------|
| 索引存储-性能优先 | 0.0118 元/小时·GB | 二选一（必选） |
| 索引存储-成本优先 | 0.0066 元/小时·GB | 二选一（必选） |
| 多模态文件存储 | 0.0003 元/小时·GB | 涉及视频时必选 |
| 文件格式转换与处理（ASR） | 1.20 元/小时 | 需音视频转写时选择 |
| 向量构建（quanmiao-clip） | 0.0004 元/千 Token | 必选 |

> **注意**：索引存储的性能优先方案适用于知识库 ≥1TB 且并发用户多的场景；成本优先适用于 <1TB 且并发少的场景。如果仅有文本知识库且已存放在阿里云 OSS 或其他支持读取的云上，多模态文件存储可不选。

## 使用方式

### 开通与入口

1. 前往[全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 页面，选择开通妙搜或妙读。
2. 妙搜可通过 [SaaS 控制台](https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search&from=bailian#/search_copilot_reference) 或直接调用 API 使用。
3. 妙读仅通过 PaaS 接口调用。

也可从百炼[应用广场](https://bailian.console.aliyun.com/#/app-market/solution)进入全妙产详页，点击对应卡片进入。完整的产品导航结构见 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md)。

### 数据源管理

妙搜支持四种数据源接入方式：

- **手动创建**：分组上传文件（文本、图片、视频），每个 UID 上限 100 万条文档。
- **OSS 对接**：授权阿里云 OSS 作为存储数据源，实现对其数据的搜索与问答。
- **视频理解 Agent**：通过影视传媒视频理解 Agent 对视频做深度解析，将分析结果作为元数据源导入妙搜。
- **API 引入**：配置外部 API 数据源接入。

数据源支持多路元数据与标签管理，标签和 meta 信息均参与搜索链路。meta 信息目前仅支持通过 `CreateDataset` 接口上传。

### 最佳实践

- 妙搜：参考妙搜 API 最佳实践文档。
- 妙读：参考妙读最佳实践文档。

## 限制和注意事项

### 文件上传限制

| 文件类型 | 大小上限 |
|----------|----------|
| HTML | 20 MB |
| PDF | 50 MB |
| Word | 20 MB |
| Excel | 20 MB |
| CSV | 15 MB |
| 图片 | 40 MB |
| 音频 | 100 MB |
| 视频 | 2 GB |

每个 UID 可上传文档总数不超过 100 万条。如需突破限制，可联系产研团队调整。

### 其他注意事项

- 妙搜在线计费基于实际调用模型消耗的输入和输出总 Token 数，采用后付费方式。
- 妙读统一按接口调用消耗的 Token 计费，不区分离线/在线。
- 涉及视频知识库时，多模态文件存储为必选项（抽帧会自动存入并计费）。
- 账单可通过[阿里云费用中心](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)查询。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


