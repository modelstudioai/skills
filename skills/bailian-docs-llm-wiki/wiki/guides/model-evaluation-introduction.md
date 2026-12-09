# model evaluation introduction

模型评测是百炼平台提供的模型能力评估功能，支持**自定义评测**（基于业务数据集与自定义维度）和**基线评测**（基于公开标准数据集）两种方式。评测对象覆盖文本生成类模型及视觉理解、文生图、图生图、图生视频等多模态模型，通过评分、报告与排行榜量化模型表现，用于选型对比、调优效果验证与持续质量监控。整体流程与术语见 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)。

## 支持的模型与任务类型

- **被评测模型**：官方预置模型（千问系列及 Kimi 等第三方模型）与"我的模型"（已部署的调优模型）。控制台中灰色显示的模型表示当前不支持评测。
- **任务类型**由所选模型能力决定，不支持的类型置灰：

| 任务类型 | 适用模型 | 可用评测方式 |
| --- | --- | --- |
| 文本生成 | 文本生成类模型、具备理解能力的多模态模型 | 自定义 + 基线 |
| 视觉理解 | 具备图片/视频理解能力的模型（如 Qwen4-Max） | 自定义 + 基线 |
| 文生图 / 图生图 | 图片生成模型 | 仅自定义（人工评估） |
| 图生视频（首帧 / 首尾帧） | 视频生成模型 | 仅自定义（人工评估） |

> **注意**：任务类型命名与数据管理中评测集场景命名不一致——任务类型"文生图""图生图"对应评测集场景"文生图片""图生图片"，上传数据集时以创建数据集页面的场景选项为准。详见 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。

### 两种评测方式对比

| 对比项 | 自定义评测 | 基线评测 |
| --- | --- | --- |
| 数据来源 | 用户评测数据集或推理结果集 | 平台预设公开数据集 |
| 评测维度 | 自定义创建 / 预置模板 | 系统预设基线库，部分支持子维度勾选 |
| 评分方式 | AI 评测 / 规则评估 / 人工标注 | 系统自动评分 |
| 可用范围 | 全地域 | **仅北京地域** |
| 人工标注 | 支持（人工评估维度） | 不支持 |
| 结果下载 | 支持 | 支持 |

基线库包含文本 5 大类共 13 个 benchmark（通用知识：MMLU-Pro、MMMLU、BrowseComp-ZH-Revised、IFEval；数学：GSM8K、MATH-500、AIME-2025；代码：HumanEval；上下文推理：LongBench-v2、OpenAI-MRCR；领域专项：FinanceQA、PubMedQA、MedMCQA），以及视觉理解 4 个（CMMMU Validation、MMMU-Pro Standard 4 / Standard 10 / Vision）。完整题目数与维度说明见 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)。

## 评测维度与关键参数

评测维度定义评分规则，创建为模板后可被多个任务复用。共三大类五种评分器，平台提供 47 个预置模板（大模型评估 19 个 + 规则评估 28 个）。类型选择与配置详解见 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)。

| 维度类型 | 评估方式 | 需要参考答案 | 典型场景 |
| --- | --- | --- | --- |
| 大模型评估-数值型 | 裁判模型按区间打整数分 | 否 | 问答质量、生成质量 |
| 大模型评估-分类型 | 裁判模型输出 Pass/Fail 标签 | 否 | 内容安全、答案正确性 |
| 规则评估-字符串匹配 | 相等 / 不相等 / 包含 | 是 | Function Calling、NL2SQL |
| 规则评估-文本相似度 | BLEU / ROUGE / 余弦等算法 | 是 | 翻译、摘要、改写 |
| 人工评估-分类型 | 人工按标签评审 | 否 | 语气风格、合规审核 |

选型决策路径：有固定格式标准答案 → 字符串匹配（成本最低）；答案表述多样 → 文本相似度；需语义理解 → 大模型评估；需主观判断 → 人工评估。

### 维度侧参数

| 参数 | 约束 |
| --- | --- |
| 维度名称 | 必填，长度上限见下方注意事项 |
| 描述 | 选填，≤ 100 字符 |
| 类型 | 必填，**创建后不可更改**，选错只能删除重建 |
| 裁判模型 | 大模型评估必填，推荐千问-Max |
| 评分器 Prompt | 大模型评估必填，≤ 20000 字符，至少含一个变量 |
| 评分范围 | 数值型必填，整数，最小值 ≥ 0、最大值 ≥ 1，默认 0~5 |
| 通过阈值 | 数值型步长 0.1；文本相似度范围 0~1、步长 0.01 |
| Pass / Fail 标签 | 每个 ≤ 20 字符，两组之间及组内均不可重复 |

评分器 Prompt 支持三个变量，执行时自动替换（编辑器输入 `/` 快速引用）：`${messages}`（完整对话）、`${completion}`（参考答案，多轮取最后一条 assistant 消息）、`${output}`（被评测模型输出）。切换预置模板会覆盖已编辑的 Prompt，请先备份。平台另提供 **AI 优化**与**试运行**用于小样本校准。

文本相似度可选算法：模糊匹配、BLEU、余弦相似度、ROUGE-1/2/L、Accuracy（预置模板另含 ROUGE-3/4/5、Sentence BLEU、GLEU、Jaccard、F1、Levenshtein、编辑距离）。算法建议：翻译用 BLEU，摘要用 ROUGE-L，语义相关性用余弦，分类用 Accuracy，OCR/语音识别用模糊匹配。

### 任务侧参数

| 参数 | 默认值 / 约束 |
| --- | --- |
| System Prompt | ≤ 5000 字符，作用于**被评测模型**，多数场景可留空 |
| 并发数 | 默认 8，可设 1~20，只影响速度不影响结果 |
| 单样本推理次数 | 默认 1；> 1 时计算 Pass@K，推理与评分费用成倍增加 |
| 推理参数 | enable_thinking、top_p、temperature、stop、enable_search、thinking_budget，按模型动态加载 |
| 任务名称 | ≤ 50 字符，默认"评测_日期时间" |
| 参与排行 | 默认关闭；开启需选择排行榜，维度为空时阻止提交 |
| 数据采样百分比 | 仅基线评测，按百分比采样以缩短耗时 |

> **注意**：区分两个 Prompt——**评分器 Prompt** 配置在评测维度上，指导裁判模型打分，产生裁判模型费用；**System Prompt** 配置在评测任务上，设定被评测模型的角色行为，产生被评测模型推理费用。两者作用对象与费用归属不同。

## 使用方式

端到端四步：**准备数据集 → 创建评测维度 → 创建评测任务 → 查看结果**。

### 1. 准备数据集

在数据管理模块创建**评测集（EvaluationSet）**类型数据集并**发布版本**（训练集不可用于评测）。文本支持两种样本格式：

- `prompt&completion`（单轮）：仅 xls/xlsx，单文件 ≤ 20 MB。
- `ChatML-messages`（多轮）：jsonl/xls/xlsx，单文件 ≤ 200 MB，参考答案取最后一条 assistant 消息。
- 多模态场景：Zip 压缩包，单文件 ≤ 2 GB，根目录含 `data.jsonl`，图片/视频可置于子目录。

导入方式限制：**评测集不支持 OSS 导入与云存储挂载**；日志回流仅支持文本生成 `prompt&completion` 格式。数据集类型创建后不可变更，规格详见 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)。

数据量建议：小规模验证 50–100 条，正式评测 200–500 条，全面评估 500 条以上。评测集应与训练数据不重叠。

### 2. 创建维度与任务

控制台左侧导航 **模型评测** → **评测维度** 页签创建维度（可套用预置模板）→ **评测任务** 页签创建任务，选择评测方式、模型、任务类型、数据来源，多选关联维度，配置并发与推理次数后单击**开始评测**。

数据来源二选一：

| 对比项 | 评测数据集 | 推理结果集 |
| --- | --- | --- |
| 内容 | Prompt + Completion | 已含模型 Output |
| 是否调用推理 | 是 | 否 |
| 推理费用 | 产生 | 不产生 |

多模态任务的数据来源**仅支持评测数据集**。

### 3. 查看结果与分析

状态流转：待执行 → 进行中 → 评测完成 / 评测失败 / 评测终止。完成后进入详情页：

- **任务总览**：基础信息、各维度综合得分与 Bad Case 数、Token/张数/时长消耗总览。
- **Case 分析**：逐次采样视图（每次推理一行）与按题聚合视图（Pass@K）；支持普通模式与快速标注切换。
- **多任务对比**：仅相同模态任务可对比，最多 5 个（含当前任务），生成雷达图/柱状图与优劣势分析。
- **基线评测报告**额外提供"基线评分明细"页签，可按 Benchmark 下钻子维度。

**分桶与导出**：仅评测完成的任务支持分桶，按指标得分区间划分（含下限不含上限），首个命中生效，未命中归入"其他"。导出为 XLSX，可下载到本地或**回流为平台数据集**用于针对性调优。结果解读与难例挖掘见 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)。

**人工标注**：使用人工评估维度的任务需逐条打标签，最多可配置 10 个人工标注维度；全部标注完成后任务才转为"评测完成"，此前始终为"进行中"。

**排行榜**：绑定评测维度（创建后不可修改），得分归一化为 0–100，与维度自身评分范围（如 0–5）不同。建议榜内所有任务使用相同数据集以保证公平性。

## 计费

费用 = 被评测模型推理费 + 裁判模型评分费，评测功能本身不额外收取服务费。

| 维度类型 | 推理费 | 裁判模型评分费 |
| --- | --- | --- |
| 大模型评估（数值型/分类型） | 按被评测模型计费规则 | 按 Token 计费 |
| 规则评估 | 按被评测模型计费规则 | 无 |
| 人工评估 | 按被评测模型计费规则 | 无 |
| 使用推理结果集 | 无 | 按维度类型决定 |

已部署模型的评测调用计费随部署方式而异：预置吞吐部署使用已购额度（开启自动溢出时溢出部分按公池按量计费）；模型单元等独占算力按时长与规格计费，不再按 Token 收费；Token 按量部署（部分 LoRA 模型）按实际用量收费。

> **注意**：[大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) 中说明裁判模型调用与试运行"当前限时免费"，而概述文档的计费表按 Token 计费列示。以控制台提交前的费用计算详情为准，限时免费政策结束后按裁判模型标准计费。

## 限制与注意事项

**功能限制**

- 基线评测**仅北京地域**可用，其他地域不显示该选项属预期行为。
- 多模态任务（视觉理解、文生图、图生图、图生视频）**仅支持人工评估维度**，大模型评估与规则评估维度及预置模板均禁用，相关能力即将上线。
- 图片生成、视频生成模型不支持基线评测。
- 基线评测不支持推理结果集数据来源，不可进入人工标注页面，任务列表不显示维度详情列。

**不可逆操作**

| 操作 | 可逆性 | 影响 |
| --- | --- | --- |
| 终止任务 | 不可逆 | 已评测数据保留，无法续跑；排行榜得分列显示短横线 |
| 删除任务 | 不可逆 | 结果永久删除；已入榜任务需先移除 |
| 删除评测维度 | 不可逆 | 被任务引用时无法删除；排行榜绑定维度为空将阻止新任务 |
| 删除排行榜 | 不可逆 | 不影响已关联任务与结果 |
| 重命名 / 从排行榜移除任务 | 可逆 | 仅影响显示 / 可重新添加 |

- 任务提交后**不可更换被评测模型**，只能删除重建，已消耗 Token 不可追回。
- 评分器类型创建后不可更改；数据集类型创建后不可变更；排行榜评测维度创建后不可修改。

**结果解读**

- 关注分数分布而非仅看综合得分，均值可能掩盖维度间差异。
- 1–3% 的分差通常为评测噪声，不建议据此做选型决策。
- Pass@K 显示为 `-` 表示该样本存在未成功的推理（评分失败/终止/进行中），此类样本不参与分桶。
- 数值型评分范围建议不超过 10，范围过大降低 LLM 评分一致性；默认 0~5、阈值 3 为常用配置。
- 建议先用 10~20 条小样本验证维度效果，调整 Prompt 后再扩大规模。

> **注意**：维度名称长度上限在不同文档中不一致——[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 记为 50 字符，而 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)、[规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)、[人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) 均记为 20 字符。建议按 20 字符以内命名以避免提交失败，实际以控制台校验为准。

**常见失败排查**：任务提交后失败时依次检查——数据集是否为评测集类型且已发布版本、模型是否可选（灰色即不支持）、数据格式是否正确（`prompt&completion` 须含 Prompt 与 Completion 列，ChatML 须为含 `messages` 数组的合法 jsonl）。

## 来源文档

- [模型评测](../../raw/model-user-guide/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)


