# agent development light application billing document

全妙轻应用系列是百炼平台 Agent 开发模块下的一组场景化 AI Agent，涵盖电商文案、影视传媒、企业智能、内容安全、教育批改等场景。各轻应用均采用**后付费（按量计费）**模式，根据实际调用的模型 Token 用量或功能调用次数收费。本文汇总各轻应用的计费规则、支持模型及价格，供开发者在接入前评估成本。

---

## 计费总览

全妙轻应用共包含 10 个场景化 Agent，按计费方式可分为三类：

| 计费类型 | 适用轻应用 |
|---|---|
| **按 Token 计费**（输入/输出分别计价） | 电商零售推广文案写作、电商文案智能可控生成、影视互娱剧本创作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核、作文批改 |
| **Token + 视频时长 + 可选增值项** | 影视传媒视频理解、视频智能拆条 |
| **按调用次数计费** | 车机网络热点信息互动问答 |

完整的应用列表见 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)。

---

## 一、按 Token 计费的轻应用

### 通用计费规则

- 系统根据实际选取的大模型的**输入与输出 Token 总数**分别计量，采用后付费模式。
- 部分应用（电商零售推广文案写作、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核）在"效果调试"页面提供**免费体验**。
- 如需基模扩容升级，可联系钉钉群（群号 `116015001424`）。

### 电商类应用

**电商零售推广文案写作**和**电商文案智能可控生成**共享大部分模型选项，但后者额外支持全妙可控式 LLM 系列。

| 模型 | 输入价格（元/千tokens） | 输出价格（元/千tokens） | 适用应用 |
|---|---|---|---|
| 千问-Plus / Plus-Latest | 0.0008 | 0.002 | 两者均支持 |
| 千问-Max / Max-Latest | 0.0024 | 0.0096 | 两者均支持 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 | 两者均支持 |
| DeepSeek-R1 | 0.002 | 0.008 | 两者均支持 |
| 全妙可控式LLM标准版 | 0.0008 | 0.002 | 仅电商文案智能可控生成 |
| 全妙可控式LLM高级版 | 0.003 | 0.009 | 仅电商文案智能可控生成 |

详见 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) 和 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)。

### 影视互娱剧本创作

仅支持单一模型：

| 模型 | 输入价格（元/千tokens） | 输出价格（元/千tokens） |
|---|---|---|
| 全妙-Max | 0.06 | 0.06 |

> **注意**：该应用的单价显著高于其他轻应用（输入输出均为 0.06 元/千tokens），接入前请充分评估成本。

### 泛企业类 & 网络内容安全审核

泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核三个应用支持的模型和价格完全一致：

| 模型 | 输入价格（元/千tokens） | 输出价格（元/千tokens） |
|---|---|---|
| 千问-Plus / Plus-Latest | 0.0008 | 0.002 |
| 千问-Max / Max-Latest | 0.0024 | 0.0096 |
| Qwen-Long | 0.0005 | 0.002 |

其中 Qwen-Long 的输入价格最低（0.0005 元/千tokens），适合长文本处理场景。

### 作文批改

作文批改使用专用模型体系，输入输出同价：

| 模型 | 价格（元/千tokens，输入=输出） |
|---|---|
| 作文批改模型1 | 0.015 |
| 作文批改轻量模型 | 0.0015 |
| 自定义批改模型 | 0.0015 |
| 通义千问-OCR模型 | 0.01 |
| 通义千问-OCR轻量模型 | 0.0006 |

开通地址为全妙智能检索生成应用后付费 API（commodityCode: `sfm_quanmiaoAPI_public_cn`）。

---

## 二、视频处理类轻应用

影视传媒视频理解和视频智能拆条采用复合计费结构：**大模型推理（必选）+ 多模态信息处理（必选）+ 可选增值项**。

### 调用模式与限制

两个应用均提供实时和异步两种模式，推荐优先使用异步模式：

| 参数 | 实时模式（在线） | 异步模式（离线） |
|---|---|---|
| 免费并发数 | 1（不可扩展） | 2（可扩展至 30） |
| 单视频最大时长 | 30 分钟 | 1 小时 |
| 单视频最大体积 | 200 MB | 450 MB |
| 最大分辨率 | 1080P | 1080P |
| 队列上限 | — | 10 万个视频文件 |

> **注意**：千问系列模型的新人免费额度**不适用于**影视传媒视频理解和视频智能拆条功能。

### 大模型推理价格

**影视传媒视频理解**支持的模型更多，包含 VL（视觉语言）系列：

| 模型 | 输入（元/千tokens） | 输出（元/千tokens） | 视频理解 | 智能拆条 |
|---|---|---|---|---|
| Qwen-VL-Post | 0.0015 | 0.0045 | ✓ | ✗ |
| 全妙VL-turbo | 0.0008 | 0.002 | ✓ | ✗ |
| 全妙VL-plus | 0.0016 | 0.004 | ✓ | ✗ |
| 全妙VL-max（思考/非思考） | 0.004 | 0.01 | ✓ | ✗ |
| 全妙LLM-turbo | 0.0008 | 0.002 | ✓ | ✓ |
| 全妙LLM-plus | 0.0024 | 0.0096 | ✓ | ✓ |
| 全妙LLM-max（思考/非思考） | 0.0048 | 0.0192 | ✓ | ✓ |
| DeepSeek-R1 | 0.004 | 0.016 | ✗ | ✓ |

> **注意**：DeepSeek-R1 在电商类应用中的价格为输入 0.002 / 输出 0.008 元/千tokens，而在视频智能拆条中为输入 0.004 / 输出 0.016 元/千tokens，价格翻倍。不同应用场景下的同名模型定价可能不同，请以各应用计费文档为准。

### 多模态信息处理（必选）

两个应用均为 **2.8 元/小时**，按实际成功处理的视频总时长计费。视频智能拆条的多模态处理包含视频格式转化、连接、分镜、抽帧、ASR 识别。

### 可选增值项

| 增值项 | 影视传媒视频理解 | 视频智能拆条 |
|---|---|---|
| 角色识别 | 0.03 元/分钟视频 | — |
| 分镜增强（全妙VL） | — | 输入 0.0016 / 输出 0.004 元/千tokens |
| 分镜增强（OCR） | — | 输入 0.0003 / 输出 0.0005 元/千tokens |
| 增加并发配额 | 1 元/小时 × 并发数 | 1 元/小时 × 并发数 |

并发配额的计费时间从任务提交开始到执行结束为止。上传任务优先使用免费并发，免费并发占满后才使用付费并发。可通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig`（视频理解）或 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`（智能拆条）接口管理并发。

详见 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 和 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md)。

### 节省计划（仅影视传媒视频理解）

影视传媒视频理解提供预付费节省计划，可抵扣多模态信息处理、角色识别、增加并发配额的费用（**大模型推理无折扣**）。购买时长 1 年，全预付，支持退订。

| 承诺消费金额（元） | 多模态信息处理折扣 | 角色识别折扣 | 扩并发折扣 |
|---|---|---|---|
| 10,000 | 7 折 | 8.5 折 | 9.5 折 |
| 20,000 | 6.5 折 | 8 折 | 9 折 |
| 50,000 | 6 折 | 7.5 折 | 8 折 |
| 100,000 | 5 折 | 7 折 | 7 折 |
| 200,000 | 4 折 | 6 折 | 6.5 折 |

---

## 三、按调用次数计费：车机网络热点信息互动问答

该应用采用开通型后付费，开通本身不产生费用，按功能调用次数计费：

| 计费项 | 单价 | 说明 |
|---|---|---|
| 获取播报单及聚合摘要风格化 | 1 元/次 | 每天 3 版（7:00、13:00、19:00），同版本多次调用只收 1 元；修改频道/热点条数/风格导致版本变化则重新计费 |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次收费 |
| 新闻问答互动 | 0.018 元/次 | 每提问一次收费，支持联网搜索问答及答案配图 |

**开通要求**：
- 仅使用播报单功能：开通"新闻榜单订阅"（commodityCode: `sfm_newshotlist_public_cn`）
- 使用个性化推荐 + 新闻问答：需同时开通"全妙智能检索生成应用后付费 API"（commodityCode: `sfm_quanmiaoAPI_public_cn`）

该应用还支持通过 MCP Server 形式接入。

---

## 四、通用注意事项

### 任务失败计费规则

所有轻应用遵循统一的失败计费逻辑：
- 最后一个事件消息的 event 为 `task-failed` → **不计费**
- 部分成功部分失败 → 成功部分计费，失败部分不计费
- 客户端页面会立即中断并展示状态

### 账单查询

所有轻应用的账单统一在阿里云费用中心查看：[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)。

### 开通前置依赖

- **视频智能拆条**需先开通影视传媒视频理解（免费开通），两者共用开通入口（commodityCode: `sfm_videoanalysis_public_cn`）。
- **作文批改**和**车机热点问答的部分功能**共用同一个商品入口（commodityCode: `sfm_quanmiaoAPI_public_cn`）。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)


