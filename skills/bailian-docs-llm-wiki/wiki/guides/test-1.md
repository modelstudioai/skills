# test 1

`test 1` 是阿里云百炼平台面向开发者的核心计费与资源管理主题，涵盖模型调用、训练、部署、吞吐预留等全链路成本控制机制。本文整合免费额度、按量计费、吞吐预留、节省计划、预算管理及账单溯源六大能力，帮助开发者在保障业务连续性的同时实现精细化成本治理。所有策略均需结合地域、模型版本、调用方式（实时/批量/Batch）及服务形态（标准/高速）综合判断。

## 支持的模型/功能

- **支持免费额度的模型**：仅限华北2（北京）地域的指定模型，如 `qwen4-max`、`qwen3.8-max` 等（最新列表以控制台为准），且必须完成[实名认证](https://myaccount.console.aliyun.com/cert-info)；ASR 类模型需在业务空间中单独开通权限后方可消耗额度 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **不支持免费额度的场景**：Batch 调用、模型调优、模型部署、自定义模型（含调优后或已部署模型）、PAI-DSW、OSS 存储及请求费用均不可抵扣 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留支持模型**：包括 `qwen4-max`、`qwen3.8-max`、`qwen3.7-flash-2026-07-15`、`glm-5.3`、`deepseek-v4-pro` 等，分标准模式与高速模式，部分模型仅支持特定地域或付费形态（如按天/按8h/按小时） [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **节省计划覆盖范围**：AI 通用型节省计划可抵扣 A 类（千问、向量、排序等）、B 类（图像/语音/视频生成）、C 类（DeepSeek、Kimi、GLM 等阿里直供版本）模型的调用费用，但 C 类无折扣，且三方直供模型不支持抵扣 [原文标题](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

> **注意**：文档 1 中明确列出 `qwen3.7-max-2026-05-20` 等快照版本“无”免费额度，而文档 3 的价格表中将其列为华北2（北京）有免费额度的模型（显示为“无”）。经交叉比对，文档 1 的[已下架的免费额度](../../raw/model-user-guide/test-1/new-free-quota.md#free-quota-removal)章节未包含该版本，但其在文档 3 表格中被归类为“无”，与文档 1 “适用范围”中“带日期后缀的快照版本……各自拥有独立额度”的原则一致——即该版本额度可能已耗尽或从未发放。应以控制台实时显示为准，而非价格表静态标注。

## 关键参数

- **免费额度有效期**：90 天，自开通百炼、模型发布或申请通过之日三者中**最晚者**起算；2025年9月8日前开通用户有效期可能不足90天 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **Token 计费粒度**：模型调用按输入/输出 Token 分别计费，单价单位为“每百万 Token”；模型训练按训练 Token 总量计费，最小计费单位为 1 Token；吞吐预留按 kTPM（1,000 Tokens/分钟）购买，输入/输出容量可独立配置（起步 200kTPM / 20kTPM） [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **阶梯计费阈值**：部分模型（如 `qwen4-max`）对单次请求输入 Token 数设阶梯区间（如 0 < Token ≤ 1M），该请求所有 Token 均按对应区间单价结算 [原文标题](../../raw/model-user-guide/test-1/model-pricing.md)。
- **缓存折算系数**：吞吐预留中，缓存命中部分按模型专属系数折算（如 `qwen3.8-max` 为 0.125），长输入还可能叠加阶梯系数（如 `qwen3.7-flash-2026-07-15` 在 (32K,256K] 区间系数为 3x） [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

## 使用方式

- **启用免费额度**：完成实名认证后，主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台，系统自动发放；额度延迟通常≤2小时 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **开启“免费额度用完即停”**：在[免费额度页面](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota)或[模型广场详情页](https://bailian.console.aliyun.com/cn-beijing/model/market/detail/qwen3.8-max)操作开关，开启后额度耗尽返回 HTTP 403 错误（错误码 `AllocationQuota.FreeTierOnly`）；**生产环境不建议开启**，以免服务中断 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **配置吞吐预留**：创建后获得专属 model code，需在 API 请求中替换原 `model` 参数；支持标准/高速模式、预付费（按天/按8h）或后付费（按小时），容量换算需考虑缓存与长输入阶梯系数 [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **应用节省计划**：购买后使用**百炼通用 API Key** 与 Base URL 接入，费用在结算时自动按[抵扣顺序](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md#h3-deduction-order)抵扣，**仅生效后产生的费用可抵扣** [原文标题](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
- **设置预算**：在[预算管理页面](https://bailian.console.aliyun.com/cn-beijing/costing-balance/budget)按账号/业务空间/API Key 维度设置月度预算，开启“达到预算后立即停止”将返回 HTTP 429 错误；**生产环境不建议开启此开关** [原文标题](../../raw/model-user-guide/test-1/budget-management.md)。

## 限制和注意事项

- **免费额度共享规则**：主账号与 RAM 子账号共享同一模型额度（如 `qwen-max` 总额 100 万 Token），但不同模型（含快照版本）额度完全独立，不互通、不转移 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留退订限制**：预付费实例退订时，已使用部分按 1.2 倍系数结算，剩余金额退回；8 小时时段预留**不支持扩缩容、续订与退订**，到期后容量自动失效 [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **预算管理范围限制**：仅统计阿里直供模型的 API 按调用量付费费用，**不包含**模型训练、预置吞吐（PTU）、模型单元（DTU）、三方直供模型费用；节省计划与优惠券抵扣部分不计入预算累计 [原文标题](../../raw/model-user-guide/test-1/budget-management.md)。
- **异步任务欠费风险**：生图、生视频等异步任务提交时账户正常，但执行/结算期间若发生欠费，任务仍可能完成并产生费用，导致充值后再次欠费；建议批量提交前预留充足余额 [原文标题](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。
- **账单延迟与溯源**：模型推理账单分钟级出账（2–10 分钟），批量/训练类账单小时级出账；完整字段需通过[阿里云费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)查看，其中“资产/资源实例ID”字段以 `;` 分隔，第 3 段即为模型名称 [原文标题](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

## 来源文档

- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md)


