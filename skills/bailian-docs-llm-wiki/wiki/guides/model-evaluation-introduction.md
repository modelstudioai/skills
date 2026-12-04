# model evaluation introduction

百炼平台的模型评测功能用于量化评估模型推理质量，支持**自定义评测**（用户数据集 + 自定义评分维度）和**基线评测**（平台内置公开标准数据集）两种方式。评测对象覆盖文本生成模型及视觉理解、文生图、图生图、图生视频等多模态模型，可用于模型选型对比、调优效果验证和持续质量监控。端到端流程为：准备评测集 → 创建评测维度 → 创建评测任务 → 查看结果与排行榜对比，详见 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)。

## 支持的模型与评测方式

### 评测对象

- **官方预置模型**：千问系列及 Kimi 等第三方模型；控制台模型选择弹层中灰色显示的模型表示暂不支持评测。
- **我的模型**：已部署的调优模型（LoRA 微调模型、独占算力部署模型等）。
- **任务类型**由所选模型能力决定：文本生成、视觉理解、文生图、图生图、图生视频（首帧/首尾帧）。图片/视频生成模型不可选文本生成任务。

> **注意**：任务类型命名与评测集场景命名存在差异——任务类型"文生图/图生图"对应数据管理中的评测集场景"文生图片/图生图片"，以创建数据集页面的场景选项为准。

### 两种评测方式对比

| 对比项 | 自定义评测 | 基线评测 |
| --- | --- | --- |
| 数据来源 | 用户评测数据集或推理结果集 | 平台预设公开数据集 |
| 评测维度 | 自定义创建 / 预置模板 | 系统预设基线库，自动评分 |
| 评分方式 | AI 评测 / 规则评估 / 人工标注 | 系统自动评分 |
| 可用范围 | 全地域 | **仅北京地域** |

基线评测内置文本基线 5 大类共 13 个（通用知识：MMLU-Pro、MMMLU、BrowseComp-ZH-Revised、IFEval；数学：GSM8K、MATH-500、AIME-2025；代码：HumanEval；上下文推理：LongBench-v2、OpenAI-MRCR；领域专项：FinanceQA、PubMedQA、MedMCQA），以及视觉理解模态 4 个多模态基线（CMMMU Validation 及 MMMU-Pro 的 Standard 4 / Standard 10 / Vision 三种设置）。部分 benchmark 支持子维度勾选，可开启数据采样百分比缩短耗时。完整清单见 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。图片生成与视频生成模型暂不支持基线评测，需使用自定义评测（人工评估方式）。

## 评测维度（评分器）

评测维度定义评分规则，创建为模板后可被多个任务复用。共三大类五种评分器类型，平台提供 47 个预置模板（大模型评估 19 个 + 规则评估 28 个），详见 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)。

| 类型 | 机制 | 适用场景 | 需要参考答案 | 评分费用 |
| --- | --- | --- | --- | --- |
| 大模型评估-数值型 | 裁判模型按区间打整数分 | 问答质量、生成质量 | 否 | 按 Token 计费 |
| 大模型评估-分类型 | 裁判模型输出 Pass/Fail 标签 | 内容安全、答案正确性 | 否 | 按 Token 计费 |
| 规则评估-字符串匹配 | 相等/不相等/包含判定 | Function Calling、NL2SQL | 是 | 无 |
| 规则评估-文本相似度 | BLEU/ROUGE/余弦等算法 | 翻译、摘要、改写 | 是 | 无 |
| 人工评估-分类型 | 人工逐条标注标签 | 创意写作、专业审核 | 否 | 无 |

选型决策路径：有固定格式标准答案 → 字符串匹配（成本最低）；答案表述多样 → 文本相似度；需语义理解 → 大模型评估；需主观判断 → 人工评估。

### 关键配置参数

**公共字段**：维度名称、描述（≤100 字符）、类型（**创建后不可更改**，选错只能删除重建）。

> **注意**：维度名称长度限制在不同文档中不一致——[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 写"不超过 50 个字符"，而 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)、规则评估、人工评估专篇均写"不超过 20 个字符"。建议按 20 字符以内命名以确保兼容，以控制台实际校验为准。

**大模型评估**（[大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)）：

- **裁判模型**：推荐千问-Max，当前限时免费调用（含试运行）。
- **评分器 Prompt**：必须至少包含一个变量，长度 ≤20000 字符。支持三个变量：`${messages}`（完整对话）、`${completion}`（参考答案）、`${output}`（被评测模型输出）。切换预置模板会覆盖手动编辑的 Prompt，请先备份。
- **数值型**：评分范围为整数（最小值 ≥0，最大值 ≥1），默认 0~5；通过阈值步长 0.1，常用配置为阈值 3。建议评分范围不超过 10，过大降低 LLM 评分一致性。
- **分类型**：Pass/Fail 标签每个 ≤20 字符，两组标签互不重复且应互斥穷尽。
- 支持 **AI 优化** Prompt 与样例数据**试运行**。

**规则评估**：字符串匹配配置比较操作符（相等/不相等/包含）；文本相似度支持模糊匹配、BLEU、余弦相似度、ROUGE-1/2/L、Accuracy 共 7 种算法，通过阈值范围 0~1（步长 0.01）。评测输入与模型输出至少一侧包含变量。算法选择建议：翻译用 BLEU、摘要用 ROUGE-L、语义相关性用余弦、分类用 Accuracy、OCR/语音识别用模糊匹配。部分匹配模板（包含全部/任意子串、正则匹配）以评测数据的 `extra` 自定义字段作为入参。

**人工评估**：仅需配置 Pass/Fail 标签，无裁判模型。任务须全部样本标注完成后才变为"评测完成"状态，单任务最多添加 10 个人工标注维度，支持快速标注模式，流程见 [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)。

## 评测数据集

评测数据须在**数据管理**模块提前上传为**评测集（EvaluationSet）类型且已发布版本**，训练集不可用于评测。数据集类型创建后不可变更。规格详见 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)：

| 样本格式/场景 | 文件格式 | 单文件上限 |
| --- | --- | --- |
| 文本生成（ChatML-messages，多轮对话） | jsonl / xls / xlsx | 200 MB |
| 文本生成（[prompt](prompt.md)&completion，单轮） | xls / xlsx | 20 MB |
| 多模态场景（视觉理解、文生图片、图生图片、图生视频） | Zip 压缩包（根目录 data.jsonl，媒体文件可在子目录） | 2 GB |

- 多轮对话数据以完整对话送评，参考答案为最后一条 assistant 消息，默认以最后一轮 user 消息作为当前问题。
- 评测集导入支持本地上传和日志回流（仅文本生成 [prompt](prompt.md)&completion 格式），**不支持 OSS 导入和云存储挂载**。
- 评测集应与训练数据不重叠，以客观评估泛化能力。数据量建议：小规模验证 50–100 条，正式评测 200–500 条，全面评估 500 条以上。

## 创建评测任务

在百炼控制台 **模型评测 > 评测任务** 页签创建，完整参数说明见 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。

### 数据来源

- **评测数据集**：系统调用被评测模型推理生成 Output 后评分，产生推理费用。
- **推理结果集**：数据已含模型 Output，直接评分不调用推理、不产生推理费用，适合已有输出想降低成本的场景。**多模态任务与基线评测不支持此来源**。

### 关键任务参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| System Prompt | 空 | 为**被评测模型**设定角色，≤5000 字符，多数场景可留空 |
| 并发数 | 8 | 可设 1~20，只影响执行速度不影响结果 |
| 单样本推理次数 | 1 | >1 时每条样本多次采样，计算 Pass@K；推理与评分费用相应倍增 |
| 推理参数 | 随模型动态加载 | enable_thinking、top_p、temperature、stop、enable_search、thinking_budget |
| 参与排行 | 关闭 | 开启须选择排行榜；排行榜绑定维度为空时阻止提交 |
| 任务名称 | 评测_日期时间 | ≤50 字符 |

> **注意**：区分两个 Prompt 概念——**评分器 Prompt** 配置于评测维度，指导裁判模型打分；**System Prompt** 配置于评测任务，作用于被评测模型。两者作用对象和费用归属不同，勿混淆。

任务提交后**不可更换被评测模型**，选错只能删除重建，已消耗 Token 费用不可追回。

### 任务状态与管理

状态流转：待执行 → 进行中 → 评测完成 / 评测失败 / 评测终止。

- **终止**：不可逆，已评测部分保留但无法恢复继续。
- **删除任务**：仅终态可删，不可逆；已关联排行榜的任务须先从排行榜移除。
- **删除维度**：不可逆；被任务引用的维度无法删除；被排行榜绑定的维度删除后会导致该排行榜无法创建新任务。
- 评测失败常见原因：数据集非评测集类型或未发布、模型不支持（置灰）、数据格式错误。

## 查看结果与排行榜

任务完成后详情页提供以下能力（详见 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)）：

- **任务总览**：各维度综合得分、Bad Case 数、Token/张数/时长消耗明细。
- **Case 分析**：逐次采样视图与按题聚合视图（Pass@K = K 次推理中通过的占比；某次推理未成功时显示 `-` 且不参与分桶）。多模态任务的图片可放大、视频可播放，输出与参考答案并列展示。
- **多任务对比**：仅相同模态任务可对比，每次最多 5 个（含当前任务），生成雷达图/柱状图与优劣势分析。
- **分桶与导出**：仅评测完成的任务支持分桶；按得分区间划分（含下限不含上限，首个命中生效）；可导出 XLSX 到本地，或**回流为平台数据集**用于难例针对性调优。
- **基线评测报告**：额外含"基线评分明细"页签，可按 Benchmark 下钻子维度；基线任务不可进入人工标注页面。

**排行榜**：在相同评测维度下对比多模型，得分归一化为 0–100（与维度自身评分范围如 0–5 不同）。排行榜维度**创建后不可修改**；建议榜内所有任务使用相同评测数据集以保证公平。从排行榜入口创建任务时维度和排行榜字段自动锁定。

结果分析建议：关注分数分布而非仅看综合均值；1–3% 的分差通常为评测噪声，不建议据此决策；结合 Pass@K 定位难例并回流调优。

## 计费说明

评测费用由两部分构成，平台不额外收取评测服务费：

1. **被评测模型推理费**：官方模型按各自计费规则（文本按 Token，图片按张数，视频按时长等）；已部署模型随部署方式计费（预置吞吐用已购额度、独占算力按时长、Token 按量部署按用量）。使用推理结果集时不产生此项费用。
2. **裁判模型评分费**：仅大模型评估维度产生，按 Token 计费（**当前限时免费**）；规则评估与人工评估无评分费用。

单样本推理次数 >1 时，两项费用均按次数倍增。

## 限制与注意事项汇总

- **基线评测仅北京地域可用**，其他地域不显示该选项属预期行为。
- **多模态任务（视觉理解、文生图、图生图、图生视频）当前仅支持人工评估维度**，大模型评估与规则评估维度及预置模板均禁用，相关能力即将上线；数据来源仅支持评测数据集。
- 评分器类型、数据集类型、排行榜绑定维度均**创建后不可变更**。
- 评分器 Prompt 缺少变量（`${messages}`/`${completion}`/`${output}` 至少一个）将无法提交。
- Pass/Fail 标签组内与组间均不可重复。
- 终止任务、删除任务/维度/排行榜均为不可逆操作，执行前确认影响范围。

## 来源文档

- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)


