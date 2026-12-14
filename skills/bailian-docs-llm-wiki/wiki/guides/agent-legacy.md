# agent legacy

Agent Legacy 是阿里云百炼平台中旧版智能体应用（Flow Agent）及相关 Prompt 工程能力的统称，主要包含基于零代码构建的智能体应用（Agent 1.0）以及配套的 Prompt 模板管理与优化功能。该模块适用于需要快速搭建具备知识库检索、插件调用能力的对话式 AI 应用的场景，但需注意其部分功能仅支持特定地域且入口位于旧版控制台。

## 核心组件与功能

### 1. 智能体应用 (Agent 1.0)
智能体应用通过提示词驱动大模型，协调外部工具完成复杂任务。其核心能力包括：
*   **知识库 (RAG)**：连接私有数据，提升垂直领域问答准确率。
*   **插件**：调用预置或自定义工具（如代码执行、网络搜索）。
*   **[多模态交互](../concepts/multimodal-interaction.md)**：支持文本输入及文档、图片、视频等文件上传。

详细配置与发布流程参见 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。

### 2. Prompt 模板管理
提供预置和自定义两类模板，实现 Prompt 的结构化复用与管理。
*   **预置模板**：由平台提供，涵盖营销文案、摘要抽取等通用场景，不可修改但可复制为自定义模板。
*   **自定义模板**：支持通过控制台或 API 创建，允许用户根据业务需求定义变量和结构。

模板的创建、管理及 API 调用方式详见 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)。

### 3. Prompt 自动优化
针对高质量 Prompt 构建需求，平台提供两种优化路径：
*   **结构化框架**：内置 ICIO、CRISPE、RASCEF 等 Prompt 工程框架，辅助用户从零构建逻辑严密的提示词。
*   **反馈优化**：基于用户提供的“样例数据”和“评测数据”，利用推理模型自动迭代生成最佳 Prompt。

关于自定义模板的具体创建步骤及框架详解，请参考 [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)。

## 关键参数与配置

在创建智能体应用时，需关注以下核心参数：

| 参数项 | 说明 | 建议/限制 |
| :--- | :--- | :--- |
| **模型选择** | 驱动推理的核心 LLM | 支持千问系列及自定义部署模型；推荐 `千问-Plus` 或 `千问-Max`。 |
| **温度系数** | 控制生成随机性 | 取值范围 `[0, 2)`。越高多样性越强，越低一致性越强。 |
| **上下文轮数** | 携带的历史对话轮数 | 轮数越多相关性越强，但会增加 Token 消耗。 |
| **最长回复长度** | 生成内容上限 | 不含提示词，具体上限因模型而异。 |
| **Prompt 字符限制** | 模板内容最大长度 | 控制台编辑框最大支持 6144 个字符。 |

> **注意**：
> 1. **地域限制**：Prompt 模板相关功能（包括创建、API 调用）**仅适用于华北2（北京）地域**。
> 2. **控制台版本**：Agent 1.0 应用仅在**旧版百炼控制台**支持。在新版控制台创建智能体时，需点击弹窗底部的“旧版 Agent 创建入口”跳转至旧版界面。
> 3. **超时限制**：自定义插件调用存在 **5 秒** 超时限制。

## 使用方式

### 控制台操作
1.  **进入页面**：访问旧版控制台 [应用管理](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center) 或 [提示词管理](https://bailian.console.aliyun.com/flow-agent/prompt-manage)。
2.  **创建应用**：选择“智能体应用”，配置模型、系统提示词，并挂载知识库或插件。
3.  **调试与发布**：在左侧对话框测试效果，确认无误后点击右上角“发布”。每个应用最多保留 10 个历史版本。

### API/SDK 调用
*   **获取模板**：调用 `GetPromptTemplate` 接口，传入 `workspaceId` 和 `promptTemplateId` 获取模板内容及变量列表。
*   **创建模板**：调用 `CreatePromptTemplate` 接口创建自定义模板。
*   **调用应用**：应用发布后，通过 API Key 和 App ID 进行调用。若使用 RAM 账号创建应用，需确保拥有 `ram:CreateServiceLinkedRole` 权限。

### Prompt 反馈优化流程
1.  在“提示词管理” > “反馈优化”中新增优化包。
2.  选择推理模型（推荐千问-Max），输入初始 Prompt。
3.  上传**样例数据**（建议 5~10 条，覆盖不同场景）和**评测数据**（建议至少 20 条，用于评估最优解）。
4.  启动优化，系统将自动生成符合期望的 Prompt，可直接保存为模板或创建应用。

## 限制与注意事项

*   **计费说明**：
    *   创建应用本身不收费，但调用时产生模型 Token 费用。
    *   知识库检索增加的 Input Token 会计费。
    *   [长期记忆](../concepts/long-term-memory.md)的数据存储免费，但合并到 Prompt 中的 Token 暂不计费（未来政策可能调整）。
    *   部分 MCP 服务涉及第三方 API 调用，费用由第三方收取。
*   **Assistant API 差异**：虽然支持通过 Assistant API 创建类似智能体的应用，但该方式创建的应用**不支持控制台管理**，仅适合纯代码开发场景。
*   **知识库命中问题**：若智能体回答未引用知识库，需检查相似度得分，调整检索配置，并在系统提示词中明确约束“仅基于知识库内容回答”。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


