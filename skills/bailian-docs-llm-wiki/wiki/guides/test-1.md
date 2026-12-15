# test 1

阿里云百炼平台提供灵活的计费体系，涵盖新人免费额度、按量付费、模型训练与部署、吞吐预留及节省计划等多种模式。开发者可通过控制台查询账单明细、管理成本预算，并根据业务需求选择最经济的调用方式。本文汇总了核心计费规则、关键参数及使用注意事项，帮助开发者优化模型使用成本。

## 支持的模型与功能范围

百炼平台的计费覆盖文本生成、图像/视频生成、语音处理及向量检索等多模态能力。不同功能的计费逻辑存在显著差异：

*   **实时推理**：默认按量计费，支持阶梯定价（如千问 Max 系列）。部分模型支持上下文缓存和 Batch 调用以降低成本 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。
*   **模型训练与部署**：独立于推理计费，需单独购买算力或按 Token 消耗计费。训练后的模型必须完成部署才能进行评测和调用 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。
*   **吞吐预留 (TPM)**：为高并发场景提供专属容量保障，分为标准模式和高速模式，支持预付费和后付费两种形态 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

> **注意**：
> 仅华北2（北京）地域的模型享有新人免费额度，其他地域无免费额度。此外，Batch 调用、模型调优、模型部署及自定义模型不支持使用免费额度抵扣 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

## 关键计费参数与规则

### 1. 新人免费额度
*   **有效期**：自开通百炼、模型发布或申请通过之日起 90 天（以较晚者为准）。过期后自动失效，不可延期或重置。
*   **适用范围**：仅限模型实时推理产生的输入和输出 Token 费用。
*   **独立性**：不同模型（含同一模型的不同快照版本）额度相互独立，不互通。主账号与 RAM 子账号共享额度。
*   **用完即停**：可开启“免费额度用完即停”功能，额度耗尽时返回 HTTP 403 错误，避免意外扣费。生产环境不建议开启此功能，以免导致服务中断 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

### 2. 模型调用计费
*   **阶梯计费**：单价取决于单次请求的输入 Token 总量。例如，若输入 Token 落在第二档区间，该请求所有 Token 均按第二档单价结算。
*   **折扣机制**：
    *   **Batch 调用**：输入和输出 Token 单价通常为实时推理价格的 50%。
    *   **上下文缓存**：命中缓存的输入 Token 享受大幅折扣（如显式缓存创建按 125% 计费，命中按 10% 计费），具体比例依模型而定 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。

### 3. 吞吐预留 (TPM) 计费
*   **单位换算**：1 kTPM = 1,000 Tokens/分钟。长输入和缓存命中部分会按特定系数折算消耗额度。
*   **计费公式**：
    *   预付费（按天）：`费用 = 天数 × (输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM)`
    *   后付费（小时）：`费用 = (使用分钟 ÷ 60) × (后付费输入单价 × 输入 kTPM + ...)`
*   **生效规则**：创建成功即开始计费，无论是否实际调用。预留容量内的调用不额外收费，超出部分按溢出策略处理 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

### 4. 节省计划与资源包
*   **AI 通用型节省计划**：承诺每月消费金额换取阶梯折扣（最高 5.3 折），覆盖绝大部分阿里直供模型。额度按月发放，当月未用完部分清零，不可累积 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
*   **抵扣顺序**：免费额度 > 节省计划/资源包 > 按量付费。节省计划仅抵扣生效后产生的费用，无法追溯抵扣购买前费用。

## 使用方式与管理

### 查看剩余额度与账单
开发者可通过以下三种方式监控用量：
1.  **免费额度页面**：查看各模型剩余 Token 数、到期时间及“用完即停”开关状态。
2.  **模型广场**：在模型详情页查看特定版本的免费额度余量。
3.  **模型用量页面**：查看整体使用趋势及详细统计 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

账单数据存在延迟，大模型推理通常 2-10 分钟出账，批量推理和训练任务可能延迟至小时级。建议通过[费用成本](https://bailian.console.aliyun.com/cn-beijing/costing-balance/overview)页面设置高额消费预警 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

### 预算管理
支持按账号、业务空间或 API Key 粒度设置月度预算。
*   **告警阈值**：可设置达到预算百分比（如 80%）时发送通知。
*   **达预算即停**：开启后，当实付金额达到预算上限时，系统自动限制按量调用并返回 429 错误。注意，三方直供模型费用不计入预算，但阿里直供模型超预算后，API 直接调用三方模型也可能被限制 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

## 限制与注意事项

1.  **欠费影响隔离**：欠费限制按商品 Code 隔离。例如，“百炼容量预留”欠费不影响“百炼大模型推理”服务的正常使用，反之亦然。结清欠费后服务自动恢复 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。
2.  **异步任务计费**：生图、生视频等异步任务在提交时若账户正常，即使执行期间发生欠费，成功完成的任务仍会计费。充值后可能因此前任务结算而再次欠费，建议预留充足余额。
3.  **停止计费操作**：
    *   **推理**：删除 API Key 或停止代码调用。
    *   **部署**：下线或删除已部署模型。预付费实例需在退订管理页面手动退订，已使用部分按 1.2 倍系数结算。
    *   **订阅产品**：Token Plan 团队版可按席位退订；Coding Plan 不支持中途取消，到期自动停止 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。
4.  **配置生效延迟**：开启或关闭“免费额度用完即停”等功能存在生效延迟（约半小时），在此期间调用可能产生意外计费。建议在变更配置后等待片刻再验证效果 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

## 来源文档

- [模型计费](../../raw/model-user-guide/test-1.md) · [官网](https://help.aliyun.com/zh/model-studio/test-1)
- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/new-free-quota)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-pricing)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-billing)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md) · [官网](https://help.aliyun.com/zh/model-studio/savings-plan-and-resource-package)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md) · [官网](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md) · [官网](https://help.aliyun.com/zh/model-studio/budget-management)


