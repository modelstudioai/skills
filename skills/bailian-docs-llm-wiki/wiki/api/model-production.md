# model production

model production 是百炼平台中用于将训练/调优后的模型投入实际服务的关键能力集合，涵盖吞吐预留、模型微调与在线部署三大核心环节。它面向需要稳定推理服务、定制化模型行为或规模化部署的开发者场景，提供统一 API 接口与资源管理机制。所有功能均通过 RESTful API 调用，需配合百炼平台身份认证与项目上下文使用。

## 支持的模型/功能

- **吞吐预留（Throughput Reservation）**：为指定模型实例预分配 GPU 算力资源，保障低延迟与高并发下的服务稳定性，适用于 SLO 敏感型业务。  
- **模型调优（Fine-tuning）**：支持 LoRA 等轻量级参数高效微调方式，兼容 Qwen 系列、Qwen2、Qwen2.5 及部分开源 LLM（如 Llama 3-8B），详见 [模型调优](../../raw/model-api-reference/model-production/fine-tuning-jobs-api.md)。  
- **模型部署（Deployments）**：将微调后或基础模型发布为可调用的 HTTP 接口服务，支持自动扩缩容、灰度发布与版本管理；当前仅支持 `qwen-max`、`qwen-plus`、`qwen-turbo` 及已成功完成调优任务的自定义模型，具体约束见 [模型部署](../../raw/model-api-reference/model-production/deployments-api.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型标识符，须为平台支持的模型 ID 或已完成 `succeeded` 状态的 fine-tuning job ID（格式如 `ftjob-xxx`） |
| `throughput` | string | 否 | 吞吐规格，取值范围：`1x`（默认）、`2x`、`4x`；仅在创建 deployment 或 reservation 时生效，详见 [吞吐预留 API参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) |
| `max_tokens` | integer | 否 | 部署服务级默认最大生成长度，上限 8192；若未设置，继承模型原生限制 |

> **注意**：`model` 参数在调优任务创建时接受 `qwen-turbo` 等基础模型名，但在部署时若引用调优模型，必须使用 `ftjob-xxx` ID —— 直接传入原始模型名将导致 404 错误，该行为与 [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) 文档描述一致，但与旧版文档中“支持模型名别名”的说明存在冲突，请以本条为准。

## 使用方式

1. **调优模型**：先调用 `/v1/fine_tuning/jobs` 创建任务，上传数据集并指定 `model=qwen-turbo`；等待状态变为 `succeeded` 后获取 `id` 字段值。  
2. **预留吞吐（可选）**：调用 `/v1/throughput_reservations` 为后续部署预占资源，需指定 `model` 和 `throughput`。  
3. **部署服务**：调用 `/v1/deployments`，`model` 填写上一步的 `ftjob-xxx` 或基础模型 ID，`throughput` 可复用已预留规格或单独指定。

## 限制和注意事项

- 单个百炼项目下，最多同时存在 5 个 active deployment；吞吐预留总数不超过 10 个。  
- 调优任务不支持中断后恢复，失败任务需重新提交；其输出模型仅可在同一项目内部署，不可跨项目复用。  
- 所有 deployment 默认启用自动扩缩容，但最小副本数固定为 1，无法设为 0；缩容至 1 后若持续无请求，实例将在 15 分钟后自动释放（此行为与 [模型部署](../../raw/model-api-reference/model-production/deployments-api.md) 中“永久驻留”的旧描述矛盾，应以当前运行时逻辑为准）。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md)


