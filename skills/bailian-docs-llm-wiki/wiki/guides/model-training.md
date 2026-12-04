# model training

百炼平台的模型训练（model training）围绕"数据准备 → 模型调优 → 模型管理与部署"的链路展开，本文汇总训练前的数据侧能力与训练后的模型管理能力。核心包括：训练集/评测集的统一管理、基于数据流的清洗与增强、SLS 推理日志回流生成数据集，以及调优模型和 OSS 导入模型的集中管理。模型调优本身的执行流程不在本文范围内，请参见控制台的模型调优文档。

## 整体流程

1. **准备数据**：在[数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)中创建训练集（用于调优）或评测集（用于评测），支持版本管理与发布。
2. **提升数据质量**（可选）：通过数据流对 SFT 训练集做清洗和增强；或通过日志回流将线上推理日志转化为训练数据。
3. **执行调优**：使用高质量训练集进行模型调优（SFT / DPO 等）。
4. **管理与部署**：在"我的模型"中管理调优产出或从 OSS 导入的微调模型，部署后通过 API 调用。

## 数据管理

数据管理对业务空间下所有大模型相关数据集进行统一管理，控制台入口为 `bailian.console.aliyun.com/cn-beijing/model/data`，包含两个 Tab：

- **数据集**：列表展示名称、类型、最新版本、数据量、导入状态、发布状态、存储位置、导入方式等；支持创建数据集、新增版本、发布和删除。
- **数据流**：可视化画布搭建数据清洗/增强流程。

数据集分为两类：

| 类型 | 用途 |
| --- | --- |
| 训练集 | 模型调优（SFT、DPO 等） |
| 评测集 | 模型评测 |

详见 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)。

## 数据清洗与增强

数据处理通过模型算子对训练集进行清洗和增强，目标是获得更高质量的 SFT 训练数据（有效 SFT 训练集通常需要 1000+ 样本）。完整操作见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

### 支持范围与限制

- 仅支持 **SFT-文本生成训练集**（ChatML 格式 JSONL），不支持 SFT-图片理解训练集和 DPO-文本生成训练集。
- 仅在**华北2（北京）**地域可用。
- **暂无 API**，只能通过控制台操作。
- 法律文件、医学记录、文学作品、方言汇总、技术手册等专业性强的数据不适合自动清洗增强，建议跳过。

### 数据流节点

| 节点 | 说明 |
| --- | --- |
| 开始 / 结束 | 每个数据流必须各含一个；开始节点预设 `对话文本` 输入参数，不可自定义 |
| 数据清洗 | 支持特殊内容移除、敏感信息打码、文章相似度去重、敏感词过滤、毒性消除等十种算子；可拖拽调整执行顺序，建议每节点只开启一个算子便于排错；输出 `dataSetCount`（messages 数量） |
| 数据增强 | 场景分通用 / 文本分类 / 文本抽取 / 文本创作；基于 Few-Shot 策略请求千问-Max 生成新数据（不可选模型） |
| 条件判断 | 支持且/或条件，按 `dataSetCount` 等字段分支路由 |

### 关键参数（数据增强-通用）

| 参数 | 说明 |
| --- | --- |
| 指令生成依赖样本数 | 须小于当前节点输入的数据量，否则保持默认 |
| 过滤相似度阈值 | 控制生成数据的去重严格程度，一般保持默认 |
| 生成样本数 | 本节点需要生成的数据量 |
| Prompt 配置 | 可使用平台默认模板，支持自定义 |

### 使用方式

1. 在数据流页签创建数据流，拖入节点并连线（推荐先清洗后增强），点击**发布**。也可直接使用预置的**数据流模板**。
2. 在**任务列表**中基于已发布的数据流创建任务，选择目标训练集及版本，任务自动执行。
3. 处理完成后系统自动生成训练集的**新版本**，独立保存，不覆盖原数据。使用时注意区分版本，并建议人工抽查清洗结果。

注意：任务执行期间不支持手动终止；高峰时段需排队；删除任务后执行过程不可找回。

## 日志回流

日志回流将 SLS（日志服务）中的推理日志格式化后生成结构化数据集（JSONL），可直接用于微调或评测，也可继续做数据清洗。详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

### 支持范围

- **训练集**：仅文本生成 + SFT。
- **评测集**：文本生成 [prompt](prompt.md)&completion 格式。
- 仅在**华北2（北京）**和**新加坡** Region 可用。
- 单次回流上限 **10 万条**（非数据集总量上限，可多次回流到不同版本累积数据）。

### 前置授权

使用前需在模型监控页面完成六项开通/授权（审计日志与推理日志各三项），且**必须先开审计日志再开推理日志**；关闭时反序操作。涉及的服务关联角色：

| 角色 | 用途 |
| --- | --- |
| AliyunServiceRoleForSFMAccessSLS | 访问 SLS 日志数据 |
| AliyunServiceRoleForAccessCusOss | OSS 写入（仅 OSS 挂载模式） |
| AliyunServiceRoleForSFMDataHubOSSImport | DataHub 导入（仅 OSS 挂载模式） |

> **注意**：关闭日志后已有数据不可复原；推理日志开启后 SLS 持续产生存储和读写费用，不再需要时应及时关闭。

### 关键参数

| 参数 | 约束 |
| --- | --- |
| 回流位置 | 平台存储（默认）或 OSS 挂载；评测集禁用 OSS 挂载；创建后不可更改 |
| 时间范围 | 最近 30 天（含当天），精确到时分秒；修改会重置 API Key 和模型选择 |
| API Key 过滤 | 全部 / 其他（排除已列出 Key，含已删除 Key 和其他工作空间的日志）/ 多选具体 Key |
| 模型选择 | 最多 10 个 |
| 数据集名称 | 最大 50 字符，创建后不可修改，建议 `功能场景_模型名_时间` 格式 |

表单存在联动重置规则，建议严格按从上到下顺序填写。预估数据量为近似值，与实际回流条数可能略有差异。

### 存储方式对比

| 维度 | 平台存储 | OSS 挂载 |
| --- | --- | --- |
| 额外授权 | 无 | 需两个服务关联角色 + 数据访问协议 |
| 新增版本 | 支持 | 不支持，需通过导入数据页追加 |
| 评测集 | 支持 | 不支持 |
| 自动发布 | 导入完成后自动发布 | 不自动发布 |

最佳实践：分批次按时段/模型回流，优选表现良好的模型和业务高峰时段数据，逐步积累高质量训练集。

## 我的模型：调优与导入模型管理

"我的模型"页面统一管理百炼调优产出的模型和从 OSS 导入的微调模型（LoRA / 全参），支持云端部署提供推理服务。详见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

### 支持导入的模型（华北2·北京）

千问3-32B / 14B / 8B / 4B-Instruct-2507、千问3-VL-8B-Instruct、千问2.5-72B / 32B / 14B / 7B-Instruct、千问2.5-VL-72B / 7B-Instruct。新加坡地域暂无支持列表，以界面实际显示为准。全参微调模型导入属白名单功能，需联系客户经理开通。

### LoRA 模型文件要求

必需文件（直接放在 Bucket 子目录下，不支持根目录）：

- `adapter_model.safetensors`（适配器权重）
- `adapter_config.json`（rank、alpha 等配置）
- `config.json`（基础模型配置）

训练参数硬约束：

| 约束 | 要求 |
| --- | --- |
| rank | 必须为 8 / 16 / 32 / 64 之一，且所有 LoRA 层一致 |
| 词汇表 | 不可添加 token 或修改，须与基座完全一致 |
| chat_template | 不可修改，须与基座默认配置一致 |
| 视觉模型 | 必须冻结 VIT；适配器含 `visual` 开头权重则无法导入 |

选中目录后系统自动校验，失败会阻断提交（常见错误码 `AvailableModelFileNotFound`）。原文提供了检查 safetensors 结构的 Python 脚本，可用于导入前自查 VIT 是否冻结。

### OSS 授权要点

- 首次导入需授权服务关联角色 `AliyunServiceRoleForSFMDataHubOSSImport`，并为目标 Bucket 添加标签 `bailian-datahub-access=read`（未打标签的 Bucket 在下拉中不可选）。
- 子账号需主账号先授予 `ram:CreateServiceLinkedRole` 权限（Condition 限定 `ram:ServiceName=datahub.sfm.aliyuncs.com`）。
- Bucket 存储类型不支持归档/冷归档/深度冷归档；加密仅支持 SSE-OSS，不支持 SSE-KMS。
- 报错 `10041495` 通常是主账号未开通 OSS 服务。

### 模型状态与操作

状态：**创建中**（列表每 3 秒静默刷新，属正常行为）→ **创建成功**（可部署）/ **创建失败**（悬停查看错误码与文件路径）；创建成功后 OSS 源文件变更会变为**已失效**，需重新导入。

- **部署**：仅创建成功状态可用。
- **增量训练**：OSS 导入的模型不支持。
- **删除**：仅删除百炼侧记录，不影响 OSS 源文件；已部署模型须先下线部署；不支持批量操作。

### 调用限制

- 模型须部署成功后才能调用，且**仅支持 API 调用**。
- 只能使用模型所在业务空间的 API-KEY，**仅支持 DashScope 方式，不支持 OpenAI 兼容方式**。
- 调用时显式配置 `presence_penalty`、`frequency_penalty`、`repetition_penalty` 等推理超参，并与线下微调时的设置保持一致，否则效果可能与本地 vLLM/SGLang 推理不一致。

## 限制与注意事项汇总

- **地域限制**：数据清洗/增强仅北京；日志回流限北京和新加坡；OSS 导入模型的 Bucket 地域按当前 Region 过滤（北京：国内所有地域；新加坡：国内所有地域及新加坡）。
- **API 覆盖**：数据处理和模型导入均不支持 API/命令行，只能控制台操作。
- **不可逆配置**：日志回流的存储方式、数据类型、训练方式创建后锁定；数据流任务执行中不可终止。
- **版本意识**：数据处理和日志回流均生成新版本而非覆盖，微调和评测时务必确认所用版本。
- **数据质量**：自动清洗可能破坏专业领域数据的完整性与真实性，处理后建议人工检查。

> **注意**：各能力的地域覆盖不一致——[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)明确仅适用于华北2（北京），而日志回流额外支持新加坡。在新加坡 Region 通过日志回流产出的训练集无法直接使用数据处理功能，需自行保证数据质量或切换到北京地域处理。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)


