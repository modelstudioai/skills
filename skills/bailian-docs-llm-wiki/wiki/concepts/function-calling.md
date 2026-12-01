# 函数调用

函数调用（Function Calling）是百炼平台支持的核心能力之一，指模型在理解用户意图后，主动选择并生成结构化工具调用请求（而非纯文本回复），交由开发者后端执行真实操作（如查天气、查订单、调用数据库等），再将结果注入上下文继续推理。该机制实现了大模型与业务系统的能力闭环，是构建智能 Agent 的关键基础设施。

## 在百炼平台的不同场景中，这个概念如何使用

- **标准文本生成接口（`/generation`）**：通过 `tools` 参数传入工具定义（OpenAI 兼容格式），并在 `messages` 中包含用户请求；模型返回 `tool_calls` 字段（含 `function.name` 和 `function.arguments`），不返回 `content`；开发者需解析并执行对应函数，再将结果以 `tool_message` 形式追加到 `messages` 中发起下一轮调用。
- **Assistant API（实验性支持）**：当前虽暂不支持 memory 配置，但已支持 `tools` + `tool_choice` 控制函数调用行为（如 `"auto"`、`"required"` 或指定函数名），适用于需多步工具协同的复杂任务链。
- **RAG 增强场景**：函数调用可与 RAG 流程结合——例如先调用 `search_knowledge_base` 工具获取文档片段，再将结果作为上下文送入模型生成摘要，实现“检索→调用→生成”一体化工作流。
- **不适用场景**：异步任务（如文生图）、实时音视频流（AOQ SDK）及移动端 NUI SDK 等专用通道**不支持函数调用**，其交互模式为任务提交或流式帧处理，需通过独立接口完成业务集成。

## 关键参数和配置

- `tools`: 必填数组，每个元素为 OpenAI 兼容的工具定义对象，必须包含：
  - `type`: 固定为 `"function"`
  - `function.name`: 字符串，函数唯一标识（如 `"get_weather"`）
  - `function.description`: 简明功能描述（影响模型调用准确性）
  - `function.parameters`: JSON Schema 格式，声明参数名、类型、是否必需、示例值等（**强烈建议提供 `examples` 提升泛化能力**）
- `tool_choice`: 可选，控制调用策略：
  - `"auto"`（默认）：模型自主决定是否及调用哪个函数
  - `"none"`：禁止调用任何函数，强制文本输出
  - `"required"`：必须调用至少一个函数
  - `{"type": "function", "function": {"name": "xxx"}}`：强制调用指定函数
- `messages` 中的 `tool_message`: 当前轮次需传递上一轮函数执行结果时，以 `role: "tool"` 的消息形式加入，`content` 为 JSON 字符串（含 `name` 和 `content` 字段），**不可省略 `name` 字段**。
- 注意：流式响应（`stream: true`）中，函数调用相关 chunk 的 `delta.content` 恒为空字符串，实际数据在 `delta.tool_calls` 中，客户端须按 [快速开始](getting-started/quickstart.md) 规范解析。

## 面向开发者，简洁实用

- ✅ **立即启用**：只需在请求体中添加 `tools` 数组，无需额外开通或计费（计入常规 token 消耗）。
- ✅ **调试技巧**：首次集成时，设 `temperature=0.1` + `tool_choice="required"` 强制触发调用，验证工具定义是否被正确理解。
- ⚠️ **必做容错**：
  - `function.arguments` 可能为非法 JSON（如含未转义引号），务必用 `JSON.parse()` 包裹 `try/catch`
  - 模型可能返回多个 `tool_calls`，需顺序执行（非并发）
  - 工具执行失败时，应以清晰错误信息构造 `tool_message`（如 `{"error": "API timeout"}`），避免静默中断
- 🚫 **禁止行为**：不要在 `tools` 中定义副作用不可控的函数（如 `delete_user_account`），所有工具调用必须经业务层鉴权与审计。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [support](../guides/support.md)
- [more about models](../api/more-about-models.md)


