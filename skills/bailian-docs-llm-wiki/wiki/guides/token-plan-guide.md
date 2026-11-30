# token plan guide

Token Plan 是百炼平台为开发者提供的按量计费的模型调用资源包方案，适用于需要灵活控制成本、避免预付费或长期合约约束的场景。本文档系统说明 Token Plan 的适用范围、关键配置参数、接入方式及使用约束，帮助开发者快速集成并合规使用。所有功能均需通过百炼 API 或 SDK 调用，不支持控制台直接下发 token。

## 支持的模型/功能

Token Plan 当前支持以下模型调用：
- 通义千问系列：`qwen-max`、`qwen-plus`、`qwen-turbo`（含 `qwen-turbo-20240913` 等带时间戳的稳定版本）
- 其他已接入百炼模型服务的 LLM（不含专属模型、私有化部署模型及非标准推理接口）

> **注意**：`qwen-vl-plus` 和 `qwen-audio` 等多模态模型暂不支持 Token Plan 计费，仅支持后付费模式。该限制在 [用量与额度](../../raw/token-plan-guide/token-plan-usage-quota.md) 中明确说明，但 [Token Plan 概览](../../raw/token-plan-guide/token-plan-overview.md) 未同步更新，以 [用量与额度](../../raw/token-plan-guide/token-plan-usage-quota.md) 为准。

## 关键参数

调用时需在请求头或参数中显式指定以下字段：

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `x-bailian-token-plan-id` | string | 是 | Token Plan 账户 ID，可在控制台「费用中心 → Token Plan」获取 |
| `x-bailian-token-plan-signature` | string | 是 | 使用账户密钥对请求时间戳（毫秒）和 model 字段拼接后 HMAC-SHA256 签名，有效期 5 分钟 |
| `model` | string | 是 | 必须为 Token Plan 支持的模型名，且与购买时绑定的模型范围一致 |

签名算法细节见 [权限与使用规范](../../raw/token-plan-guide/token-plan-permissions-and-usage.md)。

## 使用方式

1. 在百炼控制台开通 Token Plan 并完成实名认证；
2. 创建 Token Plan 实例，选择目标模型范围并充值（支持余额预存）；
3. 调用 API 时，在 HTTP Header 中添加 `x-bailian-token-plan-id` 和 `x-bailian-token-plan-signature`；
4. 请求成功后，响应头 `x-bailian-used-tokens` 返回本次消耗 token 数，可用于本地对账。

SDK（Python/Java/Go）已内置 `TokenPlanAuth` 认证器，可自动注入签名，详见 [Token Plan 概览](../../raw/token-plan-guide/token-plan-overview.md)。

## 限制和注意事项

- 单次请求最大 token 数不超过 32768（含 input + output），超限将返回 `400 Bad Request`；
- Token Plan 账户余额不足时，请求将被拒绝（HTTP 402），**不会降级为后付费**；
- 同一 `x-bailian-token-plan-id` 不支持跨地域调用（如华东1实例不可用于华北2 API Endpoint）；
- 签名时间戳偏差超过 ±300 秒将被拒绝，建议同步 NTP 时间。

> **注意**：文档 [Token Plan 常见问题](../../raw/token-plan-guide/token-plan-faq.md) 中关于“余额自动续充”的描述已过时——当前不支持自动续充，需手动充值。请以控制台实际功能为准。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)


