# model high speed inference

百炼平台提供多种面向高吞吐、低延迟场景的模型推理加速方案，包括 Prime 模式（轻量级提速）、吞吐预留（专属容量保障）、独占算力部署（物理隔离）及批量/机密等专项推理模式。所有方案均基于标准 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，无需修改业务代码即可接入。

## 支持的模型/功能

- **Prime 模式**：专为输出速度敏感场景优化，TPS 提升至标准 API 的 1.5~2 倍，适用于 AI 编程助手、Agent 多步推理、实时对话等。支持文本生成模型（如 `glm-5.2-fast-preview`、`glm-5.3-prime`）和视频生成模型（如 `wan3.0-video-prime`），能力与原版模型完全一致，仅推理链路优化。详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。
- **吞吐预留（TPM Reservation）**：为指定模型锁定专属推理容量，确保高峰期不受公共限流影响。支持**标准模式**（TPS 与标准 API 相同）和**高速模式**（TPS 提升 1.5~2 倍）。华北2（北京）和新加坡地域均支持 Qwen3.8-Max、Qwen3.7-Plus、GLM-5.2、DeepSeek-v4-Pro 等主流模型，但 GLM-5.3 在两地均不支持高速模式（见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) 表格对比）。
- **独占算力部署（DTU/MU）**：提供物理隔离的 GPU 资源，DTU 按输入/输出 TPM 计费（新模型首选），MU 按模型单元数量计费（旧模型沿用）。支持基础模型与 LoRA 微调模型，性能指标（如最长上下文、限流）可自定义。> **注意**：文档 11 中 DTU 价格表存在多行重复规格（如 `qwen3.7-plus-2026-05-26` 四次列出相同 `Fast` 规格），实际价格应以控制台实时展示为准，该表格可能未及时更新。
- **其他加速方案**：批量推理（异步处理，成本降 50%，适合评测/标注）；智能路由（自动匹配最优模型，按效果或成本优先）；机密推理（TEE 硬件加密，保障数据隐私）。

## 关键参数

- **TPS/TPM 单位**：1 kTPM = 1,000 Tokens/分钟；吞吐预留与 DTU 均按此单位购买容量。
- **容量配置**：
  - 吞吐预留：输入起步 200 kTPM（步长 10），输出起步 20 kTPM（步长 1）；需结合[长输入阶梯系数](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)与缓存折算系数估算实际消耗。
  - DTU：按基准 TPM 的整数倍购买，各模型有固定基准值（如 `qwen3.8-flash` Efficient 规格基准输入 580,000 TPM）。
- **溢出策略**：吞吐预留支持 `自动溢出`（默认，超量转按量计费）或 `仅使用预留容量`（超量返回 429 错误）。
- **计费粒度**：所有高速方案均按 token 精确计费（最小 1 token），但吞吐预留与 DTU 预付费按容量×时长结算，不依赖实际用量。

## 使用方式

- **Prime 模式**：直接将 `model` 参数设为 Prime 模型 ID（如 `glm-5.2-fast-preview`），使用标准兼容域名（如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`），无需额外参数。
- **吞吐预留**：创建后获取专属 `model code`，在请求中替换 `model` 参数即可。支持 OpenAI Chat、Anthropic Messages、OpenAI Responses 三种协议，但 Responses 协议不消耗预留容量（见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md) 说明）。
- **独占算力部署（DTU/MU）**：通过控制台或 API 创建专属服务，获取 `deployed_model` ID 作为 `model` 参数调用。API 示例见 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。
- **验证是否生效**：检查响应头或 JSON 字段：Prime 模式无特殊字段；吞吐预留响应含 `service_tier`（`ptu_fast` 表示命中高速预留）和 `provisioned_tokens`（折算后消耗量）；DTU/MU 部署响应中 `model` 字段即为部署的 `deployed_model` ID。

## 限制和注意事项

- **地域与协议限制**：Prime 模式仅支持华北2（北京）和新加坡；智能路由仅支持 `maas.aliyuncs.com` 域名，不支持 `dashscope.aliyuncs.com`；吞吐预留的 Responses 协议不消耗预留容量。
- **模型兼容性**：Prime 模式与吞吐预留高速模式均要求模型本身支持高速推理，部分模型（如 GLM-5.3）在吞吐预留中仅支持标准模式（见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) 表格）；Token 按量部署仅支持 LoRA 微调模型，且一个月不使用将自动释放。
- **容量估算陷阱**：吞吐预留的 TPM 容量计算器按原始 token 估算，未包含长输入阶梯放大效应。若输入普遍 >32K，需在建议值基础上手动上浮（见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)）。
- **计费与退订**：吞吐预留与 DTU/MU 预付费购买后即全额扣费，与是否调用无关；首月内退订按日单价 1.2 倍计费；Prime 模式与 Token 按量部署严格按 token 用量计费。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)


