# agent development light application billing document

全妙轻应用系列是百炼平台 Agent 开发模块下的一组场景化 AI Agent，覆盖电商文案、影视剧本、视频理解、企业数据挖掘、内容审核、教育批改等垂直领域。所有轻应用均采用**后付费（按量计费）**模式，开通服务本身不产生费用，仅在实际调用 API 时根据用量计费。本文汇总各轻应用的计费模型、价格明细、使用限制及常见问题，供开发者在接入前评估成本。

---

## 计费总览

各轻应用的计费方式可归为三类：

| 计费类型 | 适用应用 | 计量维度 |
|---------|---------|---------|
| **按 Token 计费** | 电商零售推广文案写作、电商文案智能可控生成、影视互娱剧本创作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核、作文批改 | 输入 + 输出 Token 总量 |
| **按次计费** | 车机网络热点信息互动问答 | 调用次数 / 版本数 |
| **混合计费**（Token + 视频时长 + 可选增值项） | 影视传媒视频理解、视频智能拆条 | Token + 视频处理时长 + 并发配额 |

> **注意**：千问系列模型的免费额度**不适用于**影视传媒视频理解和视频智能拆条功能，详见 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 和 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md)。

---

## 一、按 Token 计费的应用

### 1.1 通用文本类应用共享模型价格

以下应用共享相同的千问系列模型定价（单位：元/千 Tokens）：

| 模型 | 输入价格 | 输出价格 | 适用应用 |
|------|---------|---------|---------|
| 千问-Plus / Plus-Latest | 0.0008 | 0.002 | 电商零售推广文案写作、电商文案智能可控生成、VOC 挖掘、线索挖掘、内容安全审核 |
| 千问-Max / Max-Latest | 0.0024 | 0.0096 | 同上 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 | 电商零售推广文案写作、电商文案智能可控生成 |
| DeepSeek-R1 | 0.002 | 0.008 | 电商零售推广文案写作、电商文案智能可控生成 |
| Qwen-Long | 0.0005 | 0.002 | VOC 挖掘、线索挖掘、内容安全审核 |

详细价格表参见 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)。

### 1.2 电商文案智能可控生成 — 额外模型

除上述通用模型外，该应用还支持两个专用模型：

| 模型 | 输入价格 | 输出价格 |
|------|---------|---------|
| 全妙可控式 LLM 标准版 | 0.0008 | 0.002 |
| 全妙可控式 LLM 高级版 | 0.003 | 0.009 |

### 1.3 影视互娱剧本创作

该应用使用独立的全妙定制模型，输入输出同价：

| 模型 | 输入价格 | 输出价格 |
|------|---------|---------|
| 全妙-Max | 0.06 | 0.06 |

> **注意**：全妙-Max 的单价（0.06 元/千 Tokens）远高于千问-Max（输入 0.0024 / 输出 0.0096），选型时需关注成本差异。

### 1.4 作文批改

作文批改使用专用模型体系，输入输出同价：

| 模型 | 价格（元/千 Tokens） |
|------|---------------------|
| 作文批改模型 1 | 0.015 |
| 作文批改轻量模型 | 0.0015 |
| 自定义批改模型 | 0.0015 |
| 通义千问-OCR 模型 | 0.01 |
| 通义千问-OCR 轻量模型 | 0.0006 |

开通地址：[作文批改开通页面](https://common-buy.aliyun.com/?commodityCode=sfm_quanmiaoAPI_public_cn)。

---

## 二、按次计费 — 车机网络热点信息互动问答

该应用按功能模块分别计费，不按 Token 计量：

| 计费项 | 单价 | 说明 |
|-------|------|------|
| 获取播报单及聚合摘要风格化 | **1 元/次** | 每天 3 版（7:00、13:00、19:00），同版本多次调用只收 1 元；修改频道/热点条数/风格导致版本变化则重新计费 |
| 个性化内容推荐 | **0.009 元/次** | 每推荐一次收费 |
| 新闻问答互动 | **0.018 元/次** | 每次提问收费，支持联网搜索与答案配图 |

**开通要求**：
- 仅使用播报单功能 → 开通「新闻榜单订阅」商品
- 同时使用个性化推荐和问答 → 还需开通「全妙智能检索生成应用后付费 API」商品

该应用也支持通过 MCP Server 形式接入。

---

## 三、混合计费 — 视频类应用

影视传媒视频理解与视频智能拆条采用相同的计费架构：**大模型推理（必选）+ 多模态信息处理（必选）+ 可选增值项**。

### 3.1 运行模式与限制

| 参数 | 实时模式（在线） | 异步模式（离线，推荐） |
|------|----------------|---------------------|
| 免费并发 | 1 个/主账号 | 2 个/主账号 |
| 最大并发 | 不支持扩容 | 最多 30 并发 |
| 单视频时长上限 | 30 分钟 | 1 小时 |
| 单视频大小上限 | 200 MB | 450 MB |
| 分辨率上限 | 1080P | 1080P |
| 队列容量 | — | ≤ 10 万个视频文件 |

### 3.2 大模型推理价格

**影视传媒视频理解**支持的模型（元/千 Tokens）：

| 模型 | 输入 | 输出 |
|------|------|------|
| Qwen-VL-Post | 0.0015 | 0.0045 |
| 全妙 VL-turbo | 0.0008 | 0.002 |
| 全妙 VL-plus | 0.0016 | 0.004 |
| 全妙 VL-max（思考/非思考） | 0.004 | 0.01 |
| 全妙 LLM-turbo | 0.0008 | 0.002 |
| 全妙 LLM-plus | 0.0024 | 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 | 0.0192 |

**视频智能拆条**支持的模型（元/千 Tokens）：

| 模型 | 输入 | 输出 |
|------|------|------|
| 全妙 LLM-turbo | 0.0008 | 0.002 |
| 全妙 LLM-plus | 0.0024 | 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 | 0.0192 |
| DeepSeek-R1 | 0.004 | 0.016 |

> **注意**：DeepSeek-R1 在不同应用中的定价不一致——电商文案类应用中为输入 0.002 / 输出 0.008，而视频智能拆条中为输入 0.004 / 输出 0.016（翻倍）。请以各应用自身的计费文档为准。

### 3.3 多模态信息处理（必选）

两个视频类应用均为 **2.8 元/小时**，按实际成功处理的视频总时长计费。视频智能拆条的多模态处理包含视频格式转化、连接、分镜、抽帧、ASR 识别。

### 3.4 可选增值项

| 增值项 | 影视传媒视频理解 | 视频智能拆条 |
|-------|----------------|-------------|
| 角色识别 | 0.03 元/分钟视频 | — |
| 分镜增强（VL + OCR） | — | 全妙 VL：输入 0.0016 / 输出 0.004；OCR：输入 0.0003 / 输出 0.0005（元/千 Tokens） |
| 增加并发配额（仅异步） | 1 元/小时 × 并发数 | 1 元/小时 × 并发数 |

**并发计费时间**：从提交任务到任务执行结束。优先使用免费并发，免费并发占满后才启用付费并发。可通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`（视频理解）或 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条）接口管理并发。

### 3.5 节省计划（仅影视传媒视频理解）

承诺一定期限内消费一定金额，可享受折扣（大模型推理部分无折扣）：

| 承诺消费金额（元） | 多模态信息处理折扣 | 角色识别折扣 | 扩并发折扣 |
|------------------|------------------|------------|-----------|
| 10,000 | 0.70 | 0.85 | 0.95 |
| 20,000 | 0.65 | 0.80 | 0.90 |
| 50,000 | 0.60 | 0.75 | 0.80 |
| 100,000 | 0.50 | 0.70 | 0.70 |
| 200,000 | 0.40 | 0.60 | 0.65 |

购买方式为全预付、1 年期，下单立即生效，支持退订。

---

## 四、通用规则与注意事项

### 任务失败计费

所有轻应用遵循统一规则：检查最后一个事件消息的 `event` 字段——若为 `task-failed` 则**不计费**；其他情况下，已成功运行的部分正常计费，失败部分不计费。客户端页面会立即中断并展示状态。

### 免费体验

按 Token 计费的文本类应用（电商文案、VOC 挖掘、线索挖掘、内容安全审核等）在控制台的「效果调试」页面提供免费体验，不产生费用。

### 扩容支持

文本类应用支持基模的扩容升级以满足算力需求，需联系官方或加入钉钉群（群号 116015001424）咨询。

### 账单查询

所有轻应用的费用均可在阿里云费用中心统一查看：[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)。

### 开通前置条件

- **视频智能拆条**需先开通「影视传媒视频理解」（免费开通），两者共用开通入口。
- **作文批改**需单独开通对应商品。
- **车机热点问答**根据使用的功能模块需开通不同商品组合。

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


