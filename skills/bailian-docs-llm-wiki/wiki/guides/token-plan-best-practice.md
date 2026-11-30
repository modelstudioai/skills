# token plan best practice

Token Plan 是百炼平台用于精细化控制模型调用资源消耗的核心机制，适用于多模态模型接入与混合推理场景。合理配置 Token Plan 可避免突发流量导致的配额超限、提升服务稳定性，并支持按需分配不同模型的 token 预算。本文档汇总关键实践要点，适用于接入决策、生成、理解类模型的开发者。

## 支持的模型/功能

Token Plan 当前支持以下模型类型及对应能力：
- 决策类模型（如 Qwen-Max、Qwen-Plus）  
- 文本生成模型（含长上下文优化版本）  
- 图像生成模型（如 WanX）  
- 视频生成模型（如 Tongyi-Vid）  
- 语音合成（TTS）与语音识别（ASR）模型  
- 实时语音对话模型（含流式响应）  
- 视觉理解模型（需显式启用 `vision` skill，详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice.md)）

> **注意**：部分旧版文档中将“实时语音对话模型”归类为“语音识别子集”，该描述已过时；请以 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 的独立章节为准。

## 关键参数

Token Plan 配置依赖以下核心参数（均在 `model_config.token_plan` 下定义）：
- `max_tokens`：单次请求允许消耗的最大 token 总数（含 prompt + completion）  
- `prompt_ratio`：prompt token 占比上限（取值 0.1–0.9），用于约束输入长度  
- `completion_ratio`：completion token 占比上限（与 `prompt_ratio` 互斥，不可同时设置）  
- `fallback_model`：当主模型 token 超限时自动降级调用的备用模型 ID  
- `enable_vision`：布尔值，启用后允许解析图像输入（仅对支持多模态的模型生效）

参数组合需满足 `max_tokens × prompt_ratio ≤ actual_prompt_tokens`，否则请求将被拒绝。详细语义见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice.md)。

## 使用方式

1. 在模型部署配置中声明 `token_plan` 对象（YAML 或 JSON 格式）  
2. 若启用视觉理解，必须同步在 `skills` 中声明 `vision`，否则 `enable_vision: true` 不生效  
3. 多模型链路中，每个节点可独立配置 Token Plan；全局 Plan 仅作用于未显式覆盖的节点  
4. 推荐通过百炼控制台「模型调试」页实时观测 token 消耗分布，验证 ratio 设置合理性  

## 限制和注意事项

- 单次请求 `max_tokens` 上限为 32768（视频生成模型为 8192）  
- `prompt_ratio` 与 `completion_ratio` 不可共存；若两者均设置，系统以 `prompt_ratio` 为准并忽略后者  
- 启用 `fallback_model` 时，备选模型必须已部署且具备相同输入 schema，否则降级失败并返回 400  
- 视觉理解能力仅在模型本身支持多模态（如 Qwen-VL、Qwen2-VL）时有效；纯文本模型即使设置 `enable_vision: true` 也会报错 —— 此行为已在 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice.md) 中明确说明

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md)


