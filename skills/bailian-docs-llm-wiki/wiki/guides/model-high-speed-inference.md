# model high speed inference

百炼平台的模型推理能力涵盖多种加速与容量保障方案，包括 Prime 模式（高速输出）、吞吐预留（专属容量锁定）、批量推理（异步低成本处理）、专属部署（独占 GPU 资源）、机密推理（TEE 安全计算）以及智能路由（动态选模）。开发者可根据延迟敏感度、吞吐需求、安全等级和成本预算选择合适的推理方式。

---

## 核心功能概览

| 功能 | 核心价值 | 计费方式 |
|------|----------|----------|
| **Prime 模式** | TPS 提升至标准 API 的 1.5~2 倍 | 按 token 计费，与标准 API 一致 |
| **吞吐预留** | 锁定专属推理容量，不受公共限流影响 | 按 kTPM × 时长预付费/后付费 |
| **批量推理** | 异步处理大批量请求，成本为实时推理的 50% | 按 token 计费（半价） |
| **专属部署（DTU/MU）** | 独占 GPU，物理隔离，支持微调模型 | TPM × 时长 或 模型单元 × 时长 |
| **机密推理** | TEE 硬件级加密，端到端安全保障 | 按 token 目录价计费 |
| **智能路由** | 自动匹配最优模型，平衡效果与成本 | 按实际路由模型的 token 用量计费 |

---

## Prime 模式

[Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)面向对输出速度敏感的场景（AI 编程助手、Agent 多步推理、实时对话），无需额外参数即可开启。

### 使用方式

将 `model` 参数指定为 Prime 模型 ID，接入业务空间专属域名：

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5.3-prime",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": true
  }'
```

### 支持的模型（华北2-北京）

| 模型 ID | 输入单价（元/百万Token） | 输出单价 | 缓存命中 |
|---------|------------------------|----------|----------|
| glm-5.3-prime | ¥16 | ¥56 | ¥4 |
| glm-5.2-fast-preview | ¥16 | ¥56 | ¥4 |
| kimi-k3.1-pro-prime | ¥26 | ¥136 | ¥1.3 |
| wan3.0-video-prime | 按秒计费（480P: 0.45元/秒） | — | — |

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。视频模型 `wan3.0-video-prime` 按输入+输出视频总秒数计费，价格由输出分辨率决定。

---

## 吞吐预留

[吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)为指定模型购买专属推理容量，生成专属模型 code 替换 `model` 参数即可调用。

### 推理模式

- **标准模式**：速度与标准 API 相同，价格较低
- **高速模式**：速度提升 1.5~2 倍，适合高吞吐低延迟场景

### 关键参数

| 参数 | 说明 |
|------|------|
| 容量单位 | kTPM（1 kTPM = 1,000 Tokens/分钟） |
| 输入起步 | 200 kTPM，步长 10 kTPM |
| 输出起步 | 20 kTPM，步长 1 kTPM |
| 溢出策略 | 自动溢出（默认，转按量计费）/ 仅使用预留容量（超出返回 429） |

### 付费周期

| 周期 | 适用模式 | 说明 |
|------|----------|------|
| 预付费/按天 | 标准 + 高速 | 按自然日一次性支付 |
| 预付费/按 8h | 仅标准 | 当日 22:00–次日 00:00 可下单 |
| 后付费/按小时 | 仅高速 | 按实际使用时长计费，精确到分钟 |

### 接入调用

创建成功后复制专属模型 code，替换 `model` 参数发起调用。支持 OpenAI Chat 兼容、Anthropic 兼容、OpenAI Responses 三种协议。通过响应中 `service_tier` 字段确认是否命中预留容量：`ptu_default`（标准）或 `ptu_fast`（高速）。

> **注意**：专属模型 code 经 OpenAI Responses 协议调用时，当前不消耗预留容量而是按量计费。需要容量保障请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

### 长输入与前缀缓存折算

购买的 kTPM 按折算后消耗扣减，而非原始 token 数。详见[长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

- **缓存折算系数**：命中缓存的 token 乘折扣系数（如 GLM-5.2 系数 0.25，30K 命中仅计 7.5 kTPM）
- **长输入阶梯系数**：超出边界部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3x）

示例：Qwen3.7-Flash 50K 输入无缓存 → 消耗 86 kTPM（32×1 + 18×3）；前 30K 命中缓存 → 消耗 62 kTPM。

---

## 批量推理

[批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)适用于模型评测、数据标注等无需实时响应的场景，成本为实时推理的 50%。

### 工作流程

1. 上传 JSONL 文件（每行一个请求，含 `custom_id`、`method`、`url`、`body`）
2. 创建批量任务，系统异步处理
3. 下载结果文件和错误文件

### 限制

- 单文件 ≤ 50,000 请求且 ≤ 500 MB
- 单行 ≤ 6 MB
- 同一文件内所有请求须使用相同模型及思考模式
- `custom_id` 最大 256 字符
- 多模态请求的媒体文件必须使用公网可访问 URL

### 支持模型（华北2-北京）

文本生成：qwen4-max、qwen3.8-max/flash、qwen3.7-max/plus/flash、qwen3.6-plus/flash、qwen3.5-plus/flash、qwen-long 等。多模态：qwen3-vl-plus、qwen-vl-ocr、qwen3.5-omni-plus/flash。向量：text-embedding-v1~v4、qwen3.7-text-embedding 等。

> **注意**：qwen4/qwen3.8/qwen3.7/qwen3.6/qwen3.5 系列默认开启思考模式，建议显式设置 `enable_thinking` 参数。该参数须作为 `body` 顶层参数传入，不能放在 `extra_body` 中。

---

## 专属部署

[专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)提供独占 GPU 资源的推理服务，支持基础模型与微调模型。

### 部署方案对比

| 维度 | DTU（独占吞吐） | MU（模型单元） | Token 按量 |
|------|----------------|---------------|-----------|
| 计量 | 输入/输出 TPM × 时长 | 模型单元数 × 时长 | Token 用量 |
| 资源隔离 | 物理隔离 | 物理隔离 | 共享 |
| 微调模型 | 全参 + LoRA | 全参 + LoRA | 仅 LoRA |
| 性能自定义 | 平台托管 | 支持自定义指标 | 不可调 |
| 适用场景 | 新发布模型优先选择 | 已有模型 | 效果验证/低成本 |

新购部署优先选择 DTU。MU 支持 PD 分离计算模式与自动续费。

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

`plan` 取值：`mu`（模型单元）或 `lora`（Token 按量 LoRA 部署）。

> **注意**：计费方式在服务创建后无法更改，需先下线/删除再重新部署。预付费首月内提前退订，日单价按 1.2 倍计费。

---

## 机密推理

[机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)基于 TEE 硬件机密计算，数据在传输、计算和存储过程中均加密。

### 关键特性

- 端到端加密：HTTPS 之上建立业务层加密通道，会话密钥不落盘
- 远程证明：客户端可验证 TEE 硬件报告真实性
- 与专属部署互斥，不支持叠加使用

### 支持模型

`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash`、`cmaas-deepseek-v4-flash-0731`、`cmaas-deepseek-v4-pro-0813`

### 使用流程

1. 联系商务开通服务，签署《特别规则》
2. 在控制台创建机密推理部署（每个模型独立创建）
3. 通过机密推理 SDK 调用，`model` 参数填部署列表中的模型 Code

当前仅支持华北2（北京）地域，默认 TPM 上限 500,000、RPM 上限 300。

---

## 智能路由

[智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)通过动态分析请求内容，从备选模型集中自动匹配最合适的模型。

### 路由策略

| 策略 | 机制 | 适用场景 |
|------|------|----------|
| 效果优先 | 选备选集内效果最强的模型 | 关键业务、复杂推理 |
| 成本优先 | 满足效果下限前提下调度轻量模型 | 成本敏感、高并发 |

### 使用方式

创建后获得 `auto-model-XXXXXXXX` 格式的 model-code，替换 `model` 参数即可调用：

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
print(resp.model)  # 实际执行的模型名
```

### 限制

- 仅支持文本输入
- 仅支持 `maas.aliyuncs.com` 域名，不支持 `dashscope.aliyuncs.com`
- 支持 OpenAI 兼容（Chat Completions、Responses）与 Anthropic 协议，不支持 DashScope 原生协议
- 备选模型至少选择 2 个
- 按实际路由模型的账号/业务空间配额限流

---

## 方案选型建议

| 需求场景 | 推荐方案 |
|----------|----------|
| 实时对话/编程助手，追求低延迟 | Prime 模式 |
| 业务高峰期需稳定吞吐保障 | 吞吐预留（高速模式） |
| 大批量离线评测/标注 | 批量推理 |
| 微调模型上线/物理隔离/自定义性能 | 专属部署（DTU） |
| 高安全等级/合规要求 | 机密推理 |
| 多模型混合调用，自动平衡效果与成本 | 智能路由 |

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)


