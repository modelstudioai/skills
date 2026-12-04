# model high speed inference

百炼平台的高速推理能力覆盖多种方案：Prime 模式提供即开即用的高 TPS 输出，吞吐预留（高速模式）锁定专属容量保障低延迟，独占算力部署（DTU）提供物理隔离的 GPU 资源。开发者可根据业务对延迟、吞吐、成本和安全性的要求选择合适的方案。

## 方案概览与选型

| 方案 | 核心特点 | 计费方式 | 适用场景 |
|------|----------|----------|----------|
| **Prime 模式** | TPS 提升至标准 API 的 1.5~2 倍，无需额外参数 | 按 token 计费（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 锁定专属推理容量，不受公共限流影响 | TPM 额度 × 时长（预付费/按天或后付费/按小时） | 高吞吐、低延迟的生产环境 |
| **独占算力部署（DTU）** | 物理隔离 GPU 资源，支持微调模型 | TPM 额度 × 时长（预付费/按月） | 数据隔离、自定义模型、大规模持续推理 |
| **批量推理** | 异步处理大批量请求，成本为实时推理的 50% | 按 token 计费（半价） | 模型评测、数据标注等离线作业 |
| **智能路由** | 动态匹配最优模型，平衡效果与成本 | 按实际路由模型的 token 用量计费 | 多模型混合调用、自动选型 |

详细方案对比参见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 中的选型表。

## Prime 模式

### 支持的模型

**华北2（北京）：**

| 模型 ID | 类型 | 输入单价（元/百万Token） | 输出单价（元/百万Token） |
|---------|------|--------------------------|--------------------------|
| `glm-5.3-prime` | 文本生成 | ¥16 | ¥56 |
| `glm-5.2-fast-preview` | 文本生成 | ¥16 | ¥56 |
| `kimi-k3.1-pro-prime` | 文本生成 | ¥26 | ¥136 |
| `wan3.0-video-prime` | 视频生成 | 按秒计费（480P: 0.45元/秒） | — |

新加坡地域同样支持上述模型，价格略有差异。

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

### 使用方式

将 `model` 参数指定为 Prime 模型 ID 即可开启，无需额外参数。接入域名格式：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.2-fast-preview",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": true
  }'
```

Prime 模式支持流式与非流式调用，模型能力与使用限制与原版模型相同。GLM-5.2 默认返回 `reasoning_content` 思考字段，流式输出时通过 `delta.reasoning_content` 与 `delta.content` 分别推送。

## 吞吐预留（高速模式）

### 核心概念

吞吐预留为指定模型购买专属推理容量，系统生成一个**专属模型 code**。将 API 请求中的 `model` 参数替换为该 code，请求即消耗预留容量，不受公共资源限流影响。

创建时选择**高速模式**，推理速度相比标准模式提升 1.5~2 倍。详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 关键参数

| 参数 | 说明 |
|------|------|
| **容量单位** | kTPM（1 kTPM = 1,000 Tokens/分钟），输入起步 200 kTPM（步长 10），输出起步 20 kTPM（步长 1） |
| **付费周期** | 预付费/按天（1~365 天）；后付费/按小时（精确到分钟，删除即停止计费） |
| **溢出策略** | 自动溢出（默认，超出转按量计费）/ 仅使用预留容量（超出返回 429） |
| **到期自动续费** | 默认开启，到期前 1 天 8:20–20:00 间自动扣款，最多尝试 4 次 |

### 高速模式支持的模型（华北2·北京）

Qwen3.8-Max、Qwen3.7-Flash-2026-07-15、Qwen3.7-Max-2026-05-20、Qwen3.7-Plus-2026-05-26、Qwen3.6-Flash-2026-04-16、GLM-5.2、DeepSeek-v4-Flash、DeepSeek-v4-Flash-0731、DeepSeek-v4-Pro。

> **注意**：Qwen4-Max、GLM-5.3、Kimi-K2.6 等模型在吞吐预留中**不支持高速模式**，仅支持标准模式。各地域支持情况以控制台为准。

### 容量折算规则

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数：

- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大计入（如 Qwen3.7-Flash 超过 32K 部分按 3x 计入）
- **前缀缓存折算系数**：命中缓存的输入 token 按折扣计入（如 GLM-5.2 缓存系数 0.25，30K 命中仅计 7.5 kTPM）

购买前务必使用控制台的 **TPM 容量计算器**估算所需容量，并根据折算规则自行上浮。详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

### 接入调用

支持三种协议：

1. **OpenAI Chat 兼容**：`https://dashscope.aliyuncs.com/compatible-mode/v1` 或业务空间专属域名
2. **Anthropic 兼容**：`https://{workspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages`
3. **OpenAI Responses**：`https://dashscope.aliyuncs.com/compatible-mode/v1/responses`

> **注意**：专属模型 code 经 Responses 协议调用时，当前**不消耗预留容量、按量计费**。需要容量保障时请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

验证是否命中预留容量：检查响应中 `service_tier` 字段——`ptu_fast` 表示命中高速模式预留容量，`provisioned_tokens` 为本次消耗的折算容量。

完整创建与管理流程参见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。

## 独占算力部署（DTU）

DTU 按 Input/Output TPM 售卖，提供物理隔离的 GPU 资源，支持基础模型与微调模型（全参 + LoRA）部署。

### 与吞吐预留的区别

| 维度 | DTU | 吞吐预留·高速模式 |
|------|-----|-------------------|
| 资源隔离 | 物理隔离 | 逻辑隔离 |
| 微调模型 | 全参 + LoRA | 不支持 |
| 计费粒度 | TPM × 月 | kTPM × 天/小时 |
| 性能自定义 | 支持 PD 分离等 | 不支持 |

### 计费规则

DTU 采用预付费按月模式，各模型有固定的输入/输出基准 TPM，购买时需为基准 TPM 的整数倍。生产环境建议各购买 2 倍以上。提前退订已使用部分按 1.2 倍系数结算。

> **注意**：DTU 是模型单元（MU）的继任方案，新购独占部署优先选 DTU。MU 仍可用于已有模型，但新发布模型统一采用 DTU。详见 [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

## 批量推理

适用于无需实时响应的离线场景，成本为实时推理的 50%，接口兼容 OpenAI。

### 使用流程

1. 准备 JSONL 文件（每行一个请求，单文件 ≤ 50,000 请求且 ≤ 500 MB）
2. 上传文件并创建批量推理任务
3. 异步等待完成后下载结果文件

### 关键限制

- 同一文件内所有请求须使用相同模型及思考模式
- 每个请求必须包含唯一的 `custom_id`（≤ 256 字符）
- 多模态请求的媒体文件必须使用公网可访问 URL
- 批量推理结果文件**不包含 `reasoning_content` 字段**，如需思考过程请使用实时 API

支持的模型包括千问 Max/Plus/Flash/Long 系列、多模态模型及向量模型，详见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

## 智能路由

智能路由通过动态分析请求内容，在备选模型集中自动匹配最合适的模型。model-code 固定为 `auto-model-` 前缀加 8 位随机字符。

### 路由策略

| 策略 | 机制 | 适用场景 |
|------|------|----------|
| 效果优先 | 每条请求选效果最强的模型 | 关键业务、复杂推理 |
| 成本优先 | 满足效果下限前提下调度轻量模型 | 成本敏感、高并发 |

### 限制

- 仅支持文本输入
- 仅支持 `maas.aliyuncs.com` 域名，**不支持** `dashscope.aliyuncs.com`
- 至少选择 2 个备选模型
- 按实际路由模型计费，需注意各备选模型的配额限制

详见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。

## 机密推理

基于 TEE 硬件级机密计算技术，数据在传输、计算和存储过程中均处于加密状态。

### 关键约束

- 当前仅支持华北2（北京）地域
- 需联系商务申请开通并签署《特别规则》
- **不能与专属部署叠加使用**，两者互斥
- 每个模型需创建独立部署
- 默认 TPM 上限 500,000，RPM 上限 300（密钥协商请求也计入 RPM）

支持的模型：`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash`、`cmaas-deepseek-v4-flash-0731`、`cmaas-deepseek-v4-pro-0813`。

> **注意**：`cmaas-glm-5.2` 即将下线，请迁移至 `cmaas-glm-5.3`。

详见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。

## 通用注意事项

1. **计费即时生效**：吞吐预留创建成功即全额扣费，与是否发起调用无关；DTU/MU 部署成功后即开始计费。
2. **计费方式不可切换**：服务创建后无法更改计费方式，需先下线再重新部署。
3. **地域差异**：各方案在不同地域支持的模型和价格存在差异，以控制台实际展示为准。
4. **API Key 与域名**：Prime 模式和智能路由使用业务空间专属域名（`{workspace_id}.{region}.maas.aliyuncs.com`），吞吐预留同时支持 DashScope 公共域名和专属域名。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)


