# model evaluation introduction

模型评测是百炼平台提供的模型能力评估功能，支持**自定义评测**（用自己的数据集和维度评业务效果）与**基线评测**（用公开标准数据集评通用能力）两种方式，输出评测报告、Case 明细与排行榜。评测对象覆盖文本生成模型和视觉理解、文生图、图生图、图生视频等多模态模型，既可选预置模型，也可选调优后已部署的模型，用于选型对比、调优效果验证与难例回流。整体流程与术语见 [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md)。

## 支持范围

### 两种评测方式对比

| 对比项 | 自定义评测 | 基线评测 |
| --- | --- | --- |
| 数据来源 | 评测数据集 / 推理结果集 | 平台预设公开数据集 |
| 评测维度 | 自定义创建或预置模板 | 系统预设基线库，部分支持子维度勾选 |
| 评分方式 | 大模型评估 / 规则评估 / 人工评估 | 系统自动评分 |
| 结果下载 | 支持 | 支持 |
| 人工标注 | 支持（人工评估维度） | 不支持 |
| 可用范围 | 全地域 | **仅北京地域** |

### 任务类型与模型能力

任务类型可选项由所选模型能力决定，不支持的类型置灰：

- **文本生成**：文本生成模型及具备理解能力的多模态模型。
- **视觉理解**：具备图片/视频理解能力的模型（如 Qwen4-Max）。
- **文生图 / 图生图**：图片生成模型。
- **图生视频（首帧）/（首尾帧）**：视频生成模型。

模型选择弹层可按「官方模型 / 我的模型」切换，并按 Function Calling、结构化输出等能力筛选；灰色模型表示暂不支持评测。

> **注意**：任务类型命名与数据集场景命名不一致——任务类型「文生图」「图生图」对应评测集场景「文生图片」「图生图片」，上传数据时以创建数据集页面的场景选项为准。

### 基线库

文本基线 5 大类共 13 个，视觉理解基线 4 个（详见 [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md)）：

| 分类 | Benchmark（题目数） |
| --- | --- |
| 通用知识 | MMLU-Pro（12,032）、MMMLU（196,588）、BrowseComp-ZH-Revised（289）、IFEval（541） |
| 数学 | GSM8K（1,319）、MATH-500（500）、AIME-2025（30） |
| 代码 | HumanEval（164） |
| 上下文推理 | LongBench-v2（503）、OpenAI-MRCR（2,400） |
| 领域专项 | FinanceQA（148）、PubMedQA（1,000）、MedMCQA（4,183） |
| 视觉理解 | CMMMU Validation（900）、MMMU-Pro Standard 4 / Standard 10 / Vision（各 1,730） |

图片生成、视频生成模型暂不支持基线评测，需走自定义评测 + 人工评估。

## 评测维度与关键参数

评测维度是可复用的评分器模板，共 5 种类型（大模型评估 19 个预置模板 + 规则评估 28 个，合计 47 个），选型建议见 [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md)。

| 类型 | 评估方式 | 需要参考答案 | 典型场景 |
| --- | --- | --- | --- |
| 大模型评估-数值型 | 裁判模型按区间打整数分 | 否 | 问答质量、生成质量 |
| 大模型评估-分类型 | 裁判模型输出 Pass/Fail 标签 | 否 | 内容安全、答案正确性 |
| 规则评估-字符串匹配 | 相等 / 不相等 / 包含 | 是 | Function Calling、NL2SQL |
| 规则评估-文本相似度 | BLEU / ROUGE / 余弦等算法 | 是 | 翻译、摘要、改写 |
| 人工评估-分类型 | 人工按标签评审 | 否 | 创意写作、合规审核 |

决策路径：有标准答案且格式固定 → 字符串匹配（成本最低）；有标准答案但表述多样 → 文本相似度；无标准答案需语义理解 → 大模型评估；需主观判断 → 人工评估。

### 大模型评估参数

- **裁判模型**：推荐千问-Max。
- **评分器 Prompt**：必须至少包含一个变量，分类型 Prompt ≤ 20000 字符。变量在评测执行时自动替换：
  - `${messages}`：完整对话（ChatML 为全部消息，单轮为用户输入）
  - `${completion}`：参考答案（多轮为最后一条 assistant 消息）
  - `${output}`：被评测模型输出
- **评分范围**：整数，最小值 ≥ 0、最大值 ≥ 1，默认 0~5；建议不超过 10，范围过大降低评分一致性。
- **通过阈值**：步长 0.1，达到即 Pass，常用 0~5 配 3。
- **Pass/Fail 标签**：各 ≤ 20 字符，两组不可重复。
- 支持 **AI 优化**（生成 Prompt 优化版）与**试运行**（样例数据验证）。切换预置模板会覆盖已编辑的 Prompt，切换前先备份。

配置细节与 19 个预置模板清单见 [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md)。

### 规则评估参数

- **字符串匹配**：配置评测输入（参考文本）与模型输出，选择比较操作符（相等/不相等/包含），两侧至少一侧含变量。
- **文本相似度**：选择评估指标（模糊匹配、BLEU、余弦相似度、ROUGE-1、ROUGE-2、ROUGE-L、Accuracy），通过阈值范围 0~1、步长 0.01。
- 预置模板中「包含全部子串」「包含任意子串」「正则匹配」以评测数据的 **extra** 自定义字段作为评估入参。

算法选择：翻译用 BLEU，摘要用 ROUGE-L，语义相关性用余弦，分类用 Accuracy，OCR/语音识别用模糊匹配。详见 [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md)。

> **注意**：自定义文本相似度维度的可选指标为 7 种，而预置模板列表包含 ROUGE-3/4/5、GLEU、Jaccard、F1、Levenshtein 等更多算法。若需这些算法，请从预置模板套用而非自定义下拉选择。

> **注意**：维度名称长度上限在不同文档中不一致——[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 写「不超过 50 个字符」，而大模型评估/规则评估/人工评估分篇均写「不超过 20 个字符」。建议按 20 字符命名以兼容校验。

### 任务级参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| System Prompt | 空 | 为**被评测模型**设定角色，≤ 5000 字符，多数场景可留空 |
| 并发数 | 8 | 可设 1~20，仅影响执行速度，不改变结果 |
| 单样本推理次数 | 1 | >1 时多次采样并计算 Pass@K，推理与评分费用成倍增加 |
| 推理参数 | 随模型动态加载 | `enable_thinking`、`top_p`、`temperature`、`stop`、`enable_search`、`thinking_budget` |
| 是否参与排行 | 关闭 | 开启需选排行榜；排行榜绑定维度为空时阻止提交 |
| 任务名称 | 评测_日期时间 | ≤ 50 字符 |
| 数据采样百分比（基线） | 关闭 | 开启后按百分比采样以缩短耗时 |

区分两个 Prompt：**评分器 Prompt** 属于评测维度，指导裁判模型打分；**System Prompt** 属于评测任务，作用于被评测模型。

## 使用方式

端到端四步：准备数据集 → 创建评测维度 → 创建评测任务 → 查看结果。

### 1. 准备数据集

在**数据管理**上传**评测集（EvaluationSet）**类型并**已发布版本**，训练集不可用于评测。格式要求（见 [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md)）：

- **文本生成（[prompt](prompt.md)&completion）**：单轮，Prompt + Completion 两列，仅支持 xls/xlsx，单文件 ≤ 20 MB。
- **文本生成（ChatML-messages）**：多轮对话，参考答案为最后一条 assistant 消息，支持 jsonl/xls/xlsx，单文件 ≤ 200 MB。
- **多模态场景**：Zip 压缩包，单文件 ≤ 2 GB，根目录含 `data.jsonl`，图片/视频可放子目录。

评测集**不支持从 OSS 导入**、不支持云存储挂载；日志回流仅支持文本生成 [prompt](prompt.md)&completion 格式。数据量建议：小规模验证 50~100 条，正式评测 200~500 条，全面评估 500 条以上；评测集应与训练数据不重叠。

### 2. 创建维度

控制台 **模型评测 → 评测维度 → 创建评测维度**，可套用预置模板或「+ 创建自定义评测维度」。评分器类型创建后不可更改，选错只能删除重建。建议先用 10~20 条小样本验证维度效果再扩大规模。

### 3. 创建任务

**模型评测 → 评测任务 → 创建评测任务**，选择自定义或基线评测。自定义评测的数据来源二选一：

| 对比项 | 评测数据集 | 推理结果集 |
| --- | --- | --- |
| 数据内容 | Prompt + Completion | 已含模型 Output |
| 推理调用 | 调用被评测模型 | 不调用 |
| 推理费用 | 产生 | 不产生 |

多模态任务仅支持评测数据集，且仅能关联人工评估维度。完整表单说明见 [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md)。

### 4. 查看结果与标注

任务状态流转：待执行 → 进行中 → 评测完成 / 评测失败 / 评测终止。完成后单击任务名进入详情：

- **任务总览**：基础信息、各维度综合得分与 Bad Case 数、消耗总览。
- **Case 分析**：逐次采样视图（每次推理一行）与按题聚合视图（Pass@K）；可看评分依据（裁判模型 Prompt 与输出）；多模态 case 支持图片查看大图、视频播放。
- **多任务对比**：添加历史任务（仅同模态，最多 5 个含当前任务），生成雷达图/柱状图、综合对比表与优劣势分析。
- **基线报告**额外含「基线评分明细」页签，可按 Benchmark 与子维度下钻。

**分桶与导出**：仅评测完成的任务支持分桶；按所选指标（如 Pass@K）得分区间划分，含下限不含上限，自上而下首个命中生效，未命中归入「其他」。导出为 XLSX，可下载到本地或**回流为平台数据集**用于后续调优/评测。详见 [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md)。

**人工标注**：在 Case 分析页配置人工维度（最多 10 个），可开启快速标注模式，在详情抽屉逐条打标签。**全部数据标注完成后任务才变为评测完成**，流程见 [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md)。

**排行榜**：名称 ≤ 50 字符，评测维度必填且创建后不可修改；得分归一到 0~100（与维度自身评分范围如 0~5 不同）。建议榜内任务使用相同评测数据集以保证公平。从排行榜入口创建任务时维度与排行榜字段自动锁定。见 [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md)。

## 计费

费用 = 被评测模型推理费 + 裁判模型评分费，评测功能本身不收服务费。

| 维度类型 | 被评测模型推理费 | 裁判模型评分费 |
| --- | --- | --- |
| 大模型评估（数值型/分类型） | 按被评测模型计费规则 | 按 Token 计费 |
| 规则评估 | 按被评测模型计费规则 | 无 |
| 人工评估 | 按被评测模型计费规则 | 无 |
| 使用推理结果集 | 无（不调用推理） | 按维度类型决定 |

- 官方文本/视觉理解模型：输入 Token / 1M × 输入单价 + 输出 Token / 1M × 输出单价；图片、视频生成模型按张数、时长、次数计费。
- 我的模型：预置吞吐部署使用已购额度（开启自动溢出时溢出部分按公池按量计费）；模型单元等独占算力按时长与规格计费，评测调用不再按 Token 收费；Token 按量部署（部分 LoRA 模型）按实际用量计费。
- 单样本推理次数 > 1 时，推理与评分费用按次数成倍增加。

> **注意**：文档中裁判模型（千问-Max）评分与试运行标注为「当前限时免费调用」，与「按 Token 计费」的表述并存。免费为限时活动，请以控制台提交前的费用计算详情为准。

## 限制与注意事项

**功能限制**

- 基线评测仅北京地域可用；其他地域不显示该选项属预期行为。
- 多模态任务（视觉理解、文生图、图生图、图生视频）仅支持人工评估维度，大模型评估与规则评估维度及预置模板全部禁用，相关能力即将上线。
- 多模态任务不支持推理结果集；基线评测也不支持推理结果集。
- 图片/视频生成模型不支持基线评测。
- 基线评测任务不可进入人工标注页面，任务列表不显示维度详情列（显示短横线）。
- 单样本推理次数为 1 时「按题聚合」视图不可用；某次推理未成功（失败/终止/进行中）时该样本 Pass@K 显示为 `-`，且不参与分桶。

**不可逆操作**

| 操作 | 可逆性 | 影响 |
| --- | --- | --- |
| 终止任务 | 不可逆 | 已评测数据保留，无法续跑；排行榜得分列显示短横线 |
| 删除任务 | 不可逆 | 任务与结果永久删除；需先从排行榜移除 |
| 删除排行榜 | 不可逆 | 不影响已关联任务与结果 |
| 删除评测维度 | 不可逆 | 排行榜绑定维度为空将阻止新任务 |
| 更换被评测模型 | 不支持 | 提交后不可更换，只能删除重建，已消耗 Token 不退回 |
| 修改评分器类型 / 排行榜维度 | 不支持 | 只能删除重建 |

> **注意**：维度删除条件在两处描述不同——[模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) 强调删除后排行榜绑定维度为空会阻止新任务，[评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) 则说明被评测任务引用的维度无法删除、需先移除关联任务。删除前请同时确认任务引用与排行榜绑定。

**结果解读建议**

- 关注分数分布而非仅看综合得分：综合得分是各维度均值，可能掩盖维度短板。
- 1~3% 的分差通常是评测噪声，不宜据此做选型决策。
- 评分区分度低时，先检查评分器 Prompt 的评分标准是否明确、变量引用是否正确，再确认裁判模型能力，并定期人工抽查校准。
- 规则评估无法理解语义等价表述，误判较多时改用文本相似度或大模型评估。
- 结合 Pass@K 挖掘难例：通过率低的样本经分桶筛选后回流为平台数据集，用于扩充评测集或调优数据。

**任务失败排查顺序**：数据集是否为评测集类型且已发布版本 → 模型是否可选（灰色为不支持）→ 数据格式是否正确（[prompt](prompt.md)&completion 需含 Prompt 与 Completion 列，ChatML 需为含 `messages` 数组的合法 jsonl）。

## 来源文档

- [模型评测](../../raw/model-user-guide/model-evaluation-introduction/model-evaluation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
- [模型评测](../../raw/model-user-guide/model-evaluation-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-evaluation-introduction)
- [评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-task-introduction)
- [创建自定义评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-custom-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- [创建基线评测任务](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/create-baseline-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)
- [查看评测结果](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/view-evaluation-results.md) · [官网](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
- [排行榜](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-leaderboard.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-leaderboard)
- [大模型评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-llm.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-llm)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-introduction)
- [规则评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-rule.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule)
- [人工评估](../../raw/model-user-guide/model-evaluation-introduction/evaluation-dimension-manual.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
- [训练集与评测集](../../raw/model-user-guide/model-evaluation-introduction/training-set-and-evaluation-set.md) · [官网](https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set)
- [评测维度](../../raw/model-user-guide/model-evaluation-introduction/evaluation-metrics.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-metrics)
- [人工标注评测](../../raw/model-user-guide/model-evaluation-introduction/evaluation-task-introduction/evaluation-manual-annotation.md) · [官网](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)


