# token plan guide

[Token](../concepts/token.md) Plan 是百炼平台为开发者提供的按量计费与额度管理机制，用于统一管控模型调用的 token 消耗。它适用于 API 调用、控制台调试及批量任务等场景，支持细粒度配额分配与跨项目用量汇总。所有 token 计算均基于模型实际输入输出长度，遵循标准编码规则（如 tiktoken 的 cl100k_base）。

## 支持的模型/功能

[Token](../concepts/token.md) Plan 当前覆盖百炼全部公开模型（含 Qwen 系列、Qwen2、Qwen2.5、Qwen3 及多模态模型 Qwen-VL），以及以下功能模块：  
- 同步/异步 API 调用（`/v1/chat/completions`, `/v1/embeddings` 等）  
- 工作流（Workflow）中各节点的模型执行  
- 批量推理（Batch Inference）任务  
- 控制台 Playground 中的调试请求  

> **注意**：部分旧版文档（如 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)）未明确列出 Qwen3 的支持状态，但根据 [用量与额度](../../raw/token-plan-guide/token-plan-usage-quota.md) 的最新说明，Qwen3 自 2024-09 起已全量纳入 [Token](../concepts/token.md) Plan 计费体系。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `model` | 必填，指定模型 ID，决定 token 计费单价与上下文窗口 | `"qwen3"` |
| `input_tokens` | 请求输入 token 数（由平台自动计算并返回在响应头 `X-Bailian-Input-Tokens` 中） | `127` |
| `output_tokens` | 响应输出 token 数（返回在 `X-Bailian-Output-Tokens` 中） | `42` |
| `total_tokens` | 输入 + 输出总和，用于配额扣减与账单统计 | `169` |

所有 token 统计均以模型原生 tokenizer 为准，不接受客户端传入的估算值。详见 [Token Plan 概览](../../raw/token-plan-guide/token-plan-overview.md)。

## 使用方式

1. **API 调用**：无需额外参数，Token Plan 自动生效；响应头中返回 `X-Bailian-Input-Tokens` 和 `X-Bailian-Output-Tokens`  
2. **控制台配置**：在「项目设置 → Token Plan」中绑定额度池或启用独立配额  
3. **工作流节点**：每个 LLM 节点默认继承项目级 Token Plan，也可在节点配置中单独指定额度池 ID  
4. **用量查询**：调用 `/v1/usage` 接口或查看 [用量与额度](../../raw/token-plan-guide/token-plan-usage-quota.md) 文档中的实时仪表盘说明  

## 限制和注意事项

- 单次请求最大 `total_tokens` 不得超过模型上下文窗口（如 qwen3 为 32768），超限将返回 `400 Bad Request`  
- 免费额度仅限新注册用户首月使用，且不可跨项目共享；历史用户需通过 [权限与使用规范](../../raw/token-plan-guide/token-plan-permissions-and-usage.md) 申请扩容  
- Token Plan 不支持按字符或字节计费，所有计量单位均为 tokenizer 输出的整数 token  
- 异步任务（如 Batch Inference）的 token 在任务完成时一次性扣减，失败任务不扣减  

> **注意**：[开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) 中提及的“额度可手动重置”功能已于 v2.3.0 下线，当前仅支持通过工单申请重置，具体流程见 [权限与使用规范](../../raw/token-plan-guide/token-plan-permissions-and-usage.md)。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)


