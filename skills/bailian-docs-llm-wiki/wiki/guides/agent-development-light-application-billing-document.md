# agent development light application billing document

全妙轻应用（QuanMiaoLightApp）系列 AI Agent 在百炼应用广场中以场景化能力形式提供，全部采用**后付费（按量付费）**模式：开通服务本身不收费，仅在实际调用 API 时按用量结算。不同 Agent 的计量口径分为三类——按模型输入/输出 Token 计费、按视频时长+Token+并发的组合计费、按调用次数计费。本页汇总各 Agent 的计费项、单价、并发与输入限制，便于开发者做成本估算与容量规划。

## 计费模式总览

完整子文档清单见 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)。

| Agent | 计费方式 | 计量单位 |
| --- | --- | --- |
| 电商零售推广文案写作 | 模型 Token 后付费 | 千 tokens（输入/输出分别计价） |
| 电商文案智能可控生成 | 模型 Token 后付费 | 千 tokens |
| 影视互娱剧本创作 | 模型 Token 后付费 | 千 tokens |
| 泛企业 VOC 挖掘 | 模型 Token 后付费 | 千 tokens |
| 泛企业线索挖掘 | 模型 Token 后付费 | 千 tokens |
| 网络内容安全审核 | 模型 Token 后付费 | 千 tokens |
| 作文批改 | 模型 Token 后付费 | 千 tokens |
| 影视传媒视频理解 | 组合计费（推理 + 多模态处理 + 可选角色识别 + 可选扩并发） | 千 tokens / 视频小时 / 并发·小时 |
| 视频智能拆条 | 组合计费（推理 + 多模态处理 + 可选分镜增强 + 可选扩并发） | 千 tokens / 视频小时 / 并发·小时 |
| 车机网络热点信息互动问答 | 开通型后付费，按次/按版本 | 次、版本 |

## 按 Token 计费的文本类 Agent

### 通用模型单价

以下单价在多个 Agent 文档中一致（单位：元/千 tokens）：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| 千问-Plus / 千问-Plus-Latest | 0.0008 | 0.002 |
| 千问-Max / 千问-Max-Latest | 0.0024 | 0.0096 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 |
| Qwen-Long | 0.0005 | 0.002 |
| DeepSeek-R1 | 0.002 | 0.008 |

### 各 Agent 可选模型范围

| Agent | 可选模型 |
| --- | --- |
| [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) | 千问-Max(-Latest)、千问-Plus(-Latest)、千问Q-Plus-Latest、DeepSeek-R1 |
| [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) | 上述模型 + 全妙可控式 LLM 标准版（0.0008 / 0.002）、高级版（0.003 / 0.009） |
| 泛企业 VOC 挖掘 / 线索挖掘 / 网络内容安全审核 | 千问-Plus(-Latest)、千问-Max(-Latest)、Qwen-Long |
| [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) | 全妙-Max：输入 0.06、输出 0.06 |
| [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) | 作文批改模型1（0.015 / 0.015）、作文批改轻量模型（0.0015 / 0.0015）、自定义批改模型（0.0015 / 0.0015）、通义千问-OCR（0.01 / 0.01）、通义千问-OCR 轻量（0.0006 / 0.0006） |

> **注意**：多篇文档的计费说明写作"根据您实际选取的大模型的**输出、输出** token 总数做计量"，与计费详情表中同时给出输入价、输出价矛盾，应理解为**输入 + 输出**分别按对应单价计费。作文批改文档的表述（输入与输出 Tokens 总量）可作为准确参照。

> **注意**：DeepSeek-R1 在文案类 Agent 中为 0.002 / 0.008，而在 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 中为 0.004 / 0.016，同名模型跨 Agent 单价不一致，估算成本时须以对应 Agent 文档为准。另"千问Q-Plus-Latest"与"千问-Q-Plus-Latest"为同一模型的两种写法。

### 免费体验与扩容

- 电商零售推广文案写作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核在控制台"效果调试"页面可免费体验效果，不产生 API 费用。
- 上述 Agent 支持基模扩容升级，需通过官方渠道或钉钉群（群号 116015001424）申请。

## 视频类 Agent：影视传媒视频理解 / 视频智能拆条

两者共用同一套模式设计（实时 / 异步）与并发规格，推荐优先使用**异步模式**离线调用。详见 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md)。

### 计费项构成

| 计费项 | 是否必选 | 单价 | 适用 Agent |
| --- | --- | --- | --- |
| 大模型推理 | 必选 | 按所选模型 Token 单价 | 两者 |
| 多模态信息处理 | 必选 | 2.8 元/小时，按**实际成功处理**的视频总时长计费 | 两者 |
| 角色识别 | 可选 | 0.03 元/分钟视频 | 视频理解 |
| 分镜增强（VL + OCR） | 可选 | 全妙VL：0.0016 / 0.004；OCR：0.0003 / 0.0005（元/千 Token） | 视频智能拆条 |
| 增加并发配额 | 可选（仅异步） | 1 元/小时 × 并发数 | 两者 |

多模态信息处理包含视频格式转化、连接、分镜、抽帧、ASR 识别（拆条文档明确列出）。

### 推理模型单价（元/千 Token）

| 模型 | 输入 | 输出 | 视频理解 | 智能拆条 |
| --- | --- | --- | --- | --- |
| Qwen-VL-Post | 0.0015 | 0.0045 | ✔ | — |
| 全妙VL-turbo | 0.0008 | 0.002 | ✔ | — |
| 全妙VL-plus | 0.0016 | 0.004 | ✔ | — |
| 全妙VL-max（思考/非思考） | 0.004 | 0.01 | ✔ | — |
| 全妙LLM-turbo | 0.0008 | 0.002 | ✔ | ✔ |
| 全妙LLM-plus | 0.0024 | 0.0096 | ✔ | ✔ |
| 全妙LLM-max（思考/非思考） | 0.0048 | 0.0192 | ✔ | ✔ |
| deepseek r1 | 0.004 | 0.016 | — | ✔ |

### 并发与输入限制

| 维度 | 实时模式（在线） | 异步模式（离线） |
| --- | --- | --- |
| 免费并发（每阿里云主账号） | 1 个，不支持扩容 | 2 个，可扩至最多 30 并发 |
| 单视频时长 | ≤ 30 分钟 | ≤ 1 小时 |
| 单视频大小 | < 200 MB | < 450 MB |
| 分辨率 | ≤ 1080P | ≤ 1080P |
| 队列容量 | — | ≤ 10 万个视频文件 |

并发使用与计费规则：

- 任务优先占用免费并发，免费并发全部占满后才使用付费并发，按该任务**实际处理时长**计费。
- 付费并发时长口径为**从提交任务时刻起算至任务执行结束**（含排队时间），例：10 并发处理共 30 小时视频 = 1 × 30 × 10 = 300 元。
- 扩缩并发接口：
  - 视频理解：`GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`
  - 智能拆条：`GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`

> **注意**：千问系列模型的新人免费额度**不适用于**影视传媒视频理解与视频智能拆条功能，视频类调用一律按量计费。

### 节省计划（仅影视传媒视频理解）

承诺一定期限内消费一定金额，可抵扣视频理解 API 的按量付费项（多模态信息处理、角色识别、扩并发），**大模型推理不打折**。相比按量付费可降低 5%~50% 费用。

- 付款类型：全预付，一次性付清；购买时长 1 年，期满未使用额度不返还；下单后立即生效；支持退订。
- 承诺消费金额档位：10000 / 20000 / 50000 / 100000 / 200000 元。
- 折扣系数（越小越优惠）：

| 承诺消费金额（元） | 多模态信息处理 | 角色识别 | 扩并发 |
| --- | --- | --- | --- |
| 10000 | 0.7 | 0.85 | 0.95 |
| 20000 | 0.65 | 0.8 | 0.9 |
| 50000 | 0.6 | 0.75 | 0.8 |
| 100000 | 0.5 | 0.7 | 0.7 |
| 200000 | 0.4 | 0.6 | 0.65 |

> **注意**：视频智能拆条文档的常见问题中出现"购买视频智能拆条 API 节省计划后能退订吗"，但正文未定义拆条独立的节省计划商品；节省计划条款目前仅在视频理解文档中给出，拆条能否复用需向官方确认。

## 按次计费：车机网络热点信息互动问答

参见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。

| 计费项 | 单价 | 计量规则 | 主要接口 |
| --- | --- | --- | --- |
| 获取播报单及聚合摘要写作风格化 | 1 元/次（按版本） | 每天 7:00、13:00、19:00 各产出 1 版带图播报单；**同一版本多次调用只收 1 元**；修改频道、热点条数或风格导致版本变化则重新计 1 元 | `HotNewsRecommend`、`GetHotTopicBroadcast`、`RunHotTopicSummary` |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次计费 | 暂无公开接口，需通过钉钉群（101930016606）离线测试 |
| 新闻问答互动 | 0.018 元/次 | 按用户提问次数计费，支持播报单内问答、联网搜索问答、答案配图 | `RunHotTopicChat` |

开通依赖：

- 仅使用"获取播报单"能力：开通【新闻榜单订阅】（`commodityCode=sfm_newshotlist_public_cn`）。
- 需要个性化推荐 + 新闻互动问答：额外开通【全妙智能检索生成应用后付费 API】（`commodityCode=sfm_quanmiaoAPI_public_cn`）。
- 也可通过 MCP Server（全妙网络热点信息播报 MCP Server）方式接入该 Agent。

## 开通与账单查询

| 用途 | 入口 / commodityCode |
| --- | --- |
| 视频理解开通（视频智能拆条前置依赖，免费开通） | `sfm_videoanalysis_public_cn` |
| 视频理解节省计划购买 | `sfm_videoanalysis_spn_cn` |
| 作文批改开通 | `sfm_quanmiaoAPI_public_cn` |
| 新闻榜单订阅 | `sfm_newshotlist_public_cn` |
| 账单查询 | 阿里云费用中心 → 账单详情（expense-detail） |

文本类 Agent 可在百炼控制台应用广场对应页面（`#/app/app-market/quanmiao/...`）先做效果调试，再走 API 集成；各 Agent 的 API 定义位于 `QuanMiaoLightApp 2024-08-01` 命名空间下（如 `RunStyleWriting`、`RunEssayCorrection`、`RunVideoDetectShot`、`RunHotTopicChat`）。

## 失败任务计费规则

所有 Agent 采用一致口径：

- 以流式返回的**最后一个事件消息的 `event`** 为判定依据。
- `event = task-failed`：该任务**不计费**。
- 其他情况：**已成功执行的部分计费，失败部分不计费**；客户端页面会立即中断并展示状态。

开发建议：在流式消费逻辑中保留最后一个事件的 `event` 字段，用于对账与重试决策；视频类任务的多模态处理费按"实际成功处理的视频总时长"结算，失败视频不计入时长。

## 其他限制与注意事项

- 视频类任务的并发扩容仅异步模式支持，实时模式固定 1 并发且不可扩，高吞吐场景必须走异步。
- 上传 SRT（SubRip 字幕）格式的 ASR 数据若解析报错，需将文件转为标准 UTF-8 编码。
- 节省计划为 1 年期全预付，期满未消费额度不返还，购买前应按年度视频处理时长与并发规模测算。
- 影视互娱剧本创作的"全妙-Max"（0.06 / 0.06）与视频类"全妙LLM-max"（0.0048 / 0.0192）是不同计费模型，勿混用单价估算。
- 作文批改文档未单列账单地址章节，账单查询统一走阿里云费用中心；其开通商品与车机问答的检索生成 API 共用 `sfm_quanmiaoAPI_public_cn`，开通一次即覆盖对应商品下的能力。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


