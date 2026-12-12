# agent development light application billing document

全妙轻应用（QuanMiaoLightApp）是百炼应用广场中的一组场景化 AI Agent，覆盖文案生成、视频理解与拆条、企业数据挖掘、内容审核、作文批改等能力。所有轻应用均采用**后付费（按量付费）**模式：开通服务本身不收费，仅在实际调用 API 时按 Token 用量、视频时长或调用次数计费。本文汇总各轻应用的计费口径、模型单价、并发与规格限制，供开发者做成本估算与接入设计参考。

## 计费模式总览

完整清单见 [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md)。

| 轻应用 | 计费维度 | 计费项 |
| --- | --- | --- |
| 电商零售推广文案写作 | Token | 大模型输入 + 输出 |
| 电商文案智能可控生成 | Token | 大模型输入 + 输出 |
| 影视互娱剧本创作 | Token | 全妙-Max 输入 + 输出 |
| 泛企业 VOC 挖掘 | Token | 大模型输入 + 输出 |
| 泛企业线索挖掘 | Token | 大模型输入 + 输出 |
| 网络内容安全审核 | Token | 大模型输入 + 输出 |
| 作文批改 | Token | 批改模型 + OCR 模型 |
| 影视传媒视频理解 | Token + 时长 + 并发 | 大模型推理、多模态信息处理、角色识别（可选）、扩并发（可选） |
| 视频智能拆条 | Token + 时长 + 并发 | 大模型推理、多模态信息处理、分镜增强（可选）、扩并发（可选） |
| 车机网络热点信息互动问答 | 调用次数 / 版本数 | 播报单、个性化推荐、新闻问答 |

> **注意**：多篇 Token 计费文档（如 [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md)、泛企业 VOC/线索挖掘、网络内容安全审核）正文写的是"根据大模型的**输出、输出** token 总数计量"，与其价格表同时给出输入价、输出价的事实不符，应理解为**输入 + 输出**总 Token 计费（作文批改文档的表述为"输入与输出 Tokens 总量"）。

## 一、Token 计费类轻应用

### 通用文本模型单价

适用于电商零售推广文案写作、电商文案智能可控生成、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核（各应用可选模型集合略有差异）。

| 模型 | 输入（元/千 tokens） | 输出（元/千 tokens） |
| --- | --- | --- |
| 千问-Plus / 千问-Plus-Latest | 0.0008 | 0.002 |
| 千问-Max / 千问-Max-Latest | 0.0024 | 0.0096 |
| 千问-Q-Plus-Latest | 0.0016 | 0.004 |
| Qwen-Long | 0.0005 | 0.002 |
| DeepSeek-R1 | 0.002 | 0.008 |
| 全妙可控式 LLM 标准版 | 0.0008 | 0.002 |
| 全妙可控式 LLM 高级版 | 0.003 | 0.009 |

- Qwen-Long 仅在泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核中列出，适合长文本低成本场景。
- 全妙可控式 LLM 标准版/高级版仅在 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) 中提供。
- 影视互娱剧本创作仅支持 **全妙-Max：输入 0.06 / 输出 0.06 元/千 tokens**，单价显著高于通用千问模型，长剧本生成需重点评估成本。

> **注意**：DeepSeek-R1 在电商类应用中标价为 0.002/0.008 元/千 tokens，而在 [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 中标价为 0.004/0.016 元/千 tokens。同名模型跨应用价格不一致，接入前请以对应应用计费文档及控制台账单为准。

> **注意**：电商零售文档中的"千问Q-Plus-Latest"与电商文案可控生成文档中的"千问-Q-Plus-Latest"价格一致（0.0016/0.004），应为同一模型的不同写法。

### 作文批改

| 模型 | 输入（元/千 tokens） | 输出（元/千 tokens） |
| --- | --- | --- |
| 作文批改模型1 | 0.015 | 0.015 |
| 作文批改轻量模型 | 0.0015 | 0.0015 |
| 自定义批改模型 | 0.0015 | 0.0015 |
| 通义千问-OCR 模型 | 0.01 | 0.01 |
| 通义千问-OCR 轻量模型 | 0.0006 | 0.0006 |

批改与 OCR 为独立计费项，图片输入场景需叠加 OCR Token 成本。详见 [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md)。

### 免费体验与扩容

- 电商零售推广文案写作、泛企业 VOC/线索挖掘、网络内容安全审核在控制台"效果调试"页面可免费体验，不产生 API 费用。
- 支持基模扩容升级，需联系官方或加入钉钉群 **116015001424** 咨询。

## 二、视频类轻应用（视频理解 / 智能拆条）

### 调用模式与规格限制

| 项 | 实时模式（在线） | 异步模式（离线，推荐） |
| --- | --- | --- |
| 免费并发（每主账号） | 1，不支持扩容 | 2，可扩至 30 |
| 单视频时长 | ≤ 30 分钟 | ≤ 1 小时 |
| 单视频大小 | < 200 MB | < 450 MB |
| 分辨率 | ≤ 1080P | ≤ 1080P |
| 队列容量 | — | ≤ 10 万个视频文件 |

> **注意**：千问系列模型的新人免费额度**不适用于**影视传媒视频理解与视频智能拆条，视频类调用从第一次起即产生费用。

### 计费项

| 计费项 | 视频理解 | 视频智能拆条 |
| --- | --- | --- |
| 大模型推理（必选） | Qwen-VL-Post、全妙 VL-turbo/plus/max、全妙 LLM-turbo/plus/max | 全妙 LLM-turbo/plus/max、DeepSeek-R1 |
| 多模态信息处理（必选） | 2.8 元/小时 | 2.8 元/小时（含格式转换、连接、分镜、抽帧、ASR） |
| 可选增强 | 角色识别 0.03 元/分钟 | 分镜增强：全妙 VL 0.0016/0.004，OCR 0.0003/0.0005（元/千 Token） |
| 扩并发（可选，仅异步） | 1 元/小时 × 并发数 | 1 元/小时 × 并发数 |

视频理解模型单价（元/千 Token，输入/输出）：

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| Qwen-VL-Post | 0.0015 | 0.0045 |
| 全妙 VL-turbo | 0.0008 | 0.002 |
| 全妙 VL-plus | 0.0016 | 0.004 |
| 全妙 VL-max（思考/非思考） | 0.004 | 0.01 |
| 全妙 LLM-turbo | 0.0008 | 0.002 |
| 全妙 LLM-plus | 0.0024 | 0.0096 |
| 全妙 LLM-max（思考/非思考） | 0.0048 | 0.0192 |

时长类计费项均按**实际成功处理的视频总时长**结算。

### 并发管理

- 扩并发计费示例：10 并发处理共 30 小时视频 = 1 × 30 × 10 = 300 元。
- 计费时间范围：**从提交任务时刻起算至任务执行结束**（含排队时间），非纯推理耗时。
- 任务优先占用免费并发，免费并发占满后才使用付费并发。
- 视频理解通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 查看与扩缩并发；视频智能拆条对应 `GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig`。

> **注意**：[视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) 的计费表格中写的是 `GetVideoAnalysisConfig`/`UpdateVideoAnalysisConfig`（视频理解的接口），而其 FAQ 给出的是 `GetVideoDetectShotConfig`/`UpdateVideoDetectShotConfig`。拆条场景应使用后者，表格内容为沿用视频理解文档的遗留描述。

### 节省计划（预付费折扣）

仅 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) 明确定义了节省计划：

- 抵扣范围：多模态信息处理、角色识别、扩并发；**大模型推理不打折**。
- 付款类型：全预付；时长 1 年；下单立即生效；期满未使用金额不返还；支持退订。
- 承诺金额档位与折扣系数（系数越小越便宜）：

| 承诺消费金额（元） | 多模态信息处理 | 角色识别 | 扩并发 |
| --- | --- | --- | --- |
| 10000 | 0.7 | 0.85 | 0.95 |
| 20000 | 0.65 | 0.8 | 0.9 |
| 50000 | 0.6 | 0.75 | 0.8 |
| 100000 | 0.5 | 0.7 | 0.7 |
| 200000 | 0.4 | 0.6 | 0.65 |

- 对现有按量付费模式无影响，可与后付费并存。

> **注意**：视频智能拆条文档的 FAQ 中出现"购买视频智能拆条 API 节省计划后能退订吗"，但正文未给出拆条独立的节省计划商品与折扣表。目前可查的节省计划商品为视频理解侧（`sfm_videoanalysis_spn_cn`），拆条是否共享该权益需向官方确认。

## 三、按次计费：车机网络热点信息互动问答

计费方式为**开通型后付费**，开通不收费，按调用计费。

| 计费项 | 单价 | 计费规则 |
| --- | --- | --- |
| 获取播报单及聚合摘要写作风格化 | 1 元/次（按版本） | 每天 7:00、13:00、19:00 各产出 1 版带图播报单；同一版本重复调用只收 1 元；修改频道、热点条数或风格导致版本变化则重新计费 |
| 个性化内容推荐 | 0.009 元/次 | 每推荐一次计费一次 |
| 新闻问答互动 | 0.018 元/次 | 每次提问计费一次，支持基于播报单问答、联网搜索、答案配图 |

开通要求：

- 仅使用"获取播报单"：开通【新闻榜单订阅】（`sfm_newshotlist_public_cn`）。
- 需要个性化推荐 + 新闻问答：额外开通【全妙智能检索生成应用后付费 API】（`sfm_quanmiaoAPI_public_cn`）。
- 也可通过 MCP Server（全妙网络热点信息播报）接入。
- 个性化推荐效果测试需联系钉钉群 **101930016606**，以离线形式支持。

详见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。

## 四、开通与账单

| 用途 | 商品码 / 入口 |
| --- | --- |
| 视频理解开通（视频智能拆条前置依赖，免费开通） | `sfm_videoanalysis_public_cn` |
| 视频理解节省计划 | `sfm_videoanalysis_spn_cn` |
| 新闻榜单订阅 | `sfm_newshotlist_public_cn` |
| 全妙智能检索生成应用后付费 API（车机问答、作文批改） | `sfm_quanmiaoAPI_public_cn` |
| 账单查询 | 阿里云费用中心 → 账单详情 |

> **注意**：使用视频智能拆条必须先开通"影视传媒视频理解"商品，否则调用会失败；该开通动作本身免费。

## 五、失败任务计费规则（全应用通用）

所有轻应用遵循同一规则：

- 以流式返回的**最后一个事件消息的 `event`** 为判定依据。
- `event = task-failed`：**不计费**。
- 其他情况：已成功执行的部分计费，失败部分不计费；客户端页面会立即中断并展示状态。

工程建议：消费 SSE 流时务必读取到终止事件再判定成本，不要在收到 `task-failed` 前主动断连，以免无法区分计费边界。

## 六、其他注意事项

- 上传 SRT（SubRip）格式的 ASR 数据若解析报错，需将文件转为标准 **UTF-8** 编码。
- 视频类任务建议优先使用异步模式：免费并发更多、可扩容、单视频规格上限更高。
- 价格以对应应用计费文档与[百炼计费项](https://help.aliyun.com/zh/model-studio/billing-for-model-studio)公示为准，本文表格为原始文档快照，可能滞后于线上调价。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)


