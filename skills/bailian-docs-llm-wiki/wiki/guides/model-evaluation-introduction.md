# model evaluation introduction

模型评测是百炼平台提供的核心能力，用于量化评估文本生成与多模态模型的实际业务效果。它通过可复用的评测维度定义评分规则，支持自定义评测（基于用户数据集）和基线评测（基于公开标准数据集）两种方式，覆盖从快速选型到持续监控的全生命周期需求。评测结果以综合得分、Pass@K、分桶分析等形式呈现，支持导出与数据回流，形成“评测→分析→优化”的闭环。

## 支持的模型/功能

- **评测对象**：支持文本生成类模型（如 Qwen 系列）、视觉理解、文生图、图生图、图生视频（首帧/首尾帧）等多模态模型。  
- **评测方式**：  
  - **自定义评测**：使用用户上传的评测集或已有的推理结果集，关联自定义评测维度进行打分；  
  - **基线评测**：内置 13 个文本基线（覆盖通用知识、数学、代码等 5 大类）和 4 个多模态基线（CMMMU、MMMU-Pro），无需准备数据集或配置维度，仅限北京地域可用 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。  
- **评分范式**：支持三大类共五种评测维度类型，详见[评测维度概述](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md#h2-sec-overview)：  
  - 大模型评估（分类型 / 数值型）：由裁判模型（如千问-Max）执行语义级评判；  
  - 规则评估（字符串匹配 / 文本相似度）：算法直接计算，零裁判模型费用；  
  - 人工评估（分类型）：人工逐条标注，适用于主观性强的场景。

> **注意**：文档 4 与文档 3 均明确指出，**多模态任务类型（视觉理解、文生图、图生图、图生视频）当前仅支持人工评估维度**，大模型评估与规则评估维度在任务创建时呈禁用状态。该限制在文档 4 的“选择任务类型”章节和文档 3 的“自定义评测与基线评测”说明中一致，属当前平台能力边界，非矛盾信息。

## 关键参数

| 参数类别 | 参数名 | 说明 | 是否必填 | 约束与建议 |
|----------|--------|------|-----------|-------------|
| **维度配置** | 类型 | 5 种评分器类型之一，创建后不可更改 | 是 | 选错需删除重建，详见[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md#accordion-问题-定义评测维度后-发现选错了评分器类型) |
| | 裁判模型 | 仅大模型评估类型需指定 | 大模型评估必填 | 推荐千问-Max；当前限时免费调用 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) |
| | 评分范围 | 仅数值型维度需设置 | 数值型必填 | 建议 ≤10（如 0~5），过大降低 LLM 评分一致性 [评测维度设计建议](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md#h3-bp-params) |
| | 通过阈值 | 数值型/相似度型必填 | 是 | 步长 0.1（数值型）或 0.01（相似度型）；需结合业务容忍度设定 |
| **任务配置** | 单样本推理次数 | 控制每条样本的采样次数 | 否（默认 1） | >1 时支持 Pass@K 统计，用于难例挖掘；费用与次数成正比 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md) |
| | 并发数 | 影响评测执行速度 | 否（默认 8） | 可设 1~20，不改变结果 |

## 使用方式

1. **准备数据**：在[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)中创建**评测集**（类型为 EvaluationSet），按场景选择格式：  
   - 文本：`prompt&completion`（单轮）或 `ChatML-messages`（多轮）；  
   - 多模态：Zip 压缩包（含 `data.jsonl` + 图片/视频文件），字段结构见[评测集格式](../../raw/model-user-guide/model-evaluation-introduction/fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md#sec-eval-set)。  
2. **创建维度**：在**模型评测 → 评测维度**页，选择预置模板（47 个）或创建自定义维度，严格按类型配置参数（如大模型评估需填 Prompt 变量 `${output}`，规则评估需至少一侧含变量）[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md)。  
3. **创建任务**：在**模型评测 → 评测任务**页，选择：  
   - 评测方式（自定义/基线）；  
   - 模型与任务类型（注意多模态任务类型对维度类型的限制）；  
   - 数据来源（评测集 or 推理结果集）；  
   - 关联已创建的维度；  
   - 设置并发数、单样本推理次数等。  
4. **查看结果**：任务完成后，在详情页的**任务总览**看综合得分，**Case 分析**页切换“逐次采样”或“按题聚合”视图，支持分桶筛选难例并导出回流 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)。

## 限制和注意事项

- **地域限制**：基线评测仅在北京地域可用；DPO/CPT 训练方法、云存储挂载也仅限北京 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)。  
- **维度类型锁定**：评测维度的“类型”创建后不可修改，选错必须删除重建；若该维度已被任务或排行榜引用，则需先解除关联 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md#accordion-问题-定义评测维度后-发现选错了评分器类型)。  
- **多模态任务约束**：视觉理解、文生图等任务类型下，**仅允许关联人工评估维度**，大模型评估与规则评估维度及全部预置模板均禁用（文档 4、文档 3 均确认此限制）。  
- **成本控制**：  
  - 大模型评估产生裁判模型 [Token](../concepts/token.md) 费用；规则评估与人工评估无此费用；  
  - 推理结果集模式可避免重复调用被评测模型，推荐用于迭代评测 [成本优化策略](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md#h3-bi-opt)；  
  - 首次评测建议用 50–100 条数据小规模验证配置，避免无效消耗。  
- **结果解读**：综合得分是各维度平均值，可能掩盖维度间差异；应结合分数分布、Bad Case 数及分桶结果定位短板；1–3% 的分差通常属评测噪声，不宜作为决策依据 [结果分析建议](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md#h2-vr-tips)。

## 来源文档

- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)


