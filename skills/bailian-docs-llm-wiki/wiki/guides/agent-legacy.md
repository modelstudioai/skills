# agent legacy

Agent Legacy 是百炼平台旧版智能体（Agent 1.0）及其配套 Prompt 工程能力的文档集合，涵盖零代码智能体应用的创建、配置、发布与调用，以及 Prompt 模板管理和基于样例的自动优化。该体系仅在**旧版控制台**中可用，新版控制台提供跳转入口；Prompt 相关功能仅支持华北2（北京）地域。

## 文档结构

[历史文档](../../raw/application-user-guide/agent-legacy.md)为顶层索引，下设 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，包含四个子模块：

| 模块 | 说明 |
|------|------|
| 智能体应用（Agent 1.0） | 零代码构建 LLM + 工具/知识库的智能体 |
| Prompt 模板概述 | 预置与自定义模板的管理和 API 调用 |
| 自定义 Prompt 模板 | 基于 ICIO / CRISPE / RASCEF 框架创建结构化模板 |
| Prompt 反馈优化 | 根据输入输出样例自动迭代优化 Prompt |

## 支持的模型与核心能力

根据 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)，Agent 1.0 支持以下能力：

- **模型**：千问系列（如 `千问-Plus`）及自定义部署模型。
- **知识库（RAG）**：连接外部知识库，检索私有数据作为生成依据，减少幻觉。
- **插件**：调用官方预置工具（代码执行、图像生成、天气查询等）或自定义插件。
- **系统提示词**：定义角色、输出格式、约束条件和工具使用策略。

### 关键参数

| 参数 | 说明 |
|------|------|
| 最长回复长度 | 模型生成内容的 token 上限（不含提示词），因模型而异 |
| 携带的上下文轮数 | 输入模型的最大历史对话轮数 |
| 温度系数 | 控制随机性，取值 `[0, 2)` |
| 推理模式 | 是否开启深度推理，部分模型不支持 |

## 使用方式

### 创建与发布智能体

1. 进入旧版控制台 **应用管理** → **创建应用** → **智能体应用**。
2. 选择模型、编写系统提示词、按需添加知识库和插件。
3. 点击右上角 **发布**，确认版本信息后完成发布。

> **注意**：Agent 1.0 仅旧版控制台支持创建和管理。新版控制台的"创建智能体"弹窗底部提供"旧版 Agent 创建入口"跳转链接。每个应用最多保存 **10 个版本**，超出后新版本自动覆盖最早版本。

### API / SDK 调用

发布后可通过 API/SDK 调用，也可发布到钉钉、微信公众号等第三方平台。在 **发布渠道** → **调用方式** 区域获取 API Key 并进入在线调试。

> **注意**：通过 Assistant API 可创建功能类似的应用，但这类应用**不支持控制台管理**，与 Agent 1.0 控制台应用是独立体系。

### Prompt 模板

[Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) 将模板分为两类：

- **预置模板**：平台提供，已优化，不可修改，通过 `ListPromptTemplates`（`type=System`）获取。
- **自定义模板**：用户通过控制台或 `CreatePromptTemplate` API 创建，支持编辑和删除。

工作流程：创建模板 → 获取模板 ID → 通过 `GetPromptTemplate` API 拉取内容 → 填充变量 `${variable}` → 发送给模型。

[自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) 支持两种创建模式：

- **自定义创建**：直接输入 Prompt 文本，可使用一键优化。
- **基于 Prompt 工程创建**：选择框架（ICIO / CRISPE / RASCEF），按结构化字段填写后优化。

图片生成模板支持分别定义正向和负向 Prompt。

### Prompt 反馈优化

[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 以优化包为单位，流程如下：

1. 选择推理模型（推荐千问-Max）。
2. 输入初始 Prompt（≤6000 字符）。
3. 上传样例数据（建议 5–10 条，覆盖各场景）。
4. 上传评测数据（建议 ≥20 条，上限 100 条）。
5. 系统自动多轮评估、反思和优化，生成最佳 Prompt。

优化结果可保存为模板或直接创建智能体应用。

## 限制与注意事项

- **地域限制**：Prompt 模板和反馈优化功能仅适用于**华北2（北京）**地域。
- **自定义插件超时**：超时限制为 **5 秒**。
- **RAM 权限**：RAM 账号发布应用前需拥有 `ram:CreateServiceLinkedRole` 权限。
- **知识库上下文占用**：RAG 检索文本会占用模型上下文窗口，需合理调整检索策略避免超限。
- **计费**：创建应用不收费；调用时按模型类型和 token 用量计费。知识库检索切片增加输入 token；长期记忆存储免费，记忆体占用的 token 暂不计费。

> **注意**：Agent 1.0 属于旧版体系，百炼已推出新版智能体。如需使用最新功能（如工作流编排、MCP 集成等），建议迁移至新版控制台。旧版文档中的部分控制台截图和入口路径可能随版本更新发生变化。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)



