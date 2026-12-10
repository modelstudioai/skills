# agent legacy

`agent-legacy` 是百炼应用文档中归档的旧版智能体（Flow Agent）相关内容，目前主要保留 **Prompt 反馈优化**（基于输入输出样例的 Prompt 自动优化）这一项可操作能力。其余条目已改为指向新版文档的索引，例如智能体应用（Agent 1.0）、Prompt 模板等。本页汇总旧版目录结构、反馈优化的参数与使用流程，以及迁移时需要注意的限制。

## 文档范围与结构

[历史文档](../../raw/application-user-guide/agent-legacy.md) 本身只是一个入口，仅包含指向 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) 的链接。旧版 Flow Agent 页面同样是索引，列出四个条目：

| 条目 | 性质 |
| --- | --- |
| 智能体应用（Agent 1.0） | 指向新版单智能体应用文档 |
| Prompt 模板概述 | 指向新版 Prompt 模板文档 |
| 自定义 Prompt 模板 | 指向新版自定义模板文档 |
| Prompt 反馈优化 | 旧版保留的实质内容，见下文 |

> **注意**：旧版目录中除 Prompt 反馈优化外均为跳转链接，不包含独立的模型清单、API 参数或计费说明。新建应用请参照 Agent 1.0 及新版 Prompt 模板文档，不要以本页作为旧版 Flow Agent 的完整能力说明。

## 核心能力：Prompt 反馈优化

### 工作原理

根据 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)，该功能以**优化任务（优化包）**为单位管理，执行两件事：

1. 将用户提供的**样例数据**写入 Prompt（few-shot 形式）。
2. 用指定的**推理模型**在**评测数据**上跑多轮自动化评估、反思与优化，从多个候选 Prompt 中选出表现最佳的一个。

与通用的 Prompt 自动优化相比，差异在于评估标准来自用户自己的数据，因此更贴合具体业务场景（如固定 JSON 输出的分类任务）。

### 关键参数

创建优化包的表单配置：

| 配置项 | 必填 | 约束 |
| --- | --- | --- |
| 任务名称 | 是 | ≤ 20 字符 |
| 推理模型 | 是 | 用于生成多轮优化评测结果，推荐千问-Max |
| 初始 Prompt | 是 | ≤ 6000 字符，只描述任务目标即可 |
| 样例选择 | 否 | 直接上传（.xlsx/.xls，≤ 20 MB，≤ 100 条）或从样例库选择；可下载模板 |
| 评测数据 | 是 | ≤ 100 条；可下载模板 |

数据量建议：

- 样例数据：5~10 条，且每种业务场景至少 1 条（系统只会自动选取其中部分写入 Prompt）。
- 评测数据：至少 20 条，数据越多优化效果越好。

> **注意**：表单硬上限（样例/评测各 100 条）与推荐值（样例 5~10 条、评测 ≥20 条）不是同一口径。上传超过推荐量的样例并不会全部进入 Prompt；评测集则应尽量接近上限以提升选优可靠性。

### 使用方式

控制台路径：左侧导航栏 **工具 > 提示词管理** → **反馈优化** 分类 → **新增优化包**（直达地址 `https://bailian.console.aliyun.com/flow-agent/prompt-manage`）。

1. 选择推理模型（多轮 Prompt 评测在该模型上执行）。
2. 填写初始 Prompt，仅描述任务目标与输出格式。
3. 可选：上传或选择样例数据（`query` / `answer` 两列，`answer` 为期望输出，如 `{"type": "质量投诉"}`）。
4. 上传评测数据，作为选优标准。
5. 点击开始优化，等待多轮评测完成。

优化结果支持两种落地方式：**保存为 Prompt 模板**，或**直接基于该 Prompt 创建智能体应用**。

### 典型场景

原文给出的案例是汽车论坛文章分类：初始 Prompt 声明六个类别（产品解析、车商卖车、经典怀旧、质量投诉、销量表现、其他）并要求输出 `{"type":"<类别结果>"}`。直接使用时分类不稳定，通过人工标注少量样例 + 评测集做反馈优化后得到更准确的 Prompt。

> **注意**：原文案例正文将某篇文章的期望类别写作“销售表现”，而类别定义中为“销量表现”，属原文用词不一致。构造数据时 `answer` 必须与 Prompt 中声明的类别字符串完全一致，否则评测会失真。

## 限制与注意事项

- **仅控制台流程**：原文只描述控制台操作，未提供反馈优化的 API/SDK 接口，无法直接编排进 CI 或离线批处理。
- **文件格式固定**：样例与评测数据均为 Excel（.xlsx/.xls），两列 `query`/`answer`；样例文件 ≤ 20 MB。
- **成本与耗时**：优化过程会用推理模型对评测集做多轮推理，评测条数 × 轮数决定调用量，选择千问-Max 时需评估开销。
- **旧版入口**：控制台路径仍位于 `flow-agent` 命名空间下，属遗留页面。

> **注意**：模型名称在原文中同时出现“千问-Max”和“千问-max”两种写法，实际应以控制台模型下拉列表中的名称为准；旧版文档未给出可选模型的完整清单。

> **注意**：本页内容基于归档文档整理，参数上限与推荐值可能随控制台迭代变化，落地前请以 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 及控制台实际表单为准。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


