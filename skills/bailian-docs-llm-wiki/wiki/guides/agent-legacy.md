# agent legacy

Agent Legacy（旧版智能体）是阿里云百炼平台早期推出的零代码大模型应用构建方案，主要包含 Agent 1.0 智能体应用及配套的 Prompt 模板管理体系。该模块支持通过提示词驱动模型调用知识库、插件等外部能力，适用于需要快速搭建客服助手、内容生成工具等场景的开发者。目前部分功能仅保留在旧版控制台入口，建议新项目优先评估新版智能体能力。

## 核心组件与功能

### 智能体应用（Agent 1.0）
Agent 1.0 允许用户以零代码方式将大模型与外部工具和私有知识库连接。其工作原理是由提示词驱动，模型识别意图后自主规划任务并调用工具。核心能力包括：
*   **知识库（RAG）**：检索增强生成，用于解决垂直领域问答和减少幻觉。
*   **插件**：调用预置或自定义工具（如代码执行、网络搜索）。
*   **交互方式**：支持多轮文本对话及文件上传（文档、图片、视频、音频）。

详细配置流程参见 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。

### Prompt 模板管理
为了解决 Prompt 复用和维护难题，Legacy 版本提供了完整的模板体系，分为预置模板和自定义模板。
*   **预置模板**：由平台提供，涵盖营销文案、摘要抽取等通用场景，不可修改但可复制为自定义模板。
*   **自定义模板**：支持通过控制台或 API 创建，允许用户定义变量（如 `${name}`），实现逻辑与内容分离。

模板类型对比及使用方式详见 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)。

### Prompt 自动优化
针对复杂业务场景，平台提供基于输入输出样例的反馈优化功能。用户上传样例数据（建议 5-10 条）和评测数据（建议至少 20 条），系统利用推理模型（推荐千问-Max）进行多轮自动化评估与反思，生成更符合预期的高质量 Prompt。此功能有助于提升特定场景下的回复准确率。

具体操作案例参见 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

## 关键参数配置

在创建或编辑 Agent 1.0 应用时，需关注以下模型参数：

| 参数名称 | 说明 | 取值/限制 |
| :--- | :--- | :--- |
| **最长回复长度** | 模型生成内容的 Token 上限（不含提示词） | 因模型而异 |
| **上下文轮数** | 携带的历史对话轮数，影响相关性 | 数值越大相关性越强 |
| **温度系数** | 控制生成随机性 | `[0, 2)`，越高越多样 |
| **推理模式** | 是否开启深度思考 | 仅部分模型支持 |
| **Prompt 字符限制** | 模板输入框最大字符数 | 6144 字符 |

> **注意**：从知识库检索到的文本会占用上下文窗口，需合理调整检索策略以避免超限。此外，自定义插件存在 **5 秒** 的超时限制。

## 使用方式

### 控制台操作
1.  **入口**：访问旧版百炼控制台 [应用管理](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center) 页面。若在新版控制台，需在“创建智能体”弹窗底部点击“旧版 Agent 创建入口”。
2.  **创建**：选择“智能体应用”，配置模型、提示词、知识库及插件。
3.  **发布**：点击右上角“发布”，每个应用最多保存 10 个版本，超出后自动覆盖最早版本。

### API/SDK 调用
应用发布后，可通过 API Key 进行调用。
*   **获取模板**：使用 `GetPromptTemplate` 接口，传入 `workspaceId` 和 `promptTemplateId`。
*   **创建模板**：使用 `CreatePromptTemplate` 接口。
*   **地域限制**：Prompt 模板相关 API 目前仅适用于 **华北2（北京）** 地域。

## 限制与注意事项

1.  **地域限制**：Prompt 模板管理及相关 API 仅支持华北2（北京）地域。
2.  **版本管理**：Agent 1.0 应用仅支持旧版控制台创建和管理，新版控制台无直接创建入口。
3.  **计费说明**：
    *   创建应用不收费，调用产生模型 Token 费用。
    *   知识库检索增加的 Token 计入模型调用费用。
    *   长期记忆的数据存储免费，但合并到 Prompt 中的 Token 暂不计费。
    *   部分 MCP 服务涉及第三方 API 调用，费用由第三方收取。
4.  **权限要求**：若由 RAM 账号创建应用，发布前需确认拥有 `ram:CreateServiceLinkedRole` 权限。
5.  **Assistant API 差异**：虽然 Assistant API 可创建类似应用，但其创建的应用 **不支持** 在旧版控制台进行可视化管理。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


