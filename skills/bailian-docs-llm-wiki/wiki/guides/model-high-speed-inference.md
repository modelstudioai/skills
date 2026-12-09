# model high speed inference

百炼平台的模型高速推理能力覆盖多种场景：通过 Prime 模式获得 1.5~2 倍 TPS 提升、通过吞吐预留锁定专属容量保障高峰期稳定性、通过独占算力部署（DTU）实现物理隔离的 GPU 资源专享。此外，平台还提供批量推理（成本减半）、智能路由（自动选模）、机密推理（TEE 加密）等差异化推理方案，开发者可根据延迟、吞吐、成本与安全需求灵活选型。

---

## 核心推理加速方案

### Prime 模式

Prime 模式面向对输出速度敏感的场景（AI 编程助手、Agent 多步推理、实时对话），将 TPS 提升至标准 API 的 **1.5~2 倍**，计费逻辑与标准 API 一致（按输入/输出 token 计费）。详见 [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md)。

**使用方式**：将 `model` 参数指定为 Prime 模型 ID 即可开启，无需额外参数。接入域名格式：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

**支持的模型（华北2-北京）**：

| 模型 ID | 类型 | 输入单价（元/百万Token） | 输出单价（元/百万Token） |
|---------|------|------------------------|------------------------|
| `glm-5.3-prime` | 文本生成 | ¥16 | ¥56 |
| `glm-5.2-fast-preview` | 文本生成 | ¥16 | ¥56 |
| `kimi-k3.1-pro-prime` | 文本生成 | ¥26 | ¥136 |
| `wan3.0-video-prime` | 视频生成 | 按秒计费（480P: 0.45元/秒） | — |

> **注意**：GLM-5.2 的 Prime 模式模型名称仍为 `glm-5.2-fast-preview`，而非 `glm-5.2-prime`。新加坡地域价格高于北京，具体以控制台为准。

**调用示例**：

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

流式输出时，思考内容通过 `delta.reasoning_content` 推送，回答内容通过 `delta.content` 推送。

---

### 吞吐预留

吞吐预留为指定模型购买**专属推理容量**，确保业务高峰期不受公共限流影响。购买后系统生成专属模型 code，替换 API 请求中的 `model` 参数即可消耗预留容量。详见 [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md)。

**两种推理模式**：

| 维度 | 标准模式 | 高速模式 |
|------|---------|---------|
| TPS | 与标准 API 相同 | 提升 1.5~2 倍 |
| 付费周期 | 预付费/按天、预付费/按8小时时段 | 预付费/按天、后付费/按小时 |
| 适用场景 | 常规吞吐保障 | 高吞吐、低延迟 |

**容量单位**：kTPM（1 kTPM = 1,000 Tokens/分钟），输入起步 200 kTPM（步长 10），输出起步 20 kTPM（步长 1）。

**溢出策略**：
- **自动溢出**（默认）：超出部分转按量计费，业务不中断
- **仅使用预留容量**：超出返回 429 限流错误，不产生额外费用

**支持高速模式的模型（北京）**：Qwen3.8-Max、Qwen3.7-Flash、Qwen3.7-Max、Qwen3.7-Plus、Qwen3.6-Flash、GLM-5.2、DeepSeek-v4-Flash、DeepSeek-v4-Flash-0731、DeepSeek-v4-Pro。

> **注意**：Qwen4-Max、GLM-5.4、GLM-5.3、Kimi-K2.6 等模型目前仅支持标准模式，不支持高速模式。各地域支持情况不同，以控制台展示为准。

#### 创建与接入

完整流程见 [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md)：

1. 在控制台「模型推理 > 吞吐预留」创建预留，选择模型、推理模式、容量与付费周期
2. 创建成功后复制**专属模型 code**
3. 将 `model` 参数替换为该 code 发起调用

支持三种协议接入：OpenAI Chat 兼容、Anthropic 兼容、OpenAI Responses。

> **注意**：通过 OpenAI Responses 协议调用专属模型 code 时，当前**不消耗预留容量、按量计费**。需要容量保障请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

**验证命中预留容量**：检查响应中 `service_tier` 字段——`ptu_default`（标准模式）或 `ptu_fast`（高速模式）表示命中预留。

#### 长输入与前缀缓存折算

购买的 kTPM 按**折算后**消耗扣减，而非原始 token 数。详见 [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md)。

- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3x 计入）
- **前缀缓存折算系数**：命中缓存的输入按折扣计入（如 GLM-5.2 缓存系数 0.25，30K 命中仅计 7.5 kTPM）

购买前务必使用 TPM 容量计算器估算，并考虑长输入阶梯的放大效应。

---

### 独占算力部署（DTU / MU）

独占算力部署提供物理隔离的 GPU 资源，支持基础模型与自定义微调模型。详见 [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)。

| 方案 | 计量方式 | 适用模型 | 特点 |
|------|---------|---------|------|
| **DTU** | 输入/输出 TPM × 时长（按月预付费） | 新发布模型 | 更直接的吞吐保障，全托管 |
| **MU** | 模型单元数量 × 时长 | 已有模型 | 支持自定义性能指标、PD 分离 |

新购部署优先选择 DTU。两者均支持微调模型部署，不主动设 RPM/TPM 上限。

**与其他方案的对比**：

| 维度 | DTU | 吞吐预留·高速模式 | Token 按量 |
|------|-----|------------------|-----------|
| 资源隔离 | 物理隔离 | 逻辑隔离 | 共享公池 |
| 微调模型 | 全参 + LoRA | 不支持 | 仅 LoRA |
| 计费模式 | TPM 额度 × 时长 | TPM 额度 × 时长 | Token 用量 |

---

## 其他推理方案

### 批量推理

适用于无需实时响应的场景（模型评测、数据标注），成本为实时推理的 **50%**。详见 [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md)。

- 上传 JSONL 文件（≤50,000 请求，≤500 MB），异步处理后下载结果
- 接口兼容 OpenAI，支持千问全系列、向量模型等
- 同一文件内所有请求须使用相同模型及思考模式

关键限制：单行 ≤6 MB；`custom_id` ≤256 字符；多模态媒体文件必须使用公网可访问 URL；批量结果文件不包含 `reasoning_content` 字段。

### 智能路由

通过动态分析请求内容，在备选模型集中自动匹配最合适的模型。详见 [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md)。

- model-code 固定为 `auto-model-XXXXXXXX` 格式
- 两种策略：**效果优先**（选最强模型）/ **成本优先**（满足效果下限前提下选轻量模型）
- 至少选择 2 个备选模型
- 仅支持 `maas.aliyuncs.com` 域名，不支持 `dashscope.aliyuncs.com`
- 按量计费，按实际路由模型的 token 价格收费

### 机密推理

基于 TEE 硬件级机密计算，数据在传输、计算和存储过程中均加密。详见 [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md)。

- 当前仅支持华北2（北京）地域
- 需联系商务开通并签署《特别规则》
- 支持模型：`cmaas-qwen3.8-flash`、`cmaas-glm-5.3`、`cmaas-deepseek-v4.1-flash` 等
- 按 Token 目录价计费，通过专用 SDK 调用
- **不能与专属部署叠加使用**，两者互斥

> **注意**：`cmaas-glm-5.2` 即将下线，建议迁移至 `cmaas-glm-5.3`。

### Token 按量部署

仅支持 LoRA 微调模型，不使用不计费，适用于调优后效果验证。详见 [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md)。吞吐/并发和生成速度由平台预置，用户不可调。一个月内不使用将自动释放。

---

## 方案选型速查

| 需求场景 | 推荐方案 | 关键特征 |
|---------|---------|---------|
| 输出速度敏感（编程助手、实时对话） | Prime 模式 | TPS 1.5~2x，按 token 计费，零改动接入 |
| 高峰期吞吐保障 | 吞吐预留（标准/高速） | 锁定容量，不受公共限流 |
| 物理隔离 + 微调模型部署 | DTU 独占算力 | GPU 独占，支持全参/LoRA |
| 大批量离线处理 | 批量推理 | 成本 50%，异步处理 |
| 自动选模降本 | 智能路由 | 动态匹配，按量计费 |
| 数据安全合规 | 机密推理 | TEE 加密，端到端安全 |
| 微调模型低成本验证 | Token 按量部署 | 不使用不计费 |

---

## 通用注意事项

1. **计费即时生效**：吞吐预留创建成功即全额扣费，与是否发起调用无关；专属部署成功后即开始计费。
2. **计费方式不可变更**：服务创建后无法切换计费方式，需先下线再重新部署。
3. **地域差异**：各方案在北京与新加坡的支持模型、价格存在差异，以控制台实际展示为准。
4. **模型导入**：支持从 OSS 导入 LoRA 模型后部署，需完成 OSS 授权与 Bucket 标签配置，详见 [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md)。

## 来源文档

- [模型推理](../../raw/model-user-guide/model-high-speed-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/model-high-speed-inference)
- [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/prime-mode)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation)
- [创建、接入与管理](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-create.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-create)
- [长输入与前缀缓存](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-long-input.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-long-input)
- [批量推理](../../raw/model-user-guide/model-high-speed-inference/batch-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-inference)
- [模型部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-index)
- [模型导入](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-import.md) · [官网](https://help.aliyun.com/zh/model-studio/model-import)
- [专属部署概述](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-introduction)
- [部署模式](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-modes)
- [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/dtu-model-deployment)
- [API 部署指南](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-quick-start)
- [智能路由](../../raw/model-user-guide/model-high-speed-inference/model-routing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-routing)
- [机密推理](../../raw/model-user-guide/model-high-speed-inference/confidential-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/confidential-inference)
- [Token 按量部署](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/model-deployment-token.md) · [官网](https://help.aliyun.com/zh/model-studio/model-deployment-token)
- [吞吐预留](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation-index.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-index)


