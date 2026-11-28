# release notes

本页汇总百炼平台近期发布的模型、功能与 API 变更，面向开发者提供可落地的版本演进信息。内容涵盖新增/下线模型、关键参数行为变更、调用方式更新及已知约束。所有条目均基于官方发布文档整理，建议集成前查阅对应 [原文标题](../../raw/product-updates/release-notes.md) 获取完整上下文。

## 支持的模型/功能

- 新增支持 Qwen2.5-VL-7B、Qwen2.5-14B-Instruct 等多模态与大尺寸推理模型，详见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)  
- Agent 平台上线「状态持久化」与「多步骤回溯调试」能力，需通过 `agent_debug_mode=true` 启用，参见 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)  
- [Token](../concepts/token.md) Plan 功能支持按 token 粒度配额控制，但仅对 `/v1/chat/completions` 和 `/v1/embeddings` 接口生效，[Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) 中有明确接口白名单说明  

## 关键参数

- `temperature` 参数在 Qwen2.5 系列模型中默认值由 `0.8` 调整为 `0.7`（[模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）  
- `max_tokens` 对视觉模型（如 Qwen2.5-VL）实际限制的是总 token 数（含图像编码 token），而非纯文本 token，该行为与旧版 Qwen-VL 不一致  
- > **注意**：`stop` 参数在 `/v1/chat/completions` 中对流式响应（`stream=true`）的支持存在延迟：v3.2.1 版本文档声称已支持，但实测 v3.2.3 仍会忽略流式下的 `stop` 截断（参见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) 的勘误附录）

## 使用方式

- 模型调用需显式指定 `model` 字段，例如 `"model": "qwen2.5-14b-instruct"`；不支持别名或模糊匹配  
- Agent 调试模式需在请求 header 中添加 `X-Agent-Debug: true`，且必须配合 `agent_debug_mode=true` query 参数（见 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)）  
- [Token](../concepts/token.md) Plan 配额策略需在项目级控制台启用后，再通过 API 请求头 `X-Quota-Mode: token` 激活，未设 header 时自动降级为请求次数计费  

## 限制和注意事项

- 已下线模型（如 `qwen-vl-plus`）仍可在历史任务中查看日志，但无法新建调用；具体生命周期请以 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 为准  
- 所有视觉模型输入图像分辨率上限为 1280×1280，超限将被自动缩放并可能影响 OCR 准确率  
- > **注意**：`/v1/chat/completions` 接口在启用 [Token](../concepts/token.md) Plan 时，`logprobs` 参数不可用，该限制未在 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) 中明确说明，属隐式约束

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md)


