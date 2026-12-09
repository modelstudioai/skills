# model training

百炼平台的模型训练（Model Training）模块覆盖从数据准备到模型管理的完整流程，包括数据集管理、数据清洗与增强、日志回流以及调优/导入模型的统一管理。开发者可通过控制台完成训练集构建、质量优化和模型导入部署，形成"数据→训练→推理"的闭环工作流。

## 核心功能概览

| 功能模块 | 用途 | 入口 |
|---------|------|------|
| [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) | 训练集与评测集的创建、版本管理、发布 | 控制台 · 数据管理 |
| [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) | 通过可视化数据流对训练集进行清洗和增广 | 数据管理 · 数据流 Tab |
| [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) | 将 SLS 推理日志转化为结构化训练/评测数据集 | 模型监控 / 数据管理 |
| [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) | 管理调优模型和 OSS 导入模型，支持部署推理 | 控制台 · 我的模型 |

## 数据管理

数据管理是训练集和评测集的统一管理中心，提供**数据集**和**数据流**两个 Tab：

- **数据集 Tab**：列表展示所有数据集的名称、类型、最新版本、数据量、导入状态、发布状态等，支持创建数据集、新增版本、发布和删除操作。
- **数据流 Tab**：用于搭建可视化数据处理流程（清洗/增强）。

数据集分为两类：
- **训练集**：用于模型调优（SFT/DPO）
- **评测集**：用于模型评测

详细操作参见 [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)。

## 数据清洗与增强

### 适用场景

在模型调优前，对低质量或数据量不足的训练集进行预处理。构建有效的 SFT 训练集通常需要 **1000+ 样本**。

> **注意**：数据处理仅适用于**华北2（北京）**地域，且仅支持 **SFT-文本生成训练集**（ChatML 格式），不支持图片理解训练集和 DPO 训练集。法律文件、医学记录、文学作品等专业领域数据不建议使用自动清洗。

### 数据清洗算子

平台提供十种清洗操作，包括：
- **特殊内容移除**：剔除 URL、特殊字符等
- **敏感信息打码**：识别并脱敏敏感信息
- **文章相似度去重**
- **敏感词过滤**
- **毒性消除**

每个数据清洗节点建议只开启一个算子，便于检测和纠正错误。算子按编排顺序依次执行，可通过拖拽调整顺序。

### 数据增强场景

| 场景 | 说明 |
|------|------|
| 数据增强-通用 | 基于 Few-Shot 策略，调用千问-Max 生成新数据 |
| 数据增强-文本分类 | 针对分类任务优化 |
| 数据增强-文本抽取 | 针对抽取任务优化 |
| 数据增强-文本创作 | 针对创作任务优化 |

关键参数：
- **指令生成依赖样本数**：须小于输入数据量
- **过滤相似度阈值**：控制生成数据与原始数据的差异度
- **生成样本数**：期望增广的数据条数

### 使用方式

1. 在数据管理页面创建数据流（或使用预置模板）
2. 在画布中编排节点：开始 → 数据清洗 → 数据增强 → 结束
3. 发布数据流后，创建数据流任务并选择目标训练集
4. 任务完成后自动生成训练集新版本（不覆盖原数据）

> **注意**：数据处理目前**不提供 API**，仅支持控制台操作。任务执行期间不支持手动终止。

详见 [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)。

## 日志回流

将线上推理日志（SLS）转化为可用于微调或评测的结构化 JSONL 数据集，实现生产数据到训练数据的闭环。

### 支持范围

- **训练集**：文本生成 + SFT
- **评测集**：文本生成 [prompt](prompt.md)&completion 格式
- **可用地域**：华北2（北京）、新加坡
- **单次上限**：10 万条（可多次回流累积，总量不受此限制）

### 前置条件

需按序完成以下授权和开通：

1. 授权 SLS 服务关联角色（`AliyunServiceRoleForSFMAccessSLS`）
2. 开通 SLS 日志服务
3. 开启审计日志（推理日志的前置依赖）
4. 开启推理日志

若选择 OSS 挂载存储，还需额外授权 `AliyunServiceRoleForAccessCusOss` 和 `AliyunServiceRoleForSFMDataHubOSSImport`。

### 存储方式对比

| 维度 | 平台存储 | OSS 挂载 |
|------|---------|----------|
| 额外授权 | 无 | 需两个服务关联角色 |
| 新增版本 | 支持 | 不支持，需通过导入数据页追加 |
| 自动发布 | 导入完成后自动发布 | 不自动发布 |
| 评测集支持 | 支持 | 不支持 |

### 关键参数

| 参数 | 约束 |
|------|------|
| 时间范围 | 最近 30 天，精确到时分秒 |
| API Key 过滤 | 全部 / 其他（排除已列出 Key）/ 指定 Key（多选） |
| 模型选择 | 最多 10 个 |
| 数据集名称 | 最大 50 字符，创建后不可修改 |

> **注意**：存储方式、数据类型和训练方式在创建后均不可更改。关闭日志后已有数据不可复原，推理日志开启后 SLS 持续产生费用。

详见 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)。

## 我的模型：导入与管理

### 支持的导入模型（华北2-北京）

| 系列 | 模型 |
|------|------|
| 千问3 | 32B、14B、8B、4B-Instruct-2507 |
| 千问3-VL | 8B-Instruct |
| 千问2.5 | 72B/32B/14B/7B-Instruct |
| 千问2.5-VL | 72B/7B-Instruct |

支持 LoRA 微调和全参微调模型的导入（全参微调属白名单功能）。

### LoRA 模型文件要求

必需文件：
- `adapter_model.safetensors`（适配器权重）
- `adapter_config.json`（含 rank、alpha 等参数）
- `config.json`（基础模型配置）

**训练参数约束**：
- rank 必须为 8、16、32 或 64，且所有 LoRA 层一致
- 词汇表不可修改（须与基础模型完全一致）
- chat_template 不可修改
- 视觉模型须冻结 VIT（适配器中不能包含 `visual` 开头的参数键）

### OSS 导入前置步骤

1. 完成服务关联角色授权（`AliyunServiceRoleForSFMDataHubOSSImport`）
2. 为目标 Bucket 添加标签 `bailian-datahub-access=read`
3. 模型文件放在 Bucket **子目录**下（不支持根目录）

Bucket 限制：不支持归档/冷归档/深度冷归档存储类型；加密仅支持 SSE-OSS，不支持 SSE-KMS。

### 模型状态流转

`创建中` → `创建成功`（可部署） / `创建失败`

创建成功后若 OSS 源文件变更 → `已失效`（需重新导入）

### 调用限制

- 模型须部署后才能推理，仅支持 API 调用
- 调优模型只能使用所在业务空间的 API-KEY，仅支持 DashScope 方式调用
- 不支持 OpenAI 兼容方式调用
- 建议显式配置推理超参（`presence_penalty`、`frequency_penalty`、`repetition_penalty`），与线下微调设置保持一致

详见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)。

## 限制与注意事项汇总

1. **地域限制**：数据清洗/增强仅限华北2（北京）；日志回流限华北2（北京）和新加坡；模型导入的地域支持以控制台实际显示为准。
2. **API 缺失**：数据处理和模型导入均不支持 API/命令行，仅控制台操作。
3. **数据格式**：数据处理仅支持 ChatML 格式的 SFT-文本生成训练集。
4. **版本管理**：清洗/增强后自动生成新版本，不覆盖原数据；使用前注意区分版本。
5. **费用提醒**：推理日志开启后 SLS 持续计费，不再需要时应及时关闭（先关推理日志，再关审计日志）。

## 来源文档

- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) · [官网](https://help.aliyun.com/zh/model-studio/data-processing)
- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/model-data-overview)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) · [官网](https://help.aliyun.com/zh/model-studio/my-model-center)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log-backflow)


