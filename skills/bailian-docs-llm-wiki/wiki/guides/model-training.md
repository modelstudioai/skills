# model training

百炼平台的模型训练相关能力覆盖训练数据准备与模型资产管理两个环节：通过**数据管理**统一管理训练集/评测集，通过**日志回流**将线上推理日志转为训练数据，通过**数据流**做数据清洗与增强，通过**我的模型**管理调优产出模型和从 OSS 导入的微调模型。本页汇总各功能的支持范围、关键参数、操作路径与限制，供开发者在搭建微调链路时快速查阅。具体的调优任务配置与部署调用请参见对应的模型调优、部署运维文档。

## 功能范围与支持对象

| 功能 | 支持对象 | 可用地域 | API 支持 |
| --- | --- | --- | --- |
| 数据集管理 | 训练集、评测集；版本管理、发布、删除 | 控制台业务空间 | 见训练集与评测集文档 |
| 日志回流 | 训练集（文本生成 + SFT）、评测集（文本生成 [prompt](prompt.md)&completion） | 华北2（北京）、新加坡 | 控制台操作 |
| 数据清洗/增强 | 仅 SFT-文本生成训练集（ChatML 格式） | 仅华北2（北京） | 暂未提供 API |
| 我的模型 | 调优模型；OSS 导入的 LoRA / 全参微调模型 | 华北2（北京）为主 | 导入不支持 API/命令行 |

数据管理的整体入口与列表字段说明见 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)，页面顶部包含**数据集**与**数据流**两个 Tab。

**支持导入的基座模型（华北2 北京）**：千问3-32B / 14B / 8B / 4B-Instruct-2507、千问3-VL-8B-Instruct、千问2.5-72B / 32B / 14B / 7B-Instruct、千问2.5-VL-72B / 7B-Instruct。全参微调模型导入属白名单功能，需联系客户经理开通。完整清单与状态说明见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

> **注意**：[我的模型](../../raw/model-user-guide/model-training/my-model-center.md) 中新加坡地域的支持模型表格为空（"-"），但同文档的 Bucket 字段说明又指出新加坡地域可展示国内所有地域及新加坡地域的 Bucket。新加坡是否可实际导入模型请以控制台界面实际显示为准。

## 关键参数

### 日志回流表单

参数存在前置依赖，建议自上而下按序填写：API Key 过滤依赖时间范围，模型选择依赖时间范围与 API Key。

| 参数 | 必填 | 取值与约束 |
| --- | --- | --- |
| 回流位置 | 是 | 平台存储（默认）/ OSS 挂载；评测集禁用 OSS 挂载；创建后不可改 |
| 数据集名称 | 是 | 中英文、数字、下划线、斜杠、连字符，≤50 字符；创建后不可改 |
| 数据集描述 | 否 | ≤200 字符 |
| 类型与格式 | 是 | 训练集 / 评测集；创建后不可改 |
| 训练场景 | 是 | 当前仅文本生成（仅训练集显示） |
| 训练方式 | 是 | 仅 SFT；创建后锁定 |
| 时间范围 | 是 | 最近 30 天（含当天），精确到时分秒 |
| API Key 过滤 | 是 | 全部 / 其他（排除已列出 Key，含已删除 Key 与其他工作空间日志）/ 指定 Key 多选 |
| 模型选择 | 是 | 最多 10 个，能力不匹配的模型置灰 |
| OSS 数据路径 | 是 | 仅 OSS 挂载模式；Bucket 须同 Region |

联动重置规则：修改时间范围会重置 API Key（回到"全部"）并清空模型选择；修改数据类型、训练场景或训练方式会重置存储位置与导入方式。单次回流上限 **10 万条**，超出部分不回流，预估过多时"确定"按钮禁用。预估值为近似估算，与实际条数存在差异属正常。参数细节见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

### 数据增强节点

- **场景选择**：数据增强-通用 / 文本分类 / 文本抽取 / 文本创作。后三者为场景优化版本，在各自场景效果优于通用。
- **生成模型**：固定使用 `千问-Max`，暂不支持切换。
- **指令生成依赖样本数**：须小于当前节点输入的数据量，否则保持默认。
- **过滤相似度阈值**、**生成样本数**：一般保持默认。
- **Prompt 配置**：默认 Few-Shot 模板，含 `${few_shot_examples}` 占位符。

数据清洗节点输出变量 `dataSetCount` 表示结果中 messages 的数量，可用于**条件判断**节点（例如 `dataSetCount <= 10` 时才走增强分支）。算子包括特殊内容移除、敏感信息打码、文章相似度去重、敏感词过滤、毒性消除等，执行顺序按拖拽编排顺序生效。详见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

> **注意**：[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) 中"清洗算子"参数描述为"支持单选"，但同文档的操作步骤与执行过程示例又展示了在同一节点开启多个算子（敏感信息打码 + 敏感词过滤）并给出"建议每个节点只开启一个算子"的建议。以控制台实际可勾选行为为准，工程上建议每个清洗节点只启用一个算子以便定位问题。

### 模型导入表单与 LoRA 约束

| 字段 | 约束 |
| --- | --- |
| 模型名称 | 必填，≤50 字符 |
| 基础模型 | 必填，须与 LoRA 训练基座一致 |
| 训练方式 | 必填，选项随基础模型渲染，默认选中第一项 |
| 导入来源 | 只读，仅"从 OSS 导入" |
| Bucket | 仅列出已打 `bailian-datahub-access=read` 标签且当前地域支持的 Bucket |
| 模型目录 | 必须为子目录，不支持 Bucket 根目录 |
| 模型加密 | 只读，平台强制 SSE-OSS（AES256，OSS 完全托管密钥） |

LoRA 文件硬性约束（提交前系统自动校验，失败阻断提交）：

- 必需文件：`adapter_model.safetensors`、`adapter_config.json`、`config.json`，且直接放在所选子目录下。
- `rank` ∈ {8, 16, 32, 64}，且同一模型所有 LoRA 层 rank 一致。
- 词汇表不可修改（不得新增 token）。
- `chat_template` 不可修改（位于 `config.json` 或 `tokenizer_config.json`）。
- 视觉语言模型必须冻结 VIT：适配器中不得含 `visual` 开头的参数键。可用 `safetensors.safe_open` 遍历 key 自检，仅含 `lora_A`/`lora_B` 类键即可导入。

校验失败常见错误码 `AvailableModelFileNotFound`，表示文件格式或完整性不合规，单纯重传无法解决。

## 使用方式

### 1. 日志回流：从推理日志构造训练集

1. 确认 Region 为华北2（北京）或新加坡，在**模型监控**页完成授权：先审计日志（授权 `AliyunServiceRoleForSFMAccessSLS` → 开通 SLS → 创建并开启审计日志，LogStore 就绪轮询最多 60 秒），再推理日志（同样三步）。
2. 选择入口：模型监控列表页顶部**日志回流**；模型监控详情页时间选择器区域（自动预填时间范围、API Key、模型，模型不可改）；数据管理页新建数据集时导入方式选**日志回流**。
3. 按序填写表单，核对预估条数后提交。
4. 在数据管理列表页查看导入状态、数据量、存储位置；失败可查看具体原因。平台存储在导入完成后**自动发布版本**。
5. 追加数据：平台存储可用详情页**新增版本**或**导入数据**页；OSS 挂载只能用**导入数据**页（该入口额外支持按工作空间过滤）。

推荐分批次增量回流（按时段、按模型分别执行），单次 ≤10 万条，多次回流到同一数据集的不同版本，累计总量不受 10 万条限制。

### 2. 数据流：清洗 + 增强

1. 数据管理 → **数据流** Tab → 创建数据流，进入画布（未发布前为**草稿**，退出自动保存）。也可直接使用**数据流模板**。
2. 编排：`开始 → 数据清洗（开启敏感信息打码）→ 数据增强（通用场景）→ 结束`。开始节点的 `对话文本` 参数与清洗节点的 `dataSetCount` 均不可自定义。先清洗后增强，保证增广基于干净数据。
3. 单击**发布**。再次编辑会回到草稿状态；未发布的数据流无法创建任务。
4. **任务列表** → 创建任务 → 选择已发布数据流 → 填任务名称 → 在数据来源级联选择器中选训练集及版本 → 创建完成后自动执行。
5. 刷新查看处理状态：处理中 / 已完成 / 处理失败。完成后单击**执行过程**查看各节点中间结果与耗时。
6. 处理结果自动生成训练集**新版本**（如 V1 → V2），独立保存不覆盖原数据，使用时注意区分版本。

构建有效 SFT 训练集通常需要 1000+ 样本，可据此判断是否需要增强。

### 3. 从 OSS 导入模型

1. 首次导入先完成 OSS 服务关联角色授权（`AliyunServiceRoleForSFMDataHubOSSImport`，Service Name `datahub.sfm.aliyuncs.com`），并为目标 Bucket 添加 `bailian-datahub-access=read` 标签。
2. 子账号需主账号先授予 `ram:CreateServiceLinkedRole`（Condition 限定 `ram:ServiceName = datahub.sfm.aliyuncs.com`）的自定义策略，再回到导入页授权。
3. 将 checkpoint 文件上传至 Bucket 子目录（LoRA 通常有 `best_model_checkpoint` 与 `last_model_checkpoint`，择一导入；全参微调文件与开源模型保持一致）。
4. 我的模型 → **导入模型** → 填名称、选基础模型与训练方式 → 选 Bucket 与模型目录 → 通过自动校验后确定。
5. 状态流转：创建中 → 创建成功（可部署）/ 创建失败；创建成功后 OSS 源文件变更则转为**已失效**，需重新导入。列表存在创建中模型时每 3 秒静默刷新，属正常行为。
6. 创建成功后单击**部署**，部署完成后**仅支持 API 调用**。

## 限制与注意事项

**地域与格式**
- 数据清洗/增强仅华北2（北京）可用；日志回流仅华北2（北京）与新加坡可用，其他 Region 不显示入口。
- 数据处理仅支持 SFT-文本生成训练集（ChatML），不支持 SFT-图片理解训练集、DPO-文本生成训练集及非 ChatML 格式。
- 法律文件、医学记录、文学作品、方言汇总、用户评论、技术手册等数据不适合自动清洗与增强，建议跳过。

**不可逆与不可改**
- 日志回流的存储方式、数据类型、训练方式、数据集名称创建后均不可更改。
- 日志开启顺序：先审计日志再推理日志；关闭必须反序。关闭后已有日志数据不可复原，且推理日志开启期间 SLS 持续产生存储与读写费用，不用时应及时关闭。
- 数据流任务执行期间不支持手动终止；任务删除后执行过程不可找回。
- 我的模型删除仅删除百炼侧记录，不影响 OSS 源文件；已部署模型须先下线或删除部署；创建中状态不可删除；量化模型须到模型压缩界面删除；不支持批量删除/部署。

**存储与权限**
- 平台存储 vs OSS 挂载：OSS 挂载需额外授权 `AliyunServiceRoleForAccessCusOss` 与 `AliyunServiceRoleForSFMDataHubOSSImport`，不支持新增版本、不支持评测集、不自动发布，但可在 Bucket 中直接管理 JSONL 文件。
- 模型导入的 Bucket 不支持归档/冷归档/深度冷归档存储类型，不支持 SSE-KMS 等非 OSS 完全托管加密，不支持根目录文件；支持私有 Bucket 与任意大小模型文件（导入后使用百炼免费存储空间）。
- 报错 `10041495` 通常为主账号未开通 OSS，需主账号先开通后重试授权。

**调用与效果对齐**
- 从 OSS 导入的模型**不支持增量训练**（按钮置灰）。
- 百炼调优后的模型部署成功后，只能使用其所在业务空间的 API-KEY 调用，且仅支持 DashScope 方式，**不支持 OpenAI 兼容方式**。
- 调用时显式配置 `presence_penalty`、`frequency_penalty`、`repetition_penalty` 等推理超参，并与线下微调时的设置保持一致，否则可能出现与本地 vLLM / SGLang 推理效果不一致的情况。

> **注意**：[日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) 的详情页说明中，"平台存储"被表述为"平台存储（OSS 导入）"并展示"OSS 导入地址"，与表单中"平台存储 / OSS 挂载"的二分命名不完全一致。理解上应以表单选项为准：平台存储由平台托管并自动发布版本，OSS 挂载指向用户自有 Bucket。

> **注意**：[数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) 未标注地域限制，但其下属的数据清洗/增强与日志回流均有明确地域约束。跨地域规划训练链路时，需先确认目标地域是否具备完整的数据处理能力。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)


