# agent development miaosou and miaodu

妙搜和妙读是百炼平台全妙解决方案中的两款智能检索与文档处理产品。妙搜基于 multi-agent 架构提供多模态搜索能力，支持问答式搜索和纯搜索两种模式；妙读则通过 PaaS 接口提供文档生成、抽取和问答服务。两者均按模型 Token 消耗后付费计费，支持 `quanmiao-max` 和 `quanmiao-plus` 两档模型选择。

## 支持的模型与功能

### 模型选择

| 模型 | 标识 | 单价 |
|------|------|------|
| 全妙-max（含思考/非思考） | `quanmiao-max` | 0.06 元/千 Token |
| 全妙-Plus（含思考/非思考） | `quanmiao-Plus` | 0.002 元/千 Token |

妙搜的问答式搜索额外支持对应的思考模型变体；纯搜索仅支持 max 和 plus 基础模型。妙读通过接口的 `ModelName` 字段指定模型。详见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

### 妙搜核心功能

- **问答式搜索**：大模型自主筛选相关资料并总结答案，支持深度追问。搜索类型包括通用（默认）、深度、研究、自动四种模式。
- **纯搜索**：面向大规模媒资库的检索，检索后可对结果进行聚类、原文回答、时间线总结、新闻要素抽取等加工。
- **多模态支持**：回答模态覆盖文档、图片、视频、音频（可多选）。
- **数据源管理**：支持手动上传、OSS 授权对接、视频理解 Agent 引入、API 引入四种方式，支持标签和 meta 信息维护。

### 妙读核心功能

妙读仅提供 PaaS 接口调用，包含生成类、抽取类、问答类三种接口类型。入口为"获取文档信息"API。

## 关键参数与配置

### 妙搜搜索配置

| 参数 | 可选值 | 说明 |
|------|--------|------|
| 搜索类型 | 通用 / 深度 / 研究 / 自动 | 仅问答式搜索支持 |
| 搜索源 | 互联网搜索、方寸搜索、自定义数据源 | 可多选 |
| 回答形式 | 总结生成答案 / 用原文语句回答 / 按时间线总结 | 仅问答式搜索 |
| 时间范围 | 最近7天 / 1个月 / 2个月 / 6个月 / 1年 / 自定义 | — |
| 回答模态 | 文档 / 图片 / 视频 / 音频 | 可多选 |

### 离线计费项（妙搜独有）

| 计费项 | 单价 | 是否必选 |
|--------|------|----------|
| 索引存储-性能优先 | 0.0118 元/小时·GB | 二选一（≥1TB 推荐） |
| 索引存储-成本优先 | 0.0066 元/小时·GB | 二选一（<1TB 推荐） |
| 多模态文件存储 | 0.0003 元/小时·GB | 涉及视频时必选 |
| 文件格式转换与处理（ASR） | 1.20 元/小时 | 需音视频转写时选择 |
| 向量构建（quanmiao-clip） | 0.0004 元/千 Token | 必选 |

> **注意**：如果仅有文本知识库且已存放在阿里云 OSS 或其他支持读取的云存储上，多模态文件存储可不选；但知识库涉及视频时此项必选，因为抽帧会自动存入并计费。

## 使用方式

### 开通与入口

1. 前往[全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 开通所需产品（妙搜/妙读）。
2. 妙搜可通过 SaaS 控制台或 API 两种方式使用；妙读仅支持 API 调用。

具体产品入口和功能说明参见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)。

### API 调用

- **妙搜**：主要涉及"数据源管理"和"智能搜索"两组 API。最佳实践见妙搜 API 最佳实践文档。
- **妙读**：通过 `GetDocInfo` 等接口调用，`ModelName` 字段传入 `quanmiao-max` 或 `quanmiao-plus`。

### 数据源接入

支持四种方式添加数据源：

1. **手动创建**：分组上传文件（文本、图片、视频）。
2. **授权 OSS 对接**：直接对接云存储中的数据。
3. **视频理解 Agent**：通过影视传媒视频理解 Agent 深度解析视频后导入元数据。
4. **API 引入**：配置外部 API 数据源接入。

数据源支持多路元数据与标签管理，meta 信息通过 `CreateDataset` 接口上传，标签和 meta 均参与搜索链路。更多使用细节参见 [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md)。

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

- 妙搜在线计费基于输入和输出总 Token 数，离线计费独立于在线部分。
- 妙读统一按接口调用消耗的 Token 计费，无离线费用。
- 索引存储为必选项，需根据知识库体量选择性能优先或成本优先方案。
- 账单可通过阿里云费用中心的账单详情页面查询。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


