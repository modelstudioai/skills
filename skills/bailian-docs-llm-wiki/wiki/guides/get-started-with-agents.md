# get started with agents

百炼平台的 Agent 服务允许开发者基于大语言模型构建具备自主决策和工具调用能力的智能体应用。通过配置模型、工具和提示词，Agent 能够自动拆解任务并执行多步推理，适用于对话助手、自动化工作流等场景。本文介绍 Agent 服务的核心概念与快速上手路径。

## 服务概览

Agent 服务是百炼平台应用层的核心能力之一，提供从创建、调试到发布的完整生命周期管理。详细的功能说明和架构介绍请参阅 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 中的 Agent 服务概览部分。

### 支持的模型

Agent 底层依赖百炼平台提供的大语言模型（如通义千问系列），开发者可在创建 Agent 时选择具体模型版本。模型选择直接影响推理能力、响应速度和成本，建议根据业务复杂度进行权衡。

### 核心功能

- **工具调用（Function Calling）**：Agent 可根据用户意图自动选择并调用预定义的工具或 API，实现与外部系统的交互。
- **多轮对话**：支持上下文记忆，维持连贯的多轮交互体验。
- **提示词工程**：通过系统提示词（System Prompt）定义 Agent 的角色、行为边界和输出格式。
- **知识库集成**：可关联百炼平台的知识库，使 Agent 基于私有数据进行检索增强生成（RAG）。

## 关键参数

| 参数 | 说明 |
|------|------|
| `model` | 指定底层大语言模型，如 `qwen-max`、`qwen-plus` 等 |
| `system_prompt` | 系统提示词，定义 Agent 角色与行为约束 |
| `tools` | 工具列表，声明 Agent 可调用的函数及其参数 schema |
| `temperature` | 控制输出随机性，值越低输出越确定 |
| `max_tokens` | 单次生成的最大 token 数 |

> **注意**：原始文档 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 当前仅包含导航索引，具体参数取值范围和默认值请以平台控制台及 API 参考文档为准。

## 使用方式

1. **创建 Agent**：在百炼控制台进入应用中心，选择"创建智能体"，配置模型、提示词和工具集。
2. **调试与测试**：利用内置的调试面板发送测试消息，观察 Agent 的推理链路和工具调用过程。
3. **发布与集成**：调试完成后发布 Agent，通过 API 或 SDK 将其集成到业务系统中。

完整的入门流程和子页面导航见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 限制和注意事项

- Agent 的工具调用能力依赖模型的 Function Calling 支持程度，不同模型版本表现可能存在差异。
- 单次对话的上下文长度受所选模型的 context window 限制，超长对话需自行管理历史截断策略。
- 工具的输入输出需严格遵循 JSON Schema 定义，否则可能导致调用失败或不可预期的行为。
- 生产环境部署前务必进行充分的边界测试，避免提示词注入等安全风险。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md)


