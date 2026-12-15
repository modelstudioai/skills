# agent development light application billing document

全妙轻应用系列（Quanmiao Light Application）是百炼平台提供的场景化 AI Agent 能力，涵盖电商文案、影视理解、企业挖掘等多个垂直领域。本文档汇总了各轻应用的计费模式、支持模型及价格详情，旨在帮助开发者评估成本并选择合适的调用方式。所有应用均采用后付费模式，具体费用依据实际调用的模型类型及 Token 消耗量或处理时长计算。

## 1. 通用计费原则与注意事项

### 计费模式
绝大多数文本生成类轻应用（如电商文案、VOC挖掘等）采用**按 Token 计费**的后付费模式。系统根据实际选取的大模型的输入和输出 Token 总数进行计量 [原文标题](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)。

> **注意**：部分视频类应用（如影视传媒视频理解、视频智能拆条）除了 Token 费用外，还包含“多模态信息处理”的按时长计费项，且不同模式的并发限制差异较大，需仔细区分实时与异步模式。

### 失败任务计费规则
对于所有轻应用，若任务运行中途失败，计费逻辑如下：
- 如果最后一个事件消息的 `event` 为 `task-failed`，则**不计费**。
- 其他运行成功的部分正常计费，失败部分不计费。
- 产品客户端页面会立即中断并展示状态 [原文标题](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md)。

### 免费体验与扩容
- **免费体验**：多数文本类应用在“效果调试”页面提供免费的体验功能。
- **基模扩容**：支持基模的扩容升级以满足算力需求。如需扩容，建议联系官方或加入钉钉群咨询（群号：116015001424）。

## 2. 文本生成类应用计费详情

此类应用主要依赖千问系列（Qwen）及 DeepSeek 模型，价格结构相对统一。

| 应用名称 | 支持模型示例 | 输入价格 (¥/千tokens) | 输出价格 (¥/千tokens) | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| **电商零售推广文案写作** | 千问-Max-Latest | 0.0024 | 0.0096 | 支持基模扩容 |
| | 千问-Plus-Latest | 0.0008 | 0.002 | |
| | DeepSeek-R1 | 0.002 | 0.008 | |
| **电商文案智能可控生成** | 全妙可控式LLM标准版 | 0.0008 | 0.002 | 含专用可控模型 |
| | 全妙可控式LLM高级版 | 0.003 | 0.009 | |
| **泛企业VOC/线索挖掘** | Qwen-Long | 0.0005 | 0.002 | 适合长文本处理 |
| | 千问-Plus | 0.0008 | 0.002 | |
| **网络内容安全审核** | 千问-Max | 0.0024 | 0.0096 | 同电商文案价格体系 |
| **作文批改** | 作文批改模型1 | 0.015 | 0.015 | 专用垂直模型 |
| | 通义千问-OCR轻量模型 | 0.0006 | 0.0006 | 用于图片文字识别 |

*注：以上数据基于 [原文标题](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) 及 [原文标题](../../raw/_short/composition-correction-billing-c5a236387b305558.md) 整理。*

## 3. 视频与多媒体类应用计费详情

视频类应用计费结构复杂，分为**大模型推理**、**多模态信息处理**（必选）和**可选增强功能**。推荐优先使用**异步模式**以获取更高并发配额。

### 影视传媒视频理解 & 视频智能拆条

#### 核心计费项
1.  **大模型推理（必选）**：按 Token 计费。
    *   全妙VL-turbo: ¥0.0008 (入) / ¥0.002 (出)
    *   全妙LLM-max: ¥0.0048 (入) / ¥0.0192 (出)
    *   Qwen-VL-Post: ¥0.0015 (入) / ¥0.0045 (出)
2.  **多模态信息处理（必选）**：**¥2.8/小时**。
    *   包含视频格式转化、连接、分镜、抽帧、ASR识别等基础处理。
    *   按实际成功处理的视频总时长计费。
3.  **角色识别/分镜增强（可选）**：
    *   角色识别：¥0.03/分钟视频。
    *   分镜增强（VL+OCR）：按对应模型 Token 单价计费。
4.  **增加并发配额（仅异步模式可选）**：**¥1/小时/并发数**。
    *   例如：用10并发处理共30小时视频，费用为 $1 \times 30 \times 10 = 300$ 元。
    *   时间定义：从提交任务开始到执行结束。

#### 模式限制对比

| 特性 | 实时模式 (在线调用) | 异步模式 (离线调用) |
| :--- | :--- | :--- |
| **免费并发** | 1个 (不支持扩展) | 2个 (最多扩展至30个) |
| **单视频时长** | ≤ 30分钟 | ≤ 1小时 |
| **单视频大小** | < 200MB | < 450MB |
| **分辨率限制** | ≤ 1080P | ≤ 1080P |
| **队列限制** | - | ≤ 10万个文件 |

> **注意**：千问系列模型的**新人免费额度不适用于**影视传媒视频理解和视频智能拆条功能 [原文标题](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md)。

#### 节省计划
针对视频理解 API，阿里云提供节省计划，可抵扣多模态信息处理、角色识别及扩并发费用（大模型推理无折扣）。承诺消费金额越高，折扣力度越大（最高可达 4折），购买后支持退订。

## 4. 特殊交互类应用：车机网络热点信息互动问答

该应用不单纯按 Token 计费，而是按**功能调用次数**计费，属于开通型后付费。

| 功能模块 | 计费标准 | 说明 |
| :--- | :--- | :--- |
| **获取播报单** | ¥1/次 | 每天产出3版带图新闻播报单。同版本多次调用只收1元；修改频道/风格导致版本变更则重新收费。 |
| **个性化内容推荐** | ¥0.009/次 | 每推荐一次收费。测试需加钉钉群（101930016606）。 |
| **新闻问答互动** | ¥0.018/次 | 用户提问收费，支持联网搜索及配图。 |

*注：若仅使用第一步“获取播报单”，只需开通【新闻榜单订阅】；若需完整功能，需同时开通【全妙智能检索生成应用后付费API】 [原文标题](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。*

## 5. 账单查询与管理

所有轻应用的账单均可通过阿里云控制台统一查询：
- **账单详情地址**：[https://usercenter2.aliyun.com/finance/expense-report/expense-detail](https://usercenter2.aliyun.com/finance/expense-report/expense-detail?spm=a2c4g.11186623.0.0.619355efACwmfT)
- **产品体验入口**：各应用均提供百炼控制台内的直接体验链接，建议在正式接入前先在“效果调试”页面验证效果。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)


