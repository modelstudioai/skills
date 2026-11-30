# agent legacy

`agent legacy` 指百炼平台早期推出的基于 Prompt 驱动、零代码配置的智能体能力体系（即 Agent 1.0），核心是通过系统提示词协调模型、知识库（RAG）与插件（Plugin）完成多步任务。该体系已逐步被新版 Agent（如 MCP 架构、Tool Calling 原生支持）替代，但仍在旧版控制台和部分存量应用中持续维护与调用。

## 支持的模型与功能

- **模型支持**：仅限旧版控制台可用模型，包括 `千问-Plus`、`千问-Max` 等千问系列模型及用户自定义部署模型；不支持新版控制台中新增的推理优化型或长上下文专用模型（如 Qwen2.5-72B-Instruct-1M）。  
- **核心能力**：  
  - **知识库（RAG）**：支持连接私有文档知识库，检索结果作为 Prompt 上下文注入模型输入；检索文本占用模型上下文窗口，需手动平衡切片长度与轮数 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。  
  - **插件（Plugin）**：调用平台预置工具（如代码执行、天气查询）或用户自定义插件；自定义插件超时限制为 **5 秒**，且不支持流式响应或异步回调。  
  > **注意**：文档 2 中称插件适用于“网络搜索”，但当前旧版 Agent 实际**不提供原生网络搜索插件**，需用户自行封装第三方 API；此为过时描述。

## 关键参数

在模型配置环节可设置以下运行时参数（均作用于单次 LLM 调用）：

| 参数 | 说明 | 取值范围/约束 |
|------|------|----------------|
| **最长回复长度** | 模型生成内容的 token 上限（不含 Prompt） | 因模型而异，如 `千问-Plus` 默认上限为 8192 |
| **携带的上下文轮数** | 输入模型的最大历史对话轮数（含用户与 AI 交互） | 建议 ≤ 5，过高易触发上下文截断 |
| **温度系数（temperature）** | 控制输出随机性 | `[0, 2)`，0 表示确定性输出 |
| **推理模式** | 是否启用结构化推理（如思维链） | 仅部分模型支持；不支持的模型该选项不可见 |

> **注意**：`推理模式` 参数在文档 2 中未明确列出其生效条件，实际仅对 `千问-Max` 等少数模型有效；其他模型开启后无行为变化，属冗余配置项。

## 使用方式

1. **创建入口**：仅可通过[旧版百炼控制台](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center)创建，新版控制台需点击“旧版 Agent 创建入口”跳转 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。  
2. **Prompt 管理**：  
   - 支持使用预置模板（如“营销文案生成”）或自定义 Prompt 模板，模板变量格式为 `${variable}`，最大长度 6144 字符 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)。  
   - 支持基于样例数据的自动优化：上传输入-输出对（`.xlsx`），系统使用指定推理模型（推荐 `千问-Max`）进行多轮评测与迭代，生成高匹配度 Prompt [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。  
3. **发布与调用**：  
   - 必须先发布应用才能调用；每个应用最多保存 10 个历史版本，新版本自动覆盖最早版本。  
   - API 调用需使用 `YOUR_API_KEY`（在“发布渠道 > API KEY”中获取），请求体需包含 `prompt`、`model` 等字段，不支持 `tools` 字段声明——插件调用由系统内部根据 Prompt 自动触发。

## 限制和注意事项

- **地域限制**：Prompt 模板功能（含自定义模板、反馈优化）**仅支持华北2（北京）地域**，其他地域控制台不可见或返回 404 [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)。  
- **Token 计费逻辑**：  
  - 知识库检索文本、长期记忆内容均计入模型输入 Token，产生模型调用费用；  
  - **记忆体内容占用的 Token 暂不计费**，但会挤占上下文空间 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。  
- **调试局限性**：  
  - 不支持可视化工具调用链路追踪；插件是否被调用仅能通过最终回复内容间接判断；  
  - 无法通过 API 创建可控制台管理的 Agent 应用——`Assistant API` 创建的应用**不支持控制台管理**，属独立体系 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。  
- **兼容性警告**：旧版 Agent 应用无法直接迁移至新版 Agent 架构；若需升级，须重新配置工具集成、重写 Prompt 并迁移知识库。

## 来源文档

- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)


