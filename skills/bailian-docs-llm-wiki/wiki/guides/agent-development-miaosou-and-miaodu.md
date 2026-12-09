# agent development miaosou and miaodu

妙搜和妙读是百炼平台全妙解决方案中的两款智能检索与文档处理产品。妙搜基于 multi-agent 架构提供多模态搜索能力，支持问答式搜索和纯搜索两种模式；妙读则专注于文档的生成、抽取和问答处理。两者均通过 API 或控制台使用，按实际消耗的 Token 量后付费计费。

## 支持的模型与功能

### 妙搜

妙搜是一款多模态搜索产品，能够对接多源异构数据库（文档、富文本、图片、视频、URL 等），支持向量化检索和多类型召回逻辑。详见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)。

**搜索模式：**

| 模式 | 说明 |
|------|------|
| 问答式搜索 | 大模型自主筛选相关资料并总结，提供答案及参考来源，支持深度追问 |
| 纯搜索 | 面向庞大媒资库的全面检索，支持聚类、原文回答、时间线总结、新闻要素抽取等后处理 |

**问答式搜索类型配置：**

- **通用（默认）**：直接搜索并总结，适合简单明确的问题
- **深度**：改写和拓展问题，搜索较多资料，适合复杂问题
- **研究**：像人类专家一样拆解步骤，更多资料、全面总结，适合深入研究
- **自动**：根据上下文和问题特点自由切换

**可选模型：** `quanmiao-max`（默认）和 `quanmiao-plus`，均支持思考/非思考模式。

### 妙读

妙读提供生成类、抽取类、问答类接口，通过 `ModelName` 字段指定模型（`quanmiao-max` 或 `quanmiao-plus`）。线上仅提供 PaaS 接口调用方式。

## 关键参数与计费

详细计费规则参见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

### 在线计费（Token 消耗）

| 模型 | 单价 |
|------|------|
| quanmiao-max（思考/非思考） | 0.06 元/千 Token |
| quanmiao-plus（思考/非思考） | 0.002 元/千 Token |

妙搜和妙读共用上述模型定价，按输入+输出总 Token 数计费。

### 离线计费（仅妙搜）

| 计费项 | 单价 | 是否必选 | 说明 |
|--------|------|----------|------|
| 索引存储-性能优先 | 0.0118 元/小时·GB | 二选一 | 知识库 ≥1TB、高并发场景 |
| 索引存储-成本优先 | 0.0066 元/小时·GB | 二选一 | 知识库 <1TB、低并发场景 |
| 多模态文件存储 | 0.0003 元/小时·GB | 条件必选 | 涉及视频时必选；纯文本且已存于 OSS 可不选 |
| 文件格式转换与处理 | 1.20 元/小时 | 可选 | 音视频 ASR 转写场景需要 |
| 向量构建（quanmiao-clip） | 0.0004 元/千 Token | 必选 | 文本及多模态文件的 Embedding 处理 |

> **注意**：妙读无离线计费项，统一按接口调用消耗的 Token 计费；妙搜则需同时考虑在线和离线两部分费用。

## 使用方式

### 开通与入口

1. 前往[全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 开通所需产品（妙搜/妙读）
2. 通过百炼[应用广场](https://bailian.console.aliyun.com/#/app-market/solution)进入全妙产详页，选择对应功能模块

### 妙搜数据源接入

妙搜支持四种数据源接入方式：

| 方式 | 说明 |
|------|------|
| 手动创建 | 分组上传文件（文本、图片、视频） |
| 授权 OSS 对接 | 对接阿里云 OSS 作为存储数据源 |
| 视频理解 Agent | 通过影视传媒视频理解 Agent 深度解析视频，将分析结果作为元数据源导入 |
| API 引入 | 通过配置外部 API 接入数据源 |

平台默认接入互联网搜索数据源，可在配置页面启用自定义数据源参与搜索。

### 妙搜搜索配置项

- **搜索范围**：互联网搜索、方寸搜索、自定义数据源（可多选）
- **回答形式**：总结生成答案、用原文语句回答、按时间线总结
- **时间范围**：最近 7 天 / 1 个月 / 2 个月 / 6 个月 / 1 年 / 自定义
- **回答模态**：文档、图片、视频、音频（可多选）

### API 调用

- 妙搜 API：数据源管理接口 + 智能搜索接口（RunSearchGeneration）
- 妙读 API：获取文档信息接口（GetDocInfo）及其他生成/抽取/问答类接口

关于整体产品结构和子文档导航，参见 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md)。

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

- 每个 UID 可上传文档总数不超过 **100 万条**
- 如需超出限制，可联系产研团队调整

### 其他注意事项

- 妙搜支持对每条数据维护标签和 meta 信息，meta 信息目前仅支持通过 `CreateDataset` 接口上传
- 不同模态支持的 meta 类型不同：文本/图片支持 key-value；音频额外支持 ASR；视频额外支持 ASR 和视频理解 Agent 解析结果
- 纯搜索模式下模型选择不支持思考模型，仅支持 `quanmiao-max` 和 `quanmiao-plus` 基础版本

> **注意**：问答式搜索支持思考模型（quanmiao-max/plus 的思考版本），但纯搜索的配置项中未列出思考模型选项，开发者在 API 调用时需注意区分。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


