# agent development miaosou and miaodu

妙搜（AI 妙搜）与妙读是百炼「全妙」解决方案下的两个能力：妙搜是基于 multi-agent 架构的多模态搜索与问答产品，可对接互联网搜索、方寸搜索及本地/自定义多源异构数据；妙读面向文档的生成、抽取与问答，线上仅提供 PaaS 接口调用。两者均通过「全妙智能检索生成应用后付费 API」开通，按实际消耗的 Token（妙搜另含离线存储与索引项）计费。

## 产品形态与入口

| 产品 | 形态 | 入口 |
| --- | --- | --- |
| 妙搜 | SaaS 控制台 + PaaS API | [妙搜控制台](https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search&from=bailian#/home)；API 分为「妙搜-数据源」与「妙搜-智能搜索」两组 |
| 妙读 | 仅 PaaS API | 接口如 `GetDocInfo`（获取文档信息）等生成类/抽取类/问答类接口 |

开通地址：[全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn)，在页面中选择需要开通的产品（妙搜/妙读）。控制台路径也可从百炼**应用广场 → 全部应用 → 全妙应用**进入产详页，再点击「妙搜」卡片，详见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)。

> **注意**：[使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) 目录下目前仅包含「妙搜」子页面，妙读暂无对应的控制台使用指南，与其「线上仅提供 PaaS 接口调用」的定位一致；妙读的使用方式请以 API 参考与最佳实践文档为准。

## 支持的模型与计费

### 在线/接口调用（按 Token）

| 模型 | 计费项标识 | 单价 | 说明 |
| --- | --- | --- | --- |
| 全妙-max（思考/非思考） | `quanmiao-max` | 0.06 元/千 Token | 妙搜默认模型 |
| 全妙-plus（思考/非思考） | `quanmiao-plus` | 0.002 元/千 Token | 成本敏感场景 |

- 妙搜：按问答式搜索与纯搜索实际消耗的**输入 + 输出总 Token** 后付费计费。
- 妙读：调用生成类、抽取类、问答类接口时，通过 `ModelName` 指定 `quanmiao-max` 或 `quanmiao-plus`，按实际 Token 消耗计费。

> **注意**：[计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) 正文写作 `quanmiao-plus`，而计费表格中写作 `quanmiao-Plus`（大小写不一致）。传参时建议以正文/API 参考中的小写 `quanmiao-plus` 为准，如遇报错再核对具体接口文档。

### 妙搜离线计费项

| 计费项 | 子项 | 单价 | 是否必选 |
| --- | --- | --- | --- |
| 索引存储 | 性能优先 | 0.0118 元/小时·GB | 必选，二选一；检索快，适合知识库 ≥1TB、在线用户多 |
| 索引存储 | 成本优先 | 0.0066 元/小时·GB | 必选，二选一；检索慢，适合知识库 <1TB、在线用户少 |
| 多模态文件存储 | — | 0.0003 元/小时·GB | 可选；纯文本且已存于 OSS 等可读云上可不选；**知识库含视频时必选**（抽帧结果自动存于此） |
| 文件格式转换与处理 | — | 1.20 元/小时 | 可选；需对音视频做 ASR 转写并参与检索召回时选择 |
| 文本及多模态向量构建 | `quanmiao-clip` | 0.0004 元/千 Token | 必选（Embedding） |

账单可在阿里云费用中心「账单详情」中查询。

## 关键参数与配置项

### 问答式搜索

| 配置项 | 取值 |
| --- | --- |
| 搜索类型 | `通用`（默认，直接搜索并总结）、`深度`（改写拓展 query，召回更多）、`研究`（专家式拆解步骤，全面总结）、`自动`（按上下文自动切换） |
| 搜索源 | 互联网搜索、方寸搜索、自定义数据源（可多选） |
| 回答形式 | 总结生成答案 / 用原文语句回答 / 按时间线总结 |
| 资料时间范围 | 最近 7 天、1 个月、2 个月、6 个月、1 年、自定义 |
| 模型选择 | 全妙-max（默认）、全妙-plus，及对应**思考模型** |
| 回答模态 | 文档、图片、视频、音频（可多选） |
| 附件 | 支持上传图片 |

其他能力：支持基于当前 query 继续深度搜索/追问；结果页展示总结答案、视频片段缩略图与 ASR 文本，右侧「数据源」面板给出精排结果并高亮关键词。

### 纯搜索

面向大规模媒资库的检索，检索后可对指定资料做聚类、原文回答、时间线总结、新闻要素抽取等加工。配置项与问答式搜索基本一致，但：

- 无「搜索类型」与「回答形式」配置项；
- 模型选择仅支持全妙-max（默认）与全妙-plus；
- 附件支持上传**图片和文档**。

> **注意**：思考模型仅在**问答式搜索**中可选，纯搜索的模型选择项不含思考模型；但计费文档将「思考/非思考」统一归入 `quanmiao-max` / `quanmiao-plus` 同一单价，不额外区分计费。

### 妙读

核心参数为 `ModelName`（`quanmiao-max` / `quanmiao-plus`），其余入参随接口（生成类/抽取类/问答类）不同，参见对应 API 参考文档。

## 数据源接入方式

妙搜支持四种数据源接入方式（详见 [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md)）：

1. **手动创建数据源**：命名后分组上传文本、图片、视频文件。
2. **授权 OSS 对接**：将阿里云 OSS 作为存储数据源，参考《云存储（OSS）设置指南》完成授权。
3. **视频理解 Agent 引入**：通过「影视传媒视频理解 Agent」对视频做深度解析，解析结果作为一路 meta 数据源导入，与妙搜自有存储数据融合参与检索问答。
4. **通过 API 引入**：在控制台「配置 API」中填写数据源名称与配置信息，接入外部 API 数据源。

平台默认接入互联网搜索数据源；在**配置 → 启用的数据源**中勾选后，才会纳入问答式搜索/纯搜索的信源。

### 元数据与标签

- 每条数据可维护标签与 meta 信息，二者均参与检索链路。
- **meta 信息目前仅支持通过 `CreateDataset` 接口上传**（控制台可查看/维护）。
- 各模态支持范围：
  - 文本、图片：标签 + meta（key-value）
  - 音频：标签 + meta（key-value、ASR）
  - 视频：标签 + meta（key-value、ASR、视频理解 Agent 解析结果）
- 数据源详情页支持按文件名称、文件类型、日期范围筛选；搜索后可查看音视频的两路 meta（视频理解、ASR），并对命中片段与关键词高亮。

## 限制与注意事项

**上传限制（妙搜手动创建数据源）**

| 文件类型 | 单文件大小上限 |
| --- | --- |
| HTML | 20 MB |
| PDF | 50 MB |
| Word | 20 MB |
| Excel | 20 MB |
| CSV | 15 MB |
| 图片 | 40 MB |
| 音频 | 100 MB |
| 视频 | 2 GB |

- 每个 UID 上传文档总数不超过 **100 万条**。
- 上述限制为当前线上环境值，超出需求可联系产研调整。

**其他注意事项**

- 妙搜可对接本地知识库、本地搜索引擎、本地文件库与外部搜索引擎，实现数据不出本地的搜索增强；对接方式与可插拔能力见 [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) 下属文档。
- 含视频的知识库必须开通「多模态文件存储」，否则抽帧无处存放；需要音视频 ASR 参与召回时必须开通「文件格式转换与处理」（按小时计费，注意闲置成本）。
- 索引存储的性能/成本档位需按知识库体量（1TB 分界）与并发在线用户数选择，选错会直接影响检索延迟或成本。
- 妙读无 SaaS 页面，集成需走 API；建议参考官方「妙搜 API 最佳实践」与「妙读最佳实践」文档组织调用链路。

## 来源文档

- [计费说明（妙搜和妙读）](../../raw/_short/miaosou-miaodu-api-billing-a0753f588ea7ef13.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-miaodu-api-billing)
- [使用指南](../../raw/_short/miaodou-and-miaodu-guidelines-for-use-f6bf44bf8757d776.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodou-and-miaodu-guidelines-for-use)
- [妙搜](../../raw/_short/ai-miaosou-8a30b5956dc67e7e.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaosou)
- [妙搜和妙读](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaosou-and-miaodu.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-and-miaodu)


