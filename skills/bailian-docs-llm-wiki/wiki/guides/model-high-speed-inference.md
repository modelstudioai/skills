# model high speed inference

百炼平台的模型高速推理能力涵盖多种方案：Prime 模式提供即开即用的高速输出（TPS 提升 1.5~2 倍），吞吐预留为指定模型锁定专属容量保障高峰期稳定性，独占算力部署（DTU/MU）提供物理隔离的 GPU 资源。此外，平台还提供批量推理、智能路由和机密推理等补充能力，覆盖从低延迟实时对话到离线批处理、从成本优化到数据安全的完整场景。

## 核心方案概览

| 方案 | 核心特点 | 计费方式 | 适用场景 |
|------|----------|----------|----------|
| **Prime 模式** | TPS 提升至标准 API 的 1.5~2 倍，无需额外参数 | 按 token 计费（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 锁定专属容量，不受公共限流影响 | kTPM × 时长（预付费/后付费） | 业务高峰期吞吐保障 |
| **独占算力部署（DTU）** | 物理隔离 GPU，支持微调模型 | TPM 额度 × 时长（按月预付费） | 高并发低延迟、数据隔离、自定义模型 |
| **批量推理** | 异步处理大批量请求，成本为实时推理的 50% | 按 token 计费（半价） | 模型评测、数据标注 |
| **智能路由** | 动态匹配最优模型 | 按实际路由模型的 token 价格 | 多模型混合调度、成本优化 |
| **机密推理** | TEE 硬件级加密，端到端安全 | 按 token 目录价 | 金融、医疗等高安全场景 |

## Prime 模式

[Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)是最简单的高速推理接入方式——将 `model` 参数替换为对应的 Prime 模型 ID 即可开启，无需额外配置。

### 支持的模型

**华北2（北京）：**

| 模型 ID | 输入单价（元/百万Token） | 输出单价 | 缓存命中 |
|---------|------------------------|----------|----------|
| `glm-5.3-prime` | ¥16 | ¥56 | ¥4 |
| `glm-5.2-fast-preview` | ¥16 | ¥56 | ¥4 |
| `kimi-k3.1-pro-prime` | ¥26 | ¥136 | ¥1.3 |
| `wan3.0-video-prime`（视频） | 0.45元/秒(480P) | 0.9元/秒(720P) | 1.8元/秒(1080P) |

新加坡地域同样支持上述模型，价格略有差异。

### 调用方式

接入域名格式：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`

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

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`（而非 `glm-5.2-prime`），与其他模型的命名规则不同。

### 关键特性

- 模型支持的能力、使用限制与原版模型相同
- GLM-5.2 默认返回 `reasoning_content` 思考字段，[流式输出](../concepts/streaming-output.md)时通过 `delta.reasoning_content` 推送
- `wan3.0-video-prime` 按视频秒数计费，计费时长 = 输入视频时长 + 输出视频时长

## 吞吐预留

[吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)为指定模型购买专属推理容量，系统生成专属模型 code，替换 `model` 参数即可消耗预留容量。

### 推理模式

- **标准模式**：速度与标准 API 相同，价格较低
- **高速模式**：速度提升 1.5~2 倍，价格较高

### 容量规格

容量按 **kTPM**（1 kTPM = 1,000 Tokens/分钟）购买：
- 输入：起步 **200 kTPM**，步长 10 kTPM
- 输出：起步 **20 kTPM**，步长 1 kTPM

### 付费周期

| 付费周期 | 适用模式 | 说明 |
|----------|----------|------|
| 预付费/按天 | 标准 + 高速 | 按自然日支付，当日购买按 1 天计费 |
| 预付费/按 8 小时时段 | 仅标准 | 仅当日 22:00–次日 00:00 可下单 |
| 后付费/按小时 | 仅高速 | 按实际使用时长计费，精确到分钟 |

### 溢出策略

- **自动溢出**（默认）：超出部分转按量计费，业务不中断
- **仅使用预留容量**：超出时返回 429 限流错误

### 长输入与前缀缓存折算

购买的 kTPM 按折算后的消耗扣减，而非原始 token 数。详见[长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

关键规则：
- **缓存折算系数**：命中缓存的输入 token 乘折扣系数（如 GLM-5.2 系数 0.25，30K 命中仅计 7.5 kTPM）
- **长输入阶梯系数**：超出边界的部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3x 计入）

示例：Qwen3.7-Flash 50K 输入无缓存 → 消耗 86 kTPM（32K×1 + 18K×3）

### 验证命中预留容量

响应中 `service_tier` 字段：
- `ptu_default` = 命中标准模式预留
- `ptu_fast` = 命中高速模式预留
- `null` = 未命中，按量计费

> **注意**：专属模型 code 经 OpenAI Responses 协议调用时，当前**不消耗预留容量、按量计费**。需要容量保障时请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

### 创建流程

1. 控制台 → 模型推理 → 吞吐预留 → 创建吞吐预留
2. 选择模型、推理模式、付费周期、输入/输出容量
3. 确认支付（创建成功即全额扣费）
4. 复制专属模型 code，替换 API 请求中的 `model` 参数

## 独占算力部署（DTU / MU）

[独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)提供物理隔离的 GPU 资源，支持基础模型与微调模型部署。

### DTU vs MU

| 维度 | DTU（独占吞吐） | MU（模型单元） |
|------|-----------------|---------------|
| 计量粒度 | 输入/输出 TPM × 时长 | 模型单元数量 × 时长 |
| 适用模型 | 新发布模型 | 已有模型 |
| 自定义性能 | 不支持 | 支持（PD 分离等） |
| 推荐优先级 | 新购优先选择 | 沿用场景 |

### 方案对比

| 维度 | DTU | 吞吐预留·高速 | Token 按量 |
|------|-----|--------------|-----------|
| 资源隔离 | 物理隔离 | 逻辑隔离 | 共享公池 |
| 微调模型 | 全参 + LoRA | 不支持 | 仅 LoRA |
| 计费 | TPM × 时长（月付） | kTPM × 时长 | Token 用量 |

### API 部署示例

```bash
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "name": "my_service",
    "model_name": "qwen-plus-2025-12-01",
    "plan": "mu",
    "deploy_spec": "MU1",
    "capacity": 4
  }'
```

`plan` 取值：`mu`（模型单元）、`lora`（LoRA 按量部署）。

> **注意**：计费方式在服务创建后无法更改，需先下线再重新部署。MU 预付费首月内提前退订，日单价按 1.2 倍计费。

## 批量推理

[批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)适用于无需实时响应的场景，成本为实时推理的 50%。

### 工作流程

1. 准备 JSONL 文件（每行一个请求，含 `custom_id`、`method`、`url`、`body`）
2. 上传文件并创建批量任务
3. 异步处理后下载结果文件

### 文件限制

- 单文件 ≤ 50,000 个请求，≤ 500 MB
- 单行 ≤ 1 MB
- 同一文件内所有请求须使用相同模型及思考模式
- `custom_id` 最大 256 字符

### 注意事项

- Qwen3.8/3.7/3.6/3.5 系列默认开启思考模式，建议显式设置 `enable_thinking`
- `enable_thinking` 须作为 `body` 顶层参数，不能放在 `extra_body` 中
- 批量推理结果文件**不包含** `reasoning_content` 字段，如需思考内容请使用实时 API

## 智能路由

[智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)通过动态分析请求内容，在备选模型集中自动匹配最合适的模型。

### 关键参数

- `model-code` 格式：`auto-model-XXXXXXXX`（8 位随机字符）
- 路由策略：**效果优先**（EFFECT_FIRST）或 **成本优先**（COST_FIRST）
- 备选模型：至少选择 2 个

### 限制

- 仅支持文本输入
- 仅支持 `maas.aliyuncs.com` 域名，**不支持** `dashscope.aliyuncs.com`
- 支持 OpenAI 兼容（Chat Completions、Responses）与 Anthropic 协议
- 按实际路由模型的价格计费

## 机密推理

[机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)基于 TEE 硬件级机密计算，数据在传输、计算和存储过程中均处于加密状态。

### 支持的模型

`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash`、`cmaas-deepseek-v4-flash-0731`、`cmaas-deepseek-v4-pro-0813`

> **注意**：`cmaas-glm-5.2` 即将下线，请迁移至 `cmaas-glm-5.3`。

### 使用前提

- 需联系阿里云商务申请开通
- 仅支持华北2（北京）地域
- 须签署《阿里云百炼机密推理服务特别规则》
- 专属部署与机密推理互斥，不可叠加使用

### 默认限流

- TPM：500,000（未申请提升时）
- RPM：300（密钥协商请求也计入 RPM）

## 模型导入与自定义部署

通过[模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)可将本地训练的 LoRA 模型从 OSS 导入百炼，再进行部署。

关键约束：
- 仅支持 LoRA 模型导入，全参微调模型不可导入
- 导入前须完成 OSS 服务关联角色授权
- 目标 Bucket 须添加标签 `bailian-datahub-access=read`
- 不支持归档/冷归档存储类型的 Bucket
- 导入后的模型不支持增量训练

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)



