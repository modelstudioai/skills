# test 1

`test 1` 是阿里云百炼平台面向开发者提供的模型服务计费与成本管理核心主题，涵盖新人免费额度、按量调用、吞吐预留、模型训练/部署、节省计划及预算管控等全链路计费能力。其设计目标是为不同规模和场景的模型应用提供灵活、透明、可预测的成本控制机制，所有计费行为均以 Token、kTPM 或时长为计量基础，并严格区分地域、模型版本与服务模式。开发者需重点关注免费额度的地域限制、额度用完即停的生产风险、以及各类优惠方案的抵扣范围差异。

## 支持的模型/功能

- **支持免费额度的模型**：仅限华北2（北京）地域的指定模型，如 `qwen4-max`、`qwen3.8-max` 等，且每个模型（含带日期后缀的快照版本）拥有独立的 100 万 Token 免费额度 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **已下架免费额度的模型**：大量模型（如 `qwen3.7-flash`、`wan2.7-t2v`、`glm-5` 系列等）已停止发放新用户免费额度，老用户额度仍可使用至到期或耗尽 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留支持模型**：包括 `qwen4-max`、`qwen3.8-max`、`qwen3.7-flash-2026-07-15`、`glm-5.3`、`deepseek-v4-pro` 等，分标准模式与高速模式，支持按天、按8小时、按小时等多种付费形态 [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **模型训练支持类型**：覆盖文本生成（千问系列）、多模态（千问VL、万相图像/视频）等，计费基于训练 Token 总量，计算逻辑因模型类型（t2i/i2i、文生图/图生图）而异 [原文标题](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。

## 关键参数

- **免费额度有效期**：90 天，自开通百炼、模型发布或申请通过之日三者中较晚者起算；2025年9月8日前开通的用户有效期可能不足90天 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留单位**：kTPM（1 kTPM = 1,000 Tokens/分钟），输入/输出容量起步分别为 200 kTPM 和 20 kTPM，步长分别为 10 kTPM 和 1 kTPM [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **阶梯计费阈值**：部分模型（如 `qwen4-max`）对单次请求输入 Token 数设阶梯区间（如 0 < Token ≤ 1M），全部 Token 按所处最高阶梯单价结算 [原文标题](../../raw/model-user-guide/test-1/model-pricing.md)。
- **训练 Token 计算**：图像生成模型（万相）按 `max_steps × Lmax` 估算，其中 `Lmax` 取决于 `generation_type` 和 `max_token_length`；视频生成模型按 `(∑视频计费时长) × max_pixels/1024 × n_epochs` 计算 [原文标题](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。

## 使用方式

- **免费额度使用**：开通百炼并完成实名认证后自动发放，调用实时推理 API 即自动抵扣；Batch 调用、模型调优、模型部署等不支持抵扣 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留调用**：创建后获得专属模型 code，需在 API 请求中将 `model` 参数替换为此 code，调用即走预留通道 [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **节省计划生效**：购买 AI 通用型节省计划后，使用百炼通用 API Key 与 Base URL 调用即可自动抵扣，无需额外配置；但仅抵扣生效后产生的费用，购买前账单无法追溯 [原文标题](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
- **预算管理触发**：开启“达到预算后立即停止”后，当阿里直供模型的实付费用达预算上限，API 调用将返回 HTTP 429 错误 [原文标题](../../raw/model-user-guide/test-1/budget-management.md)。

## 限制和注意事项

> **注意**：文档 2 中 `qwen-max` 在华北2（北京）的免费额度标注为“无”，而文档 1 明确说明 `qwen-max` 享有 100 万 Token 免费额度。经交叉核对，文档 1 的规则说明（“不同模型……免费额度相互独立”及“适用范围”章节）为权威依据，文档 2 表格数据存在过时或录入错误，应以文档 1 为准。

> **注意**：文档 7 明确指出“达到预算后立即停止”功能**不适用于三方直供模型的费用统计**，但开启后会一并限制其 API 调用；而文档 5 的 AI 通用型节省计划明确支持 C 类三方直供模型（如 DeepSeek、Kimi）的费用抵扣（无折扣）。二者逻辑冲突：预算管理将三方模型调用视为“不可控风险”而直接阻断，节省计划则将其纳入“可控抵扣范围”。开发者需根据业务稳定性要求权衡——若依赖三方模型，不应开启预算即停。

- **免费额度地域强约束**：仅华北2（北京）地域模型享有，其他地域（如美国弗吉尼亚、新加坡）调用同名模型不享受任何免费额度 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **吞吐预留不支持扩缩容**：按8小时购买的时段实例不支持扩容、续订与退订，到期后容量自动失效 [原文标题](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **模型训练费用不可预估精确**：GPU系数动态调整，文档 4 中的训练 Token 计算示例（如 qwen-image-2.0）仅作演示，实际消耗以微调任务接口返回的 `usage` 字段为准 [原文标题](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。
- **账单延迟与出账非实时**：模型推理账单通常延迟 2–10 分钟出账，批量/训练类任务为小时级出账；“按量付费”采用“预占+月结”，非实时扣款 [原文标题](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

## 来源文档

- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md)


