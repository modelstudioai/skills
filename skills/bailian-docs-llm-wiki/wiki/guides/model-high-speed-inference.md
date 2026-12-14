# model high speed inference

百炼平台提供多种高速推理方案，旨在满足对低延迟、高吞吐及数据安全的不同业务需求。核心能力包括通过 Prime 模式提升输出速度、利用吞吐预留锁定专属容量以规避公共限流，以及基于硬件机密计算技术的机密推理服务。开发者可根据业务场景选择按 Token 计费的高速 API、预付费的专属容量或独立的加密推理部署。

## 支持的模型与功能

### Prime 模式
Prime 模式专为对输出速度敏感的场景（如 AI 编程助手、实时对话）设计，可将 TPS（每秒 Token 处理量）提升至标准 API 的 1.5~2 倍。该模式无需额外参数配置，直接调用指定的模型 ID 即可生效。目前支持的主要模型包括 `glm-5.3-prime`、`kimi-k3.1-pro-prime` 以及视频生成模型 `wan3.0-video-prime` 等。具体支持列表及各地域价格详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

### 吞吐预留 (TPM Reservation)
吞吐预留为指定模型锁定专属推理容量，确保业务高峰期不受公共限流影响。它分为**标准模式**和**高速模式**：
*   **标准模式**：推理速度与标准 API 相同，价格较低。
*   **高速模式**：推理速度相比标准模式提升 1.5~2 倍，适合高吞吐、低延迟场景。

支持的模型涵盖 Qwen4-Max、Qwen3.8 系列、GLM-5.x 系列、DeepSeek-v4 系列及 Kimi-K2.6 等。购买后系统生成一个**专属模型 code**，API 调用时替换 `model` 参数即可消耗预留容量。详细的支持矩阵与概念介绍见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 机密推理
基于 TEE（可信执行环境）硬件级机密计算技术，保障数据在传输、计算和存储过程中的隐私与安全。适用于对数据安全有极高要求的企业级场景。当前支持的模型包括 `cmaas-qwen3.8-flash`、`cmaas-glm-5.3` 等。注意，机密推理是独立的部署形态，**不能**叠加在普通专属部署之上。更多信息参见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。

## 关键参数与计费逻辑

### 容量折算规则（吞吐预留）
吞吐预留购买的 kTPM（1 kTPM = 1,000 Tokens/分钟）并非按原始 Token 数直接扣减，而是经过**长输入阶梯系数**和**前缀缓存折算系数**调整后的数值。
*   **长输入**：超出特定边界（如 32K）的部分会按倍数放大计入消耗。例如 Qwen3.7-Flash 在 (32K, 256K] 区间按 3x 系数计算。
*   **前缀缓存**：命中缓存的输入 Token 按折扣系数计入。例如 GLM-5.2 的缓存折算系数为 0.25，意味着命中的 Token 仅消耗 25% 的额度。

> **注意**：使用 TPM 容量计算器估算所需容量时，默认按原始 Token 计算，未包含长输入阶梯系数的放大效应。若业务普遍存在超长输入，建议在估算值基础上自行上浮，以避免实际运行中触发超额降级或限流。

### 计费方式对比
| 方案 | 计费依据 | 特点 |
| :--- | :--- | :--- |
| **Prime 模式** | 按输入/输出 Token 数量 | 单价高于标准 API，无固定容量承诺，弹性伸缩。 |
| **吞吐预留** | 按购买的 kTPM 额度 × 时长 | 预付费为主，锁定容量；超出部分可配置自动溢出至按量计费或返回 429 错误。 |
| **机密推理** | 按 Token 目录价 | 独立定价，通常高于普通 API，需单独开通服务并签署特别规则。 |

## 使用方式

### 1. Prime 模式调用
接入域名格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`。只需将 `model` 参数设置为 Prime 版本的模型 ID（如 `glm-5.2-fast-preview`），其余参数与普通 API 一致。

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.2-fast-preview",
    "messages": [{"role": "user", "content": "你是谁"}],
    "stream": false
}'
```

### 2. 吞吐预留调用
首先需在控制台创建吞吐预留实例，获取生成的**专属模型 code**。随后在 API 请求中将 `model` 参数替换为该 code。支持 OpenAI Chat 兼容、Anthropic 兼容及 DashScope 协议。

```python
import dashscope

client = dashscope.Client(api_key="your-api-key")
response = client.chat.completions.create(
    model="your-dedicated-model-code",  # 替换为控制台生成的专属 code
    messages=[{"role": "user", "content": "你好"}],
)
# 验证是否命中预留容量：检查 response.service_tier 是否为 ptu_default 或 ptu_fast
```

### 3. 机密推理调用
需先联系商务开通服务并创建机密推理部署。每个模型需独立创建部署，调用时使用部署列表中生成的“模型 Code”。由于涉及密钥协商，建议使用官方提供的专用 SDK 进行集成，以确保端到端加密链路的完整性。

## 限制与注意事项

1.  **地域差异**：不同地域（北京、新加坡、东京等）支持的模型列表、价格及功能特性存在显著差异。例如，中国香港和日本地域暂无文本生成 Prime 模型，仅支持视频生成。请以控制台实际展示为准。
2.  **吞吐预留的溢出策略**：创建预留时需选择溢出策略。**自动溢出**（默认）会在容量耗尽后转为按量计费，保证业务不中断但可能产生额外费用；**仅使用预留容量**则在超限时直接返回 429 错误，适合严格成本控制的场景。
3.  **模型切换限制**：吞吐预留创建后不支持更换基础模型。若需其他模型的容量，必须为该模型新建独立的预留实例。
4.  **Responses 协议兼容性**：使用吞吐预留的专属模型 code 通过 OpenAI Responses 协议调用时，当前**不消耗预留容量**，而是按量计费。若需享受预留容量保障，请使用 Chat Completions 或 Anthropic Messages 协议。
5.  **机密推理独立性**：机密推理与普通的专属部署（DTU/MU）互斥，无法在同一服务实例上叠加使用。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)


