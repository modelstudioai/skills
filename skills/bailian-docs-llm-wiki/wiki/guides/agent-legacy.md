# agent legacy

`agent legacy` 指百炼平台早期推出的基于 Flow 架构的智能体能力体系（即 Agent 1.0），其核心是通过提示词驱动、零代码集成知识库（RAG）与插件（Plugin）来扩展大模型能力。该体系已逐步被新版 Agent（如 MCP 驱动的架构）替代，但仍在华北2（北京）地域稳定运行，适用于需快速构建轻量级业务助手、且对模型自主规划能力要求不高的场景。

## 支持的模型与功能

- **支持模型**：仅限千问系列模型（如 `qwen-plus`、`qwen-max`），且明确要求部署在**华北2（北京）地域**；其他地域或自定义部署模型不适用 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)。
- **核心功能**：
  - **Prompt 模板管理**：提供预置模板（如营销文案生成、摘要抽取）和自定义模板两类，支持变量注入（如 `${topic}`）、结构化框架（ICIO/CRISPE/RASCEF）及效果预览。
  - **智能体应用（Agent 1.0）**：以提示词为中枢，可挂载知识库（RAG）和插件（如代码执行、天气查询），实现“意图识别→工具调用→结果整合”的闭环 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。
  - **Prompt 反馈优化**：基于用户提供的输入-输出样例（.xlsx），自动迭代生成更贴合业务场景的 Prompt，评测数据建议 ≥20 条 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

> **注意**：文档 3 中称“Agent 1.0 应用仅旧版控制台支持”，而文档 1 的导航链接指向 `/flow-agent/` 路径，表明该能力实际依赖旧版 Flow Agent 控制台入口；新版控制台中对应功能已迁移至独立模块，此处文档存在版本路径混淆，开发者应以控制台实际可见的 `Flow Agent` 入口为准。

## 关键参数

| 参数 | 说明 | 取值范围/约束 |
|------|------|----------------|
| `workspaceId` | 业务空间 ID，所有 API 调用必需 | 从[获取 APP ID 和 Workspace ID](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)获取 |
| `promptTemplateId` | 模板唯一标识符，用于 `GetPromptTemplate` 等接口 | 在控制台模板卡片或详情页复制，长度固定 |
| `temperature` | 控制输出随机性 | `[0, 2)`，推荐 0.3–0.7 保证稳定性 |
| `maxOutputLength` | 模型生成内容长度上限（不含提示词） | 因模型而异，`qwen-plus` 默认 4096 |
| `historyRound` | 输入模型的最大历史对话轮数 | 建议 ≤5，避免上下文超限 |

## 使用方式

- **控制台流程**：
  1. 进入旧版控制台 [应用管理](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center)，创建 **智能体应用**；
  2. 在提示词编辑区直接编写系统指令，或点击预置/自定义模板卡片的 `··· → 创建应用` 自动填充；
  3. 绑定知识库（RAG）或插件后发布，通过 API 或钉钉等渠道调用。
- **API 流程**：
  1. 调用 `ListPromptTemplates`（`type=System`）获取预置模板列表；
  2. 调用 `GetPromptTemplate` 获取模板内容与变量；
  3. 将业务数据填入变量生成最终 Prompt，再传入 `CreateAssistant` 或 `InvokeAssistant` 接口；
  4. 对于 Prompt 优化，使用 `CreateOptimizationTask` 提交样例与评测数据 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

## 限制与注意事项

- **地域强绑定**：所有功能（包括 Prompt 模板、Agent 1.0 应用、反馈优化）**仅支持华北2（北京）地域**，跨地域调用将失败 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)。
- **模板字符上限**：控制台提示词输入框最大支持 **6144 字符**，超出部分将被截断。
- **插件超时**：自定义插件调用有 **5 秒硬性超时限制**，超时后智能体将终止调用并返回错误。
- **知识库 Token 占用**：RAG 检索出的文本会占用模型上下文窗口，若未合理配置切片长度，易导致 `context_length_exceeded` 错误。
- **长期记忆计费说明**：记忆体内容虽不单独计费，但会合并进 Prompt 增加输入 Token，间接推高模型调用费用 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。
- **不兼容新版 SDK**：`Assistant API` 创建的应用**不支持控制台管理**，且与 Flow Agent 的模板体系无集成，二者不可混用。

## 来源文档

- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)


