# agent legacy

Agent Legacy 是百炼平台旧版智能体应用（Flow Agent / Agent 1.0）的历史文档集合，涵盖智能体创建、Prompt 模板管理及 Prompt 反馈优化等功能。这些功能属于早期版本，新用户建议优先使用当前版本的智能体开发能力。本页汇总旧版核心功能的关键信息，供仍需维护或迁移旧版应用的开发者参考。

## 功能概览

根据 [历史文档](../../raw/application-user-guide/agent-legacy.md) 和 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，旧版 Flow Agent 包含以下子模块：

| 模块 | 说明 |
|------|------|
| **智能体应用（Agent 1.0）** | 旧版单智能体应用的创建与管理 |
| **Prompt 模板概述** | Prompt 模板的基本概念与使用方式 |
| **自定义 Prompt 模板** | 用户自行创建和管理 Prompt 模板 |
| **Prompt 反馈优化** | 基于输入输出样例数据自动优化 Prompt |

> **注意**：以上均为旧版功能入口，百炼平台已推出新版智能体开发流程。如果你正在新建应用，请参考当前版本的智能体开发文档，而非此处的 Legacy 页面。

## Prompt 反馈优化（核心功能详解）

Prompt 反馈优化是旧版 Flow Agent 中最具实用价值的工具之一。它通过学习用户提供的输入输出样例，自动生成更贴合实际场景的 Prompt。详细机制见 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

### 工作原理

1. 将用户提供的**样例数据**嵌入 Prompt。
2. 基于**评测数据**，由推理模型对候选 Prompt 进行多轮自动化评估、反思和优化。
3. 从多个候选 Prompt 中选出在评测数据上表现最优的版本。

与普通的 Prompt 自动优化相比，反馈优化以用户真实数据作为评估标准，因此在特定业务场景下的回复质量更高。

### 关键参数

在提示词管理页面的「反馈优化」分类下，点击「新增优化包」创建任务，需配置以下参数：

| 参数 | 是否必填 | 约束 | 说明 |
|------|----------|------|------|
| 任务名称 | 是 | ≤ 20 字符 | 优化任务的标识名 |
| 推理模型 | 是 | — | 用于生成评测结果的模型，推荐千问-Max |
| 初始 Prompt | 是 | ≤ 6000 字符 | 待优化的原始 Prompt，只需描述任务目标 |
| 样例数据 | 否 | .xlsx/.xls，≤ 20 MB，≤ 100 条 | 会被嵌入最终 Prompt；建议 5~10 条，每种场景至少 1 条 |
| 评测数据 | 是 | ≤ 100 条 | 用于评估候选 Prompt 优劣；建议 ≥ 20 条，越多效果越好 |

样例数据支持**直接上传**和**从样例库选择**两种方式，均可下载模板。

### 使用步骤

1. 进入控制台 → 工具 → 提示词管理 → 反馈优化 → 新增优化包。
2. 选择推理模型（推荐千问-Max）。
3. 输入初始 Prompt（仅描述任务目标即可）。
4. （可选）上传样例数据。
5. 上传评测数据。
6. 点击开始优化，等待多轮迭代完成。
7. 优化完成后，可将结果**保存为 Prompt 模板**或直接**创建智能体应用**。

### 典型场景示例

以汽车论坛文章分类为例：初始 Prompt 要求模型将文章分为"产品解析""车商卖车""经典怀旧""质量投诉""销量表现""其他"六类并输出 JSON。直接使用初始 Prompt 分类准确率不足时，通过提供手动标注的样例数据和评测数据，反馈优化可显著提升分类准确率。

## 限制与注意事项

- **数据量上限**：样例数据和评测数据均不超过 100 条，文件格式限 `.xlsx` / `.xls`，样例文件不超过 20 MB。
- **Prompt 长度**：初始 Prompt 最多 6000 字符。
- **模型选择**：推理模型推荐千问-Max，其他模型可能影响优化效果。
- **旧版状态**：Flow Agent（Agent 1.0）为历史版本，后续平台更新和新功能将优先在新版智能体框架中提供。

> **注意**：旧版文档中的控制台路径（如 `工具 > 提示词管理`）对应的是 Flow Agent 旧版界面。如果你使用的是新版百炼控制台，导航结构可能已发生变化，请以实际界面为准。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)


