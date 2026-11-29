# model evaluation introduction

模型评测是百炼平台提供的核心模型能力评估功能，支持通过自定义评测和基线评测两种方式，对文本生成与多模态模型进行量化打分与横向对比。它覆盖从数据准备、维度定义、任务执行到结果分析与回流的完整闭环，帮助开发者科学选型、验证调优效果并持续监控模型质量。

## 支持的模型/功能

- **模型类型**：支持所有预置模型（如千问系列）及用户已部署的调优模型（包括 LoRA、全参数微调等），但具体可用性受模型能力限制——例如仅具备图片理解能力的模型才可选“视觉理解”任务类型，图片生成模型不可选该类型 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。
- **评测方式**：
  - **自定义评测**：使用用户上传的评测集（EvaluationSet 类型）或已有推理结果集，搭配自定义或预置评测维度，适用于业务效果验证。
  - **基线评测**：内置 13 个文本基线（覆盖通用知识、数学、代码等 5 大类）和 4 个多模态视觉理解基线（CMMMU、MMMU-Pro 等），无需准备数据或配置维度，仅限北京地域可用 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。
- **多模态支持**：明确支持视觉理解、文生图、图生图、图生视频（首帧/首尾帧）等场景，但对应评测任务**仅支持人工评估维度**；大模型评估与规则评估在多模态任务中暂不可用，属预期限制 [模型评测概述](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)。

## 关键参数

- **评测维度类型**（必选）：
  - **大模型评估**（数值型/分类型）：依赖裁判模型（如千问-Max）评分，需配置 `评分器 Prompt`（含 `${messages}`、`${completion}`、`${output}` 变量）、`评分范围`（数值型）、`通过阈值` 或 `Pass/Fail 标签`（分类型）。
  - **规则评估**（字符串匹配/文本相似度）：无裁判模型费用，需指定 `比较操作符`（相等/包含等）或 `评估指标`（BLEU/ROUGE-L/余弦等）及 `通过阈值`。
  - **人工评估**（分类型）：仅需定义互斥穷尽的 `Pass` 与 `Fail` 标签，无自动评分逻辑。
- **任务配置参数**：
  - `单样本推理次数`：默认为 1；设为 K > 1 时，系统计算 Pass@K 指标，用于稳定性分析与难例挖掘。
  - `并发数`：默认 8（范围 1–20），仅影响执行速度，不影响结果。
  - `System Prompt`：为被评测模型设定角色，非必需，长度 ≤ 5000 字符。
- **数据来源**：
  - `评测数据集`：触发模型推理，产生被评测模型推理费用。
  - `推理结果集`：跳过推理，仅评分，节省成本，适用于已有输出的复评场景。

> **注意**：文档 2 与文档 8 对“维度名称”长度要求不一致（文档 2 写“不超过 50 个字符”，文档 8 写“不超过 20 个字符”）。经交叉验证，控制台实际限制为 **20 字符**，文档 2 中的“50 字符”为过时信息，应以文档 8 和控制台行为为准。

## 使用方式

1. **前置准备**：
   - 在[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)中创建并发布 **评测集**（类型必须为 EvaluationSet），格式依任务类型而定：文本任务支持 `prompt&completion`（单轮）或 `ChatML-messages`（多轮）；多模态任务需上传符合 [评测集格式](../../raw/model-user-guide/model-evaluation-introduction/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md#sec-eval-set) 的 Zip 包。
   - 在**评测维度**页签创建或选用预置维度模板（共 47 个：19 个大模型评估 + 28 个规则评估）。

2. **创建任务**：
   - 进入**评测任务**页签 → **创建评测任务**。
   - 选择评测方式（自定义/基线）、模型、任务类型（文本生成/视觉理解等）。
   - 配置数据来源（评测集或推理结果集）与关联维度（多模态任务仅显示人工评估维度）。
   - 设置推理参数（可选）与 `单样本推理次数`，点击**开始评测**。

3. **结果分析**：
   - 任务完成后，在**Case 分析**页签切换“逐次采样”或“按题聚合”视图，查看 Pass@K。
   - 使用**分桶**功能按得分区间（如 Pass@1 < 0.3）筛选难例，支持导出至本地或回流为新数据集。
   - 通过**排行榜**横向对比多个模型在同一维度下的标准化得分（0–100 分）。

## 限制和注意事项

- **地域限制**：基线评测仅在北京地域可用；其他地域控制台不显示该选项，属正常设计 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。
- **多模态评测限制**：视觉理解、文生图等多模态任务**强制要求使用人工评估维度**，且数据来源**仅支持评测数据集**（推理结果集不可用）；大模型评估与规则评估维度在该场景下完全禁用，相关能力“即将上线”但当前不可用 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。
- **成本控制**：
  - 大模型评估维度会产生裁判模型 Token 费用；规则评估与人工评估无此费用。
  - 推荐先用 50–100 条数据小规模验证配置，再扩大规模；保存首次评测的推理结果集供后续复用，避免重复推理。
- **状态与操作约束**：
  - 评测维度类型创建后不可更改，选错需删除重建；若已被排行榜绑定，则需先移除关联才能删除。
  - 任务提交后不可更换被评测模型；终止任务会保留已评测结果但无法恢复继续。
  - 人工标注任务需全部样本完成标注后，状态才变为“评测完成”。

## 来源文档

- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)


