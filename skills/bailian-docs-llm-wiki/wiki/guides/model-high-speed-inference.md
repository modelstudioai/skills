# model high speed inference

百炼平台提供多种高速推理方案，旨在满足对低延迟、高吞吐及数据隐私有严格要求的业务场景。核心能力包括通过 **Prime 模式** 提升单请求输出速度（TPS），利用 **吞吐预留** 锁定专属算力以规避公共限流，以及通过 **机密推理** 实现硬件级数据隔离。开发者可根据业务对实时性、并发量及安全性的不同侧重，选择最合适的接入方式。

## 核心功能与适用场景

### 1. Prime 模式：极致输出速度
Prime 模式专为对首字延迟和生成速度敏感的场景设计（如 AI 编程助手、Agent 多步推理）。开启后，模型的 TPS（每秒 Token 数）可提升至标准 API 的 **1.5~2 倍**。该模式无需额外配置参数，仅需在调用时指定特定的模型 ID 即可生效。计费逻辑仍遵循标准的按 Token 计费规则，但单价通常高于普通版本。

> **注意**：部分 Prime 模型（如 `glm-5.2-fast-preview`）在文档中可能同时出现在“支持的模型”列表与计费表中，请以控制台实际展示的模型 ID 为准。此外，视频生成类 Prime 模型（如 `wan3.0-video-prime`）按视频秒数而非 Token 计费。

### 2. 吞吐预留 (TPM Reservation)：专属容量保障
吞吐预留为指定模型购买专属推理容量，确保业务高峰期不受公共资源池限流影响。它分为两种推理模式：
*   **标准模式**：速度与标准 API 一致，价格较低，适合常规高并发场景。
*   **高速模式**：速度提升 1.5~2 倍，适合低延迟要求极高的场景，价格较高。

用户需预先购买输入/输出 kTPM（千 Token/分钟）额度。超出预留容量的请求默认自动溢出至按量计费，也可配置为直接返回 429 错误以严格控制成本。详细的产品概念与选型对比请参见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 3. 机密推理：硬件级安全隔离
基于 TEE（可信执行环境）技术，机密推理在传输、计算和存储全链路加密，适用于金融、医疗等高合规要求场景。该服务独立于普通部署，需单独开通并创建专属部署实例。其优势在于平台不留存明文提示词，且支持客户端验证远程证明报告。具体开通流程与安全特性详见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。

## 关键参数与使用方式

### 接入调用规范
不同的高速推理方案在 API 调用上存在细微差异，开发者需注意以下关键点：

| 方案 | 模型参数 (`model`) | 域名/Endpoint | 特殊说明 |
| :--- | :--- | :--- | :--- |
| **Prime 模式** | 特定 Model ID<br>(如 `glm-5.3-prime`) | `{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 无需额外 Header，直接替换 model 字段。 |
| **吞吐预留** | 专属模型 Code<br>(创建后生成) | DashScope 通用域名或业务空间专属域名 | 响应中 `service_tier` 字段标识是否命中预留容量 (`ptu_default` 或 `ptu_fast`)。 |
| **机密推理** | 部署生成的模型 Code | 专用 SDK 或兼容接口 | 需安装特定 Go/Python SDK 进行密钥协商，非纯 HTTP 直连。 |

### 吞吐预留的容量折算
购买吞吐预留时，实际消耗的容量并非简单的原始 Token 数，而是经过**长输入阶梯系数**和**前缀缓存折算系数**调整后的值。例如，对于 Qwen3.7-Flash 模型，超过 32K 的输入部分会按 3x 放大计入消耗；而命中缓存的部分则按折扣系数（如 0.2）计入。

> **注意**：在估算所需 kTPM 额度时，务必考虑长输入带来的容量放大效应。若仅按原始 Token 数购买，极易导致实际运行中频繁触发溢出或限流。详细的折算规则与计算器使用方法请参考 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

### 批量推理作为低成本替代
若业务无需实时响应，**批量推理 (Batch Inference)** 是更经济的选择，成本仅为实时推理的 50%。它通过上传 JSONL 文件异步处理大批量请求，接口兼容 OpenAI。虽然不直接提升单次请求的 TPS，但通过并行处理显著降低整体作业耗时和单位成本。使用前需确认目标模型是否在 Batch 支持列表中，并注意上下文长度限制（部分模型最大支持 256K）。

## 限制与注意事项

1.  **地域支持差异**：
    *   **Prime 模式**：文本生成模型主要支持华北2（北京）和新加坡；中国香港、日本东京等地目前仅支持视频生成类 Prime 模型。
    *   **吞吐预留**：各地域支持的模型列表动态变化，请以控制台展示为准。新加坡地域不支持部分 Qwen 系列的高速模式预留。
    *   **机密推理**：当前仅支持华北2（北京）地域。

2.  **计费与退订风险**：
    *   **吞吐预留**：创建成功即全额扣费，即使未发起任何调用。预付费模式下，首月内提前退订将按日单价的 1.2 倍结算退费。
    *   **Prime 模式**：虽按 Token 计费，但单价高于标准版，建议在非高峰时段评估成本效益。

3.  **协议兼容性**：
    *   吞吐预留的专属模型 Code 在 **OpenAI Responses** 协议下调用时，当前**不消耗预留容量**，而是按量计费。若需确保命中预留资源，请使用 OpenAI Chat Completions 或 Anthropic Messages 协议。

4.  **模型迭代与下线**：
    *   部分旧版模型（如 `cmaas-glm-5.2`）在机密推理中标记为“即将下线”，建议迁移至新版本（如 `cmaas-glm-5.3`）。
    *   智能路由（Model Routing）中的备选模型集也会随版本更新调整，创建路由时需检查所选版本的可用性。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)


