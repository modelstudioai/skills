# coding plan guide

Coding Plan 是百炼平台面向代码生成任务提供的结构化推理能力，支持将自然语言需求拆解为多步可执行的编码计划，并驱动后续代码生成或工具调用。该能力内置于部分大模型中，需通过特定参数启用，适用于复杂逻辑建模、跨文件工程级代码生成等场景。详细背景请参见 [Coding Plan概述](../../raw/coding-plan-guide/coding-plan.md)。

## 支持的模型与功能

- 当前仅 `qwen-coder-32b` 和 `qwen2.5-coder-32b` 原生支持 Coding Plan 模式（含 plan generation + plan execution 两阶段）；
- 功能包括：自动识别输入中的多步骤开发目标（如“创建一个带登录页和用户管理 API 的 Flask 应用”），生成带依赖关系的 step-by-step plan（JSON 格式），并可选触发后续代码实现；
- 其他模型（如 qwen-plus、qwen-max）暂不支持 plan 输出，调用时将忽略相关参数——详见 [常见问题](../../raw/coding-plan-guide/coding-plan-faq.md) 中的兼容性说明。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `enable_coding_plan` | boolean | 否（默认 `false`） | 启用 Coding Plan 模式；设为 `true` 后模型将优先输出结构化 plan 而非直接代码 |
| `plan_depth_limit` | integer | 否（默认 `5`） | 计划最大嵌套/步骤数，超过则截断；建议值 3–8 |
| `return_full_plan` | boolean | 否（默认 `false`） | 若为 `true`，返回完整 plan JSON；若为 `false`，仅返回 plan 文本摘要（便于前端展示） |

> **注意**：`plan_depth_limit` 在 [Coding Plan概述](../../raw/coding-plan-guide/coding-plan.md) 中定义为“最大子任务数”，但实际实现中按总步骤数（含根节点）计数，开发者应以 SDK 返回的 `plan.steps.length` 为准。

## 使用方式

1. 在请求 payload 中显式设置 `enable_coding_plan: true`；
2. 推荐搭配 `response_format: { "type": "json_object" }` 使用，确保 plan 输出为合法 JSON；
3. 示例请求片段：
   ```json
   {
     "model": "qwen2.5-coder-32b",
     "messages": [{"role": "user", "content": "写一个支持增删查改的 Todo CLI 工具，用 Python 实现"}],
     "enable_coding_plan": true,
     "plan_depth_limit": 4,
     "return_full_plan": true
   }
   ```
   完整调用示例见 [常见问题](../../raw/coding-plan-guide/coding-plan-faq.md) 的“如何解析 plan 响应”小节。

## 限制和注意事项

- 单次请求最多生成 8 个顶层步骤，深层嵌套 plan 可能因 token 限制被截断；
- 不支持在流式响应（`stream: true`）中启用 `enable_coding_plan`，否则返回 `400 Bad Request`；
- Plan 阶段不执行代码，仅输出计划；如需自动执行，须在应用层解析 plan 后发起二次调用（参考 [Coding Plan概述](../../raw/coding-plan-guide/coding-plan.md) 中的 workflow 图）；
- 输入提示词中避免出现“直接写代码”“不要分步”等指令，否则可能抑制 plan 生成。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md)


