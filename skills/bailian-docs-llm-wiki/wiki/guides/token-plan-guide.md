# token plan guide

Token Plan 是百炼平台为开发者提供的按量计费的模型调用资源包方案，适用于需要灵活控制成本、避免预付费或长期合约约束的场景。本文档系统梳理 Token Plan 的适用模型、关键参数配置、接入方式及使用边界，帮助开发者快速完成集成与调用。所有能力均基于 [原文标题](../../raw/token-plan-user-guide/token-plan-guide.md) 中定义的官方规范。

## 支持的模型/功能

Token Plan 当前支持以下模型调用：
- 通义千问系列：`qwen-max`、`qwen-plus`、`qwen-turbo`（含 `qwen-turbo-20240913` 等带时间戳版本）
- 其他已接入百炼模型市场并标注“支持 Token Plan”的模型（以控制台模型详情页为准）

> **注意**：部分旧版文档（如 [原文标题](../../raw/token-plan-user-guide/token-plan-guide.md) 中引用的早期 FAQ）提及 `qwen-14b-chat` 支持 Token Plan，但该模型已于 2024 年 8 月起下线计费通道，实际调用将返回 `400 UnsupportedModel` 错误，请以 [原文标题](../../raw/token-plan-user-guide/token-plan-guide.md) 中最新《用量与额度》章节为准。

## 关键参数

调用时需在请求头或 SDK 配置中显式指定以下参数：

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `x-dashscope-token-plan-id` | string | 是 | Token Plan 资源包 ID，可在控制台「费用中心 > Token Plan」获取 |
| `x-dashscope-token-plan-mode` | string | 否 | 取值 `auto`（默认，自动匹配最优额度）或 `strict`（严格按包内额度扣减，超限立即失败） |

不传 `x-dashscope-token-plan-mode` 时默认启用 `auto` 模式，此时若当前 Plan 余额不足，系统将尝试回退至账户主余额支付（需主账户已开通后付费），该行为由 [原文标题](../../raw/token-plan-user-guide/token-plan-guide.md) 明确约定。

## 使用方式

1. **开通与购买**：登录百炼控制台 →「费用中心」→「Token Plan」→ 选择规格并支付；
2. **绑定调用**：在 API 请求 Header 中添加 `x-dashscope-token-plan-id`（无需额外鉴权密钥）；
3. **SDK 示例（Python）**：
   ```python
   from dashscope import Generation
   response = Generation.call(
       model='qwen-turbo',
       input={'messages': [{'role': 'user', 'content': '你好'}]},
       api_key='YOUR_API_KEY',  # 仍需有效 API Key
       **{'x-dashscope-token-plan-id': 'tp-xxx'}
   )
   ```

## 限制和注意事项

- 单次请求最大 token 数受模型本身限制，Token Plan 不额外放宽（例如 `qwen-turbo` 仍为 8192 tokens）；
- Token Plan 不支持流式响应（`stream=True`）场景下的分段扣费，流式调用将按完整响应总 token 一次性扣减；
- 同一 `token_plan_id` 不可跨地域（Region）复用，华东 1（`cn-shanghai`）购买的 Plan 无法在华北 2（`cn-beijing`）调用；
- 若同时配置了 `x-dashscope-token-plan-id` 和 `x-dashscope-billing-project-id`，后者优先级更高，Token Plan 将被忽略——此行为已在 [原文标题](../../raw/token-plan-user-guide/token-plan-guide.md) 的《权限与使用规范》中明确说明。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)


