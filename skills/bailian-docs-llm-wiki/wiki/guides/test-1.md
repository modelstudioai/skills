# test 1

`test 1` 是阿里云百炼平台面向开发者的核心计费与成本管理主题，涵盖模型调用、训练、部署及资源预留等全链路费用机制。本文整合免费额度、按量计费、吞吐预留、节省计划、预算控制与账单溯源六大能力，为开发者提供可落地的成本治理方案。所有计费行为均以实际出账为准，且受地域、模型供应方式（阿里直供/三方直供）和调用渠道严格约束。

## 支持的模型/功能

- **支持模型**：覆盖千问（Qwen）、GLM、DeepSeek、Kimi、万相（Wan）、CosyVoice 等主流系列，但**仅阿里直供模型**纳入免费额度、预算管理与 AI 通用型节省计划抵扣范围；三方直供模型（如 `kimi-k3`、`deepseek-v4-pro` 等）不参与免费额度发放，亦不计入预算统计 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)，其调用费用需单独按量结算。
- **核心功能**：
  - 实时推理（含思考/非思考模式、Function Calling、网页抓取等原生工具）
  - Batch 调用（输入/输出 Token 单价为实时推理的 50%）[原文标题](../../raw/model-user-guide/test-1/model-pricing.md)
  - 上下文缓存（显式/隐式命中享有独立折扣单价）
  - 模型训练（文本、多模态、图像、视频生成类）
  - 模型部署（标准/高速模式吞吐预留、DTU/PTU）
  - 异步任务（生图、生视频等，费用延迟结算）

> **注意**：文档 1 明确列出 `qwen3.7-flash`、`qwen3.7-max` 等模型已从免费额度中下架，但文档 2 的价格表仍将其列为“无免费额度”并展示单价。二者逻辑一致——下架即不再发放新额度，存量用户额度仍有效至到期或耗尽，故价格表中标注“无”属准确描述，非矛盾。

## 关键参数

- **Token 计量**：输入/输出 Token 共用免费额度总额度（如 100 万 Token），不区分类型；计费时则严格分离，按模型、地域、推理类型（实时/Batch/缓存）分别计价。
- **地域约束**：免费额度**仅华北2（北京）地域有效**，其他地域（美国、新加坡、德国、日本）无免费额度，且价格上浮 [原文标题](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **容量单位**：吞吐预留以 `kTPM`（千 Token/分钟）为单位，输入/输出容量独立配置，起步分别为 200 kTPM / 20 kTPM。
- **阶梯计费**：部分模型（如 `qwen4-max`）对单次请求输入 Token 总量分档计价，全部 Token 均按所处最高阶梯单价结算。
- **缓存折算系数**：吞吐预留中，缓存命中部分按模型专属系数（如 `qwen3.8-max` 为 0.125）折算消耗量，长输入还叠加阶梯系数（如 `qwen3.7-flash` 分三档）。

## 使用方式

- **免费额度**：首次开通百炼并完成实名认证后自动发放，无需领取；调用实时推理 API 即自动抵扣；可通过控制台 [免费额度页面](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota) 查看余量与到期时间。
- **按量付费**：使用通用 API Key 与 Base URL 调用，费用实时冻结、月结扣款；Batch 调用需在请求头指定 `X-Bailian-Batch: true` 以触发半价。
- **吞吐预留**：创建后生成专属 `model` code（如 `qwen3.8-max-ptu-xxxx`），调用时替换原 model 参数；标准/高速模式需在控制台明确选择。
- **节省计划**：购买 AI 通用型节省计划后，**自动抵扣生效后产生的所有阿里直供模型调用费用**，无需修改 API 或配置；抵扣顺序为：免费额度 → 节省计划 → 按量付费 [原文标题](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
- **预算管理**：在控制台 [预算管理](https://bailian.console.aliyun.com/cn-beijing/costing-balance/budget) 设置账号/业务空间/API Key 级月度预算，开启“达预算即停”可返回 HTTP 429 错误。

## 限制和注意事项

- **免费额度限制**：
  - 有效期 90 天（以开通/模型发布/申请通过三者最晚时间起算），过期自动作废，不延期、不补发；
  - 仅抵扣**实时推理**费用，Batch 调用、模型训练、部署、ASR/TTS、OSS 存储等均不支持抵扣；
  - 主账号与 RAM 子账号共享额度，但不同模型（含快照版本如 `qwen-max-2026-05-17`）额度完全独立，不互通。
- **吞吐预留限制**：
  - 预留容量按购买量计费，与是否调用无关；创建即计费，到期后 2 小时内释放资源；
  - 8 小时时段预留不支持扩缩容、续订、退订，仅限当日 22:00–00:00 下单。
- **预算管理限制**：
  - 仅统计阿里直供模型的**实付金额**，节省计划抵扣、优惠券、免费额度抵扣部分不计入；
  - 开启“达预算即停”后，**三方直供模型调用也会被限制**（因 API 层统一拦截），且服务停止存在延迟，延迟期内费用仍正常收取。
- **通用注意事项**：
  - 所有账单数据存在延迟（推理类 2–10 分钟，训练类小时级），查询请以 [阿里云费用与成本](https://billing-cost.console.aliyun.com/home) 最终出账为准；
  - 异步任务（生图/生视频）费用结算与任务执行时间解耦，充值后可能因历史任务出账导致二次欠费；
  - 生产环境**不建议开启“免费额度用完即停”或“达预算即停”**，以免服务意外中断。

## 来源文档

- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)


