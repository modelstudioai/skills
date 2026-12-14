# test 1

阿里云百炼平台提供灵活的计费体系，涵盖新人免费额度、按量付费、模型训练与部署、吞吐预留及节省计划等多种模式。开发者可通过控制台查询账单明细、设置预算预警，并依据业务场景选择最优的成本优化方案。本文汇总了核心计费规则、关键参数及使用注意事项，帮助开发者高效管理模型调用成本。

## 支持的模型与功能

百炼平台的计费覆盖全链路 AI 能力，主要包括：
*   **模型推理**：支持文本生成（如 Qwen-Max/Plus/Flash）、图像生成（万相系列）、视频生成、语音合成与识别等模型的实时调用及 Batch 批量调用 [模型计费](../../raw/model-user-guide/test-1.md)。
*   **模型训练与调优**：支持对千问、万相等基础模型进行微调，费用按训练 Token 总量计算 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。
*   **模型部署**：支持将调优后的模型或基础模型部署为专属服务，计费方式包括按 Token 调用、按算力单元或预置吞吐单元 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。
*   **吞吐预留 (TPM)**：提供标准模式和高速模式的专属推理容量预留，适合高并发稳定负载场景 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

## 关键计费参数与规则

### 1. 新人免费额度
*   **适用范围**：仅华北2（北京）地域的模型享有免费额度，且仅抵扣**实时推理**费用。Batch 调用、模型调优、模型部署及自定义模型不支持使用免费额度 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
*   **有效期**：自开通百炼、模型发布或申请通过之日起 90 天（以较晚者为准）。过期后剩余部分自动作废，不支持补发或延期 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
*   **独立性**：不同模型（含同一模型的不同快照版本）的免费额度相互独立，不互通、不共享。主账号与 RAM 子账号共享额度 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

### 2. 模型调用价格
*   **阶梯计费**：部分模型实行阶梯计费，单价取决于单次请求的输入 Token 总量。例如，若输入 Token 落在第二区间，该请求所有 Token 均按第二档单价结算 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。
*   **上下文缓存**：支持显式/隐式缓存的模型，缓存命中的输入 Token 及创建显式缓存的 Token 采用不同单价（通常低于标准输入单价），具体折扣需参考各模型详情页 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。
*   **Batch 调用**：支持 Batch 接口的模型，其输入和输出 Token 单价通常为实时推理价格的 50% [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。

### 3. 吞吐预留 (TPM)
*   **单位定义**：1 kTPM = 1,000 Tokens/分钟。输入与输出容量分别购买和计费 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
*   **计费公式**：`预留费用 = 购买时长 × (输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM)`。生效即计费，不因实际用量减免 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
*   **容量换算**：长输入和缓存命中部分会按特定系数折算扣减购买的 kTPM 额度，不同模型的折算系数不同 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

### 4. 节省计划与资源包
*   **AI 通用型节省计划**：承诺每月消费金额换取阶梯折扣，最高可享 5.3 折。可抵扣绝大部分阿里直供模型的调用费用，但不抵扣模型调优、部署及联网搜索插件费用 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
*   **抵扣逻辑**：节省计划额度按月分配，当月未用完部分自动清零，不可累积至下月 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

## 使用方式与管理

### 查看与监控
*   **免费额度**：可在控制台“免费额度”页面、“模型广场”或“模型用量”页面查看剩余额度及到期时间。数据更新存在分钟级延迟 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
*   **账单查询**：大模型推理通常 2-10 分钟出账，批量推理和训练按小时出账。可通过“费用成本”页面查看总览，或在“账单明细”中按 API Key、模型、推理类型筛选 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。
*   **预算管理**：支持按账号、业务空间或 API Key 设置月度预算上限及告警阈值。开启“达到预算后立即停止”后，超额调用将返回 HTTP 429 错误 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

### 成本控制策略
*   **避免意外扣费**：建议开启“免费额度用完即停”功能，额度耗尽时服务自动停止并返回 403 错误 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
*   **停止计费**：不再使用时，需删除 API Key 以防止代码继续调用；对于预付费的吞吐预留实例，需在退订管理页面手动退订 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

## 限制和注意事项

> **注意**：
> *   **地域限制**：新人免费额度仅限华北2（北京）地域，其他地域无免费额度 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
> *   **生产环境风险**：不建议在生产环境开启“免费额度用完即停”或“达到预算后立即停止”，以免因额度耗尽导致业务中断 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)、[预算管理](../../raw/model-user-guide/test-1/budget-management.md)。
> *   **异步任务欠费**：生图、生视频等异步任务在提交时若账户正常，即使执行期间发生欠费，成功完成的任务仍会计入账单并可能导致再次欠费 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。
> *   **三方直供模型**：三方直供模型的费用不计入预算管理，也不支持使用 AI 通用型节省计划抵扣（除非明确标注支持） [预算管理](../../raw/model-user-guide/test-1/budget-management.md)、[节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

## 来源文档

- [模型计费](../../raw/model-user-guide/test-1.md) · [官网](https://help.aliyun.com/zh/model-studio/test-1)
- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/new-free-quota)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-pricing)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-billing)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md) · [官网](https://help.aliyun.com/zh/model-studio/savings-plan-and-resource-package)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md) · [官网](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md) · [官网](https://help.aliyun.com/zh/model-studio/budget-management)


