# prompt

Prompt 是百炼平台中用于引导大模型生成预期输出的核心输入文本，其设计质量直接影响模型响应的准确性、相关性和稳定性。开发者可通过结构化提示词（如角色设定、任务指令、示例样本）控制模型行为，适用于问答、摘要、代码生成等多种场景。平台提供 Prompt 样例库与自动优化能力，辅助用户快速构建高质量提示词。

## 支持的模型与功能

所有百炼平台支持的大语言模型（包括 Qwen 系列、Baichuan、GLM 等）均支持基础 prompt 输入。此外，部分模型（如 Qwen2.5-72B-Instruct、Qwen3-32B）支持系统级 prompt（`system` 角色）、多轮对话上下文注入及结构化 JSON 输出约束。Prompt 自动优化功能仅对调用 `/v1/chat/completions` 接口且启用 `enable_prompt_optimization=true` 的请求生效，详见 [Prompt自动优化](../../raw/prompt/optimize-prompt.md)。

## 关键参数

- `messages`: 必填，数组格式，每个元素含 `role`（`system`/`user`/`assistant`）和 `content` 字段；`system` 消息用于设定全局行为，仅首条有效  
- `temperature`: 控制输出随机性（0.0–2.0），默认 0.8；低值增强确定性，高值提升创造性  
- `top_p`: 核采样阈值（0.0–1.0），默认 0.95；与 `temperature` 协同使用，避免重复低质输出  
- `enable_prompt_optimization`: 布尔值，启用后平台将基于历史效果微调 prompt 表达，需配合 `prompt_optimization_strategy`（如 `"clarity"` 或 `"conciseness"`）使用，具体策略说明见 [Prompt自动优化](../../raw/prompt/optimize-prompt.md)

## 使用方式

1. **基础调用**：构造标准 OpenAI 兼容的 `messages` 数组，通过 `/v1/chat/completions` 提交  
2. **样例增强**：在 `user` 消息中嵌入少样本（few-shot）示例，或参考 [Prompt样例库](../../raw/prompt/prompt-sample-optimization.md) 中的行业模板（如客服话术、SQL 生成、法律条款解析）  
3. **自动优化启用**：在请求 body 中显式设置 `"enable_prompt_optimization": true`，首次调用将触发离线分析，后续请求自动应用优化版本  

> **注意**：文档 `raw/application-user-guide/prompt.md` 中列出的链接未说明 `enable_prompt_optimization` 的生效前提（仅限 `/v1/chat/completions` 且需模型支持），而 [Prompt自动优化](../../raw/prompt/optimize-prompt.md) 明确了该限制，应以后者为准。

## 限制和注意事项

- 单次请求中 `messages` 总 token 数不得超过模型 context length 的 90%（例如 Qwen3-32B 为 32K，则上限约 28.8K）  
- `system` 消息内容长度建议 ≤ 1024 字符，过长可能导致指令被截断或弱化  
- 启用 `enable_prompt_optimization` 后，返回结果中的 `prompt_used` 字段将展示实际执行的 prompt（可能与原始输入不同），便于调试；该字段定义见 [Prompt自动优化](../../raw/prompt/optimize-prompt.md)  
- 避免在 prompt 中使用模糊指令（如“请好好回答”），应明确任务目标、输出格式与边界条件——[Prompt样例库](../../raw/prompt/prompt-sample-optimization.md) 提供了经验证的清晰表达范式

## 来源文档

- [Prompt](../../raw/application-user-guide/prompt.md)


