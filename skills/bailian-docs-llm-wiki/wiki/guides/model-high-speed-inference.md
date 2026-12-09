# model high speed inference

百炼平台的模型高速推理能力涵盖多种方案：Prime 模式提供即开即用的高速输出（TPS 提升至标准 API 的 1.5~2 倍），吞吐预留为指定模型锁定专属容量以保障高峰期稳定性，独占算力部署（DTU）提供物理隔离的 GPU 资源。此外，平台还提供批量推理、机密推理和智能路由等补充能力，开发者可根据延迟要求、成本预算和安全等级选择合适方案。

## 核心方案概览

| 方案 | 核心特点 | 计费方式 | 适用场景 |
|------|----------|----------|----------|
| **Prime 模式** | TPS 提升 1.5~2 倍，无需额外参数 | 按 token 计费（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 专属容量 + 低延迟，逻辑隔离 | TPM 额度 × 时长（预付费/后付费） | 高吞吐业务高峰保障 |
| **独占算力部署（DTU）** | 物理隔离 GPU，支持微调模型 | TPM 额度 × 时长（按月预付费） | 数据隔离、自定义模型大规模推理 |
| **批量推理** | 异步处理，成本为实时推理的 50% | 按 token 计费（半价） | 模型评测、数据标注等离线作业 |
| **机密推理** | TEE 硬件级加密，端到端安全 | 按 token 目录价计费 | 金融、医疗等高安全等级场景 |
| **智能路由** | 自动匹配最优模型 | 按实际路由模型的 token 价格计费 | 多模型混合调度、成本优化 |

## Prime 模式

[Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)是最简单的高速推理接入方式——将 `model` 参数指定为 Prime 模型 ID 即可开启，无需额外配置。

### 支持的模型

**华北2（北京）：**

| 模型 ID | 输入单价（元/百万 Token） | 输出单价 | 缓存命中 |
|---------|--------------------------|----------|----------|
| `glm-5.3-prime` | ¥16 | ¥56 | ¥4 |
| `glm-5.2-fast-preview` | ¥16 | ¥56 | ¥4 |
| `kimi-k3.1-pro-prime` | ¥26 | ¥136 | ¥1.3 |

视频生成模型 `wan3.0-video-prime` 按秒数计费（480P: 0.45 元/秒，720P: 0.9 元/秒，1080P: 1.8 元/秒）。

> **注意**：GLM 5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。新加坡地域的价格高于北京地域（如 glm-5.3-prime 输入 ¥20.42 vs ¥16）。

### 调用方式

接入域名格式：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.2-fast-preview",
    "messages": [{"role": "user", "content": "你是谁"}],
    "stream": true
}'
```

流式输出时，思考内容通过 `delta.reasoning_content` 推送，回答内容通过 `delta.content` 推送。模型支持的能力和使用限制与原版模型相同。

## 吞吐预留

[吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)介绍了为指定模型购买专属推理容量的完整机制。购买后系统生成专属模型 code，替换 API 请求中的 `model` 参数即可消耗预留容量。

### 推理模式

- **标准模式**：速度与标准 API 相同，价格较低
- **高速模式**：速度提升 1.5~2 倍，价格较高

### 关键参数

| 参数 | 说明 |
|------|------|
| 容量单位 | kTPM（1 kTPM = 1,000 Tokens/分钟） |
| 输入容量 | 起步 200 kTPM，步长 10 kTPM |
| 输出容量 | 起步 20 kTPM，步长 1 kTPM |
| 溢出策略 | **自动溢出**（默认，超出转按量计费）或 **仅使用预留容量**（超出返回 429） |

### 付费周期

| 付费周期 | 适用模式 | 说明 |
|----------|----------|------|
| 预付费/按天 | 标准 + 高速 | 按自然日支付，当日购买按 1 天计费 |
| 预付费/按 8 小时时段 | 仅标准 | 仅当日 22:00–次日 00:00 可下单 |
| 后付费/按小时 | 仅高速 | 按实际使用时长计费，精确到分钟 |

### 容量折算规则

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数。两类系数影响实际消耗：

- **缓存折算系数**：命中前缀缓存的输入 token 按折扣计入（如 GLM-5.2 系数 0.25，30K 命中 token 仅计 7.5 kTPM）
- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3x 计入）

详细折算规则与计算器参见[长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)。

> **注意**：TPM 容量计算器按原始 token 估算，未包含长输入阶梯系数的放大。输入普遍超过 32K 时，需在建议值基础上自行上浮。

### 创建与接入流程

根据[创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)，完整流程为：

1. 在控制台创建吞吐预留，选择模型、推理模式、容量和付费周期
2. 复制专属模型 code
3. 替换 `model` 参数发起调用（支持 OpenAI Chat 兼容、Anthropic 兼容、OpenAI Responses 三种协议）
4. 通过响应中 `service_tier` 字段确认命中预留容量（`ptu_default` = 标准模式，`ptu_fast` = 高速模式）

> **注意**：专属模型 code 经 OpenAI Responses 协议调用时，当前**不消耗预留容量、按量计费**。需要容量保障时请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

> **注意**：创建成功即全额扣费，即使从未调用费用也全额产生，不按实际用量退减。

## 独占算力部署（DTU）

[独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)提供物理隔离的 GPU 资源，支持基础模型和自定义微调模型部署。

### DTU vs 吞吐预留·高速模式

| 维度 | DTU | 吞吐预留·高速模式 |
|------|-----|-------------------|
| 资源隔离 | 物理隔离 | 逻辑隔离 |
| 微调模型 | 全参 + LoRA | 不支持 |
| 计费模式 | TPM 额度 × 时长（按月） | TPM 额度 × 时长（按天/按小时） |
| 限流 | 不主动设上限，受实际承载力限制 | 按购买容量限流 |

DTU 按输入/输出 TPM 分别计费，购买时需为基准 TPM 的整数倍。新购独占部署优先选 DTU；已有模型沿用 MU（模型单元）方案。

> **注意**：[专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)中提到"预置吞吐单元（PTU）的创建与管理现已支持在吞吐预留页面进行"，说明 PTU 已整合进吞吐预留产品，新用户应直接使用吞吐预留而非旧的 PTU 入口。

## 批量推理

[批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)适用于无需实时响应的场景，成本为实时推理的 50%，接口兼容 OpenAI。

### 关键限制

- 单文件 ≤ 50,000 个请求，且 ≤ 500 MB
- 单行 JSON ≤ 6 MB
- 同一文件内所有请求须使用相同模型及思考模式
- 每个请求必须包含唯一的 `custom_id`（最大 256 字符）
- 多模态请求的媒体文件必须使用公网可访问 URL

### 工作流程

1. 准备 JSONL 输入文件（每行一个独立 JSON 请求）
2. 上传文件并创建批量推理任务
3. 异步等待处理完成
4. 下载结果文件和错误文件

> **注意**：`qwen4`、`qwen3.8`、`qwen3.7`、`qwen3.6` 和 `qwen3.5` 系列模型默认开启思考模式。在 JSONL 中 `enable_thinking` 须作为 `body` 顶层参数与 `model` 同级传入，不能放在 `extra_body` 中。

## 机密推理

[机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)基于 TEE 硬件级机密计算技术，数据在传输、计算和存储过程中均处于加密状态。

### 支持的模型

`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash`、`cmaas-deepseek-v4-flash-0731`、`cmaas-deepseek-v4-pro-0813`。

> **注意**：`cmaas-glm-5.2` 标注为"即将下线"，新项目应避免使用。

### 使用限制

- 当前仅支持华北2（北京）地域
- 需联系阿里云商务申请开通并签署《特别规则》
- 专属部署与机密推理互斥，不可叠加使用
- 默认 TPM 上限 500,000，RPM 上限 300
- 密钥协商请求计入 RPM 限额，实际可用推理 RPM 略低于配置值
- 调用需使用专用机密推理 SDK（Go 语言）

## 智能路由

[智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)通过动态分析请求内容，在备选模型集中自动匹配最合适的模型。

### 关键特性

- model-code 格式：`auto-model-XXXXXXXX`（8 位随机字符）
- 路由策略：**效果优先**（选最强模型）或 **成本优先**（满足效果下限前提下选轻量模型）
- 备选模型至少选择 2 个
- 仅支持文本输入，支持北京和新加坡地域
- 仅支持 `maas.aliyuncs.com` 域名，**不支持** `dashscope.aliyuncs.com`

### 调用示例

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="auto-model-abcd1234",
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.model)  # 查看实际执行的模型名
```

## 方案选型建议

| 需求 | 推荐方案 |
|------|----------|
| 快速接入、按量付费、输出速度敏感 | Prime 模式 |
| 业务高峰容量保障、可预测负载 | 吞吐预留（标准/高速模式） |
| 物理隔离、部署微调模型 | DTU 独占算力部署 |
| 离线批量处理、成本优先 | 批量推理 |
| 数据安全合规、端到端加密 | 机密推理 |
| 多模型混合调度、自动选型 | 智能路由 |

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)


