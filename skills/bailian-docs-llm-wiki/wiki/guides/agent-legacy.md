# agent legacy

Agent 1.0（旧版智能体）是百炼平台上一代零代码智能体应用，通过提示词驱动模型自主调用知识库和插件完成任务。本页汇总旧版智能体的创建、配置、发布调用方式，以及配套的 Prompt 模板与反馈优化工具链，供仍在使用或需要迁移旧版应用的开发者参考。

## 适用范围与控制台入口

- Agent 1.0 仅在**旧版控制台**支持创建与管理。新版控制台的「创建智能体」弹窗底部提供「旧版 Agent 创建入口」跳转链接，旧版控制台顶部提供「前往新版」入口。
- 旧版模块整体结构见 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，包含智能体应用、Prompt 模板概述、自定义 Prompt 模板、Prompt 反馈优化四部分。

> **注意**：智能体应用文档指向旧版控制台（`bailian-legacy.console.aliyun.com`），而 Prompt 模板相关文档中的「提示词管理」链接指向 `bailian.console.aliyun.com/flow-agent/prompt-manage`。两者入口不一致，实际操作时请以控制台内「工具 > 提示词管理」导航为准。

## 支持的模型与核心能力

根据 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)：

| 能力 | 说明 |
| --- | --- |
| 模型 | 千问系列模型（如 `千问-Plus`）及自定义部署模型 |
| 知识库（RAG） | 连接外部知识库，基于私有数据回答；检索文本会占用上下文窗口 |
| 插件 | 官方预置插件（代码执行、图像生成、天气查询等）+ 自定义插件 |
| 交互 | 多轮文本对话，支持上传文档、图片、视频、音频附件 |

### 关键模型参数

- **最长回复长度**：生成内容长度上限（不含提示词），因模型而异。
- **携带的上下文轮数**：输入模型的最大历史对话轮数。
- **温度系数**：取值范围 `[0, 2)`，越高越随机。
- **推理模式**：仅支持推理模式的模型可配置。

系统提示词建议包含：角色定义、输出格式、约束条件、工具使用引导（明确工具名称与触发时机）。

## 发布与 API 调用

1. **发布是调用的前提**。在应用管理界面右上角点击「发布」确认版本。
2. 版本 ID 从 V1.0 递增，每个应用最多保留 **10 个版本**，超出后自动覆盖最早版本；支持通过「版本管理」回滚历史版本（覆盖当前草稿）。
3. 发布后在「发布渠道 > 调用方式」获取 API 调试入口和 API Key，也可发布到钉钉、微信公众号或作为组件集成。
4. RAM 账号创建的应用，发布前需具备 `ram:CreateServiceLinkedRole` 权限。

> **注意**：Assistant API 可创建功能类似智能体的应用，但这类应用**不支持控制台管理**，与 Agent 1.0 应用不是同一体系，不要混用管理方式。

## Prompt 模板

[Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) 定义了模板的标准工作流：**创建模板 → 通过 API + 模板 ID 拉取 → 填充变量生成 Prompt → 发送给模型**。

- **预置模板**：平台提供、已优化、不可修改；通过 `ListPromptTemplates`（`type=System`）获取列表，可复制为自定义模板。
- **自定义模板**：控制台或 `CreatePromptTemplate` API 创建，可编辑、删除。
- 关键 API：`GetPromptTemplate`（入参 `workspaceId` + `promptTemplateId`），返回 `content` 与 `variables` 列表，业务侧用 `${变量名}` 占位符替换。
- 相比代码内拼接字符串，模板化的价值在于逻辑与内容分离、集中管理、版本一致性。

### 自定义模板创建方式

详见 [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)：

- **文本生成模板**：支持「自定义创建」（已有 Prompt 快速模板化）和「基于 Prompt 工程创建」两种模式。内置三种框架：
  - **ICIO**：简单明确的任务（数据分析、摘要）。
  - **CRISPE**：角色扮演类交互（客服、创意写作）。
  - **RASCEF**：多步骤复杂流程（项目规划、战略分析）。
  - 各框架输入项上限 2000 字符，带 `*` 字段必填；模板名称最多 20 字符。
- **图片生成模板**：分别定义正向 Prompt（应包含内容）与负向 Prompt（应排除内容）。

## Prompt 反馈优化

[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 以「优化包」为单位，基于用户提供的样例与评测数据自动迭代 Prompt：

| 配置项 | 约束 |
| --- | --- |
| 任务名称 | 必填，≤ 20 字符 |
| 推理模型 | 必填，推荐千问-Max |
| 初始 Prompt | 必填，≤ 6000 字符，只需描述任务目标 |
| 样例数据 | 可选，.xlsx/.xls ≤ 20 MB、≤ 100 条；建议 5~10 条且每种场景至少 1 条，会被加入优化后的 Prompt |
| 评测数据 | 必填，≤ 100 条；建议 ≥ 20 条，作为候选 Prompt 的评估标准 |

优化完成后，可将结果**保存为 Prompt 模板**或直接**创建智能体应用**。与普通 Prompt 自动优化的区别在于：反馈优化以用户真实数据为评估标准，在实际业务场景中输出质量更高。

## 限制与注意事项

- **地域限制**：Prompt 模板与自定义模板功能**仅适用于华北2（北京）地域**。
- **插件超时**：自定义插件超时限制为 **5 秒**，长耗时任务需自行拆分或异步化。
- **提示词长度**：模板填充到智能体提示词编辑框时最大支持 **6144 字符**（注意与反馈优化初始 Prompt 的 6000 字符上限区分）。
- **RAG 上下文占用**：知识库检索文本计入模型上下文窗口，需调整检索策略避免超限；命中效果差时先做知识库命中测试，再在提示词中约束「仅基于知识库回答」。
- **计费**：
  - 创建应用不收费，调用时按模型类型和 Token 用量计费。
  - 知识库检索切片增加输入 Token，间接增加费用。
  - 部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的费用由第三方收取。
  - 长期记忆存储免费，记忆体合并进 Prompt 产生的 Token **暂不计费**。

> **注意**：「记忆体内容占用的 Token 暂不计费」为当前阶段性政策，后续可能调整，成本估算时请预留余量。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)


