# agent legacy

Agent Legacy 是百炼平台中旧版智能体应用（Flow Agent）的历史文档集合，涵盖 Agent 1.0 架构下的 Prompt 管理与自动优化能力。该模块已被新版智能体应用替代，但其中的 Prompt 反馈优化功能仍可供参考和使用。

## 模块结构

[历史文档](../../raw/application-user-guide/agent-legacy.md)作为入口，指向 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，后者包含以下子模块：

| 子模块 | 说明 |
|--------|------|
| 智能体应用（Agent 1.0） | 旧版单智能体应用的创建与管理 |
| Prompt 模板概述 | Prompt 模板的基本概念与使用方式 |
| 自定义 Prompt 模板 | 用户自行创建和管理 Prompt 模板 |
| Prompt 反馈优化 | 基于输入输出样例的 Prompt 自动优化 |

> **注意**：Agent 1.0 为旧版架构，新开发建议直接使用当前版本的智能体应用。旧版文档保留供存量用户参考。

## Prompt 反馈优化

这是 Agent Legacy 中最具实用价值的功能，详见[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。其核心思路是：用户提供输入输出样例数据，系统通过多轮自动化评估、反思和优化，生成在用户实际场景中表现更优的 Prompt。

### 关键参数

在提示词管理页面的「反馈优化」分类下，点击「新增优化包」创建任务，需配置以下参数：

| 参数 | 是否必填 | 约束 | 说明 |
|------|----------|------|------|
| 任务名称 | 是 | ≤ 20 字符 | 优化任务的标识名 |
| 推理模型 | 是 | — | 用于多轮评测的模型，推荐千问-Max |
| 初始 Prompt | 是 | ≤ 6000 字符 | 只需描述任务目标，无需包含样例 |
| 样例数据 | 否 | .xlsx/.xls，≤ 20 MB，≤ 100 条 | 会被添加到优化后的 Prompt 中；建议 5~10 条，每种场景至少 1 条 |
| 评测数据 | 是 | ≤ 100 条 | 作为选择最优 Prompt 的评估标准；建议 ≥ 20 条，越多效果越好 |

### 工作流程

1. **注入样例**：系统从样例数据集中选取部分数据添加到 Prompt。
2. **多轮优化**：基于评测数据，由推理模型对多个候选 Prompt 进行推理，自动评估、反思并迭代优化。
3. **输出结果**：选出在评测数据上表现最佳的 Prompt。

相较于普通的 Prompt 自动优化，反馈优化以用户提供的真实数据作为评估标准，因此在特定业务场景中的回复质量更高。

### 使用方式

1. 进入控制台 → 工具 → 提示词管理 → 反馈优化 → 新增优化包。
2. 选择推理模型（推荐千问-Max）。
3. 输入初始 Prompt（仅描述任务目标）。
4. （可选）上传样例数据或从样例库选择。
5. 上传评测数据。
6. 点击开始优化，等待系统完成多轮迭代。
7. 优化完成后，可将结果**保存为 Prompt 模板**或直接**创建智能体应用**。

### 限制和注意事项

- 样例数据和评测数据均上限 **100 条**，文件格式仅支持 `.xlsx` / `.xls`。
- 初始 Prompt 上限 **6000 字符**。
- 样例数据建议覆盖所有目标场景（每种场景至少 1 条），否则优化后的 Prompt 可能在未覆盖场景上表现不佳。
- 评测数据量直接影响优化质量，20 条为建议下限。
- 该功能属于旧版 Flow Agent 体系，控制台入口路径为 `/flow-agent/prompt-manage`。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


