# agent development light application billing document

全妙轻应用（QuanMiaoLightApp）是百炼 Agent 开发中的一组场景化 AI Agent，涵盖文案生成、视频理解与拆条、热点问答、企业与教育类挖掘/批改等能力。本文汇总各轻应用的计费模式、可选模型单价、并发与视频规格限制、开通与账单入口，以及任务失败时的计费规则，供开发者做成本估算与集成设计参考。各应用的详细计费口径以对应原始文档为准，索引见 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)。

## 一、计费模式总览

轻应用整体为**后付费（按量付费）**，开通服务本身不收费，仅在实际调用 API 时计量。按计量维度可分为三类：

| 计费类型 | 计量维度 | 涉及应用 |
| --- | --- | --- |
| Token 计费 | 所选模型的输入 + 输出 token 总量 | 电商零售推广文案写作、电商文案智能可控生成、影视互娱剧本创作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核、作文批改 |
| Token + 时长 + 并发组合计费 | 大模型推理 token（必选）+ 多模态信息处理时长（必选）+ 可选增强项/扩并发 | 影视传媒视频理解、视频智能拆条 |
| 按调用次数计费 | 版本数 / 调用次数 / 提问次数 | 车机网络热点信息互动问答 |

> **注意**：多篇 Token 计费文档的“计费说明”原文写作“根据……大模型的**输出、输出** token 总数做计量”，与计费详情表中同时列出输入价、输出价不一致，应理解为**输入 + 输出** token 总量计费（作文批改文档表述为“输入与输出 Tokens 总量”，可作为口径参照）。

## 二、Token 计费类应用与模型单价

### 2.1 电商文案类

| 模型 | 输入（元/千 tokens） | 输出（元/千 tokens） |
| --- | --- | --- |
| 千问-Max / 千问-Max-Latest | 0.0024 | 0.0096 |
| 千问-Plus / 千问-Plus-Latest | 0.0008 | 0.002 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 |
| DeepSeek-R1 | 0.002 | 0.008 |
| 全妙可控式 LLM 标准版 | 0.0008 | 0.002 |
| 全妙可控式 LLM 高级版 | 0.003 | 0.009 |

- 电商零售推广文案写作：支持千问 Max/Plus 系列、千问 Q-Plus-Latest、DeepSeek-R1，详见 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)。
- 电商文案智能可控生成：在上述基础上额外支持“全妙可控式 LLM 标准版/高级版”，用于风格与格式的可控生成，详见 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md)。

> **注意**：同一模型在两篇文档中命名不一致——电商零售推广文案写作写作“千问Q-Plus-Latest”，电商文案智能可控生成写作“千问-Q-Plus-Latest”，单价相同（0.0016/0.004），应为同一模型的不同写法。

### 2.2 企业与内容安全类（VOC 挖掘 / 线索挖掘 / 网络内容安全审核）

三个应用的模型清单与单价完全一致：

| 模型 | 输入（元/千 tokens） | 输出（元/千 tokens） |
| --- | --- | --- |
| 千问-Plus / 千问-Plus-Latest | 0.0008 | 0.002 |
| 千问-Max / 千问-Max-Latest | 0.0024 | 0.0096 |
| Qwen-Long | 0.0005 | 0.002 |

长文本场景（如大批量评论、线索文本）可优先选 Qwen-Long 以降低输入成本，参考 [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md)、[泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) 与 [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md)。

### 2.3 剧本创作与作文批改（专用模型，输入输出同价）

| 应用 | 模型 | 输入 = 输出（元/千 tokens） |
| --- | --- | --- |
| 影视互娱剧本创作 | 全妙-Max | 0.06 |
| 作文批改 | 作文批改模型1 | 0.015 |
| 作文批改 | 作文批改轻量模型 | 0.0015 |
| 作文批改 | 自定义批改模型 | 0.0015 |
| 作文批改 | 通义千问-OCR 模型 | 0.01 |
| 作文批改 | 通义千问-OCR 轻量模型 | 0.0006 |

剧本创作仅有单一模型可选，单价显著高于通用千问模型，长剧本生成需重点评估输出长度，见 [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md)。作文批改需注意 OCR 与批改模型分别计量，图片输入会同时产生 OCR token 费用，见 [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md)。

## 三、视频类应用：模型、时长与并发

影视传媒视频理解与视频智能拆条采用相同的“**必选 + 可选**”组合计费结构，实时与异步两种模式的单价一致，差异体现在并发与视频规格上。

### 3.1 计费项

| 计费项 | 是否必选 | 单价 |
| --- | --- | --- |
| 大模型推理 | 必选 | 按所选模型 token 单价（见下表） |
| 多模态信息处理（格式转换、连接、分镜、抽帧、ASR） | 必选 | 2.8 元/小时，按**实际成功处理**的视频总时长计 |
| 角色识别（仅视频理解） | 可选 | 0.03 元/分钟视频 |
| 分镜增强（仅智能拆条，VL + OCR） | 可选 | 全妙 VL：0.0016 / 0.004；OCR：0.0003 / 0.0005（元/千 tokens） |
| 增加并发配额（仅异步模式） | 可选 | 1 元/小时 × 并发数 |

模型推理单价（元/千 tokens，输入 / 输出）：

| 模型 | 视频理解 | 视频智能拆条 |
| --- | --- | --- |
| Qwen-VL-Post | 0.0015 / 0.0045 | — |
| 全妙 VL-turbo | 0.0008 / 0.002 | — |
| 全妙 VL-plus / 全妙 VL | 0.0016 / 0.004 | 0.0016 / 0.004（分镜增强） |
| 全妙 VL-max（思考/非思考） | 0.004 / 0.01 | — |
| 全妙 LLM-turbo | 0.0008 / 0.002 | 0.0008 / 0.002 |
| 全妙 LLM-plus | 0.0024 / 0.0096 | 0.0024 / 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 / 0.0192 | 0.0048 / 0.0192 |
| DeepSeek-R1 | — | 0.004 / 0.016 |

> **注意**：DeepSeek-R1 在文案类应用中为 0.002 / 0.008，在视频智能拆条中为 0.004 / 0.016，同名模型在不同轻应用下报价不同，估算成本时须按具体应用取价，不要跨应用套用。

### 3.2 关键参数与限制

| 参数 | 实时模式（在线调用） | 异步模式（离线调用，推荐） |
| --- | --- | --- |
| 免费并发（每阿里云主账号） | 1 个，不支持扩容 | 2 个，可扩至最多 30 并发 |
| 单视频时长上限 | ≤ 30 分钟 | ≤ 1 小时 |
| 单视频大小 | < 200 MB | < 450 MB |
| 分辨率 | ≤ 1080P | ≤ 1080P |
| 队列任务上限 | — | ≤ 10 万个视频文件 |

并发使用与计费规则：

- 任务优先占用免费并发，免费并发全部占满后才使用付费并发。
- 扩并发计费时长 = **从提交任务时刻到任务执行结束**（含排队等待），而非仅推理耗时；示例：10 并发处理共 30 小时视频 = 1 × 30 × 10 = 300 元。
- 视频理解通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 查看与扩缩并发；智能拆条通过 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条-获取/更新配置）操作。
- 千问系列模型的免费额度**不适用**于视频理解与视频智能拆条。

完整口径见 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 与 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md)。

### 3.3 节省计划（视频理解）

视频理解提供通用型节省计划，可抵扣**多模态信息处理、角色识别、扩并发**三项按量费用，**大模型推理不打折**。

- 付款类型：全预付；时长 1 年；下单立即生效；期满未使用额度不返还；支持退订。
- 承诺消费金额档位与折扣系数（系数越小越便宜）：

| 承诺金额（元） | 多模态信息处理 | 角色识别 | 扩并发 |
| --- | --- | --- | --- |
| 10000 | 0.7 | 0.85 | 0.95 |
| 20000 | 0.65 | 0.8 | 0.9 |
| 50000 | 0.6 | 0.75 | 0.8 |
| 100000 | 0.5 | 0.7 | 0.7 |
| 200000 | 0.4 | 0.6 | 0.65 |

节省计划不影响现有按量付费模式。

> **注意**：视频智能拆条文档的常见问题中出现“购买视频智能拆条 API 节省计划后能退订吗”，但其正文并未给出拆条专属节省计划的购买入口与折扣表；目前仅视频理解文档提供了明确的节省计划商品与档位。拆条场景如需预付费折扣，请先与商务确认。

## 四、按次计费：车机网络热点信息互动问答

| 计费项 | 单价 | 计量说明 |
| --- | --- | --- |
| 获取播报单及聚合摘要的写作风格化 | 1 元/次（按版本） | 每天 7:00、13:00、19:00 各产出 1 版带图播报单；同一版本多次调用只收 1 元；修改频道、热点条数或风格导致版本变化时重新计费 |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次计一次 |
| 新闻问答互动 | 0.018 元/次 | 每次提问计一次，支持基于播报单问答、联网搜索问答、答案配图 |

使用方式与开通依赖：

- 仅使用第一步（播报单 + 风格化摘要）：开通商品「新闻榜单订阅」（`sfm_newshotlist_public_cn`）。
- 需要个性化推荐与新闻问答：同时开通「全妙智能检索生成应用后付费 API」（`sfm_quanmiaoAPI_public_cn`）。
- 相关接口：`HotNewsRecommend`（新闻热点推荐）、`GetHotTopicBroadcast`（查询完整播报单）、`RunHotTopicSummary`（自定义摘要生成）、`RunHotTopicChat`（播报单问答）。
- 也可通过 MCP Server「全妙网络热点信息播报」接入。
- 个性化推荐效果测试目前以离线形式支持，需通过钉钉群（101930016606）联系。

详见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。

## 五、开通、体验与账单

| 场景 | 入口 |
| --- | --- |
| 视频理解 / 视频智能拆条开通 | common-buy 商品 `sfm_videoanalysis_public_cn`（拆条需先开通视频理解，开通免费） |
| 作文批改开通 | common-buy 商品 `sfm_quanmiaoAPI_public_cn` |
| 热点播报单开通 | common-buy 商品 `sfm_newshotlist_public_cn` |
| 视频理解节省计划购买 | common-buy 商品 `sfm_videoanalysis_spn_cn` |
| 效果体验 | 百炼控制台应用广场对应应用页（`#/app/app-market/quanmiao/...`）；文案、VOC、线索、内容安全等在“效果调试”页可免费体验 |
| 账单查询 | 阿里云费用中心「账单详情」页 |

## 六、失败计费与注意事项

- **任务中途失败的计费规则（各应用一致）**：以最后一个事件消息的 `event` 判断——若为 `task-failed` 则不计费；其他情况下已成功执行的部分计费、失败部分不计费，客户端会立即中断并展示状态。集成时务必消费流式事件并记录终态 event，用于对账。
- **视频类按“成功处理时长”计费**：多模态信息处理与角色识别均按实际成功处理的视频总时长计，失败片段不计入；但扩并发费用按提交到结束的墙钟时间计，排队积压会直接抬高成本，建议控制提交速率与并发数匹配。
- **免费额度边界**：千问系列模型的免费/新人免费额度不适用于视频理解与视频智能拆条；文案、VOC、线索、内容安全类仅在控制台“效果调试”页免费体验，API 调用照常计费。
- **基模扩容**：文案、VOC、线索、内容安全类支持基模扩容升级，需联系官方或钉钉群 116015001424。
- **ASR 字幕格式**：上传 SRT（SubRip）字幕作为 ASR 数据时若解析报错，请先将文件转为标准 UTF-8 编码。
- **价格时效性**：以上单价摘自各原始计费文档，实际结算以阿里云费用中心公示价格与账单为准；模型清单（尤其 Latest 版本与全妙自研模型档位）可能随版本迭代变化。

## 来源文档

- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


