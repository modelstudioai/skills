# agent legacy

本文档汇总百炼平台 Agent 旧版（Flow Agent）相关的历史功能文档，包括智能体应用（Agent 1.0）、Prompt 模板管理以及基于输入输出样例的 Prompt 反馈优化能力。这些功能属于早期版本，部分能力已被新版智能体应用替代，建议新项目优先使用当前版本的智能体编排方案。

## 功能概览

根据 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) 的目录结构，旧版 Flow Agent 包含以下核心模块：

| 模块 | 说明 |
|------|------|
| 智能体应用（Agent 1.0） | 早期单智能体应用构建方式 |
| Prompt 模板概述 | Prompt 模板的管理与复用机制 |
| 自定义 Prompt 模板 | 用户自行创建和维护 Prompt 模板 |
| Prompt 反馈优化 | 基于样例数据自动迭代优化 Prompt |

> **注意**：[历史文档](../../raw/application-user-guide/agent-legacy.md) 仅保留了 Flow Agent（旧版）入口，表明该系列功能已归档。新开发项目应参考当前版本的智能体应用文档。

## Prompt 反馈优化

这是旧版 Flow Agent 中最具实用价值的工具功能，详细用法见 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

### 工作原理

1. 将用户提供的**样例数据**嵌入 Prompt 中作为 few-shot 示例。
2. 基于**评测数据**对候选 Prompt 进行多轮自动化推理、评估和反思，选出最优 Prompt。

与普通 Prompt 自动优化的区别在于：反馈优化以用户实际业务数据作为评估标准，生成的 Prompt 在特定场景下表现更准确。

### 关键参数

| 配置项 | 约束 | 说明 |
|--------|------|------|
| 任务名称 | ≤ 20 字符 | 必填 |
| 推理模型 | — | 用于生成评测结果，推荐千问-Max |
| 初始 Prompt | ≤ 6000 字符 | 只需描述任务目标，无需手写 few-shot |
| 样例数据 | .xlsx/.xls，≤ 20 MB，≤ 100 条 | 建议 5~10 条，每种场景至少 1 条；系统自动选取部分嵌入 Prompt |
| 评测数据 | ≤ 100 条 | 建议 ≥ 20 条，数据越多优化效果越好 |

### 使用流程

1. 进入控制台 **工具 > 提示词管理 > 反馈优化**，点击「新增优化包」。
2. 选择推理模型（推荐千问-Max）。
3. 填写初始 Prompt（仅描述任务目标）。
4. 上传或从样例库选择样例数据（可选但强烈建议提供）。
5. 上传评测数据（必填）。
6. 启动优化，等待多轮迭代完成。
7. 优化完成后，可将结果**保存为 Prompt 模板**或直接**创建智能体应用**。

### 典型场景

适用于分类、抽取、格式化输出等有明确正确答案的任务。例如汽车论坛文章分类场景中，通过提供手动标注的分类样例和评测集，系统自动生成包含有效 few-shot 示例的分类 Prompt，显著提升分类准确率。

## 限制与注意事项

- **文件限制**：样例和评测数据均上限 100 条，单次上传不超过 20 MB。
- **模型依赖**：优化质量取决于所选推理模型的能力，推荐使用千问-Max。
- **数据质量**：样例需覆盖所有目标场景；评测数据量直接影响优化效果。
- **版本状态**：该功能位于旧版 Flow Agent 路径下（`/flow-agent/prompt-manage`），后续可能迁移或下线。

> **注意**：旧版文档中的控制台路径 `bailian.console.aliyun.com/flow-agent/prompt-manage` 可能随平台升级发生变化，如遇页面不可用请查阅最新版文档。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)


