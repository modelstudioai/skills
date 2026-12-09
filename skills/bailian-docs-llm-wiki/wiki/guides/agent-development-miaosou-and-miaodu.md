# agent development miaosou and miaodu

妙搜和妙读是百炼平台全妙解决方案中的两款智能检索与文档处理产品。妙搜基于 multi-agent 架构提供多模态搜索能力，支持问答式搜索和纯搜索两种模式；妙读则提供文档生成、抽取和问答类 PaaS 接口服务。两者均按模型 Token 消耗计费，开发者可通过 API 或控制台接入使用。

## 支持的模型与功能

### 妙搜

妙搜是一款多模态搜索产品，能够对接多源异构数据库（文档、富文本、图片、视频、URL 等），支持向量化检索和多类型召回逻辑。核心功能包括：

- **问答式搜索**：大模型自主决策筛选相关资料并总结，提供答案及参考来源，支持深度追问。
- **纯搜索**：面向庞大媒资库的全面检索，支持对结果进行聚类、原文回答、时间线总结、新闻要素抽取等加工。

详细功能说明参见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)。

### 妙读

妙读线上仅提供 PaaS 接口调用，覆盖生成类、抽取类、问答类三种接口类型，通过 `ModelName` 字段指定模型。

### 可选模型

| 模型 | 标识 | 说明 |
|------|------|------|
| 全妙-max | `quanmiao-max` | 默认模型，支持思考/非思考模式 |
| 全妙-plus | `quanmiao-plus` | 轻量模型，支持思考/非思考模式 |

> **注意**：[计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) 中妙读计费表格将模型标识写为 `quanmiao-Plus`（大写 P），而正文描述为 `quanmiao-plus`（小写 p）。实际调用时请以 API 文档中的字段值为准，建议统一使用小写 `quanmiao-plus`。

## 关键参数

### 问答式搜索配置项

| 参数 | 可选值 | 说明 |
|------|--------|------|
| 搜索类型 | 通用（默认）、深度、研究、自动 | 控制问题改写与资料召回深度 |
| 搜索范围 | 互联网搜索、方寸搜索、自定义数据源（可多选） | 指定信源 |
| 回答形式 | 总结生成答案、用原文语句回答、按时间线总结 | 控制输出格式 |
| 时间范围 | 最近7天/1个月/2个月/6个月/1年/自定义 | 过滤资料时效 |
| 模型选择 | quanmiao-max（默认）、quanmiao-plus 及对应思考模型 | — |
| 回答模态 | 文档、图片、视频、音频（可多选） | 期望返回的内容类型 |

### 纯搜索配置项

纯搜索与问答式搜索类似，但不包含"搜索类型"和"回答形式"选项，且模型选择不支持思考模型。支持上传图片和文档作为查询输入。

### 妙读接口参数

调用时通过 `ModelName` 字段指定 `quanmiao-max` 或 `quanmiao-plus`，系统按实际 Token 消耗计费。

## 计费说明

根据 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)，计费分为在线和离线两部分：

### 在线计费（妙搜 & 妙读共用）

| 模型 | 单价 |
|------|------|
| quanmiao-max | 0.06 元/千 Token |
| quanmiao-plus | 0.002 元/千 Token |

### 离线计费（仅妙搜）

| 计费项 | 单价 | 是否必选 |
|--------|------|----------|
| 索引存储-性能优先 | 0.0118 元/小时·GB | 二选一（≥1TB 推荐） |
| 索引存储-成本优先 | 0.0066 元/小时·GB | 二选一（<1TB 推荐） |
| 多模态文件存储 | 0.0003 元/小时·GB | 涉及视频时必选 |
| 文件格式转换与处理（ASR） | 1.20 元/小时 | 需音视频转写时选择 |
| 向量构建（quanmiao-clip） | 0.0004 元/千 Token | 必选 |

> **注意**：如果仅有文本知识库且已存放在阿里云 OSS 或其他支持读取的云上，多模态文件存储可不选；但知识库涉及视频时此项必选，因为构建索引时抽帧会自动存储于此。

## 使用方式

### 开通与入口

1. 前往 [全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 开通所需产品（妙搜/妙读）。
2. 通过百炼 [应用广场](https://bailian.console.aliyun.com/#/app-market/solution) 进入全妙产详页，点击妙搜卡片进入控制台。

### API 调用

- **妙搜**：提供数据源管理接口和智能搜索接口，详见 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) 中列出的接口文档链接。
- **妙读**：通过获取文档信息等 PaaS 接口调用，支持生成、抽取、问答三类操作。

### 数据源接入（妙搜）

妙搜支持四种数据源接入方式：

1. **手动创建**：分组上传文件（文本、图片、视频）。
2. **授权 OSS 对接**：直接对接阿里云 OSS 存储桶。
3. **视频理解 Agent 引入**：通过影视传媒视频理解 Agent 深度解析视频，将分析结果作为元数据源导入。
4. **API 引入**：配置外部 API 数据源接入。

数据源支持多路元数据与标签管理，标签和 meta 信息均参与搜索链路。meta 信息目前仅支持通过 `CreateDataset` 接口上传。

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

- 每个 UID 可上传文档总数不超过 **100 万条**。
- 如需超出上述限制，可联系产研团队调整。

### 其他注意事项

- 妙搜采用后付费模式，基于实际调用模型消耗的输入和输出总 Token 数计费。
- 妙读线上**不提供 SaaS 控制台**，仅支持 PaaS 接口调用。
- 索引存储方案需根据知识库体量和并发用户数选择：≥1TB 且高并发选性能优先，<1TB 且低并发选成本优先。
- 账单可通过阿里云 [费用中心](https://usercenter2.aliyun.com/finance/expense-report/expense-detail) 查询。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


