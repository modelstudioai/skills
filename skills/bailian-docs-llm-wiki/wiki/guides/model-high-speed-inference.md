# model high speed inference

百炼平台的「模型推理」模块提供多种推理加速与容量保障方案，覆盖从按 token 计费的高速输出（Prime 模式）、锁定专属吞吐的预留容量（吞吐预留），到独占 GPU 资源的专属部署（DTU/MU）。开发者可根据延迟敏感度、成本预算、隔离要求选择合适的方案，所有方案均兼容 OpenAI 协议，接入时仅需替换 `model` 参数。

## 方案总览与选型

| 方案 | 核心特点 | 资源隔离 | 计费方式 | 适用场景 |
|------|---------|---------|---------|---------|
| **Prime 模式** | TPS 提升 1.5~2 倍，零改动接入 | 共享公池 | 按 token（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 锁定专属 TPM，TPS 提升 1.5~2 倍 | 逻辑隔离 | kTPM × 时长（预付费/后付费） | 业务高峰期吞吐保障 |
| **吞吐预留·标准模式** | 锁定专属 TPM，速度与标准 API 相同 | 逻辑隔离 | kTPM × 时长 | 稳定负载、成本优先 |
| **DTU（独占吞吐）** | 独占 GPU，支持微调模型 | 物理隔离 | TPM × 时长（按月预付费） | 高并发低延迟、数据隔离、全参/LoRA 微调部署 |
| **Token 按量部署** | 不使用不计费 | 共享 | 按 token 用量 | LoRA 微调模型效果验证 |
| **批量推理** | 异步处理，成本为实时推理 50% | 共享 | 按 token（半价） | 模型评测、数据标注等离线作业 |
| **机密推理** | TEE 硬件级加密，端到端安全 | 独立资源池 | 按 token 目录价 | 金融、医疗等高安全等级场景 |
| **智能路由** | 动态匹配最优模型 | 共享公池 | 按实际路由模型计费 | 多模型混合调度、成本与效果平衡 |

详细对比见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 中的方案选型表。

## Prime 模式

Prime 模式面向对输出速度敏感的场景，将 TPS 提升至标准 API 的 **1.5~2 倍**，计费逻辑不变，按输入与输出 token 计费。调用时将 `model` 参数指定为 Prime 模型的 model ID 即可开启，无需额外参数。

### 支持的模型

**华北2（北京）：**

| 模型 ID | 类型 | 输入单价（¥/百万 token） | 输出单价 | 缓存命中 |
|---------|------|------------------------|---------|---------|
| `glm-5.3-prime` | 文本生成 | 16 | 56 | 4 |
| `glm-5.2-fast-preview` | 文本生成 | 16 | 56 | 4 |
| `kimi-k3.1-pro-prime` | 文本生成 | 26 | 136 | 1.3 |
| `wan3.0-video-prime` | 视频生成 | 按秒计费：480P 0.45 / 720P 0.9 / 1080P 1.8 元/秒 |||

新加坡地域价格略高，详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。`wan3.0-video-prime` 按视频秒数计费（输入+输出时长之和），与文本模型的 token 计费逻辑不同。

### 接入方式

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

流式输出时，GLM-5.2 默认返回 `reasoning_content` 思考字段，通过 `delta.reasoning_content` 与 `delta.content` 分别推送。模型支持的能力与使用限制与原版模型相同。

## 吞吐预留

吞吐预留为指定模型锁定专属推理容量，确保业务高峰期不受公共限流影响。购买后系统生成**专属模型 code**，将 API 请求中的 `model` 参数替换为该 code 即可消耗预留容量。

### 推理模式

- **标准模式**：推理速度与标准 API 相同，价格较低。
- **高速模式**：推理速度提升 **1.5~2 倍**，价格较高。

### 关键参数

| 参数 | 说明 |
|------|------|
| **容量单位** | kTPM（1 kTPM = 1,000 Tokens/分钟），输入起步 200、步长 10；输出起步 20、步长 1 |
| **付费周期** | 标准模式：预付费/按天、预付费/按 8 小时时段；高速模式：预付费/按天、后付费/按小时 |
| **溢出策略** | 自动溢出（默认，超出转按量计费）/ 仅使用预留容量（超出返回 429） |
| **购买时长** | 按天：1~30、60、90、120、365 天 |

### 支持的模型（部分）

华北2（北京）地域支持 Qwen4-Max、Qwen3.8-Max、Qwen3.7 系列、GLM-5.3/5.2、DeepSeek-v4 系列、Kimi-K2.6 等。各模型对标准/高速模式的支持情况不同，以控制台展示为准。完整列表见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 容量折算规则

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数：

- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大（如 Qwen3.7-Flash 在 32K~256K 区间按 3x 计入）。
- **前缀缓存折算系数**：命中缓存的输入按折扣计入（如 GLM-5.2 缓存系数 0.25，30K 命中 token 仅计 7.5 kTPM）。

示例：Qwen3.7-Flash 50K 输入无缓存 → 消耗 86 kTPM（32K×1 + 18K×3）；前 30K 命中缓存 → 消耗 62 kTPM。

购买前可用控制台的 **TPM 容量计算器**估算所需容量。

> **注意**：计算器按原始 token 估算，未包含长输入阶梯系数的放大。输入普遍超过 32K 时，需自行上浮建议值。详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

### 接入调用

支持三种协议：

| 协议 | Endpoint | 是否消耗预留容量 |
|------|----------|----------------|
| OpenAI Chat 兼容 | `dashscope.aliyuncs.com/compatible-mode/v1` 或业务空间专属域名 | ✅ |
| Anthropic 兼容 | `{workspaceId}.{region}.maas.aliyuncs.com/apps/anthropic/v1/messages` | ✅ |
| OpenAI Responses | `dashscope.aliyuncs.com/compatible-mode/v1/responses` | ❌ 当前不消耗预留容量，按量计费 |

> **注意**：通过 Responses 协议调用专属模型 code 时，当前**不消耗预留容量**，按量计费。需要容量保障时请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

确认命中预留容量：响应中 `service_tier` 字段返回 `ptu_default`（标准模式）或 `ptu_fast`（高速模式）。

### 创建流程

1. 登录百炼控制台 → 模型推理 → 吞吐预留 → 创建吞吐预留
2. 选择模型、推理模式、付费周期、输入/输出容量、溢出策略
3. 确认费用并支付（**创建成功即全额扣费**，与是否调用无关）
4. 在列表页复制专属模型 code，替换 `model` 参数发起调用

详细操作见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)。

## 专属部署（DTU / MU）

专属部署提供独占 GPU 资源与物理隔离，支持基础模型和自定义模型（微调/导入）部署。

### DTU vs MU

| 维度 | DTU（独占吞吐） | MU（模型单元） |
|------|----------------|---------------|
| 计量粒度 | 输入/输出 TPM × 时长 | 模型单元数量 × 时长 |
| 适用模型 | 新发布模型 | 已有模型 |
| 计费模式 | 预付费按月，基准 TPM 整数倍购买 | 随用随付 / 包月 |
| 自定义性能 | 不支持自定义 RPM/TPM 上限 | 支持自定义性能指标、PD 分离 |

新购部署优先选择 DTU。两者均支持全参 + LoRA 微调模型部署。

### API 部署示例

```bash
# MU 部署
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my_service",
    "model_name": "qwen-plus-2025-12-01",
    "plan": "mu",
    "deploy_spec": "MU1",
    "capacity": 4
  }'

# Token 按量部署（仅 LoRA 微调模型）
curl "https://dashscope.aliyuncs.com/api/v1/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "qwen3-8b-ft-xxx",
    "plan": "lora",
    "capacity": 1,
    "name": "my_lora_service"
  }'
```

> **注意**：计费方式在服务创建后无法更改，需先下线再重新部署。MU 预付费首月内提前退订，日单价按 **1.2 倍**计费。Token 按量部署一个月不使用将自动释放。

详见 [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) 和 [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)。

## 批量推理

批量推理异步处理大批量请求，成本为实时推理的 **50%**，接口兼容 OpenAI。

### 使用流程

1. 准备 JSONL 文件（每行一个请求，含 `custom_id`、`method`、`url`、`body`）
2. 上传文件并创建批量任务
3. 查询任务状态，完成后下载结果文件

### 关键限制

- 单文件 ≤ 50,000 个请求，≤ 500 MB
- 单行 ≤ 1 MB，不超过模型上下文长度
- 同一文件内所有请求须使用相同模型及思考模式
- `custom_id` 最大 256 字符
- 多模态请求的媒体文件必须使用公网可访问 URL
- 结果文件**不包含** `reasoning_content` 字段，如需思考过程请使用实时 API

支持千问 Max/Plus/Flash/Long 系列、多模态模型、向量模型等，详见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

## 机密推理

基于 TEE 硬件级机密计算，数据在传输、计算和存储过程中均处于加密状态。

- **支持模型**：`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash`、`cmaas-deepseek-v4-flash-0731`、`cmaas-deepseek-v4-pro-0813`
- **地域**：仅华北2（北京）
- **前提**：需联系商务开通，签署《特别规则》
- **限制**：专属部署与机密推理互斥，不可叠加；默认 TPM 500,000 / RPM 300

> **注意**：`cmaas-glm-5.2` 即将下线，请迁移至 `cmaas-glm-5.3`。

详见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。

## 智能路由

智能路由动态分析请求内容，从备选模型集中自动匹配最合适的模型。model-code 固定为 `auto-model-` 前缀 + 8 位随机字符。

- **路由策略**：效果优先（EFFECT_FIRST）/ 成本优先（COST_FIRST）
- **备选模型**：至少选择 2 个，由路由模型版本决定可选范围
- **协议支持**：OpenAI 兼容（Chat Completions、Responses）、Anthropic；**不支持** DashScope 原生协议
- **域名限制**：仅支持 `maas.aliyuncs.com`，不支持 `dashscope.aliyuncs.com`
- **地域**：北京 + 新加坡

详见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。

## 模型导入

支持从阿里云 OSS 导入 LoRA 微调模型，导入后可通过专属部署上线服务。

- 首次导入需完成 OSS 服务关联角色授权，并为目标 Bucket 添加 `bailian-datahub-access=read` 标签
- 当前支持千问 3.8/3.6/3.5/3/2.5 系列、GLM、Gemma、万相等基础模型（部分需白名单）
- 仅支持 LoRA 模型导入，全参微调模型不可导入
- 导入后不支持增量训练，需重新训练后再次导入

详见 [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)。

## 通用注意事项

1. **地域差异**：各方案支持的模型和价格在华北2（北京）与新加坡之间存在差异，以控制台实际展示为准。
2. **计费不可逆**：吞吐预留创建即全额扣费；专属部署成功即开始计费，与是否调用无关。
3. **协议兼容性**：吞吐预留的 Responses 协议当前不消耗预留容量；智能路由不支持 DashScope 原生协议和 `dashscope.aliyuncs.com` 域名。
4. **容量折算**：吞吐预留的 kTPM 按折算后消耗扣减，长输入和前缀缓存会显著影响实际可用容量，购买前务必使用计算器估算并考虑阶梯系数。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)



