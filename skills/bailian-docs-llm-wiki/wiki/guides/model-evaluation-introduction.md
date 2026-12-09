# model evaluation introduction

模型评测是百炼平台提供的模型能力评估功能，支持**自定义评测**（使用自有数据集与自定义维度）和**基线评测**（使用公开标准数据集）两种方式，对模型推理结果打分、对比并生成评测报告与排行榜。评测对象覆盖文本生成模型及视觉理解、文生图、图生图、图生视频等多模态模型，可用于模型选型、调优效果验证与持续质量监控。本文汇总核心概念、关键参数、使用流程与限制，详细操作见 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)。

## 支持的模型与任务类型

- **被评测模型**：官方预置模型（千问系列及 Kimi 等第三方模型）与"我的模型"（已部署的调优模型）。控制台中灰色显示的模型表示当前不支持评测。
- **任务类型**由所选模型能力决定：
  - 文本生成：文本生成类模型及具备理解能力的多模态模型可选；
  - 视觉理解：具备图片/视频理解能力的模型可选；
  - 文生图、图生图：图片生成模型可选；
  - 图生视频（首帧/首尾帧）：视频生成模型可选。
- **基线评测**仅面向文本生成与视觉理解模型；图片生成、视频生成模型只能走自定义评测（人工评估），详见 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。

> **注意**：任务类型命名与数据管理中评测集场景命名不一致——任务类型"文生图/图生图"对应评测集场景"文生图片/图生图片"，上传数据集时以创建数据集页面的场景选项为准。

## 两种评测方式对比

| 对比项 | 自定义评测 | 基线评测 |
| --- | --- | --- |
| 数据来源 | 用户评测数据集或推理结果集 | 平台预设公开数据集 |
| 评测维度 | 自定义创建 / 预置模板 | 系统预设基线库，部分支持子维度勾选 |
| 评分方式 | AI 评测 / 规则评估 / 人工标注 | 系统自动评分 |
| 可用范围 | 全地域 | **仅北京地域** |
| 人工标注 | 支持（人工评估维度） | 不支持 |

基线库包含文本 5 大类共 13 个 benchmark（通用知识：MMLU-Pro、MMMLU、BrowseComp-ZH-Revised、IFEval；数学：GSM8K、MATH-500、AIME-2025；代码：HumanEval；上下文推理：LongBench-v2、OpenAI-MRCR；领域专项：FinanceQA、PubMedQA、MedMCQA），以及视觉理解 4 个多模态基线（CMMMU Validation 与 MMMU-Pro 的 Standard 4 / Standard 10 / Vision 三种设置）。基线评测支持按百分比采样数据以缩短耗时。

## 评测维度与评分器

评测维度定义评分规则，创建为模板后可被多个任务复用。共三大类五种评分器，平台提供 47 个预置模板（大模型评估 19 个 + 规则评估 28 个），详见 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)。

| 评分器类型 | 评估方式 | 需要参考答案 | 典型场景 |
| --- | --- | --- | --- |
| 大模型评估-数值型 | 裁判模型按区间打整数分 | 否 | 问答质量、生成质量 |
| 大模型评估-分类型 | 裁判模型输出 Pass/Fail 标签 | 否 | 内容安全、答案正确性 |
| 规则评估-字符串匹配 | 相等/不相等/包含判定 | 是 | Function Calling、NL2SQL |
| 规则评估-文本相似度 | BLEU/ROUGE/余弦等算法 | 是 | 翻译、摘要、改写 |
| 人工评估-分类型 | 人工按标签评审 | 否 | 创意写作、合规审核 |

选型建议：有固定标准答案优先字符串匹配（成本最低）；表述多样用文本相似度；需语义理解用大模型评估；主观判断用人工评估。

### 关键参数

**大模型评估**（详见 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)）：

- **裁判模型**：推荐千问-Max，当前限时免费调用。
- **评分器 Prompt**：必须至少包含一个变量，长度 ≤ 20000 字符。支持三个变量：`${messages}`（完整对话）、`${completion}`（参考答案）、`${output}`（被评测模型输出）。切换预置模板会覆盖手动编辑的 Prompt，请先备份。
- **评分范围**：整数，最小值 ≥ 0、最大值 ≥ 1，默认 0~5；建议不超过 10，范围过大降低 LLM 评分一致性。
- **通过阈值**：达到该值及以上判 Pass，步长 0.1，常用配置为 0~5 分、阈值 3。
- **Pass/Fail 标签**：每个 ≤ 20 字符，两组之间及组内均不可重复。
- 支持 **AI 优化** Prompt 与样例数据**试运行**（限时免费）。

**规则评估**（详见 [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)）：

- 字符串匹配：比较操作符为相等/不相等/包含；评测输入与模型输出至少一侧包含变量。
- 文本相似度：自定义创建支持 7 种算法（模糊匹配、BLEU、余弦相似度、ROUGE-1/2/L、Accuracy）；通过阈值范围 0~1，步长 0.01。预置模板额外提供 ROUGE-3/4/5、Sentence BLEU、GLEU、Jaccard、F1、Levenshtein 等算法，以及正则匹配、JSON 格式校验等匹配规则（其中包含全部/任意子串、正则匹配三个模板依赖评测数据的 `extra` 自定义字段）。
- 算法选择：翻译用 BLEU，摘要用 ROUGE-L，语义相关性用余弦，分类用 Accuracy，OCR/语音识别用模糊匹配。

**公共约束**：评分器类型创建后不可更改，选错只能删除重建；维度被评测任务引用时无法删除。

> **注意**：维度名称长度限制在不同文档中不一致——[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 写"不超过 50 个字符"，而大模型评估、规则评估、人工评估三篇创建文档均写"不超过 20 字符"。建议按 20 字符以内命名，以控制台实际校验为准。

## 数据集准备

在数据管理模块创建**评测集（EvaluationSet）**类型数据集并**发布版本**后方可用于评测（训练集不可用于评测）。格式要求见 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)：

| 样本格式/场景 | 文件格式 | 单文件上限 |
| --- | --- | --- |
| 文本生成（[prompt](prompt.md)&completion，单轮） | xls、xlsx | 20 MB |
| 文本生成（ChatML-messages，多轮） | jsonl、xls、xlsx | 200 MB |
| 多模态场景（视觉理解/文生图片/图生图片/图生视频） | Zip（根目录含 data.jsonl） | 2 GB |

- 多轮对话以完整对话送评，参考答案为最后一条 assistant 消息，默认以最后一轮 user 消息作为当前问题。
- 评测集**不支持从 OSS 导入**、不支持云存储挂载；日志回流仅支持文本生成 [prompt](prompt.md)&completion 格式。
- 数据量建议：小规模验证 50~100 条，正式评测 200~500 条，全面评估 500 条以上。评测集应与训练数据不重叠。

## 使用方式

端到端流程：**准备数据集 → 创建评测维度 → 创建评测任务 → 查看结果**。

### 创建自定义评测任务

在百炼控制台 **模型评测 > 评测任务 > 创建评测任务**，选择自定义评测，配置项见 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)：

- **数据来源**：
  - 评测数据集：系统调用被评测模型推理后评分，产生推理费用；
  - 推理结果集：已含模型 Output，直接评分不调用推理、不产生推理费用（多模态任务不可用）。
- **关联维度**：可多选，自定义维度与预置模板可混用。
- **推理参数**：System Prompt（≤ 5000 字符，为被评测模型设定角色，通常留空）、enable_thinking、top_p、temperature、stop、enable_search、thinking_budget，按模型动态加载。
- **并发数**：默认 8，范围 1~20，只影响速度不影响结果。
- **单样本推理次数**：默认 1；大于 1 时每条样本多次推理，用于计算 Pass@K，推理与评分费用相应倍增。
- **排行参与**：默认关闭，开启需选择排行榜。

> **注意**：区分两个 Prompt——**评分器 Prompt** 配置于评测维度，指导裁判模型打分；**System Prompt** 配置于评测任务，作用于被评测模型。两者作用对象与费用归属不同，勿混淆。

### 查看结果与后续分析

任务状态流转：待执行 → 进行中 → 评测完成/评测失败/评测终止。完成后进入详情页，解读方法见 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)：

- **任务总览**：基础信息、各维度综合得分与 Bad Case 数、Token/张数/时长消耗。
- **Case 分析**：逐次采样视图（每次推理一行）与按题聚合视图（Pass@K，单样本推理次数为 1 时不可用；存在未成功推理时显示 `-`）。多模态任务支持图片大图查看与视频播放。
- **多任务对比**：仅相同模态任务可对比，每次最多 5 个（含当前任务），生成雷达图/柱状图与优劣势分析。
- **分桶与导出**：仅评测完成的任务支持分桶；按得分区间划分（含下限不含上限，首个命中生效），可导出 XLSX 到本地或**回流为平台数据集**用于难例调优。
- **人工标注**：使用人工评估维度的任务须全部标注完成后才变为评测完成；Case 分析页最多可配置 10 个人工标注维度，支持快速标注模式，流程见 [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)。

结果分析建议：关注分数分布而非仅看综合均值；1~3% 的分差通常为评测噪声，不宜据此决策。

### 排行榜

排行榜在相同评测维度下对比多个模型，得分归一化为 0~100（与维度自身评分范围如 0~5 不同）。创建时绑定的评测维度**不可修改**；从排行榜入口创建任务时维度与排行榜字段自动锁定。建议榜内任务使用相同评测数据集以保证公平，详见 [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)。

## 计费说明

评测不额外收取服务费，费用由两部分构成：

| 维度类型 | 被评测模型推理费 | 裁判模型评分费 |
| --- | --- | --- |
| 大模型评估 | 按被评测模型计费规则 | 按 Token 计费（当前限时免费） |
| 规则评估 / 人工评估 | 按被评测模型计费规则 | 无 |
| 使用推理结果集 | 无 | 按维度类型决定 |

已部署模型的评测调用计费随部署方式而异：预置吞吐部署使用已购额度（溢出部分按公池按量规则）；独占算力部署按时长计费不再按 Token 收费；Token 按量部署（部分 LoRA 模型）按实际用量收费。

## 限制与注意事项

- **地域限制**：基线评测仅北京地域可用，其他地域不显示该选项属预期行为。
- **多模态限制**：任务类型为视觉理解、文生图、图生图、图生视频时，数据来源仅支持评测数据集，评测维度**仅支持人工评估**类型（大模型评估与规则评估即将上线）。
- **不可逆操作**：终止任务（已评测数据保留但无法续跑）、删除任务（结果永久删除）、删除维度、删除排行榜均不可逆；已关联排行榜的任务需先从榜中移除才能删除。
- **维度删除的连锁影响**：

> **注意**：关于删除被引用的维度，[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 称"被评测任务引用时无法删除"，而 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) 的管理章节称"被排行榜绑定的维度删除后，排行榜绑定维度为空，会阻止新任务创建"。两处描述的保护机制不一致，删除维度前请同时确认评测任务与排行榜的引用情况。

- **任务提交后不可更换被评测模型**，只能删除重建，已消耗费用不可追回。
- 排行榜绑定维度为空时，系统阻止在该榜下提交新任务；清空评测维度会自动清空排行榜选择。
- 评测失败的常见原因：数据集非评测集类型或未发布版本、模型不支持（置灰）、数据格式不符合规范（[prompt](prompt.md)&completion 缺列、ChatML 非法 jsonl）。

## 来源文档

- [模型评测](../../raw/model-user-guide/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)


