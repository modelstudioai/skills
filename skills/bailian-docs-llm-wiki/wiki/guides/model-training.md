# model training

百炼平台的 model training 功能涵盖从数据准备、清洗增强、日志回流到模型调优与导入的全链路能力，支持 SFT、DPO、CPT 等主流微调范式。所有训练任务均基于结构化数据集（JSONL 格式）驱动，并与数据管理、模型监控等模块深度集成，确保训练数据可追溯、可复现、可迭代。

## 支持的模型与功能

- **支持的微调方式**：SFT（监督微调）、DPO（直接偏好优化）、CPT（持续预训练）。其中，[数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md) 仅支持 SFT-文本生成训练集（ChatML 格式），不支持 SFT-图片理解或 DPO 训练集；而 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) 同时支持 SFT、DPO 和 CPT 场景的训练集构建。
- **支持的模型类型**：
  - 调优模型：千问3系列（32B/14B/8B/4B-Instruct-2507）、千问3-VL（8B-Instruct）、千问2.5系列（72B/32B/14B/7B-Instruct）、千问2.5-VL（72B/7B-Instruct）等，详见 [我的模型](../../raw/model-user-guide/model-training/my-model-center.md) 文档；
  - 导入模型：LoRA 微调模型（需满足 rank=8/16/32/64、词汇表与 chat_template 未修改、VIT 冻结等约束）及白名单开放的全参微调模型。
- **核心数据功能**：
  - 数据管理：统一维护训练集与评测集，支持版本管理、发布与删除；
  - 数据清洗与增强：通过可视化数据流对训练集执行敏感信息打码、去重、毒性消除、Few-Shot 增广等操作；
  - 日志回流：将 SLS 推理日志自动转化为结构化 JSONL 数据集，支持增量追加与多版本积累。

> **注意**：文档 2 明确指出“数据处理暂不支持 SFT-图片理解训练集和 DPO-文本生成训练集”，但文档 3 明确说明日志回流“支持创建训练集：训练方式支持 SFT、DPO 和 CPT”。二者覆盖范围不同——前者指**人工构建的数据集的后处理能力**，后者指**日志自动生成的数据集的原始产出能力**，无实质矛盾，但需在使用时严格区分适用阶段。

## 关键参数

| 参数类别 | 参数名 | 说明 | 约束 |
|----------|--------|------|------|
| **数据集** | 数据集名称/描述 | 用于标识数据用途，建议采用 `功能场景_模型名_时间` 格式 | 名称 ≤50 字符，描述 ≤200 字符 |
| **日志回流** | 回流位置 | 平台存储（默认）或 OSS 挂载 | 创建后不可更改；评测集不支持 OSS 挂载 |
| | 时间范围 | 最近 30 天（含当天），精确到秒 | 修改后联动重置 API Key 与模型选择 |
| | API Key 过滤 | 全部 / 其他 / 多选具体 Key | “其他”包含已删除 Key 或跨工作空间日志 |
| | 单次上限 | 10 万条 | 超出部分不回流；总量无限制，支持多版本追加 |
| **LoRA 导入** | rank | LoRA 层秩值 | 必须为 8、16、32 或 64，且全层一致 |
| | 词汇表与 chat_template | 基础模型一致性校验项 | 训练中不得新增 token 或修改 chat_template，否则校验失败 |

## 使用方式

1. **准备数据集**：
   - 上传原始训练集（SFT-ChatML 格式 JSONL）至 [数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data) → **数据集** Tab；
   - 或通过 [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md) 自动构建：在 [模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry) 页面开启审计日志与推理日志（华北2/新加坡 Region），配置时间范围、API Key、模型后提交回流任务；
2. **清洗与增强（可选）**：
   - 在 [数据管理](https://bailian.console.aliyun.com/cn-beijing/model/data?tab=data_flow) → **数据流** Tab 创建数据流，依次连接「开始→数据清洗→数据增强→结束」节点；
   - 清洗节点启用「敏感信息打码」等算子；增强节点选择「数据增强-通用」或场景专用模式；
   - 启动数据流任务，系统将为原数据集生成新版本（如 V1 → V2），**不覆盖原始数据**；
3. **启动模型调优**：
   - 在模型调优页面选择基础模型、训练方式（SFT/DPO/CPT）、训练集与评测集（若需验证），配置超参后提交；
4. **导入外部模型（LoRA/全参）**：
   - 在 [我的模型](https://bailian.console.aliyun.com/model/custom) → **导入模型**，完成 OSS 授权与 Bucket 标签（`bailian-datahub-access=read`）；
   - 选择含 `adapter_model.safetensors`、`adapter_config.json`、`config.json` 的子目录，系统自动校验文件完整性与训练约束。

> **注意**：文档 2 明确声明“阿里云百炼目前暂未提供可用的API进行数据处理”，而文档 4 同样指出“导入模型不支持通过API或命令行操作”。当前所有数据流与模型导入操作**仅限控制台交互**，无公开 SDK 或 REST API 支持。

## 限制和注意事项

- **地域限制**：数据清洗与增强、日志回流功能**仅在华北2（北京）地域可用**（文档 2、3 均明确标注）；新加坡仅支持日志回流，不支持数据清洗增强；千问2.5/VL 系列模型在新加坡 Region 尚未开放（文档 4 表格显示为空）。
- **格式强约束**：
  - SFT 训练集必须为 ChatML 格式 JSONL（每行一个 `{ "messages": [...] }` 对象），非 ChatML 格式无法被数据清洗/增强或日志回流识别；
  - LoRA 模型导入要求 `adapter_model.safetensors` 中**不能包含 `visual.*` 类参数键**（即 VIT 必须冻结），否则校验失败（文档 4 提供 Python 脚本用于本地预检）。
- **版本与覆盖**：
  - 数据清洗/增强、日志回流均**自动生成新版本**，不会覆盖原数据集（文档 2、3 均强调）；
  - OSS 挂载数据集**不支持「新增版本」弹窗操作**，只能通过「导入数据」页追加（文档 3）；
- **授权与依赖**：
  - 日志回流需**先开通审计日志，再开通推理日志**，关闭顺序相反（文档 3）；
  - OSS 导入需主账号或具备 `ram:CreateServiceLinkedRole` 权限的子账号完成服务关联角色授权，并为目标 Bucket 添加 `bailian-datahub-access=read` 标签（文档 4）；
- **性能与容量**：
  - 单次日志回流上限 10 万条，但可通过多次回流同一数据集的不同版本突破总量限制（文档 3）；
  - 构建有效 SFT 训练集通常需 ≥1000 条高质量样本（文档 2）；
  - 数据流任务执行期间**不支持手动终止**（文档 2）。

## 来源文档

- [数据管理](../../raw/model-user-guide/model-training/model-data-overview.md)
- [数据清洗或增强](../../raw/model-user-guide/model-training/model-data-overview/data-processing.md)
- [日志回流](../../raw/model-user-guide/model-training/model-data-overview/model-log-backflow.md)
- [我的模型](../../raw/model-user-guide/model-training/my-model-center.md)


