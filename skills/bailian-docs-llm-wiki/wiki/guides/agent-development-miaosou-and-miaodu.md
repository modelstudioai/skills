# agent development miaosou and miaodu

妙搜与妙读是百炼「全妙」解决方案下的两个检索/阅读类 Agent 产品：妙搜是基于 multi-agent 架构的多模态搜索产品，支持多源异构数据的向量化检索与问答式生成；妙读面向文档的生成、抽取与问答处理，线上仅提供 PaaS 接口调用。两者共用全妙系列模型（quanmiao-max / quanmiao-plus），按 Token 及离线资源用量后付费计费。本页汇总模型选择、关键配置参数、接入方式与配额限制，便于开发者快速集成。

## 能力概览

| 维度 | 妙搜 | 妙读 |
| --- | --- | --- |
| 形态 | SaaS 控制台 + PaaS API | 仅 PaaS API |
| 核心能力 | 问答式搜索、纯搜索、多路召回、结果加工（聚类/时间线/要素抽取） | 文档生成类、抽取类、问答类接口 |
| 数据接入 | 手动上传、OSS 授权、视频理解 Agent、外部 API | 通过接口传入文档（如 GetDocInfo） |
| 计费 | 在线 Token + 离线存储/索引/预处理 | 统一按接口调用 Token |

产品目录与入口见 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md)。

## 支持的模型

- `quanmiao-max`：默认模型，支持思考 / 非思考模式。
- `quanmiao-plus`：低成本模型，支持思考 / 非思考模式。
- `quanmiao-clip`：离线计费项，用于文本及多模态文件的向量化（Embedding），不可在问答接口中直接指定。

妙读接口通过 `ModelName` 字段指定 `quanmiao-max` 或 `quanmiao-plus`；妙搜在 SaaS 页面的「模型选择」中切换。

> **注意**：[妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) 中「问答式搜索」支持 max/plus 及其思考模型，而「纯搜索」仅列出 max/plus（未提及思考模型）；同时计费文档中子计费项写作 `quanmiao-Plus`（大写 P），妙读接口参数写作 `quanmiao-plus`。集成时请以接口文档中的实际枚举值为准，避免因大小写导致参数校验失败。

## 关键参数与配置项

### 妙搜 · 问答式搜索

- **搜索类型**
  - `通用`（默认）：直接搜索并总结，适合简单明确的问题。
  - `深度`：改写与拓展问题，召回更多资料，适合复杂问题。
  - `研究`：拆解步骤、全面总结，适合深入研究。
  - `自动`：依据上下文与问题特征自动切换。
- **搜索范围**
  - 搜索源：互联网搜索、方寸搜索，可多选自定义数据源。
  - 回答形式：总结生成答案 / 用原文语句回答 / 按时间线总结。
  - 时间范围：最近 7 天、1 个月、2 个月、6 个月、1 年或自定义。
- **模型选择**：全妙-max（默认）、全妙-plus 及对应思考模型。
- **回答模态**：文档、图片、视频、音频（可多选）。
- 支持上传图片作为查询输入；支持基于当前 query 继续深度搜索与追问。

### 妙搜 · 纯搜索

面向大规模媒资库的检索，检索后可对指定资料做聚类、原文回答、时间线总结、新闻要素抽取等加工。配置项与问答式搜索基本一致，但**不含「搜索类型」与「回答形式」**，支持同时上传图片与文档。

### 妙读

调用生成类 / 抽取类 / 问答类接口时，通过 `ModelName` 指定模型，按实际输入输出 Token 计费。

## 使用方式

### 1. 开通与入口

1. 在阿里云购买页开通「全妙智能检索生成应用后付费 API」，按需选择妙搜 / 妙读。
2. 百炼控制台 → **应用广场** → 全部应用 → 全妙应用产详页，页面中部包含妙策、妙笔、妙搜、妙读、原子能力五个模块，点击对应卡片进入。
3. 妙搜可直接访问其控制台；妙读无 SaaS 页面，只能走接口。

### 2. 妙搜数据源接入（四选一或组合）

| 方式 | 说明 |
| --- | --- |
| 手动创建数据源 | 分组上传文件，控制台内直接体验检索效果 |
| 授权 OSS 对接 | 将阿里云 OSS 作为存储数据源，需按《云存储（OSS）设置指南》完成授权 |
| 视频理解 Agent | 由「影视传媒视频理解 Agent」产出解析结果，作为一路 meta 源与妙搜自有数据融合参与检索 |
| 通过 API 引入 | 在控制台「配置 API」中填写外部 API 配置，接入外部数据源 |

接入后在**配置 → 启用的数据源**中勾选，才会纳入问答式搜索 / 纯搜索的信源；平台默认接入互联网搜索。

### 3. 元数据与标签

- 文本、图片：支持标签 + meta（key-value）。
- 音频：支持标签 + meta（key-value、ASR）。
- 视频：支持标签 + meta（key-value、ASR、视频理解 Agent 解析结果）。
- **meta 信息目前仅支持通过 `CreateDataset` 接口上传**；标签与 meta 均参与检索链路。
- 数据源详情页可按文件名称、文件类型、日期范围筛选，并在操作列维护标签 / Meta。

### 4. API 调用

- 妙搜：数据源管理接口 + 智能搜索接口（`RunSearchGeneration`）。
- 妙读：文档基础操作接口（如 `GetDocInfo`）及生成 / 抽取 / 问答类接口。
- 建议参考官方「妙搜 API 最佳实践」「妙读最佳实践」组织调用链路。

## 计费

详细规则见 [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md)。

### 在线（妙搜 / 妙读通用）

| 模型 | 单价 |
| --- | --- |
| quanmiao-max（思考/非思考） | 0.06 元/千 Token |
| quanmiao-plus（思考/非思考） | 0.002 元/千 Token |

按实际调用的输入 + 输出总 Token 后付费。

### 妙搜离线计费项

| 计费项 | 子项 | 单价 | 是否必选 |
| --- | --- | --- | --- |
| 索引存储 | 性能优先 | 0.0118 元/小时·GB | 必选（二选一），知识库 ≥1TB、在线用户多时选用 |
| 索引存储 | 成本优先 | 0.0066 元/小时·GB | 必选（二选一），知识库 <1TB、在线用户少时选用 |
| 多模态文件存储 | — | 0.0003 元/小时·GB | 可选；**含视频时必选**（抽帧结果自动存于此） |
| 文件格式转换与处理 | — | 1.20 元/小时 | 可选；需对音视频做 ASR 转写并参与召回时选择 |
| 向量构建 | quanmiao-clip | 0.0004 元/千 Token | 必选 |

若知识库**仅有文本**且已存放在 OSS 或其他支持读取的云上，多模态文件存储可不选。账单可在阿里云费用中心「账单详情」查询。

## 限制与注意事项

### 文件配额

- 每个 UID 上传文档总数 **不超过 100 万条**。
- 单文件大小上限：HTML 20 MB、PDF 50 MB、Word 20 MB、Excel 20 MB、CSV 15 MB、图片 40 MB、音频 100 MB、视频 2 GB。
- 超出总量或单文件限制需联系产研调整，非自助配置。

> **注意**：[妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) 的「手动创建数据源」章节表述为支持文本、图片、视频三类，而常见问题章节的文件类型清单额外包含音频，且离线计费中存在音视频 ASR 转写项。以 FAQ 中的完整格式清单为准；若控制台上传入口未开放音频，请改用 OSS 或 API 方式接入。

### 其他

- 妙读线上**不提供 SaaS 控制台**，只能通过 PaaS 接口调用；[使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) 目录当前仅收录妙搜章节，妙读的用法需查阅其 API 参考与最佳实践文档。
- 索引存储的性能/成本档位为二选一且必选，选型直接影响检索延迟与长期成本，建议按知识库体量（1TB 为分界）与并发量评估。
- 视频类知识库务必勾选多模态文件存储，否则抽帧数据无处存放；需要 ASR 内容参与召回时必须开通文件格式转换与处理。
- 数据源需在「启用的数据源」中显式勾选才会生效，仅创建数据源不会自动进入检索链路。
- meta 信息只能通过 `CreateDataset` 写入，控制台仅支持查看与维护标签，批量元数据治理需走接口。

## 来源文档

- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)
- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)


