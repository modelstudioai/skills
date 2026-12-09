# agent development light application billing document

全妙轻应用系列是百炼平台 Agent 开发中的一组场景化 AI Agent，覆盖电商文案、影视创作、视频理解、企业数据挖掘、内容审核、作文批改等场景。所有轻应用均采用**后付费（按量计费）**模式，开通服务本身不产生费用，仅在实际调用 API 时根据用量计费。本文汇总各轻应用的计费模型、价格明细、使用限制及常见问题，帮助开发者快速评估成本并合理选型。

---

## 计费总览

全妙轻应用的计费方式分为三类：

| 计费类型 | 适用应用 | 计量维度 |
|---------|---------|---------|
| **按 Token 计费** | 电商零售推广文案写作、电商文案智能可控生成、影视互娱剧本创作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核、作文批改 | 输入 + 输出 Token 总量 |
| **按次计费** | 车机网络热点信息互动问答 | 调用次数 / 版本数 |
| **混合计费（Token + 时长 + 并发）** | 影视传媒视频理解、视频智能拆条 | 大模型推理 Token + 视频处理时长 + 可选并发配额 |

> **注意**：千问系列模型的免费额度**不适用于**影视传媒视频理解和视频智能拆条功能，详见 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 和 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md)。

---

## 按 Token 计费的应用

### 通用文本类应用

以下应用共享相似的模型选项和定价结构，均支持在"效果调试"页面免费体验：

- **电商零售推广文案写作**
- **电商文案智能可控生成**
- **泛企业 VOC 挖掘**
- **泛企业线索挖掘**
- **网络内容安全审核**

#### 常用模型价格表

| 模型 | 输入价格（元/千tokens） | 输出价格（元/千tokens） | 可用应用 |
|------|----------------------|----------------------|---------|
| 千问-Plus / Plus-Latest | 0.0008 | 0.002 | 全部五个应用 |
| 千问-Max / Max-Latest | 0.0024 | 0.0096 | 全部五个应用 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 | 电商零售推广文案写作、电商文案智能可控生成 |
| DeepSeek-R1 | 0.002 | 0.008 | 电商零售推广文案写作、电商文案智能可控生成 |
| Qwen-Long | 0.0005 | 0.002 | 泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核 |
| 全妙可控式 LLM 标准版 | 0.0008 | 0.002 | 仅电商文案智能可控生成 |
| 全妙可控式 LLM 高级版 | 0.003 | 0.009 | 仅电商文案智能可控生成 |

详细定价参见 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) 和 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md)。

> **注意**：电商零售推广文案写作文档中模型名称为"千问Q-Plus-Latest"，而电商文案智能可控生成文档中为"千问-Q-Plus-Latest"（多一个连字符），实际应为同一模型，以控制台显示为准。

### 影视互娱剧本创作

该应用使用专用模型，定价显著高于通用文本类应用：

| 模型 | 输入价格（元/千tokens） | 输出价格（元/千tokens） |
|------|----------------------|----------------------|
| 全妙-Max | 0.06 | 0.06 |

输入输出同价，约为千问-Max 价格的 25 倍（输入）和 6.25 倍（输出），开发者需注意成本控制。

### 作文批改

作文批改提供多种专用模型，输入输出同价：

| 模型 | 价格（元/千tokens） |
|------|-------------------|
| 作文批改模型1 | 0.015 |
| 作文批改轻量模型 | 0.0015 |
| 自定义批改模型 | 0.0015 |
| 通义千问-OCR 模型 | 0.01 |
| 通义千问-OCR 轻量模型 | 0.0006 |

使用前需通过 [作文批改开通页面](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) 开通服务。

---

## 按次计费的应用：车机网络热点信息互动问答

该应用采用**开通型后付费**，按功能模块分别计费：

| 功能 | 单价 | 说明 |
|------|------|------|
| 获取播报单及聚合摘要风格化 | **1 元/次** | 每天 3 版（7:00、13:00、19:00），同版本多次调用只收 1 元；修改频道/热点条数/风格会产生新版本并重新计费 |
| 个性化内容推荐 | **0.009 元/次** | 每推荐一次收费 |
| 新闻问答互动 | **0.018 元/次** | 每次提问收费，支持联网搜索和答案配图 |

**开通要求**：
- 仅使用播报单功能：开通 [新闻榜单订阅](https://common-buy.aliyun.com/?commodityCode=sfm_newshotlist_public_cn)
- 使用个性化推荐 + 问答互动：还需开通 [全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn)

该应用还支持通过 MCP Server 形式接入，详见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。

---

## 混合计费的应用：视频理解与视频智能拆条

影视传媒视频理解和视频智能拆条共享相同的架构设计，均提供**实时模式**和**异步模式**，推荐优先使用异步模式。

### 运行模式与限制

| 参数 | 实时模式（在线调用） | 异步模式（离线调用） |
|------|-------------------|-------------------|
| 免费并发 | 1 个/主账号 | 2 个/主账号 |
| 最大并发 | 不支持扩容 | 最多 30 个（付费扩容） |
| 单视频时长上限 | 30 分钟 | 1 小时 |
| 单视频大小上限 | 200 MB | 450 MB |
| 分辨率上限 | 1080P | 1080P |
| 队列任务上限 | — | 10 万个视频文件 |

### 计费组成

费用由三部分叠加：

**① 大模型推理（必选）**——按 Token 计费

影视传媒视频理解支持的模型：

| 模型 | 输入（元/千tokens） | 输出（元/千tokens） |
|------|-------------------|-------------------|
| Qwen-VL-Post | 0.0015 | 0.0045 |
| 全妙 VL-turbo | 0.0008 | 0.002 |
| 全妙 VL-plus | 0.0016 | 0.004 |
| 全妙 VL-max（思考/非思考） | 0.004 | 0.01 |
| 全妙 LLM-turbo | 0.0008 | 0.002 |
| 全妙 LLM-plus | 0.0024 | 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 | 0.0192 |

视频智能拆条支持的模型：

| 模型 | 输入（元/千tokens） | 输出（元/千tokens） |
|------|-------------------|-------------------|
| 全妙 LLM-turbo | 0.0008 | 0.002 |
| 全妙 LLM-plus | 0.0024 | 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 | 0.0192 |
| DeepSeek-R1 | 0.004 | 0.016 |

> **注意**：DeepSeek-R1 在不同应用中的定价不一致——电商文案类应用中为输入 0.002 / 输出 0.008 元/千tokens，而视频智能拆条中为输入 0.004 / 输出 0.016 元/千tokens（翻倍）。这可能是因为视频场景下的推理链路更复杂，具体以各应用计费文档为准。

**② 多模态信息处理（必选）**——按视频时长计费

- **2.8 元/小时**，按实际成功处理的视频总时长计费
- 包含视频格式转化、连接、分镜、抽帧、ASR 识别等处理

**③ 可选增值项**

| 增值项 | 适用应用 | 价格 |
|--------|---------|------|
| 角色识别 | 影视传媒视频理解 | 0.03 元/分钟视频 |
| 分镜增强（全妙 VL） | 视频智能拆条 | 输入 0.0016 / 输出 0.004 元/千tokens |
| 分镜增强（OCR） | 视频智能拆条 | 输入 0.0003 / 输出 0.0005 元/千tokens |
| 增加并发配额 | 两者均支持（仅异步模式） | 1 元/小时 × 并发数 |

**并发计费说明**：时间从提交任务开始计算到任务执行结束。系统优先使用免费并发，免费并发占满后才使用付费并发。可通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`（视频理解）或 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条）接口查看和调整并发。

### 节省计划（仅影视传媒视频理解）

影视传媒视频理解提供预付费节省计划，可抵扣多模态信息处理、角色识别、扩并发的费用（**大模型推理不享受折扣**）。

| 承诺消费金额（元） | 多模态信息处理折扣 | 角色识别折扣 | 扩并发折扣 |
|------------------|------------------|------------|----------|
| 10,000 | 7 折 | 8.5 折 | 9.5 折 |
| 20,000 | 6.5 折 | 8 折 | 9 折 |
| 50,000 | 6 折 | 7.5 折 | 8 折 |
| 100,000 | 5 折 | 7 折 | 7 折 |
| 200,000 | 4 折 | 6 折 | 6.5 折 |

- 付款类型：全预付，购买时长 1 年
- 期满未使用的费用不返还，但支持退订
- 对现有按量付费模式无影响

---

## 开通与账单

### 开通地址汇总

| 应用 | 开通方式 |
|------|---------|
| 影视传媒视频理解 / 视频智能拆条 | [视频理解开通](https://common-buy.aliyun.com/?commodityCode=sfm_videoanalysis_public_cn)（免费开通，拆条依赖此服务） |
| 车机热点 - 播报单 | [新闻榜单订阅](https://common-buy.aliyun.com/?commodityCode=sfm_newshotlist_public_cn) |
| 车机热点 - 推荐与问答 / 作文批改 | [全妙智能检索生成应用后付费 API](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn) |
| 其他文本类应用 | 直接在百炼控制台应用市场开通 |

### 账单查询

所有应用统一在阿里云费用中心查看：[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)。

---

## 常见问题

### 任务中途失败如何计费？

所有轻应用遵循统一规则：检查最后一个事件消息的 `event` 字段——若为 `task-failed` 则**不计费**；其他情况下，已成功运行的部分正常计费，失败部分不计费。客户端页面会立即中断并展示状态。

### 如何扩容？

- **文本类应用**：支持基模扩容升级，联系官方或加入钉钉群（群号 116015001424）咨询
- **视频类应用**：通过配置接口自助扩缩并发，最多 30 并发

### SRT 字幕解析错误怎么办？

上传 SRT（SubRip 字幕）格式的 ASR 数据时如遇解析错误，请将文件转为标准 UTF-8 编码。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


