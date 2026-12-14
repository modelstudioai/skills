# agent development light application billing document

百炼平台的全妙轻应用系列提供多种场景化 AI Agent 能力，其计费模式主要依据所选模型类型分为“按 Token 后付费”和“按功能/时长混合计费”两类。开发者需根据具体应用场景（如文案生成、视频理解或热点问答）选择对应的计费策略，并注意部分高级功能可能涉及并发配额或节省计划抵扣。

## 支持的模型与计费模式

全妙轻应用的计费逻辑紧密关联于底层调用的大模型或特定处理能力。不同应用类别采用不同的计量单位：

### 1. 基于 Token 的后付费模式
适用于文本生成、挖掘及审核类应用。系统根据实际选取的大模型的输入和输出 Token 总数进行计量，采用后付费模式收取费用。若任务中途失败且最终事件为 `task-failed`，则失败部分不计费，仅对成功运行的部分计费。

此类应用通常支持以下主流模型，价格因模型版本而异：
*   **千问系列**：包括 Qwen-Plus, Qwen-Max, Qwen-Q-Plus-Latest 等。例如在 [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) 中，Qwen-Plus 的输入价格为 ¥0.0008/千tokens，输出为 ¥0.002/千tokens；而 Qwen-Max 的价格更高，分别为 ¥0.0024/千tokens 和 ¥0.0096/千tokens。
*   **DeepSeek-R1**：部分应用支持该模型，如电商文案应用中输入 ¥0.002/千tokens，输出 ¥0.008/千tokens。
*   **专用模型**：如作文批改应用使用特定的“作文批改模型”或“通义千问-OCR模型”，其单价与普通通用模型不同，详见 [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md)。

> **注意**：不同轻应用支持的模型列表可能存在差异。例如，泛企业 VOC 挖掘和线索挖掘支持 Qwen-Long，而电商零售推广文案写作不支持 DeepSeek-R1 以外的某些特定变体。请以各应用具体的计费文档为准。

### 2. 基于功能调用或时长的混合计费模式
适用于视频处理、实时资讯获取等复杂场景。这类应用不仅包含大模型推理费用，还包含多模态处理、并发资源或特定功能点的调用费用。

*   **影视传媒视频理解 & 视频智能拆条**：
    *   **大模型推理**：按 Token 计费，支持 Qwen-VL-Post, 全妙 VL/LLM 系列等。
    *   **多模态信息处理**：必选项，按视频实际成功处理的总时长计费，标准为 2.8元/小时。
    *   **可选增强功能**：如角色识别（0.03元/分钟）、分镜增强（按 VL/OCR Token 计费）。
    *   **并发配额**：异步模式下，超出免费并发的部分需支付 1元/小时*并发数 的费用。详细规则可参考 [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md)。
*   **车机网络热点信息互动问答**：
    *   采用开通型后付费，按调用次数或版本收费。
    *   **获取播报单**：1元/次（同版本多次调用只收一次，修改参数导致版本变化则重新收费）。
    *   **个性化推荐**：0.009元/次。
    *   **新闻问答互动**：0.018元/次。
    *   具体计费项定义见 [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md)。

## 关键参数与限制

在使用全妙轻应用时，开发者需关注以下技术参数和资源限制，以避免服务中断或产生意外费用：

1.  **视频处理限制**：
    *   **实时模式**：单个视频时长 ≤ 30分钟，大小 < 200MB，分辨率 ≤ 1080P。每个主账号仅提供 1 个免费并发，不支持扩容。
    *   **异步模式**：单个视频时长 ≤ 1小时，大小 < 450MB，分辨率 ≤ 1080P。每个主账号提供 2 个免费并发，最多可扩展至 30 并发。队列中任务上限为 10万个视频文件。
2.  **免费额度适用性**：
    *   千问系列模型的通用新人免费额度**不适用**于影视传媒视频理解和视频智能拆条功能。这些功能需单独开通并按量付费或使用节省计划。
3.  **并发管理**：
    *   对于支持扩并发的应用（如视频理解），可通过 `GetVideoAnalysisConfig` 和 `UpdateVideoAnalysisConfig` 接口查看和调整并发配置。上传任务优先占用免费并发，耗尽后自动切换至付费并发。

## 使用方式与账单查询

*   **开通方式**：大部分轻应用需在阿里云控制台开通对应商品。例如，视频理解需先开通“影视传媒视频理解”基础服务；车机热点问答若仅需播报单，可开通“新闻榜单订阅”，若需完整功能则需开通“全妙智能检索生成应用后付费API”。
*   **体验入口**：多数应用在百炼控制台的“效果调试”页面提供免费体验功能，允许开发者在不产生正式 API 调用费用的情况下测试效果。
*   **账单查询**：所有后付费产生的费用均可在阿里云用户中心的 [账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail) 页面查询。建议定期核对 Token 消耗与视频处理时长，以优化成本。

## 注意事项

*   **任务失败计费逻辑**：在所有基于 Token 计费的轻应用中，若任务运行中途失败，系统会检查最后一个事件消息。如果 event 为 `task-failed`，则该次失败请求不计费；已成功执行的部分仍会计费。
*   **节省计划**：针对高频使用的视频理解类应用，阿里云提供节省计划（Savings Plan）。承诺一定期限内的消费金额可享受折扣（最高降低 50% 费用），但需注意节省计划通常不抵扣大模型推理部分的 Token 费用，仅抵扣多模态处理、角色识别和并发配额费用。
*   **数据格式要求**：在处理字幕或 ASR 数据时，请确保文件格式为标准 UTF-8 编码，否则可能导致解析错误。

## 来源文档

- [计费说明（全妙轻应用）](../../raw/_short/light-application-billing-document-31b5564250189863.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-billing-document)
- [电商文案智能可控生成计费](../../raw/_short/e-commerce-copy-intelligent-controllable-generat-329dcd9c915f098b.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-copy-intelligent-controllable-generation-billing)
- [电商零售推广文案写作计费](../../raw/_short/e-commerce-retail-promotion-copywriting-billing-8ff9aa55a11f6e76.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copywriting-billing)
- [影视互娱剧本创作计费](../../raw/_short/film-and-television-mutual-entertainment-script--5bfc5feef84fa44c.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-mutual-entertainment-script-creation-billing)
- [影视传媒视频理解计费](../../raw/_short/film-and-television-media-video-understanding-bi-3c33978b6baa2e4f.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-billing)
- [车机网络热点信息互动问答计费文档](../../raw/_short/car-machine-network-hot-information-interactive--d65310fb8abb74e5.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-network-hot-information-interactive-question-and-answer-billing)
- [泛企业VOC挖掘计费](../../raw/_short/pan-enterprise-voc-mining-billing-fcd459d917f08674.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-billing)
- [泛企业线索挖掘计费](../../raw/_short/pan-enterprise-lead-mining-billing-7de971f728f3c3f6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-billing)
- [作文批改计费](../../raw/_short/composition-correction-billing-c5a236387b305558.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-billing)
- [网络内容安全审核计费](../../raw/_short/network-content-security-audit-billing-834d9648e25221c2.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-billing)
- [视频智能拆条计费](../../raw/_short/video-smart-strip-billing-cf0314c642b3f3c9.md) · [官网](https://help.aliyun.com/zh/model-studio/video-smart-strip-billing)


