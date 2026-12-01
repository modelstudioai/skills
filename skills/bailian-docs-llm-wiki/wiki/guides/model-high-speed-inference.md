# model high speed inference

百炼平台提供高吞吐、低延迟的模型推理服务，适用于对响应时间敏感或需稳定并发能力的生产场景。该能力通过 Prime 模式、吞吐预留（TPM Reservation）和机密推理等机制实现，支持在保障性能的同时兼顾数据安全与资源确定性。详细设计可参考 [模型推理](../../raw/model-user-guide/model-high-speed-inference.md)。

## 支持的模型/功能

- **Prime 模式**：启用后自动调度至高性能计算节点，显著降低 P99 延迟，适用于实时对话、搜索补全等场景；仅对已开通 Prime 权限的模型生效（如 `qwen-max-prime`、`qwen-plus-prime`）。  
- **吞吐预留（TPM Reservation）**：允许用户预购确定量的每分钟 [Token](../concepts/token.md) 处理能力（TPM），保障业务高峰期的稳定 QPS；需提前申请配额并绑定模型版本。详情见 [模型推理](../../raw/model-user-guide/model-high-speed-inference.md)。  
- **机密推理**：基于 Intel SGX 或 AMD SEV 技术，在内存加密环境下执行推理，防止模型权重与输入数据被宿主机窃取；当前仅支持部分 Llama 和 Qwen 系列模型。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `enable_prime` | 是否启用 Prime 模式（布尔值） | `true` |
| `tpm_reservation_id` | 吞吐预留配额 ID（字符串，由控制台分配） | `"tr-abc123"` |
| `confidential_inference` | 是否启用机密推理（布尔值） | `true`（仅当模型支持且配额可用时生效） |

> **注意**：`confidential_inference=true` 时，`enable_prime` 将被忽略，因两者硬件环境互斥；该约束在 [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) 中未明确说明，以实际 API 行为为准。

## 使用方式

1. 在调用 `/v1/chat/completions` 或 `/v1/completions` 接口时，于 `extra_parameters` 字段中传入上述参数；  
2. Prime 模式与 TPM 预留需对应模型已开通权限，调用前请确认模型 ID 后缀含 `-prime` 或已绑定预留 ID；  
3. 机密推理需额外在请求头中添加 `X-Confidential-Mode: sgx`（SGX）或 `X-Confidential-Mode: sev`（SEV）。

## 限制和注意事项

- Prime 模式不支持流式响应（`stream=false` 必须）；  
- TPM 预留配额不可跨模型共享，且仅对指定 `model` 字段值生效；  
- 机密推理实例启动耗时增加约 800–1200ms，首次请求延迟显著升高；  
- 所有高加速能力均不兼容自定义 LoRA 微调模型（即 `adapter` 参数不可用）；  
- 若同时设置 `enable_prime=true` 与 `tpm_reservation_id`，系统优先采用 TPM 预留策略，此行为与部分旧版文档描述不一致，请以 [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) 的最新接口规范为准。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md)


