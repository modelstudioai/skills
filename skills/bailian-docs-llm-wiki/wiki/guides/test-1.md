# test 1

`test 1` 是阿里云百炼平台面向开发者提供的核心计费与成本管理能力集合，涵盖模型调用、训练、部署、吞吐预留及预算控制等全链路费用场景。本文档结构化梳理关键能力、参数、使用方式及限制，帮助开发者快速建立成本认知并规避常见误用风险。所有计费行为均以实际出账为准，且受地域、模型供应方式（阿里直供/三方直供）和调用渠道影响。

## 支持的模型/功能

- **模型调用**：支持千问（Qwen）、万相（Wan）、GLM、DeepSeek、Kimi 等主流大模型系列，覆盖文本生成、图像生成、视频生成、语音合成与识别、多模态理解等能力。其中，新人免费额度仅适用于华北2（北京）地域的指定模型，其他地域无免费额度 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **模型训练与调优**：支持文本生成（如 `qwen3.8-27b`）、多模态（如 `qwen3-vl-8b-instruct`）、图像生成（如 `wan2.7-image-pro`）及视频生成（如 `wan2.7-i2v`）等模型的微调，按训练 [Token](../concepts/token.md) 总量计费 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。
- **吞吐预留（PTU）**：提供标准模式与高速模式两种推理容量预留方案，支持按天预付费、按8小时预付费及按小时后付费，适用于高并发、低延迟场景 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **成本优化工具**：提供 AI 通用型节省计划（推荐）、模型专属节省计划、资源包及 [Token](../concepts/token.md) Plan 四类优惠方案，覆盖不同用量规模与业务形态 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

> **注意**：文档 1 明确指出“ASR 类模型需在百炼控制台业务空间逐一开通权限后方可调用并消耗免费额度”，而文档 2 的价格表中未体现 ASR 模型的免费额度状态，存在信息缺口；实际使用前请务必在控制台确认目标 ASR 模型是否已开通且享有额度。

## 关键参数

- **[Token](../concepts/token.md) 计费粒度**：模型调用按输入 Token 和输出 Token 分别计费，单价单位为“元/百万 Token”。部分模型（如 `qwen4-max`）支持阶梯计费，单价随单次请求输入 Token 总量变化 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。
- **吞吐预留单位（kTPM）**：1 kTPM = 1,000 Tokens/分钟。输入容量起步 200 kTPM，输出容量起步 20 kTPM，步长分别为 10 kTPM 和 1 kTPM [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **免费额度有效期**：自开通百炼、模型发布或模型申请通过之日起 90 天（以较晚者为准）。但 2025年9月8日11点前已开通的用户，有效期可能不足 90 天 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **预算统计周期**：严格按自然月（如 9 月 1 日 00:00 至 9 月 30 日 24:00）累计，仅包含阿里直供模型的实付按量费用，不包含节省计划抵扣、优惠券、模型训练、PTU 等费用 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

## 使用方式

- **免费额度**：首次开通并完成实名认证后自动发放，无需手动领取。调用实时推理 API 即自动抵扣，剩余量可通过控制台的[免费额度页面](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota)、[模型广场](https://bailian.console.aliyun.com/model/market)或[模型用量页面](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)查看 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **节省计划**：购买后自动生效，使用百炼通用 API Key 与 Base URL 接入，费用在结算时按规则自动抵扣。AI 通用型节省计划是绝大多数场景的首选，可覆盖绝大部分阿里直供模型 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。
- **吞吐预留**：创建后生成专属模型 code（如 `qwen3.8-max-ptu-xxxx`），需在 API 请求中将 `model` 参数替换为此 code 才能享受预留容量 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。
- **预算管理**：在控制台[预算管理](https://bailian.console.aliyun.com/cn-beijing/costing-balance/budget)页面，按账号、业务空间或 API Key 粒度设置月度预算与告警阈值。开启“达到预算后立即停止”可自动限制调用（生产环境慎用） [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

## 限制和注意事项

- **免费额度限制**：仅抵扣**实时推理**费用；Batch 调用、模型调优、模型部署、PAI-DSW、OSS 存储等均不支持抵扣 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。不同模型（含快照版本）额度独立，`qwen-max` 与 `qwen-max-2026-05-17` 视为两个模型，额度不可互通。
- **地域与模型绑定**：免费额度、部分模型价格及吞吐预留支持情况均与地域强绑定。例如，`qwen-max` 在华北2（北京）有免费额度且价格为 2.4 元/百万输入 Token，而在美国（弗吉尼亚）则无免费额度且价格升至 11.743 元/百万输入 Token [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。
- **“达预算即停”与“免费额度用完即停”差异**：前者作用于预算维度（返回 HTTP 429），后者作用于单个模型（返回 HTTP 403，错误码 `AllocationQuota.FreeTierOnly`）。两者开关独立，且开启后均存在服务延迟停止的风险 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)、[新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。
- **异步任务欠费风险**：生图、生视频等异步任务提交后，费用可能在任务完成数分钟后才结算。若任务执行期间账户发生欠费，任务仍可能完成并产生费用，导致充值后再次欠费 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

## 来源文档

- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)


