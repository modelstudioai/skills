# token plan guide

[Token](../concepts/token.md) Plan 是百炼平台为开发者提供的按量计费的模型调用资源包方案，适用于需要灵活控制成本、避免预付费或长期承诺的场景。它支持多种大模型服务，通过 API 调用实时扣减额度，无需单独开通模型权限（部分模型需额外申请）。本文档汇总关键配置项、使用方式及约束条件，帮助开发者快速集成并规避常见问题。

## 支持的模型/功能

[Token](../concepts/token.md) Plan 当前支持以下模型调用：
- 通义千问系列：`qwen-max`、`qwen-plus`、`qwen-turbo`（含 `qwen-turbo-20240913` 等快照版本）
- 通义万相、通义听悟、通义星尘等 AIGC 类模型（需在控制台开通对应服务）
- **不支持**：自定义微调模型（Fine-tuned models）、私有部署模型、以及未在 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide.md) 中明确列出的实验性模型（如 `qwen-vl-plus-beta`）

> **注意**：原始文档 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide.md) 中提及“支持所有百炼托管模型”，但该描述已过时；实际以控制台「[Token](../concepts/token.md) Plan 可用模型列表」为准，最新兼容性请参考 [用量与额度](../../raw/token-plan-user-guide/token-plan-usage-quota.md) 文档中“适用模型”表格。

## 关键参数

调用时需在请求头或参数中显式指定以下字段：

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `x-dashscope-token-plan-id` | string | 是 | Token Plan 资源包 ID（可在控制台「费用中心 > Token Plan」获取） |
| `model` | string | 是 | 必须为当前 Token Plan 已授权的模型名（见上节），且与 `x-dashscope-token-plan-id` 绑定关系一致 |
| `input.token_type` | string | 否（默认 `text`） | 指定输入 token 类型，如 `text`、`image`、`audio`；影响计费粒度，详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-permissions-and-usage.md) |

## 使用方式

1. **开通与绑定**：在百炼控制台「费用中心 > Token Plan」购买资源包，并为指定项目（Project）绑定；
2. **API 调用**：在标准 DashScope API 请求中添加 `x-dashscope-token-plan-id` 请求头（推荐），或通过 SDK 的 `token_plan_id` 参数传入；
3. **验证生效**：成功调用后，响应头中将包含 `x-dashscope-used-tokens: <n>`，表示本次消耗的 token 数；若返回 `403 Forbidden` 且提示 `token plan not authorized for model`，说明模型未授权或参数不匹配。

## 限制和注意事项

- 单次请求最大 token 数受模型自身限制（如 `qwen-turbo` 上下文上限为 8192），Token Plan 不额外放宽；
- Token Plan 额度**不可跨项目共享**，即使同一阿里云账号下多个项目共用一个 `token_plan_id`，也仅对绑定项目生效；
- 过期资源包余额自动清零，不支持延期或退款；
- 所有计费均以「实际处理 token 数」为准（含 system [prompt](prompt.md)、function call schema 等隐式输入），具体规则请严格参照 [用量与额度](../../raw/token-plan-user-guide/token-plan-usage-quota.md) 中的计量说明。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)


