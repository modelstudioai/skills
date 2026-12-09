# model training

百炼平台的模型训练（model training）能力围绕**数据准备 → 模型调优 → 模型管理与部署**展开。本文汇总训练数据的统一管理、清洗增强、线上日志回流，以及调优/导入模型的托管与调用方式，帮助开发者快速搭建可用的微调链路。具体的调优任务配置请参见模型调优相关文档，本页聚焦其上下游的数据与模型管理环节。

## 整体流程

1. **准备数据**：在[数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)中创建训练集（SFT / DPO），支持版本管理与发布。
2. **提升数据质量**：通过数据流做清洗与增强，或从线上推理日志回流真实业务数据。
3. **执行调优**：使用训练集发起模型调优任务。
4. **管理与部署**：在「我的模型」中查看调优产物或导入外部微调模型，部署后通过 API 调用。

## 数据管理

数据管理对业务空间下所有数据集做统一管理，控制台提供两个 Tab：

| Tab | 用途 |
| --- | --- |
| 数据集 | 列表展示名称、类型、最新版本、数据量、导入状态、发布状态、存储位置、导入方式；支持创建数据集、新增版本、发布、删除 |
| 数据流 | 可视化画布搭建数据清洗 / 增强流程 |

数据集分为两类：**训练集**（用于模型调优）和**评测集**（用于模型评测）。训练集具备版本管理能力，处理后的数据会生成新版本而非覆盖原数据，使用时注意区分版本号。详见 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)。

## 数据清洗与增强

高质量训练集显著提升微调效果，构建有效的 SFT 训练集通常需要 **1000+ 样本**。数据流通过节点编排完成处理，典型链路为 `开始 → 数据清洗 → 数据增强 → 结束`（先清洗再增强，保证增广基于干净数据）。

### 支持范围

- 仅支持 **SFT-文本生成训练集**（ChatML 格式 JSONL）。
- **不支持** SFT-图片理解训练集、DPO-文本生成训练集，也不支持 ChatML 以外的格式。
- 法律文件、医学记录、文学作品、方言汇总、用户评论、技术手册等数据不适合清洗增强，建议跳过。

### 节点与关键参数

| 节点 | 说明 | 关键参数 |
| --- | --- | --- |
| 开始 / 结束 | 每个数据流必须各含一个；开始节点输入固定为 `对话文本`，结束节点输出处理后训练集并自动生成新版本 | 均不支持自定义变量 |
| 数据清洗 | 修正规范性、合规性、一致性与重复问题，已支持特殊内容移除、敏感信息打码、文章相似度去重、敏感词过滤、毒性消除等十种算子 | 算子可拖拽排序，按编排顺序依次执行；输出附带 `dataSetCount`（结果中 messages 数量） |
| 条件判断 | 按条件选择后续链路，支持且/或组合，多条件自上而下执行 | 可对 `dataSetCount` 判断，如 ≤10 时才走增强分支 |
| 数据增强 | 从种子池随机采样拼接到 Prompt，请求 `千问-Max`（不可换模型）以 Few-Shot 生成新数据 | 场景选择（通用 / 文本分类 / 文本抽取 / 文本创作）、指令生成依赖样本数（须小于输入数据量）、过滤相似度阈值、生成样本数、Prompt 配置 |

场景化增强（分类/抽取/创作）在各自场景下效果优于「数据增强-通用」。建议每个清洗节点只开启一个算子，便于定位问题。

### 使用方式

1. 数据管理 → 数据流 → **创建数据流**，拖入节点连线，单击右上角**发布**（未发布的数据流无法创建任务）。也可直接使用预置**数据流模板**。
2. 切到**任务列表**，选择目标数据流 → 填写任务名称 → 在数据来源中选择训练集及版本 → **创建完成**后自动执行。
3. 刷新查看处理状态：`处理中` / `已完成` / `处理失败`。完成后在**执行过程**中查看各节点中间结果与耗时。

完整步骤见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

> **注意**：数据处理目前**没有可用 API**，只能在控制台操作；任务执行期间**不支持手动终止**；删除任务后执行过程不可恢复。此外该功能仅适用于华北2（北京）地域。

## 日志回流

日志回流把 SLS 中的推理日志转换为结构化 JSONL 数据集，直接用于微调或评测，产出的是格式化数据而非原始日志副本。

### 支持范围与限制

- 训练集：训练场景仅**文本生成**，训练方式仅 **SFT**。
- 评测集：文本生成 [prompt](prompt.md)&completion 格式。
- 单次回流上限 **10 万条**；这是单次上限而非数据集总量上限，可多次回流到同一数据集的不同版本累积数据。
- 时间范围为最近 30 天（含当天），精确到时分秒。

### 前置授权

必须先开审计日志、再开推理日志（关闭时反序），共六个条件全部满足才可使用：授权 `AliyunServiceRoleForSFMAccessSLS` → 开通 SLS → 创建并开启日志（LogStore 就绪最多轮询 60 秒）。选择 OSS 挂载时还需一键授权 `AliyunServiceRoleForAccessCusOss` 与 `AliyunServiceRoleForSFMDataHubOSSImport`。

> **注意**：推理日志开启后 SLS 会持续产生存储与读写费用，不再需要时应及时关闭；关闭日志后已有数据不可复原。

### 关键参数

| 参数 | 取值要点 |
| --- | --- |
| 回流位置 | 平台存储（默认）/ OSS 挂载；评测集禁用 OSS 挂载；**创建后不可更改** |
| 数据集名称 | 最大 50 字符，建议 `功能场景_模型名_时间`；创建后不可修改 |
| 类型与格式 / 训练方式 | 训练集或评测集、SFT；创建后锁定 |
| 时间范围 | 修改会重置 API Key（回到「全部」）与模型选择 |
| API Key 过滤 | 全部 / 其他（排除已列出 Key，含已删除 Key 及其他工作空间日志）/ 指定 Key 多选 |
| 模型选择 | 最多 10 个，能力不匹配的模型置灰 |
| OSS 数据路径 | Bucket 须与当前 Region 一致 |

三个入口：模型监控列表页、模型监控详情页（自动预填时间范围/API Key/模型且模型不可改）、数据管理新建数据集时选择「日志回流」导入方式。预估条数为近似值，与实际结果略有差异属正常。

### 存储方式差异

| 维度 | 平台存储 | OSS 挂载 |
| --- | --- | --- |
| 额外授权 | 无 | 需两个服务关联角色 + 数据访问协议 |
| 新增版本 | 支持 | 不支持，需走「导入数据」页追加 |
| 评测集 | 支持 | 不支持 |
| 自动发布 | 导入完成自动发布版本 | 不自动发布 |

推荐分批次增量回流（按时段或模型分别执行），优先选取表现良好的模型与业务高峰时段数据。详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

> **注意**：地域支持在各文档中口径不一致——[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) 声明仅华北2（北京）可用，而 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) 支持华北2（北京）与新加坡。请以控制台实际显示的入口为准。

## 我的模型：调优产物与导入模型

「我的模型」统一管理百炼调优产出的模型和从 OSS 导入的外部微调模型（限 LoRA 微调与全参微调，**全参微调导入为白名单功能**，需联系客户经理开通）。

### 支持导入的模型（华北2·北京）

千问3-32B / 14B / 8B / 4B-Instruct-2507、千问3-VL-8B-Instruct、千问2.5-72B / 32B / 14B / 7B-Instruct、千问2.5-VL-72B / 7B-Instruct。新加坡地域暂无可导入模型列表，以界面实际显示为准。

### LoRA 文件要求与训练约束

目录中必须包含 `adapter_model.safetensors`、`adapter_config.json`、`config.json`，选中目录后系统自动校验，失败会阻断提交（常见错误码 `AvailableModelFileNotFound`）。

- **rank** 必须为 8 / 16 / 32 / 64 之一，且同一模型所有 LoRA 层 rank 一致。
- **词汇表不可修改**：新增 token 或改动原始词表的模型无法导入。
- **chat_template 不可修改**：须与基础模型默认配置一致（位于 `config.json` 或 `tokenizer_config.json`）。
- **视觉模型须冻结 VIT**：适配器中若含 `visual` 开头的权重键则无法导入，可用 `safetensors.safe_open` 遍历 keys 自检。

LoRA 训练通常产出 `best_model_checkpoint` 与 `last_model_checkpoint`，按需选择其一导入；全参微调所需文件与开源模型保持一致。

### OSS 导入前置条件

1. 完成服务关联角色授权（子账号需主账号先授予 `ram:CreateServiceLinkedRole`，Condition 限定 `ram:ServiceName = datahub.sfm.aliyuncs.com`）。
2. 为目标 Bucket 添加标签 `bailian-datahub-access=read`，未打标签的 Bucket 在下拉中不可选。
3. 文件必须放在 **子目录**，不支持 Bucket 根目录。
4. Bucket 存储类型不支持归档/冷归档/深度冷归档；服务端加密仅支持 OSS 完全托管，不支持 SSE-KMS。
5. 报错 `10041495` 通常是主账号尚未开通 OSS。

导入表单关键字段：模型名称（≤50 字符）、基础模型（须与训练基座一致）、训练方式、Bucket、模型目录；模型加密由平台强制开启 SSE-OSS（AES256）。导入后使用百炼提供的免费存储空间，支持任意大小模型文件。

### 状态与操作

状态流转：`创建中` → `创建成功`（可部署）/ `创建失败`（悬停查看错误码与 `oss://bucket/path`）；创建成功后源文件变更则变为 `已失效`，需重新导入。列表存在创建中模型时每 3 秒静默刷新，属正常行为。

- **部署**：仅创建成功状态可用。
- **增量训练**：OSS 导入的模型不支持。
- **删除**：创建中不可删除；已部署模型须先下线或删除部署；量化模型需在模型压缩界面删除。删除仅清理百炼侧记录，不影响 OSS 源文件与调优任务记录。
- 所有操作按单模型进行，不支持批量。

### 调用限制

模型必须部署成功后才能推理，且**只能通过 API 调用**：

- 只能使用模型所在业务空间的 API-KEY。
- 目前仅支持 **DashScope** 方式，**不支持 OpenAI 兼容方式**。
- 显式配置 `presence_penalty`、`frequency_penalty`、`repetition_penalty` 等超参，并与线下微调时的推理设置保持一致，否则效果可能与本地 vLLM / SGLang 不一致。

更多细节见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 限制速查

| 环节 | 主要限制 |
| --- | --- |
| 数据处理 | 仅 SFT-文本生成 + ChatML；无 API；任务不可中途终止；仅北京地域 |
| 日志回流 | 仅 SFT 文本生成 / 评测集 [prompt](prompt.md)&completion；单次 ≤10 万条；最近 30 天；存储方式与训练方式创建后不可改 |
| 模型导入 | 仅控制台操作，无 API/命令行；仅 OSS 导入；全参微调需白名单；rank/词表/chat_template/VIT 约束 |
| 模型调用 | 需先部署；仅 DashScope；仅本业务空间 API-KEY |

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)


