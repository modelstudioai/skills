# agent legacy

Agent Legacy（旧版 Flow Agent）是百炼平台上一代智能体应用体系，包含零代码构建的 Agent 1.0 智能体和配套的 Prompt 模板管理、Prompt 反馈优化能力。该体系仅在旧版控制台创建和管理，适用于需要快速将大模型与知识库、插件连接的场景。本文汇总其核心功能、关键参数和使用方式，供开发者参考。

## 模块组成

根据 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) 的目录结构，Agent Legacy 包含以下子模块：

| 模块 | 说明 |
|------|------|
| 智能体应用（Agent 1.0） | 零代码构建智能体，支持 RAG、插件、多轮对话 |
| Prompt 模板概述 | 预置/自定义模板的创建、管理和 API 调用 |
| 自定义 Prompt 模板 | 基于 ICIO/CRISPE/RASCEF 框架的结构化模板设计 |
| Prompt 反馈优化 | 基于输入输出样例的多轮自动 Prompt 优化 |

## 支持的模型与核心能力

### 模型

Agent 1.0 支持千问系列模型和自定义部署模型。在应用配置界面通过下拉菜单选择，点击**更多模型**可扩展选择范围。

### 核心能力

据 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) 描述，智能体由提示词驱动，接收请求后自主规划任务并调用外部工具：

- **知识库（RAG）**：连接外部知识库，基于私有数据回答问题，减少幻觉。检索到的文本会占用模型上下文窗口，需合理调整检索策略。
- **插件**：调用平台预置工具（代码执行、图像生成、天气查询等）或自定义插件，完成超出模型内置能力的操作。
- **系统提示词**：定义角色、输出格式、约束条件和工具使用引导。
- **文件上传**：支持文档、图片、视频、音频作为对话附件。

## 关键参数

### 模型参数

| 参数 | 说明 | 取值 |
|------|------|------|
| 最长回复长度 | 生成内容长度上限（不含提示词），因模型而异 | 模型相关 |
| 携带的上下文轮数 | 输入模型的最大历史对话轮数 | 轮数越多相关性越强 |
| 温度系数 | 控制生成随机性 | [0, 2) |
| 推理模式 | 是否开启推理模式 | 仅部分模型支持 |

### Prompt 模板参数

| 参数 | 限制 |
|------|------|
| 模板名称 | 最多 20 字符 |
| 提示词内容（控制台） | 最大 6144 字符 |
| 初始 Prompt（反馈优化） | 最多 6000 字符 |
| 样例数据 | .xlsx/.xls，≤20 MB，上限 100 条，建议 5~10 条 |
| 评测数据 | 上限 100 条，建议 ≥20 条 |
| Prompt 工程框架各字段 | 每项 0~2000 字符 |

### Prompt 工程框架

[自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) 提供三种结构化框架：

| 框架 | 适用场景 | 核心要素 |
|------|----------|----------|
| **ICIO** | 简单明确的任务（数据分析、摘要） | Instruction / Context / Input Data / Output Indicator |
| **CRISPE** | 角色扮演交互（客服、创意写作） | Capacity & Role / Insight / Statement / Personality / Experiment |
| **RASCEF** | 多步骤复杂流程（项目规划、战略分析） | Role / Action / Script / Content / Example / Format |

## 使用方式

### 创建智能体

1. 访问旧版控制台 [应用管理](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center)，点击**创建应用** → **智能体应用** → **立即创建**。
2. 选择模型（如 `千问-Plus`），配置系统提示词、知识库和插件。
3. 在左侧对话框测试效果。

> **注意**：Agent 1.0 仅旧版控制台支持创建。新版控制台的**创建智能体**弹窗底部提供**旧版 Agent 创建入口**跳转链接。

### 发布与 API 调用

- 发布是调用的前提。版本 ID 从 V1.0 递增，每个应用最多保存 **10 个版本**，超出后自动覆盖最早版本。
- 发布后在**发布渠道** → **调用方式**获取 API Key，通过 API/SDK 调用。
- 也可发布到钉钉、微信公众号等第三方平台，或作为可复用组件集成。
- RAM 账号创建的应用发布前需确认拥有 `ram:CreateServiceLinkedRole` 权限。

### Prompt 模板工作流

根据 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)，标准流程为：

1. **创建模板**：控制台或 `CreatePromptTemplate` API 创建，获取模板 ID。
2. **获取模板**：调用 `GetPromptTemplate` API，传入 `workspaceId` 和 `promptTemplateId`。
3. **填充变量**：将业务数据填入 `${variable}` 占位符，生成最终 Prompt。
4. **调用模型**：将生成的 Prompt 发送给目标模型。

预置模板通过 `ListPromptTemplates`（`type=System`）获取列表；自定义模板支持编辑、复制、删除。两类模板均可通过**更多 → 创建应用**直接填充到智能体的提示词中。

### Prompt 反馈优化

[Prompt反馈优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 基于用户提供的样例数据自动迭代优化 Prompt：

1. 在**提示词管理 → 反馈优化**中点击**新增优化包**。
2. 选择推理模型（推荐千问-Max），输入初始 Prompt。
3. 上传样例数据（可选，用于嵌入 Prompt）和评测数据（必填，用于评估候选 Prompt）。
4. 系统自动进行多轮评估、反思和优化，选出最佳 Prompt。
5. 优化结果可保存为 Prompt 模板或直接创建智能体应用。

## 计费说明

- **模型调用**：按模型类型和 Token 用量计费，仅创建应用不收费。
- **知识库**：检索文本增加输入 Token，间接增加模型调用费用。
- **MCP**：部分官方 MCP（文生图、语音合成等）按模型调用计费；涉及第三方 API 的费用由第三方收取。
- **长期记忆**：数据存储不收费，记忆体内容占用的 Token 暂不计费。

## 限制与注意事项

- **地域限制**：Prompt 模板和反馈优化功能仅适用于**华北2（北京）**地域。
- **自定义插件超时**：超时限制为 **5 秒**。
- **版本上限**：每个应用最多 10 个已发布版本。
- **API 创建智能体**：可通过 Assistant API 创建类似应用，但 Assistant API 创建的应用**不支持控制台管理**。
- **知识库命中问题**：若回答与知识库无关，先做命中测试检查相似度得分，调整检索配置，并在提示词中明确要求仅基于知识库回答。

> **注意**：Agent 1.0 属于旧版体系，新版控制台已推出新一代智能体。旧版应用的创建入口仅保留在旧版控制台中，开发者在新项目中应评估是否采用新版智能体以获得更完整的功能支持。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)


