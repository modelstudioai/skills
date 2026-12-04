# model evaluation introduction

模型评测是百炼平台提供的模型能力评估功能，支持**自定义评测**（业务数据集 + 自定义评分维度）与**基线评测**（公开标准数据集自动打分）两种方式，覆盖文本生成、视觉理解、文生图、图生图、图生视频等模态。评测结果以综合得分、通过率、Pass@K 和 Case 明细呈现，可用于模型选型对比、调优效果验证与难例回流。本文汇总评测的核心概念、关键参数、使用流程与限制，详细操作见各原始文档。

## 支持的模型与任务类型

- **被评测模型**：官方预置模型（千问系列及 Kimi 等第三方模型）与「我的模型」（已部署的调优模型）。控制台模型选择弹层中灰色显示的模型表示暂不支持评测。
- **任务类型**由所选模型能力决定，不支持的类型置灰：

| 任务类型 | 适用模型 | 可用评测方式 |
| --- | --- | --- |
| 文本生成 | 文本生成类模型、具备理解能力的多模态模型 | 自定义 / 基线 |
| 视觉理解 | 具备图片与视频理解能力的模型（如 Qwen4-Max） | 自定义 / 基线 |
| 文生图、图生图 | 图片生成模型 | 仅自定义（人工评估） |
| 图生视频（首帧 / 首尾帧） | 视频生成模型 | 仅自定义（人工评估） |

> **注意**：任务类型命名与数据管理中评测集场景命名不一致——任务类型「文生图」「图生图」对应评测集场景「文生图片」「图生图片」。上传数据集时以创建数据集页面的场景选项为准，详见 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。

### 两种评测方式对比

| 对比项 | 自定义评测 | 基线评测 |
| --- | --- | --- |
| 数据来源 | 用户评测数据集或推理结果集 | 平台预设公开数据集（不支持推理结果集） |
| 评测维度 | 自定义创建 / 预置模板 | 系统预设基线库，部分支持子维度勾选 |
| 评分方式 | AI 评测 / 规则评估 / 人工标注 | 系统自动评分 |
| 可用范围 | 全地域 | **仅北京地域** |
| 人工标注 | 支持（人工评估维度） | 不可进入人工标注页面 |

基线库包含文本 5 大类共 13 个 benchmark（通用知识 MMLU-Pro / MMMLU / BrowseComp-ZH-Revised / IFEval；数学 GSM8K / MATH-500 / AIME-2025；代码 HumanEval；上下文推理 LongBench-v2 / OpenAI-MRCR；领域专项 FinanceQA / PubMedQA / MedMCQA），以及视觉理解 4 个（CMMMU Validation、MMMU-Pro Standard 4 / Standard 10 / Vision）。完整题量与维度说明见 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。

## 评测维度与评分器

评测维度定义评分规则，创建为模板后可被多个任务复用。共三大类五种评分器：

| 评分器类型 | 机制 | 需要参考答案 | 典型场景 |
| --- | --- | --- | --- |
| 大模型评估-数值型 | 裁判模型按区间打整数分，通过阈值判定 Pass/Fail | 否 | 问答质量、生成质量 |
| 大模型评估-分类型 | 裁判模型输出 Pass/Fail 标签 | 否 | 内容安全、答案正确性 |
| 规则评估-字符串匹配 | 相等 / 不相等 / 包含 | 是 | Function Calling、NL2SQL |
| 规则评估-文本相似度 | BLEU / ROUGE / 余弦等算法 | 是 | 翻译、摘要、改写 |
| 人工评估-分类型 | 人工逐条打标签 | 否 | 创意写作、合规审核 |

选型决策路径：有固定格式标准答案 → 字符串匹配（成本最低）；答案表述多样 → 文本相似度；需语义理解 → 大模型评估；需主观判断 → 人工评估。平台提供预置模板（大模型评估 19 个 = 数值型 14 + 分类型 5；规则评估 28 个 = 相似度 14 + 匹配 14），可一键套用后再定制。维度配置与模板清单见 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)、[大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) 与 [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)。

### 关键参数速查

| 参数 | 位置 | 取值 / 默认 |
| --- | --- | --- |
| 维度名称 | 评测维度 | ≤ 50 字符（见下方注意事项） |
| 描述 | 评测维度 | ≤ 100 字符 |
| 评分器类型 | 评测维度 | 创建后**不可更改**，选错只能删除重建 |
| 评分范围 | 大模型评估-数值型 | 整数，最小值 ≥ 0、最大值 ≥ 1，默认 0~5；建议不超过 10 |
| 通过阈值 | 数值型 / 文本相似度 | 数值型步长 0.1（常用 3）；相似度 0~1，步长 0.01 |
| 评分器 Prompt | 大模型评估 | ≤ 20000 字符，至少含一个变量：`${messages}`（完整对话）、`${completion}`（参考答案）、`${output}`（模型输出） |
| Pass/Fail 标签 | 分类型 / 人工评估 | 每标签 ≤ 20 字符，两组间及组内均不可重复 |
| System Prompt | 评测任务 | ≤ 5000 字符，作用于**被评测模型**，多数场景可留空 |
| 并发数 | 评测任务 | 1~20，默认 8，只影响速度不影响结果 |
| 单样本推理次数 | 评测任务 | 默认 1；> 1 时启用 Pass@K 聚合，费用按次数线性增加 |
| 推理参数 | 评测任务 | `enable_thinking`、`top_p`、`temperature`、`stop`、`enable_search`、`thinking_budget`，按模型动态加载 |
| 数据采样百分比 | 基线评测任务 | 开启后按比例采样以缩短耗时 |
| 任务名称 | 评测任务 | ≤ 50 字符，默认「评测_日期时间」 |

区分两个易混概念：**评分器 Prompt** 配置在评测维度上，指导裁判模型如何打分（产生裁判模型费用）；**System Prompt** 配置在评测任务上，为被评测模型设定角色（计入被评测模型推理费用）。

## 数据准备

评测数据集须在**数据管理**模块创建为**评测集（EvaluationSet）**类型并**已发布版本**，训练集不可用于评测。数据集类型创建后不可变更。

| 样本格式 / 场景 | 文件类型 | 单文件上限 |
| --- | --- | --- |
| 文本生成（[prompt](prompt.md)&completion，单轮） | xls、xlsx | 20 MB |
| 文本生成（ChatML-messages，多轮） | jsonl、xls、xlsx | 200 MB |
| 多模态场景（视觉理解 / 文生图片 / 图生图片 / 图生视频） | Zip（根目录 data.jsonl，媒体文件可在子目录） | 2 GB |

导入方式：本地上传、日志回流（评测集仅支持文本生成 [prompt](prompt.md)&completion 格式）；**评测集不支持 OSS 导入与云存储挂载**。字段规格与模板下载见 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)。

数据来源二选一：

- **评测数据集**：系统调用被评测模型推理生成 Output 后评分，产生推理费用。多轮对话以完整对话送评，默认取最后一轮 user 消息为当前问题、最后一条 assistant 消息为参考答案。
- **推理结果集**：已含模型 Output，直接评分不调用推理，无推理费用。适合复用历史输出降本。**多模态任务不支持此来源。**

数据量建议：小规模验证 50–100 条，正式评测 200–500 条，全面评估 500 条以上。评测集应与训练数据不重叠。

## 使用方式

端到端四步：**准备数据集 → 创建评测维度 → 创建评测任务 → 查看结果**。

1. **创建评测维度**：控制台左侧导航 **模型评测** → **评测维度** 页签 → **创建评测维度**，选用预置模板或 **+ 创建自定义评测维度**。大模型评估维度支持 Prompt **AI 优化**与**试运行**（样例数据验证评分效果）。
2. **创建评测任务**：**评测任务** 页签 → **创建评测任务** → 选择自定义或基线 → 选模型与任务类型 → 指定数据来源 → 多选关联维度 → 配置并发数、单样本推理次数、是否参与排行 → **开始评测**。提交前可查看费用计算详情。
3. **等待执行**：状态流转 `待执行 → 进行中 → 评测完成 / 评测失败 / 评测终止`。使用人工评估维度的任务须全部样本标注完成后才变为「评测完成」。
4. **查看结果**：单击任务名进入详情页。自定义报告含**任务总览**、**Case 分析**、**多任务对比**；基线报告额外含**基线评分明细**。

### 结果分析与导出

- **Case 分析**支持「逐次采样」（每次推理一行）与「按题聚合」（按样本聚合，展示 Pass@K）两种视图。单样本推理次数为 1 时按题聚合不可用；某次推理未成功（失败/终止/进行中）时该样本 Pass@K 显示 `-`。
- **分桶**：仅「评测完成」的任务可配置。按所选指标得分区间划分，含下限不含上限，自上而下首个命中生效，未命中归入「其他」。Pass@K 为 `-` 的样本不参与分桶。
- **导出**：可选导出全部或按分桶下载；去向为本地 XLSX 文件或**回流平台数据集**（用于扩充评测集或调优数据）。
- **多任务对比**：仅相同模态任务可对比，每次最多 5 个（含当前任务），输出雷达图/柱状图、综合对比表与优劣势分析。
- **排行榜**：绑定评测维度（创建后不可修改），得分归一化为 0–100，与维度自身评分范围（如 0–5）不同。建议榜内任务使用相同数据集以保证公平。从排行榜入口创建任务时维度与排行榜字段自动锁定。

结果解读与分桶细节见 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)，人工标注流程见 [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)，榜单管理见 [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)。

## 计费

费用 = 被评测模型推理费 + 裁判模型评分费，平台不额外收取评测服务费。

| 维度类型 | 推理费 | 裁判模型评分费 |
| --- | --- | --- |
| 大模型评估（数值型/分类型） | 按被评测模型计费规则 | 按 Token 计费 |
| 规则评估 | 按被评测模型计费规则 | 无 |
| 人工评估 | 按被评测模型计费规则 | 无 |
| 使用推理结果集 | 无 | 按维度类型决定 |

「我的模型」计费随部署方式而异：预置吞吐部署消耗已购额度（开启自动溢出时溢出部分按公池按量计费）；模型单元等独占算力按时长与规格计费，评测调用不再按 Token 收费；Token 按量部署（部分 LoRA 模型）按实际用量收费。

> **注意**：[大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) 中说明裁判模型（千问-Max）调用与试运行「当前限时免费」，而 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) 的计费章节按 Token 计费描述。免费为阶段性策略，实际以控制台提交前的费用计算详情为准。

成本优化：先用 50–100 条验证配置；下载含 Output 的结果并以推理结果集复用；有确定性标准时优先规则评估。

## 限制与注意事项

- **地域**：基线评测仅北京地域可用，其他地域不显示该选项属预期行为。
- **多模态限制**：任务类型为视觉理解、文生图、图生图、图生视频时，数据来源仅支持评测数据集，评测维度**仅支持人工评估-分类型**，大模型评估与规则评估维度及预置模板整体禁用（相关能力即将上线）。图片/视频生成模型不支持基线评测。
- **不可逆操作**：终止任务（已评测部分保留但无法续跑）、删除任务（结果永久删除）、删除排行榜（不影响关联任务）、删除评测维度。重命名与从排行榜移除任务可逆。
- **维度删除约束**：被评测任务引用的维度无法删除，需先处理关联任务；已被排行榜绑定的维度删除后，该排行榜绑定维度为空，将**阻止在其下创建新任务**。删除前务必确认使用情况。
- **任务提交后不可更换被评测模型**，只能删除重建，已消耗 Token 不可追回。
- **切换评分器模板会覆盖当前 Prompt**，手动编辑内容请先备份。
- **人工标注维度上限 10 个**（在 Case 分析页「人工维度配置」中添加）。
- **结果判读**：综合得分为各维度均值，可能掩盖短板，应逐维度看分布；1–3% 的分差通常为评测噪声，不宜据此决策。

> **注意**：维度名称长度限制在文档间不一致——[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 写「不超过 50 个字符」，而 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)、[规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)、[人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) 的创建步骤均写「不超过 20 字符」。建议按 20 字符以内命名以兼容各类型表单，实际以控制台校验提示为准。

> **注意**：规则评估自定义配置的「评估指标」下拉列出 7 种算法（模糊匹配、BLEU、余弦相似度、ROUGE-1/2/L、Accuracy），但预置模板覆盖 ROUGE-3/4/5、Sentence BLEU、GLEU、Jaccard、F1、Levenshtein、编辑距离等更多算法。若需使用下拉列表外的算法，请从预置模板套用而非手动创建。

### 常见失败排查

| 现象 | 排查方向 |
| --- | --- |
| 任务提交后状态为失败 | 数据集是否为 EvaluationSet 且已发布版本；模型是否置灰不可选；[prompt](prompt.md)&completion 是否含 Prompt/Completion 两列，ChatML 是否为含 messages 数组的合法 jsonl |
| 看不到基线评测选项 | 当前地域非北京 |
| 多模态任务无法关联 AI/规则维度 | 预期限制，改用人工评估维度 |
| 评分集中在某分数段、区分度低 | 评分器 Prompt 缺少明确分档判定条件；裁判模型能力不足（推荐千问-Max）；定期人工抽查校准 |
| 规则评估误判语义等价表述 | 改用文本相似度算法或大模型评估 |

## 来源文档

- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)


