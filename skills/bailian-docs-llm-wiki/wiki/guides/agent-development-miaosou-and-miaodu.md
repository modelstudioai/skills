# agent development miaosou and miaodu

妙搜和妙读是百炼平台全妙解决方案中的两个核心产品：妙搜基于 multi-agent 架构提供多模态搜索与问答能力，妙读则面向文档理解场景提供生成、抽取和问答类接口。两者均支持 `quanmiao-max` 和 `quanmiao-plus` 两档模型，按实际 Token 消耗后付费计费。本文汇总其功能特性、接入方式、计费规则及使用限制，供开发者快速参考。

## 支持的模型与功能

### 妙搜

[妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)是一款多模态搜索产品，支持对接文档、富文本、图片、视频、URL 等多源异构数据，提供两种搜索模式：

- **问答式搜索**：大模型自主筛选相关资料并总结答案，支持深度追问。可配置搜索类型（通用 / 深度 / 研究 / 自动）、搜索范围（互联网 + 自定义数据源）、回答形式（总结生成 / 原文语句 / 时间线）、时间范围及回答模态（文档 / 图片 / 视频 / 音频）。
- **纯搜索**：面向大规模媒资库的检索，检索后可对结果进行聚类、原文回答、时间线总结、新闻要素抽取等加工。

两种模式均支持 `quanmiao-max`（默认）和 `quanmiao-plus`，问答式搜索额外支持对应的思考模型。

### 妙读

妙读仅提供 PaaS 接口调用，覆盖生成类、抽取类、问答类三种接口。通过请求中的 `ModelName` 字段指定模型（`quanmiao-max` 或 `quanmiao-plus`），按实际 Token 消耗计费。详见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

## 关键参数与计费

### 在线计费（Token 消耗）

| 模型 | 单价 |
|---|---|
| quanmiao-max（含思考/非思考） | 0.06 元 / 千 Token |
| quanmiao-plus（含思考/非思考） | 0.002 元 / 千 Token |

妙搜和妙读的在线部分共用上述价格体系。

### 妙搜离线计费项

| 计费项 | 单价 | 是否必选 | 说明 |
|---|---|---|---|
| 索引存储 - 性能优先 | 0.0118 元/小时·GB | 二选一 | 知识库 ≥1TB、高并发场景 |
| 索引存储 - 成本优先 | 0.0066 元/小时·GB | 二选一 | 知识库 <1TB、低并发场景 |
| 多模态文件存储 | 0.0003 元/小时·GB | 可选 | 涉及视频时必选（抽帧自动存入）；纯文本且已存于 OSS 可不选 |
| 文件格式转换与处理 | 1.20 元/小时 | 可选 | 音视频 ASR 转写场景需要 |
| 向量构建（quanmiao-clip） | 0.0004 元/千 Token | 必选 | 文本及多模态文件的 Embedding 处理 |

> **注意**：索引存储为必选项，需在"性能优先"和"成本优先"之间二选一。如果知识库包含视频内容，多模态文件存储也变为事实上的必选项，因为视频抽帧会自动写入该存储并产生费用。

## 使用方式

### 开通与入口

1. 前往[全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 页面，选择开通妙搜或妙读。
2. 妙搜可通过 SaaS 控制台（百炼应用广场 → 全妙 → 妙搜卡片）或直接调用 API 使用；妙读仅支持 API 调用。

### 妙搜数据源接入

根据 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) 产品文档体系，妙搜支持四种数据源接入方式：

1. **手动创建**：在控制台分组上传文本、图片、视频文件。
2. **授权 OSS 对接**：直接对接阿里云 OSS 存储桶，无需重复上传。
3. **视频理解 Agent**：通过影视传媒视频理解 Agent 对视频做深度解析，将分析结果作为元数据源导入妙搜。
4. **API 引入**：通过配置外部 API 接入第三方数据源。

数据源支持多路元数据（meta）与标签管理，meta 信息通过 `CreateDataset` 接口上传，标签和 meta 均参与检索链路。不同模态支持的 meta 类型：

- 文本 / 图片：key-value 标签与 meta
- 音频：key-value + ASR 转写
- 视频：key-value + ASR + 视频理解 Agent 解析结果

### API 调用

- 妙搜 API 分为**数据源管理**和**智能搜索**两组接口。
- 妙读 API 以 `GetDocInfo` 等接口为入口，请求中通过 `ModelName` 指定模型。
- 最佳实践文档可在计费说明页底部找到对应链接。

## 限制与注意事项

### 文件上传限制

| 文件类型 | 大小上限 |
|---|---|
| HTML | 20 MB |
| PDF | 50 MB |
| Word | 20 MB |
| Excel | 20 MB |
| CSV | 15 MB |
| 图片 | 40 MB |
| 音频 | 100 MB |
| 视频 | 2 GB |

每个 UID 可上传文档总数不超过 **100 万条**。如需突破文件大小或数量限制，需联系产研团队调整。

### 其他注意事项

- 妙读线上**不提供 SaaS 控制台**，仅支持 PaaS 接口调用，开发者需自行集成。
- 妙搜的纯搜索模式不支持思考模型，仅问答式搜索支持。
- 离线计费中的"文件格式转换与处理"按小时计费（1.20 元/小时），而非按量计费，长时间开启需注意成本控制。
- 账单可通过阿里云费用中心的[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面查询。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


