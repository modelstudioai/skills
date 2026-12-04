# model high speed inference

百炼平台提供多种高速推理方案，覆盖从按量加速到独占算力的不同需求层次。核心路径包括：Prime 模式（即开即用的高速 API）、吞吐预留（锁定专属 TPM 容量）、独占算力部署（DTU/MU，物理隔离 GPU）以及批量推理（异步低成本）。开发者可根据延迟敏感度、吞吐保障需求和成本预算选择合适方案。

## 方案总览与选型

| 方案 | 资源隔离 | 速度提升 | 计费方式 | 适用场景 |
|------|----------|----------|----------|----------|
| **Prime 模式** | 共享公池 | TPS 1.5~2× | 按 token（与标准 API 一致） | AI 编程助手、Agent 多步推理、实时对话 |
| **吞吐预留·高速模式** | 逻辑隔离 | TPS 1.5~2× | kTPM × 时长（预付费/后付费） | 业务高峰期吞吐保障、低延迟 |
| **吞吐预留·标准模式** | 逻辑隔离 | 与标准 API 相同 | kTPM × 时长 | 稳定吞吐保障、成本优先 |
| **DTU（独占吞吐）** | 物理隔离 | 可自定义 | TPM × 时长（按月） | 微调模型部署、数据隔离、高并发 |
| **Token 按量部署** | 共享 | 平台预置 | 按 token 用量 | LoRA 微调模型效果验证 |
| **批量推理** | 共享 | 异步处理 | 实时推理的 50% | 模型评测、数据标注等离线作业 |

详细对比见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) 中的方案选型表。

## Prime 模式

Prime 模式无需额外参数，将 `model` 指定为对应的高速模型 ID 即可开启。接入域名格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`。

### 支持的模型

**文本生成**（华北2-北京）：

| 模型 ID | 输入（元/百万 Token） | 输出（元/百万 Token） | 缓存命中 |
|---------|----------------------|----------------------|----------|
| `glm-5.3-prime` | ¥16 | ¥56 | ¥4 |
| `glm-5.2-fast-preview` | ¥16 | ¥56 | ¥4 |
| `kimi-k3.1-pro-prime` | ¥26 | ¥136 | ¥1.3 |

**视频生成**：`wan3.0-video-prime`，按秒计费（480P: 0.45 元/秒，720P: 0.9 元/秒，1080P: 1.8 元/秒），计费时长 = 输入视频时长 + 输出视频时长。

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。新加坡地域价格高于北京，具体见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

### 调用示例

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

[流式输出](../concepts/streaming-output.md)时，思考内容通过 `delta.reasoning_content` 推送，回答内容通过 `delta.content` 推送。模型支持的能力与使用限制与原版模型相同。

## 吞吐预留

吞吐预留为指定模型购买专属推理容量，创建后生成**专属模型 code**，替换请求中的 `model` 参数即可消耗预留容量，不受公共限流影响。详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)。

### 关键参数

- **容量单位**：kTPM（1 kTPM = 1,000 Tokens/分钟），输入起步 200 kTPM（步长 10），输出起步 20 kTPM（步长 1）
- **推理模式**：标准模式 / 高速模式（TPS 提升 1.5~2×）
- **付费周期**：
  - 预付费/按天：两种模式均可
  - 预付费/按 8 小时时段：仅标准模式，22:00–次日 00:00 可下单
  - 后付费/按小时：仅高速模式，精确到分钟
- **溢出策略**：自动溢出（默认，超出转按量计费）或仅使用预留容量（超出返回 429）

### 容量折算规则

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数：

- **前缀缓存**：命中部分乘以缓存折算系数（如 GLM-5.2 系数 0.25，30K 命中 token 仅计 7.5 kTPM）
- **长输入阶梯**：超出边界的部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3× 计入）

购买前务必使用 TPM 容量计算器估算，并注意计算器未包含长输入阶梯放大。详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)。

### 接入调用

支持三种协议：OpenAI Chat 兼容、Anthropic 兼容、OpenAI Responses。

```python
from openai import OpenAI
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="your-dedicated-model-code",  # 替换为专属模型 code
    messages=[{"role": "user", "content": "你好"}],
)
```

响应中 `service_tier` 字段确认是否命中预留：`ptu_default`（标准）/ `ptu_fast`（高速）/ `null`（未命中，按量计费）。

> **注意**：专属模型 code 经 OpenAI Responses 协议调用时，当前**不消耗预留容量**，按量计费。需要容量保障请使用 Chat 兼容或 Anthropic 兼容协议。

### 支持的高速模式模型（华北2-北京，部分）

Qwen3.8-Max、Qwen3.7-Flash、Qwen3.7-Max、Qwen3.7-Plus、Qwen3.6-Flash、GLM-5.2、DeepSeek-v4-Flash、DeepSeek-v4-Pro 等。完整列表以控制台为准。

## 独占算力部署（DTU / MU）

DTU 面向新发布模型，按输入/输出 TPM × 时长计费（预付费按月）；MU 用于已有模型，按模型单元数量 × 时长计费。两者均提供物理隔离的独占 GPU 资源，支持基础模型和微调模型部署。

- DTU 购买时需为基准 TPM 的整数倍，生产环境建议各购买 2 倍以上
- 支持全参微调和 LoRA 微调模型
- 不主动设 RPM/TPM 上限，流量受实际承载力限制
- 新购部署优先选 DTU

详见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。

> **注意**：DTU 文档中提到 MU 与 DTU "均为预付费模式"，但 [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) 明确 MU 支持"随用随付、包月"两种计费模式，且 API 部署指南中 MU 后付费示例返回 `charge_type: post_paid`。MU 实际支持后付费，请以控制台为准。

## 批量推理

异步处理大批量请求，成本为实时推理的 50%，接口兼容 OpenAI。流程：上传 JSONL → 创建任务 → 异步处理 → 下载结果。

关键限制：
- 单文件 ≤ 50,000 请求且 ≤ 500 MB
- 单行 ≤ 1 MB
- 同一文件内所有请求须使用相同模型及思考模式
- 结果文件**不包含** `reasoning_content` 字段，如需思考过程请使用实时 API

支持千问 Max/Plus/Flash/Long 系列、多模态模型及向量模型，详见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

## 其他能力

- **智能路由**：通过 `auto-model-*` 的 model-code 自动匹配最优模型，支持效果优先/成本优先策略，仅支持文本输入和 `maas.aliyuncs.com` 域名。详见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。
- **机密推理**：基于 TEE 硬件级机密计算，端到端加密，当前仅支持北京地域，需联系商务开通。支持 `cmaas-qwen3.8-flash`、`cmaas-glm-5.3` 等模型。专属部署与机密推理互斥，不可叠加。
- **模型导入**：支持从 OSS 导入 LoRA 模型后部署，需完成 OSS 服务关联角色授权并为目标 Bucket 添加 `bailian-datahub-access=read` 标签。

## 限制与注意事项

1. **计费方式不可变更**：专属部署创建后无法切换计费方式，需先下线再重新部署。
2. **创建即扣费**：吞吐预留和 DTU/MU 预付费创建成功即全额扣费，与是否调用无关。
3. **提前退订惩罚**：MU/DTU 预付费首月内退订，日单价按 1.2 倍计费。
4. **Token 按量部署闲置释放**：一个月不使用将自动释放。
5. **地域差异**：各方案支持的模型和价格因北京/新加坡地域不同，以控制台实际展示为准。
6. **Prime 模式与吞吐预留·高速模式的定位区别**：Prime 模式按 token 计费、无容量保障；吞吐预留·高速模式按容量计费、提供确定性吞吐保障。两者 TPS 提升幅度相同（1.5~2×），但适用场景不同。

## 来源文档

- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation.md)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index/tpm-reservation-create.md)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md)


