# agent development light application billing document

全妙轻应用系列是百炼平台 Agent 开发模块下的场景化 AI 能力集合，涵盖电商文案、影视传媒、企业智能、内容安全等多个垂直领域。所有轻应用均采用**后付费（按量计费）**模式，根据实际调用的模型 Token 用量或功能调用次数进行结算。本文汇总各轻应用的计费规则、支持模型及价格，帮助开发者快速评估成本并做出选型决策。

## 轻应用总览与计费模式分类

根据 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)，当前共有 **10 个轻应用**，按计费方式可分为三类：

| 计费类型 | 适用轻应用 |
|---|---|
| **纯 Token 计费** | 电商零售推广文案写作、电商文案智能可控生成、影视互娱剧本创作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核、作文批改 |
| **Token + 视频时长复合计费** | 影视传媒视频理解、视频智能拆条 |
| **按调用次数计费** | 车机网络热点信息互动问答 |

## 纯 Token 计费类轻应用

### 通用千问系列模型价格

以下模型在多个轻应用中共享相同定价（单位：元/千 tokens）：

| 模型 | 输入价格 | 输出价格 | 适用轻应用 |
|---|---|---|---|
| 千问-Max / Max-Latest | 0.0024 | 0.0096 | 电商文案写作、电商可控生成、VOC 挖掘、线索挖掘、内容安全审核 |
| 千问-Plus / Plus-Latest | 0.0008 | 0.002 | 同上 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 | 电商文案写作、电商可控生成 |
| DeepSeek-R1 | 0.002 | 0.008 | 电商文案写作、电商可控生成 |
| Qwen-Long | 0.0005 | 0.002 | VOC 挖掘、线索挖掘、内容安全审核 |

> **注意**：DeepSeek-R1 在电商类轻应用中的价格为输入 0.002 / 输出 0.008 元/千 tokens，但在 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 中为输入 0.004 / 输出 0.016 元/千 tokens，价格翻倍。开发者在不同场景选用同一模型时需注意价差。

### 专用模型价格

部分轻应用提供专属模型：

**电商文案智能可控生成**（详见 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md)）额外支持：

| 模型 | 输入价格 | 输出价格 |
|---|---|---|
| 全妙可控式 LLM 标准版 | 0.0008 | 0.002 |
| 全妙可控式 LLM 高级版 | 0.003 | 0.009 |

**影视互娱剧本创作**仅使用单一模型：

| 模型 | 输入价格 | 输出价格 |
|---|---|---|
| 全妙-Max | 0.06 | 0.06 |

**作文批改**使用独立的批改与 OCR 模型体系：

| 模型 | 输入价格 | 输出价格 |
|---|---|---|
| 作文批改模型 1 | 0.015 | 0.015 |
| 作文批改轻量模型 | 0.0015 | 0.0015 |
| 自定义批改模型 | 0.0015 | 0.0015 |
| 通义千问-OCR 模型 | 0.01 | 0.01 |
| 通义千问-OCR 轻量模型 | 0.0006 | 0.0006 |

### 免费体验与扩容

纯 Token 计费类轻应用（电商文案写作、VOC 挖掘、线索挖掘、内容安全审核等）均在控制台"效果调试"页面提供**免费体验**。如需基模扩容升级，可联系钉钉群（群号 `116015001424`）。

## 视频类轻应用（复合计费）

[影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 和视频智能拆条采用相同的架构，费用由多个计费项叠加组成。

### 调用模式与限制

| 参数 | 实时模式（在线） | 异步模式（离线，推荐） |
|---|---|---|
| 免费并发数 | 1（不可扩展） | 2（可扩展至 30） |
| 单视频最大时长 | 30 分钟 | 1 小时 |
| 单视频最大体积 | 200 MB | 450 MB |
| 最大分辨率 | 1080P | 1080P |
| 队列上限 | — | 10 万个视频文件 |

> **注意**：千问系列模型的新人免费额度**不适用于**影视传媒视频理解和视频智能拆条功能。

### 费用构成

每次调用的总费用 = **大模型推理费** + **多模态信息处理费** + **可选增值项**。

**① 大模型推理（必选，按 Token 计费）**

影视传媒视频理解支持的模型更多，包含 VL（视觉语言）系列：

| 模型 | 输入（元/千 Token） | 输出（元/千 Token） | 视频理解 | 智能拆条 |
|---|---|---|---|---|
| 全妙 LLM-turbo | 0.0008 | 0.002 | ✓ | ✓ |
| 全妙 LLM-plus | 0.0024 | 0.0096 | ✓ | ✓ |
| 全妙 LLM-max（含思考模式） | 0.0048 | 0.0192 | ✓ | ✓ |
| Qwen-VL-Post | 0.0015 | 0.0045 | ✓ | ✗ |
| 全妙 VL-turbo | 0.0008 | 0.002 | ✓ | ✗ |
| 全妙 VL-plus | 0.0016 | 0.004 | ✓ | ✗ |
| 全妙 VL-max（含思考模式） | 0.004 | 0.01 | ✓ | ✗ |
| DeepSeek-R1 | 0.004 | 0.016 | ✗ | ✓ |

**② 多模态信息处理（必选）**：**2.8 元/小时**，按实际成功处理的视频总时长计费。包含视频格式转化、连接、分镜、抽帧、ASR 识别等预处理。

**③ 可选增值项**：

| 增值项 | 价格 | 适用场景 |
|---|---|---|
| 角色识别 | 0.03 元/分钟视频 | 仅视频理解 |
| 分镜增强（全妙 VL） | 输入 0.0016 / 输出 0.004 元/千 Token | 仅智能拆条 |
| 分镜增强（OCR） | 输入 0.0003 / 输出 0.0005 元/千 Token | 仅智能拆条 |
| 增加并发配额 | 1 元/小时 × 并发数 | 两者均支持（仅异步模式） |

并发配额的计费时间从**任务提交时刻**算起至**任务执行结束**为止。系统优先使用免费并发，免费并发全部占用后才启用付费并发。可通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`（视频理解）或 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条）接口管理并发。

### 节省计划（仅视频理解）

影视传媒视频理解提供预付费节省计划，可抵扣多模态信息处理、角色识别和扩并发费用（**大模型推理不享受折扣**）。购买时长 1 年，全预付，支持退订。

| 承诺消费金额（元） | 多模态信息处理折扣 | 角色识别折扣 | 扩并发折扣 |
|---|---|---|---|
| 10,000 | 7 折 | 8.5 折 | 9.5 折 |
| 20,000 | 6.5 折 | 8 折 | 9 折 |
| 50,000 | 6 折 | 7.5 折 | 8 折 |
| 100,000 | 5 折 | 7 折 | 7 折 |
| 200,000 | 4 折 | 6 折 | 6.5 折 |

## 按次计费类：车机网络热点信息互动问答

该应用不按 Token 计费，而是按功能调用次数收费：

| 功能 | 单价 | 计费规则 |
|---|---|---|
| 获取播报单及风格化摘要 | 1 元/版本 | 每天 3 版（7:00、13:00、19:00），同版本多次调用只收 1 次；修改频道/热点条数/风格产生新版本则重新计费 |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次计费一次 |
| 新闻问答互动 | 0.018 元/次 | 每提问一次计费一次 |

开通方式取决于所需功能范围：
- 仅需播报单 → 开通「新闻榜单订阅」商品
- 需要个性化推荐或问答 → 同时开通「全妙智能检索生成应用后付费 API」商品

该应用还支持通过 MCP Server 形式接入。

## 失败任务的计费规则

所有轻应用遵循统一的失败计费策略：检查最后一个事件消息的 `event` 字段——若为 `task-failed`，则**整个任务不计费**；若任务部分成功后中断，则**成功部分正常计费，失败部分不计费**。客户端会立即中断并展示状态。

## 账单查询

所有轻应用的账单统一在阿里云费用中心查看：[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


