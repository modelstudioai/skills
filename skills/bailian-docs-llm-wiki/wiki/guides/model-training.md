# model training

模型训练是百炼平台的核心能力之一，涵盖训练数据准备、模型微调、模型导入与管理等完整生命周期。本文档面向开发者，系统梳理当前平台支持的训练模型类型、关键参数配置、控制台操作方式，以及地域、格式、权限等方面的限制与注意事项。

## 支持的模型与功能

百炼平台支持两类模型接入训练流程：  
- **调优模型**：在平台内完成监督微调（SFT）、直接偏好优化（DPO）或持续预训练（CPT）的模型，支持千问3、千问2.5系列及对应多模态版本（如千问3-VL），详见[我的模型](../../raw/model-user-guide/model-training/my-model-center.md)；  
- **导入模型**：从OSS导入的LoRA或全参微调模型，仅限华北2（北京）地域，且需满足rank（8/16/32/64）、词汇表一致性、chat_template未修改、视觉模型VIT冻结等硬性约束 [原文标题](../../raw/model-user-guide/model-training/my-model-center.md)。  

训练数据来源支持三类：  
- 手动上传的SFT-文本生成训练集（ChatML格式）；  
- 通过[日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)从SLS推理日志生成的结构化训练集（支持SFT/DPO/CPT）；  
- 经[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)处理后的高质量训练集。  
> **注意**：文档1明确指出数据清洗/增强**暂不支持SFT-图片理解训练集和DPO-文本生成训练集**，但文档3的日志回流功能明确支持DPO训练方式。二者存在覆盖范围矛盾，实际使用中DPO训练集应优先通过日志回流创建，而非数据流处理。

## 关键参数

| 参数类别 | 参数名 | 说明 | 约束 |
|----------|--------|------|------|
| **数据格式** | 训练集格式 | 必须为ChatML格式的JSONL文件，每行一个`{"messages": [...]}`对象 | 不支持其他格式（如纯文本、Alpaca等）；[SFT-ChatML格式示例.jsonl](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241014/utjdbx/SFT-ChatML%E6%A0%BC%E5%BC%8F%E7%A4%BA%E4%BE%8B.jsonl) |
| **数据规模** | 最小样本量 | 构建有效SFT训练集通常需≥1000条样本 | 样本过少将显著降低微调效果 [原文标题](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) |
| **日志回流** | 单次上限 | 每次日志回流任务最多处理10万条日志 | 可多次回流至同一数据集不同版本以突破总量限制 [原文标题](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) |
| **LoRA导入** | rank值 | LoRA适配器权重的rank必须为8、16、32或64之一，且所有层保持一致 | rank不合规将导致校验失败（错误码`AvailableModelFileNotFound`） |

## 使用方式

1. **准备训练数据**：  
   - 上传原始训练集至[数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data) → **数据集** Tab → **创建数据集**；  
   - 或通过[日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)自动构建（需先开通SLS审计日志与推理日志）；  
   - 或对已有训练集执行[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)，需在**数据流** Tab搭建清洗→增强流水线（注意：API暂不可用，仅支持控制台操作）。  

2. **启动模型训练**：  
   - 进入[模型调优](https://bailian.console.aliyun.com/model/tuning)页面，选择训练集、基础模型、训练方式（SFT/DPO/CPT）及超参后提交任务；  
   - 训练完成后模型自动进入[我的模型](https://bailian.console.aliyun.com/model/custom)列表，状态为“创建成功”。  

3. **管理已训练模型**：  
   - 在“我的模型”页面可执行部署、删除操作；  
   - **增量训练**仅对平台内调优模型开放，OSS导入模型不支持此功能；  
   - 部署后调用需使用业务空间专属API-KEY，且**仅支持DashScope协议，不支持OpenAI兼容方式** [原文标题](../../raw/model-user-guide/model-training/my-model-center.md)。

## 限制和注意事项

- **地域限制**：数据清洗/增强、日志回流、模型导入均**仅限华北2（北京）地域**；新加坡仅支持日志回流，不支持模型导入（文档2中新加坡模型列表为空）；  
- **格式强约束**：所有训练集必须为ChatML格式JSONL；非文本类数据（法律文件、医学记录、方言、用户评论等）**不建议**进行数据清洗/增强 [原文标题](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)；  
- **权限与授权**：  
  - OSS导入需为主账号或具备`ram:CreateServiceLinkedRole`权限的子账号完成服务关联角色授权；  
  - 日志回流需分别授权`AliyunServiceRoleForSFMAccessSLS`（SLS访问）、`AliyunServiceRoleForAccessCusOss`与`AliyunServiceRoleForSFMDataHubOSSImport`（OSS挂载时）；  
- **版本与存储**：  
  - 数据清洗/增强、日志回流均生成**新版本**，不覆盖原数据集；  
  - OSS挂载的数据集**不支持“新增版本”操作**，追加数据必须通过“导入数据”页完成；  
- > **注意**：文档1声明“阿里云百炼目前暂未提供可用的API进行数据处理”，而文档3、4均未提及API支持状态。当前所有数据流、日志回流、模型导入操作均**仅限控制台**，无公开API可用。

## 来源文档

- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)


