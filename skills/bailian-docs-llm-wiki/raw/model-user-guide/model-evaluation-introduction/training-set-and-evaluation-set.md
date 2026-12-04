---
source_url: https://help.aliyun.com/zh/model-studio/training-set-and-evaluation-set
---

# 训练集与评测集

数据集是模型训练与评测的基础，阿里云百炼数据管理功能可以帮助您高效地创建和管理数据集。

<a id="数据集概述"></a>

<a id="h2-sec-overview"></a>

## 数据集概述

阿里云百炼**数据管理**功能对您业务空间下所有大模型相关数据集进行统一管理。数据集分为**训练集**（用于[模型调优](../fine-tuning/fine-tune-text-generation-model/model-training-overview.md)，支持 SFT/DPO/CPT/RL/OPD）和**评测集**（用于[模型评测](model-evaluation-overview.md)）两类。

训练集支持 7 种训练场景：文本生成、视觉理解、图生视频（首帧）、图生视频（首尾帧）、文生图片、图生图片、模型决策。评测集支持文本生成（单轮与多轮两种样本格式），以及视觉理解、文生图片、图生图片、图生视频（首帧/首尾帧）等多模态场景，用于多模态模型评测。数据集类型创建后不可变更，请根据下游用途谨慎选择。

数据集名称最长50字符（支持中文、英文、数字、下划线、连字符和点），描述最长200字符。不支持创建或发布空数据集。数据集创建数量无限制，导入数据量无上限。

DPO、CPT、RL、OPD 训练方法、云存储挂载仅支持北京地域。

<a id="训练方法与场景"></a>

<a id="h2-sec-compare-training"></a>

## 训练方法与场景

训练集支持五种训练方法，适用场景和最低数据量要求不同：

-   **SFT**（监督微调）：指令微调，使模型学会解决特定任务。建议数据量上千条。全部站点可用。
-   **DPO**（直接偏好优化）：偏好对齐训练。建议数据量上百条。
-   **CPT**（持续预训练）：领域知识注入。建议数据量至少 5000 万 Token。
-   **RL**（强化学习）：通过奖励信号优化策略，提升模型的推理与决策能力。训练方式与数据规格参见[强化学习](../fine-tuning/rl-overview/rl-training-overview.md#67zv6p8npzi5k)。
-   **OPD**（蒸馏训练）：在线策略蒸馏，让学生模型在自身采样轨迹上对齐教师模型。训练方式与数据规格参见[OPD 蒸馏训练](../fine-tuning/opd-overview/opd-training-overview.md#opd-data-code)。

所有训练集创建提交后均为立即发布，不再支持先存为草稿；历史创建的草稿版本仍可在线编辑或删除。RL 与 OPD 的数据量建议见对应训练专篇。

| 训练方法 | 用途 | 推荐数据量 | 站点可用性 |
| --- | --- | --- | --- |
| SFT | 监督微调（指令微调） | 上千条 | 全部站点 |
| DPO | 直接偏好优化（偏好对齐） | 上百条 | 北京地域 |
| CPT | 持续预训练（领域知识） | 5000万 Token | 北京地域 |
| RL | 强化学习（奖励信号优化） | \- | 北京地域 |
| OPD | 蒸馏训练（在线策略蒸馏） | \- | 北京地域 |

<a id="导入方式"></a>

<a id="h2-sec-compare-import"></a>

## 导入方式

控制台创建表单提供**三种导入方式**（本地上传、从 OSS 导入、日志回流），另有 API 上传作为独立通道（不在创建表单中提供）。适用场景和前置条件如下：

-   **本地上传**：无前置条件，直接上传本地文件，适合小批量数据。
-   **从 OSS 导入**：需在目标 Bucket 添加标签 `bailian-datahub-access=read`，适合大批量数据。评测集不支持此方式。
-   **日志回流**：从 SLS 推理日志自动提取训练数据，需授权服务关联角色，形成推理→数据→微调增强回路。
-   **API 上传**（独立通道，不在创建表单中提供）：通过百炼 API 以编程方式上传数据文件，适合需要自动化集成的场景。详见[使用 API 或命令行进行模型调优](../fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)。

日志回流的完整限制（30 天范围、10 万条上限、API Key/模型筛选）与授权要求见[日志回流](../model-training/model-data-overview/model-log-backflow.md)专篇。

导入数据自动启用 OSS 服务端加密（SSE-OSS，AES256）。日志回流可用。完整受限项见数据集概述。

| 导入方式 | 前置条件 | 适用场景 | 评测集支持 |
| --- | --- | --- | --- |
| 本地上传 | 无 | 小批量数据 | 支持 |
| OSS 导入 | Bucket 标签 bailian-datahub-access=read | 大批量数据 | 不支持 |
| 日志回流 | 授权 + API Key/模型筛选 | 从推理日志构建训练数据 | 支持（仅文本生成 prompt&completion 格式） |

> **警告**
>
> 日志回流需先授权服务关联角色，完整限制与操作细节见[日志回流](../model-training/model-data-overview/model-log-backflow.md)专篇。

<a id="数据准备"></a>

<a id="aebd25a7f1g2v"></a>

## 数据准备

准备高质量数据是模型调优效果的关键。各训练方式（SFT/DPO/CPT 文本生成）的推荐数据量详见[调优数据上传规则](../fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md#ao7nn4pajyv00)。

视觉理解和图生视频训练集暂无官方推荐数据量，建议根据实际场景准备充足样本。

<a id="数据格式与模板"></a>

<a id="h3-dp-format"></a>

### 数据格式与模板

各训练场景（SFT 文本/视觉理解（图/视频→文本）、DPO、CPT、评测集）的数据文件格式规格详见[调优数据上传规则](../fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md#w80m77fe66000)。

建议在**数据管理**创建数据集页面下载对应场景的数据模板，按模板结构准备数据可避免导入失败。评测集支持**文本生成（prompt&completion）**单轮格式与**文本生成（ChatML-messages）**多轮对话格式，多模态场景（视觉理解、文生图片、图生图片、图生视频）的评测集为 Zip 压缩包格式，详细字段规格与示例见[调优数据上传规则-评测集格式](../fine-tuning/fine-tune-text-generation-model/text-generation-tuning-data-upload-rules.md#sec-eval-set)。

数据多样性和扩充策略请参考[模型调优](../fine-tuning/fine-tune-text-generation-model/model-training-overview.md)文档。评测集应准备一份数据不重叠的独立集合，用于客观评估模型泛化能力。

<a id="创建数据集"></a>

<a id="ff93391793hx6"></a>

## 创建数据集

创建数据集前需满足以下前提条件：已开通百炼服务；OSS 导入需在目标 Bucket 添加标签 `bailian-datahub-access=read`；日志回流需授权服务关联角色。

在**[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)** > **数据集**列表页，点击**创建数据集**进入独立创建页面，按以下步骤操作：

1.  填写数据集名称（最长50字符）和描述（最长200字符，可选）。
2.  选择数据集类型：**训练集**或**评测集**（创建后不可变更）。
3.  选择训练场景：**训练集**支持文本生成、视觉理解、图生视频（首帧）、图生视频（首尾帧）、文生图片、图生图片、模型决策；**评测集**在此选择样本格式或场景——**文本生成（ChatML-messages）**（多轮对话）、**文本生成（prompt&completion）**（单轮），或**视觉理解**、**文生图片**、**图生图片**、**图生视频（首帧）**、**图生视频（首尾帧）**等多模态场景（切换场景时数据格式说明与样例下载联动变化）。
4.  选择训练方法：SFT、DPO、CPT、RL、OPD（仅训练集需要，评测集无此配置）。
5.  选择数据格式：**Jsonl 格式**或**Excel 格式**。评测集的文件类型随样本格式确定：ChatML-messages 支持 jsonl、xls、xlsx（单文件最大 200 MB），prompt&completion 仅支持 xls、xlsx（单文件最大 20 MB）；多模态场景为 Zip 压缩包（单文件最大 2 GB，包内根目录为 data.jsonl，图片、视频文件可位于子目录）。创建页面提供对应格式的样例模板下载。
6.  选择存储位置：**平台 OSS 存储**（免费，无数据量上限）或**云存储挂载**（评测集不可用）。
7.  选择导入方式并上传数据：**本地上传**、**从 OSS 导入**、**日志回流**（详见下方分 Tab 说明）。API 上传为独立通道，不在控制台创建表单中提供，具体操作请参见[使用 API 或命令行进行模型调优](../fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md#60fd163503rmt)。
8.  点击**确认**后数据集立即发布，完成创建。

三种导入方式的操作在不同 Tab 中进行，各 Tab 的字段和操作不同。SFT 文本生成和 DPO 文本生成训练集支持同时上传多个文件。

| 参数 | 说明 | 是否必填 | 取值说明 |
| --- | --- | --- | --- |
| 数据集名称 | 数据集标识 | true | 最长50字符，中文/英文/数字/下划线/连字符/点 |
| 数据集描述 | 数据集说明 |  | 最长200字符 |
| 数据集类型 | 训练集或评测集，创建后不可变更 | true | 训练集/评测集 |
| 训练场景 | 数据适用的训练场景 | true | 文本生成/视觉理解/图生视频(首帧)/图生视频(首尾帧)/文生图片/图生图片/模型决策 (评测集可选除模型决策外的上述场景，文本生成按样本格式区分) |
| 训练方法 | 训练算法类型 | true | SFT/DPO/CPT/RL/OPD |
| 数据格式 | 数据文件的格式 | true | Jsonl格式/Excel格式；评测集为 文本生成（ChatML-messages）/文本生成（prompt&completion）两种样本格式，或多模态场景的 Zip 压缩包 |
| 存储位置 | 数据集存储方式 | true | 平台OSS存储/云存储挂载 |
| 导入方式 | 数据导入来源 | true | 本地上传/从 OSS 导入/日志回流（表单选项）；API 上传为独立通道，不在创建表单中提供 |

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1219935871/p1091636.png)

<a id="sec-tabs"></a>

<a id="本地上传"></a>

<a id="本地上传-h4"></a>

#### 本地上传

点击**上传文件**选择本地数据文件，SFT 文本生成和 DPO 文本生成支持多文件上传。文件格式需符合场景要求（详见**数据准备**章节），导入数据自动启用 SSE-OSS 加密。

<a id="从-oss-导入"></a>

<a id="从-oss-导入-h4"></a>

#### 从 OSS 导入

在目标 Bucket 添加标签 `bailian-datahub-access=read` 后，选择 Bucket 并指定数据文件路径。适合大批量数据导入，评测集不支持此方式。

<a id="日志回流"></a>

<a id="日志回流-h4"></a>

#### 日志回流

需先授权服务关联角色。选择 API Key 和模型，筛选最近 30 天内的推理日志（单次上限 10 万条），系统自动从日志提取训练数据，形成推理→数据→微调增强回路。完整操作细节请参考日志回流专篇。

<a id="版本管理"></a>

<a id="h2-sec-add-version"></a>

## 版本管理

同一数据集可有多个独立版本，版本号自动递增。在数据集详情页点击**新增版本**可创建新版本。

新增版本采用新建模式，需重新导入全部数据，不再支持基于上一版本数据增量修改的继承模式。

-   **新建模式**：重新导入全部数据，适合大规模更新。

历史创建的草稿状态数据集版本可用于[数据清洗或增强](../model-training/model-data-overview/data-processing.md)，提升数据质量后再发布。

<a id="数据集管理"></a>

<a id="0c640e2d9d9ax"></a>

## 数据集管理

在**[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data)** > **数据集**列表页可查看所有数据集。列表展示以下 9 列：数据集名称、类型、最新版本、数据量、导入状态、发布状态、存储位置、导入方式和操作（新增版本/发布/删除）。支持按存储位置和导入方式筛选。导入中的数据集每 5 秒自动刷新状态，无需手动刷新。导入状态和发布状态为两个独立列，分别反映数据导入进度和数据集是否已发布。

<a id="发布与删除"></a>

<a id="h3-mg-pubdel"></a>

### 发布与删除

**发布**操作不可逆，发布后的版本不可再编辑。已发布版本的**删除**同样不可逆，仅历史创建的草稿版本可删除；删除整个数据集会移除其下所有版本，操作均不可恢复，请谨慎执行。

<a id="编辑与导出"></a>

<a id="h3-mg-editexp"></a>

### 编辑与导出

只有历史创建的草稿版本可在线编辑（可编辑 Prompt/Completion 内容），新建数据集提交即发布、不再产生草稿版本；已发布版本编辑功能不可用。导出数据集时各类型格式不同：SFT 训练集导出为 jsonl，视觉理解训练集导出为 zip，评测集导出为 xlsx，不支持导出空数据集。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1219935871/p1091637.png)

> **重要**
>
> 发布和删除操作均不可逆。已发布版本不可再编辑，仅历史创建的草稿版本可删除，请谨慎执行。

<a id="计费说明"></a>

<a id="455a13b29bjth"></a>

## 计费说明

数据管理功能本身免费，但数据集存储和下游资源会产生费用，具体以百炼计费页面为准。

-   **平台 OSS 存储**：费用以百炼计费页面为准。
-   **云存储挂载**：费用归属用户自有 OSS 账单。
-   **日志回流**：产生的 SLS 费用归属 SLS 产品账单。

建议在使用前查阅百炼计费文档了解最新价格。

<a id="下一步"></a>

<a id="h2-sec-next-steps"></a>

## 下一步

数据集创建并发布后，可用于以下下游场景：

-   训练集发布后用于[模型调优](../fine-tuning/fine-tune-text-generation-model/model-training-overview.md)（SFT/DPO/CPT/RL/OPD）。
-   评测集发布后用于[模型评测](model-evaluation-overview.md)。
-   已发布数据集（含历史创建的草稿版本）均可用于[数据清洗或增强](../model-training/model-data-overview/data-processing.md)。

如需了解[日志回流](../model-training/model-data-overview/model-log-backflow.md)的完整操作细节（授权流程、筛选逻辑），请参考日志回流专篇。

数据集 CRUD 当前仅支持控制台操作；模型调优 API 可通过 training\_file\_ids 参数引用已发布的训练集 ID。
