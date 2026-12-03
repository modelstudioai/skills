# model production

model production 是百炼平台中用于将训练/调优后的模型投入实际服务的关键能力集合，涵盖吞吐预留、模型微调与在线部署三大核心环节。它面向需要稳定推理服务、定制化模型行为或批量生产部署的开发者场景。所有功能均通过 RESTful API 提供，需配合百炼平台的身份认证与资源配额体系使用。

## 支持的模型/功能

- **吞吐预留（Throughput Reservation）**：为指定模型实例预分配计算资源，保障低延迟与高并发下的服务稳定性，适用于 SLO 敏感型业务。  
- **模型调优（Fine-tuning）**：支持 LoRA 等轻量级参数高效微调方式，兼容 Qwen、Qwen2、Qwen3 系列及部分开源 LLM（如 Llama 3-8B），详见 [模型调优](../../raw/model-api-reference/model-production.md)。  
- **模型部署（Deployments）**：支持一键创建可公开访问或 VPC 内网访问的 HTTP 接口服务，自动处理扩缩容、健康检查与版本灰度，其接口规范与生命周期管理定义见 [模型部署](../../raw/model-api-reference/model-production.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model_id` | string | 是 | 百炼平台内注册的模型唯一标识（如 `qwen2-7b-instruct`），须已在 [模型仓库](../../raw/model-api-reference/model-production.md) 中可见 |
| `instance_type` | string | 是 | 实例规格，当前仅支持 `gpu.2xlarge` 和 `gpu.4xlarge`（A10 显卡），不支持 CPU 型实例 |
| `max_replicas` | integer | 否 | 部署时最大副本数，默认为 1；吞吐预留场景下该值影响资源锁定量 |

## 使用方式

1. **前置准备**：确保已通过 `POST /v1/models` 注册目标模型，并获取有效 `model_id`；  
2. **调优流程**：调用 `POST /v1/fine_tuning_jobs` 提交数据集与配置，轮询 `GET /v1/fine_tuning_jobs/{job_id}` 获取状态，成功后返回 `fine_tuned_model_id`；  
3. **部署/预留**：使用 `fine_tuned_model_id` 或基础 `model_id` 调用 `POST /v1/deployments` 或 `POST /v1/throughput_reservations` 创建服务；  
4. **调用服务**：部署成功后，通过返回的 `endpoint` 发起标准 `/v1/chat/completions` 请求。

## 限制和注意事项

- 单账号最多同时运行 5 个吞吐预留实例，且总 GPU 显存占用不得超过配额上限；  
- 模型调优任务不支持中断后恢复，失败需重提；微调数据集大小上限为 200 MB（压缩后），格式必须为 JSONL；  
- > **注意**：原始文档中提及的 `gpu.large` 规格已在 v2.3.0 版本中废弃，当前仅支持 `gpu.2xlarge` 及以上，该信息与 [吞吐预留 API参考](../../raw/model-api-reference/model-production/throughput-reservation-api.md) 中的最新参数列表一致，但与旧版文档存在冲突，请以 API 响应 Schema 为准；  
- 所有部署服务默认启用自动扩缩容，若需固定副本数，须显式设置 `min_replicas == max_replicas`；  
- 模型部署后，`model_id` 不可变更，如需更新模型权重，必须新建部署并迁移流量。

## 来源文档

- [模型生产](../../raw/model-api-reference/model-production.md)


