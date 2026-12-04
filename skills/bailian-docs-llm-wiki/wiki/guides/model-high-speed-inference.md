# model high speed inference

百炼平台的高速推理能力覆盖多种方案：Prime 模式提供即开即用的高 TPS 输出，吞吐预留为指定模型锁定专属容量并支持高速模式，独占算力部署（DTU）提供物理隔离的 GPU 资源保障。开发者可根据延迟敏感度、容量确定性和成本预算选择合适的方案。

## 方案概览与选型

| 方案 | 核心特点 | 计费方式 | 适用场景 |
|------|----------|----------|----------|
| **Prime 模式** | TPS 提升至标准 API 的 1.5~2 倍，无需额外参数 | 按 Token 计费（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 锁定专属容量，不受公共限流影响，TPS 提升 1.5~2 倍 | 按 kTPM × 时长（预付费/按天或后付费/按小时） | 业务高峰期需稳定吞吐保障的场景 |
| **独占算力部署（DTU）** | 物理隔离 GPU 资源，支持微调模型部署 | 按输入/输出 TPM × 时长（预付费/按月） | 高并发低延迟、数据隔离、自定义模型 |
| **批量推理** | 异步处理大批量请求，成本为实时推理的 50% | 按 Token 计费（半价） | 模型评测、数据标注等离线作业 |

> **注意**：吞吐预留的高速模式与 Prime 模式虽然都提供约 1.5~2 倍的 TPS 提升，但机制不同——Prime 模式按 Token 计费、即开即用；吞吐预留按容量×时长计费、需提前购买。两者支持的模型列表也不完全重叠，请以各方案文档为准。

## Prime 模式

### 使用方式

调用时将 `model` 参数指定为 Prime 模型的 model ID 即可开启，无需额外参数。接入域名格式：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

详细使用说明参见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

### 支持的模型（华北2-北京）

**文本生成模型：**

| 模型 ID | 输入单价（¥/百万Token） | 输出单价（¥/百万Token） | 缓存命中（¥/百万Token） |
|---------|------------------------|------------------------|------------------------|
| glm-5.3-prime | 16 | 56 | 4 |
| glm-5.2-fast-preview | 16 | 56 | 4 |
| kimi-k3.1-pro-prime | 26 | 136 | 1.3 |

**视频生成模型：**

| 模型 ID | 480P（元/秒） | 720P（元/秒） | 1080P（元/秒） |
|---------|--------------|--------------|---------------|
| wan3.0-video-prime | 0.45 | 0.9 | 1.8 |

> **注意**：glm-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。wan3.0-video-prime 按视频秒数计费，计费时长 = 输入视频时长 + 输出视频时长。

### 调用示例

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ.get("API_KEY"),
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="glm-5.2-fast-preview",
    messages=[{"role": "user", "content": "你是谁"}],
    stream=True,
)

for chunk in completion:
    if not chunk.choices:
        continue
    delta = chunk.choices[0].delta
    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
        print(delta.reasoning_content, end="", flush=True)
    if hasattr(delta, "content") and delta.content:
        print(delta.content, end="", flush=True)
```

## 吞吐预留

吞吐预留为指定模型购买专属推理容量，创建后系统生成**专属模型 code**，将 API 请求中的 `model` 参数替换为该 code 即可消耗预留容量。详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)。

### 推理模式

- **标准模式**：推理速度与标准 API 相同，价格较低。
- **高速模式**：推理速度提升 1.5~2 倍，价格较高。

### 关键参数

| 参数 | 说明 |
|------|------|
| 容量单位 | kTPM（1 kTPM = 1,000 Tokens/分钟），输入与输出分别购买 |
| 输入容量 | 起步 200 kTPM，步长 10 kTPM |
| 输出容量 | 起步 20 kTPM，步长 1 kTPM |
| 溢出策略 | **自动溢出**（默认，超出转按量计费）/ **仅使用预留容量**（超出返回 429） |
| 付费周期 | 标准模式：按天 / 按 8 小时时段；高速模式：按天 / 按小时后付费 |

### 容量折算规则

购买的 kTPM 按**折算后**的消耗扣减，而非原始 token 数。两类系数影响实际消耗：

- **缓存折算系数**：命中前缀缓存的输入 token 按折扣计入（如系数 0.2 时，30K 命中 token 只计 6 kTPM）。
- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大计入（如 Qwen3.7-Flash 在 (32K,256K] 区间按 3x 计入）。

各模型系数差异较大，详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)。

> **注意**：控制台的 TPM 容量计算器按原始 token 估算，未包含长输入阶梯系数的放大。输入普遍超过 32K 时，需在建议值基础上自行上浮。

### 接入调用

创建完成后，在控制台复制专属模型 code，替换 `model` 参数发起调用。支持三种协议：

- **OpenAI Chat 兼容**：`/compatible-mode/v1/chat/completions`
- **Anthropic 兼容**：`/apps/anthropic/v1/messages`
- **OpenAI Responses**：`/compatible-mode/v1/responses`

> **注意**：通过 OpenAI Responses 协议调用专属模型 code 时，当前**不消耗预留容量、按量计费**。需要容量保障时请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

确认是否命中预留容量：查看响应中 `service_tier` 字段——`ptu_default`（标准模式）或 `ptu_fast`（高速模式）表示命中；`provisioned_tokens` 为本次消耗的折算容量。

完整创建与管理流程参见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)。

## 独占算力部署（DTU）

DTU 以独占 GPU 资源为指定模型提供物理隔离的性能保障，支持基础模型与微调模型（全参 + LoRA）部署。新发布模型采用 DTU（按输入/输出 TPM 计量），已有模型沿用 MU（按模型单元数量计量）。新购部署优先选择 DTU。

与吞吐预留的关键区别：

| 维度 | DTU | 吞吐预留·高速模式 |
|------|-----|-------------------|
| 资源隔离 | 物理隔离 | 逻辑隔离 |
| 微调模型 | 全参 + LoRA | 不支持 |
| 计费粒度 | TPM 额度 × 月 | kTPM × 天/小时 |

DTU 购买时需为基准 TPM 的整数倍，生产环境建议各购买 2 倍以上。详见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。

## 其他相关能力

### 批量推理

对于无需实时响应的场景，[批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) 可异步处理大批量请求，成本仅为实时推理的 50%。单文件限制 ≤ 50,000 个请求且 ≤ 500 MB，接口兼容 OpenAI。

### 智能路由

[智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) 通过动态分析请求内容，在备选模型集中自动匹配最合适的模型。支持"效果优先"和"成本优先"两种策略，model-code 固定为 `auto-model-` 前缀。仅支持 `maas.aliyuncs.com` 域名，不支持 `dashscope.aliyuncs.com`。

### 机密推理

[机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) 基于 TEE 硬件级机密计算，数据在传输、计算和存储过程中均处于加密状态。当前仅支持华北2（北京）地域，需联系商务开通并签署特别规则。专属部署与机密推理互斥，不可叠加使用。

## 限制与注意事项

1. **Prime 模式**的模型能力与使用限制与原版模型相同，仅输出速度提升。
2. **吞吐预留**创建成功即全额扣费，与是否发起调用无关；预留创建后不支持更换基础模型。
3. **吞吐预留**的 8 小时时段仅标准模式可用，且仅当日 22:00–次日 00:00 可下单。
4. **DTU/MU** 预付费首月内提前退订，日单价按 1.2 倍计费。
5. **批量推理**结果文件不包含 `reasoning_content` 字段，如需思考过程请使用实时 API。
6. **智能路由**仅支持文本输入，不支持 DashScope 原生协议。
7. 各地域支持的模型列表存在差异，以控制台实际展示为准。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)


