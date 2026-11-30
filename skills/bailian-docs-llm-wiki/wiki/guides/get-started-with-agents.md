# get started with agents

Agent 是百炼平台提供的可编程智能体服务，支持开发者通过定义工具、提示词和执行逻辑快速构建具备推理与调用能力的 AI 应用。本文档指导你完成 Agent 的基础配置与首次调用，涵盖模型支持、关键参数设置、SDK/HTTP 调用方式及常见约束。所有操作均需已开通百炼 Agent 服务并获取有效 API Key。

## 支持的模型与功能

当前 Agent 服务**仅支持 `qwen-max` 和 `qwen-plus` 两个模型版本**，不支持 `qwen-turbo` 或历史旧版模型（如 `qwen-1.5-72b-chat`）。模型选择直接影响推理深度、工具调用稳定性及响应时长。Agent 内置对[函数调用](../concepts/function-calling.md)（Function Calling）、多步规划（Plan-and-Execute）、状态保持（Session-aware）的支持，但**不支持[流式输出](../concepts/streaming.md)（streaming）**。详细能力说明见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 关键参数

创建或调用 Agent 时，以下参数为必需或强推荐：

- `model`: 必填，值必须为 `qwen-max` 或 `qwen-plus`；
- `input`: 必填，结构为 `{ "prompt": string, "tools": [...] }`，其中 `tools` 为符合 OpenAI Function Calling Schema 的工具定义数组；
- `parameters.temperature`: 可选，默认 `0.3`，建议保持 `0–0.7` 区间以保障工具调用准确性；
- `session_id`: 可选但推荐，用于跨请求维持对话上下文（最长保留 30 分钟）。

> **注意**：原始文档 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 中提及“支持自定义 system prompt”，但该字段在当前 v1.2 API 中已被移除，实际请求中传入 `system` 字段将被静默忽略——请以 [Agent 服务概览](../../raw/get-started-with-agents/agent-overview.md) 的接口规范为准。

## 使用方式

### 方式一：Python SDK（推荐）
```python
from alibabacloud_bailian20231219 import models as bailian_models
from alibabacloud_bailian20231219.client import Client

client = Client(...)
req = bailian_models.CreateAgentRequest(
    model="qwen-plus",
    input={"prompt": "查一下今天北京天气", "tools": [...]}
)
resp = client.create_agent(req)
```

### 方式二：HTTP POST（兼容性高）
向 `https://dashscope.aliyuncs.com/api/v1/agents/run` 发送 JSON 请求，Header 需含 `Authorization: Bearer <api_key>`。完整示例参见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 限制和注意事项

- 单次请求最大 token 数为 32768（含输入 + 输出），超限将返回 `400 Bad Request`；
- 工具调用最多嵌套 5 层，单次 Agent 执行最多触发 10 次工具调用；
- 不支持上传文件或图像输入；所有工具必须通过 `tools` 字段显式声明，运行时无法动态注册；
- Agent 实例无持久化存储，`session_id` 仅用于短期上下文缓存，敏感数据请勿依赖其长期保存。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


