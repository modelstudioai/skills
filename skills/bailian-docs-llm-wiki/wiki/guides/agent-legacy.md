# agent legacy

Agent Legacy 是百炼平台旧版智能体（Agent 1.0）及其配套 Prompt 工程能力的文档集合，涵盖零代码智能体应用的创建、配置、发布与调用，以及 Prompt 模板管理和基于样例的自动优化。该体系仅在旧版控制台可用，适用于华北2（北京）地域。

## 支持的模型与核心能力

[智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)支持千问系列模型和自定义部署模型。智能体由提示词驱动，接收请求后自主规划任务并调用外部工具，核心扩展能力包括：

- **知识库（RAG）**：连接私有知识库，检索增强生成，减少幻觉。
- **插件**：调用平台预置或自定义插件（代码执行、图像生成、网络搜索等）。
- **MCP**：部分官方 MCP 按模型调用计费（文生图、语音合成等），第三方 API 费用由第三方收取。
- **长期记忆**：数据存储免费，记忆体内容占用的 Token 暂不计费。

## 关键参数

| 参数 | 说明 |
|------|------|
| 最长回复长度 | 模型生成内容的长度上限（不含提示词），因模型而异 |
| 携带的上下文轮数 | 输入模型的最大历史对话轮数 |
| 温度系数 | 控制随机性，取值 [0, 2)，越高多样性越强 |
| 推理模式 | 是否开启深度推理，仅部分模型支持 |

## 使用方式

### 创建与发布智能体

1. 进入旧版控制台 **应用管理** → **创建应用** → **智能体应用**。
2. 选择模型、编写系统提示词、按需添加知识库和插件。
3. 点击 **发布**，版本 ID 从 V1.0 递增，每个应用最多保存 10 个版本。
4. 发布后可通过 API/SDK 调用，或集成到钉钉、微信公众号等平台。

> **注意**：Agent 1.0 仅旧版控制台支持创建和管理。新版控制台提供跳转入口，但功能本身不在新版中维护。RAM 账号发布前需确认拥有 `ram:CreateServiceLinkedRole` 权限。

### Prompt 模板

[Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)将 Prompt 的固定结构与动态变量分离，工作流程为：创建模板 → 获取模板（API + 模板 ID）→ 填入变量生成 Prompt → 发送给模型。

模板分为两类：

| 类型 | 特点 |
|------|------|
| 预置模板 | 平台提供，已优化，不可修改，适合通用场景 |
| 自定义模板 | 用户创建，支持编辑迭代，适合特定业务需求 |

自定义模板支持两种输入模式：**自定义创建**（直接编写 Prompt）和**基于 Prompt 工程框架创建**（ICIO / CRISPE / RASCEF）。详见[自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)。

**API 调用示例**（获取模板）：

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人..."
}
```

通过 `GetPromptTemplate` 接口传入 `workspaceId` 和 `promptTemplateId` 即可拉取模板内容，在业务代码中填充变量后发送模型。

### Prompt 反馈优化

[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)以优化包为单位，根据用户提供的样例数据和评测数据，对初始 Prompt 进行多轮自动评估与优化。

关键配置：

| 配置项 | 要求 |
|--------|------|
| 推理模型 | 推荐千问-Max |
| 初始 Prompt | 最多 6000 字符 |
| 样例数据 | .xlsx/.xls，≤20 MB，上限 100 条，建议 5~10 条覆盖各场景 |
| 评测数据 | 上限 100 条，建议 ≥20 条 |

优化完成后可保存为 Prompt 模板或直接创建智能体应用。

## 限制与注意事项

- **地域限制**：Prompt 模板及反馈优化功能仅适用于华北2（北京）地域。
- **自定义插件超时**：5 秒硬限制。
- **知识库上下文占用**：检索文本会占用模型上下文窗口，需合理调整检索策略避免超限。
- **API 创建应用**：可通过 Assistant API 创建类似应用，但不支持控制台管理。
- **版本覆盖**：超过 10 个版本后新版本自动覆盖最早版本；回滚历史版本会覆盖当前草稿。

> **注意**：旧版 Agent 与新版智能体为独立体系，旧版文档中的控制台链接指向 `bailian-legacy.console.aliyun.com`，而 Prompt 模板管理页面指向 `bailian.console.aliyun.com/flow-agent/prompt-manage`，两者入口不同，使用时需注意区分。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


