# agent development light application billing document

全妙轻应用系列是百炼平台 Agent 开发下的一组场景化 AI 能力，涵盖电商文案、影视创作与视频处理、企业信息挖掘、内容安全审核、作文批改等 10 个应用。各应用的计费模型并不统一：多数按所选大模型的输入/输出 token 后付费，视频类应用叠加"多模态信息处理 + 可选增强项 + 并发配额"的组合计费，车机热点问答则按调用次数计费。本文汇总各应用的计费口径、单价、开通方式与限制，便于开发者在接入前做成本估算。完整清单见 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)。

## 计费模式总览

| 应用 | 计费维度 | 免费体验 |
| --- | --- | --- |
| 电商零售推广文案写作 | 模型输入/输出 token | "效果调试"页面免费 |
| 电商文案智能可控生成 | 模型输入/输出 token | — |
| 影视互娱剧本创作 | 模型输入/输出 token（全妙-Max） | — |
| 泛企业 VOC 挖掘 | 模型输入/输出 token | "效果调试"页面免费 |
| 泛企业线索挖掘 | 模型输入/输出 token | "效果调试"页面免费 |
| 网络内容安全审核 | 模型输入/输出 token | "效果调试"页面免费 |
| 作文批改 | 模型输入/输出 token（含 OCR） | — |
| 影视传媒视频理解 | token + 视频时长 + 角色识别 + 并发 | 实时 1 / 异步 2 免费并发 |
| 视频智能拆条 | token + 视频时长 + 分镜增强 + 并发 | 实时 1 / 异步 2 免费并发 |
| 车机网络热点信息互动问答 | 按版本数 / 调用次数 | — |

所有应用均为**后付费（按量付费）**，开通服务本身不产生费用。

## 一、Token 计费类应用

### 通用千问系列单价

以下单价在多个应用中一致（单位：元/千 tokens）：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| 千问-Plus / 千问-Plus-Latest | 0.0008 | 0.002 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 |
| DeepSeek-R1 | 0.002 | 0.008 |
| 千问-Max / 千问-Max-Latest | 0.0024 | 0.0096 |
| Qwen-Long | 0.0005 | 0.002 |

各应用支持的模型集合不同：

- **电商零售推广文案写作**：千问 Max/Plus 及其 Latest、Q-Plus-Latest、DeepSeek-R1。详见 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)。
- **电商文案智能可控生成**：在上述基础上额外提供 `全妙可控式LLM标准版`（0.0008 / 0.002）与 `全妙可控式LLM高级版`（0.003 / 0.009）。
- **泛企业 VOC 挖掘 / 泛企业线索挖掘 / 网络内容安全审核**：千问 Plus/Max 系列 + Qwen-Long，三者单价表完全相同。参见 [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md)。

> **注意**：[电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) 中模型名写作"千问Q-Plus-Latest"，而 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) 写作"千问-Q-Plus-Latest"，单价一致，应为同一模型的不同写法。传参时以对应接口文档中的枚举值为准。

### 专用模型单价

**影视互娱剧本创作**仅支持一个模型：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| 全妙-Max | 0.06 | 0.06 |

该单价显著高于千问-Max（约 25 倍），属于场景化封装模型定价，不要按通用千问价格估算成本。详见 [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md)。

**作文批改**采用批改模型 + OCR 模型组合，输入输出同价：

| 模型 | 输入 = 输出 |
| --- | --- |
| 作文批改模型1 | 0.015 |
| 作文批改轻量模型 | 0.0015 |
| 自定义批改模型 | 0.0015 |
| 通义千问-OCR模型 | 0.01 |
| 通义千问-OCR轻量模型 | 0.0006 |

图片输入场景需同时计入 OCR 与批改两部分 token。详见 [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md)。

## 二、视频类应用（组合计费）

[影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 与 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 采用相同的结构：**大模型推理（必选）+ 多模态信息处理（必选）+ 可选增强项 + 可选并发扩容**。官方推荐优先使用异步（离线）模式。

### 运行模式与限制

| 项 | 实时模式（在线） | 异步模式（离线） |
| --- | --- | --- |
| 免费并发（每主账号） | 1，不支持扩容 | 2，可扩至 30 |
| 单视频时长上限 | 30 分钟 | 1 小时 |
| 单视频大小上限 | < 200 MB | < 450 MB |
| 分辨率上限 | 1080P | 1080P |
| 队列容量 | — | ≤ 10 万个视频文件 |

### 公共计费项

- **多模态信息处理（必选）**：2.8 元/小时，按实际成功处理的视频总时长计费。视频智能拆条中该项包含格式转化、连接、分镜、抽帧、ASR 识别。
- **增加并发配额（可选，仅异步）**：1 元/小时 × 并发数。任务优先占用免费并发，免费并发占满后才使用付费并发；计时从**提交任务时刻**起算至任务执行结束。例：10 并发处理共 30 小时视频 = 1 × 30 × 10 = 300 元。
- 并发查看与扩缩容通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`（视频理解）与 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条）接口完成。

### 大模型推理单价差异

视频理解支持 VL 与 LLM 两条线（元/千 Token）：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| Qwen-VL-Post | 0.0015 | 0.0045 |
| 全妙VL-turbo | 0.0008 | 0.002 |
| 全妙VL-plus | 0.0016 | 0.004 |
| 全妙VL-max（思考/非思考） | 0.004 | 0.01 |
| 全妙LLM-turbo | 0.0008 | 0.002 |
| 全妙LLM-plus | 0.0024 | 0.0096 |
| 全妙LLM-max（思考/非思考） | 0.0048 | 0.0192 |

视频智能拆条的大模型推理仅提供全妙 LLM-turbo/plus/max 与 deepseek r1（0.004 / 0.016）；其可选的**分镜增强**使用全妙VL（0.0016 / 0.004）与 ocr（0.0003 / 0.0005），用于提升拆条准确率，可按视频特点自由开关。视频理解的可选增强项则是**角色识别**：0.03 元/分钟视频。

> **注意**：DeepSeek-R1 在文本类应用中为 0.002 / 0.008，在视频智能拆条中为 0.004 / 0.016，同名模型单价不一致，跨应用估算成本时不能直接复用。

> **注意**：千问系列模型的新人免费额度**不适用于**影视传媒视频理解与视频智能拆条，这两个应用需单独开通并全额按量计费。

### 节省计划（仅视频理解）

视频理解提供预付费节省计划，可抵扣多模态信息处理、角色识别、扩并发三项，**大模型推理不打折**。全预付、1 年期、下单立即生效，期满未用完不返还，支持退订。折扣系数如下（数值越小越便宜）：

| 承诺消费金额（元） | 多模态信息处理 | 角色识别 | 扩并发 |
| --- | --- | --- | --- |
| 10000 | 0.7 | 0.85 | 0.95 |
| 20000 | 0.65 | 0.8 | 0.9 |
| 50000 | 0.6 | 0.75 | 0.8 |
| 100000 | 0.5 | 0.7 | 0.7 |
| 200000 | 0.4 | 0.6 | 0.65 |

> **注意**：[视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 的常见问题中出现"购买视频智能拆条 API 节省计划后能退订吗"，但正文并未给出该应用的节省计划购买入口与折扣表；目前仅视频理解文档提供了完整的节省计划说明。有采购需求请先与商务确认适用范围。

## 三、按次计费：车机网络热点信息互动问答

该应用不按 token 计费，而是按功能项计次，详见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)：

| 计费项 | 单价 | 计量规则 |
| --- | --- | --- |
| 获取播报单及聚合摘要风格化 | 1 元/次（按版本） | 每天 7:00 / 13:00 / 19:00 产出 3 版带图播报单；同一版本重复调用只收 1 元；修改频道、热点条数或风格导致版本变化则重新计费 |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次计一次 |
| 新闻问答互动 | 0.018 元/次 | 每次提问计一次，支持基于播报单问答、联网搜索问答、答案配图 |

关键实现要点：

- 播报单相关接口为 `HotNewsRecommend`、`GetHotTopicBroadcast`、`RunHotTopicSummary`；问答为 `RunHotTopicChat`。
- 只用第一步（播报单）时，开通【新闻榜单订阅】即可；需要个性化推荐与问答能力时，须**同时**开通【全妙智能检索生成应用后付费 API】。
- 也可通过 MCP Server（全妙网络热点信息播报 MCP Server）方式接入。
- 个性化推荐暂无公开测试接口，需加钉钉群 101930016606 以离线形式支持测试。

由于播报单按"版本"而非"请求"计费，客户端应对当日版本做缓存，避免无意义的重复拉取；但只要调整了频道/条数/风格参数就会生成新版本并重新计费，需在参数设计上留意。

## 四、开通与账单

| 应用 | 开通要求 |
| --- | --- |
| 影视传媒视频理解 | 需开通 `sfm_videoanalysis_public_cn` |
| 视频智能拆条 | 需先免费开通影视传媒视频理解（同上商品码） |
| 作文批改 | 需开通 `sfm_quanmiaoAPI_public_cn` |
| 车机热点问答 | 播报单：`sfm_newshotlist_public_cn`；推荐/问答：`sfm_quanmiaoAPI_public_cn` |
| 其余 token 计费类应用 | 直接在控制台应用广场体验并调用 API |

账单统一在阿里云费用中心「账单详情」页查询（`usercenter2.aliyun.com/finance/expense-report/expense-detail`）。对单价有疑问时可对照百炼「计费项」公示价格。

## 五、失败任务的计费规则

所有应用遵循同一规则：以最后一个事件消息的 `event` 判断——

- `event = task-failed`：**整单不计费**；
- 其他情况：**已成功部分计费，失败部分不计费**，客户端页面立即中断并展示状态。

因此流式调用方务必消费到最后一个事件再判定成败，不要在中途断连后自行推断计费结果。视频类的"多模态信息处理"与"角色识别"均按**实际成功处理的视频总时长**计费，与该规则一致。

## 六、其他注意事项

- **扩容**：token 计费类应用支持基模扩容升级，需联系官方或加钉钉群 116015001424 咨询；视频类应用的并发扩容则可自助通过配置接口完成（上限 30 并发）。
- **字幕编码**：上传 SRT（SubRip）格式的 ASR 数据若解析报错，先将文件转为标准 UTF-8 编码。
- **免费体验边界**："效果调试"页面免费仅限控制台调试，API 调用一律计费。

> **注意**：多篇原始文档的计费说明表述为"根据您实际选取的大模型的**输出、输出** token 总数做计量"，与计费详情表中区分输入/输出单价的事实矛盾，应为"输入、输出"的笔误。实际按输入与输出分别计价。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


