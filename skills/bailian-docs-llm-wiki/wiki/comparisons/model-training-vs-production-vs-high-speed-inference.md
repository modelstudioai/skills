# 模型训练、生产部署与高速推理方案对比

## 背景与目的

百炼平台围绕大模型的全生命周期提供了三大能力模块：**模型训练**（Model Training）、**模型生产**（Model Production）和**高速推理**（High-Speed Inference）。三者在功能上存在递进关系——训练产出定制模型，生产将模型交付为在线服务，推理则保障服务的性能与成本。然而，各模块在接入方式、支持范围、计费逻辑和地域可用性上差异显著，开发者在技术选型时容易混淆。

本文从输入输出格式、API 端点、支持模型、计费方式、典型场景等维度进行横向对比，帮助开发者快速定位最适合自身业务阶段的方案组合。

---

## 核心定位对比

| 维度 | 模型训练 | 模型生产 | 高速推理 |
|------|---------|---------|---------|
| **核心目标** | 通过数据驱动优化模型效果 | 将模型资产交付为可调用的在线服务 | 保障推理性能、降低成本、满足隔离要求 |
| **所处阶段** | 模型开发期 | 模型上线期 | 模型运行期 |
| **主要用户** | 算法工程师、数据科学家 | MLOps 工程师、后端开发者 | 应用开发者、架构师 |
| **产出物** | 微调后的模型 ID / Checkpoint | 在线推理 Endpoint / 专属模型 code | 加速后的推理响应 |

---

## 关键维度详细对比

### 1. 输入格式

| 方案 | 输入格式 | 说明 |
|------|---------|------|
| **模型训练 — SFT** | `.jsonl`（ChatML messages 多轮结构） | 文本生成；多模态为 `.zip`（data.jsonl + 媒体文件） |
| **模型训练 — DPO** | `.jsonl`（chosen/rejected 偏好对） | 至少 100 条 |
| **模型训练 — CPT** | `.jsonl`（纯文本 `{text}`） | ≥5000 万 Token |
| **模型训练 — RL/OPD** | `.jsonl`（messages + rollout_extra）+ Python 函数组件 | 需编写 Rollout/Reward 函数 |
| **模型生产 — 调优 API** | `training_file_ids`（已上传文件 ID）或 `training_datasets`（OSS 挂载） | 二选一，验证集可自动划分 |
| **模型生产 — 模型导入** | OSS Bucket 中的权重文件（full/lora） | 需完成 OSS 授权 |
| **高速推理 — Prime/吞吐预留** | OpenAI Chat 兼容 JSON（messages 数组） | 替换 `model` 参数即可 |
| **高速推理 — DTU 部署** | OpenAI Chat 兼容 JSON | 必须使用业务空间专属域名 |

### 2. 输出格式

| 方案 | 输出内容 | 关键字段 |
|------|---------|---------|
| **模型训练** | 任务状态 + 产出模型 ID | `output.status`（SUCCEEDED/FAILED）、`output.finetuned_output` |
| **模型生产 — 部署** | 部署实例信息 + 专属模型 code | `deployment_id`、`model_code`、`status` |
| **模型生产 — 压缩** | 压缩后模型 ID | 量化后的模型用于后续部署 |
| **高速推理 — Prime** | 标准 Chat Completion 响应 | `choices[].message.content`；GLM-5.2 额外返回 `reasoning_content` |
| **高速推理 — 吞吐预留** | 标准响应 + 容量命中标识 | `service_tier`: `ptu_default`（标准）/ `ptu_fast`（高速） |
| **高速推理 — 批量推理** | 异步结果文件 | 成本为实时推理的 50% |

### 3. 支持模型范围

| 方案 | 文本生成 | 图像生成 | 视频生成 | 语音合成 | 决策模型 |
|------|---------|---------|---------|---------|---------|
| **模型训练** | Qwen 系列（SFT/DPO/CPT/RL/OPD） | 万相/千问图像（SFT-LoRA） | 万相（SFT-LoRA） | CosyVoice / Qwen-Audio-TTS | decision-model-preview |
| **模型生产** | Qwen 系列（cpt/sft/efficient_sft/dpo） | wan2.7-image、qwen-image 系列 | wan2.7-i2v、wan2.5/2.2 系列 | cosyvoice-v3-flash | — |
| **高速推理 — Prime** | GLM-5.3/5.2、Kimi-K3.1-Pro | — | wan3.0-video-prime | — | — |
| **高速推理 — 吞吐预留** | Qwen4-Max、Qwen3.8/3.7 系列、GLM-5.3/5.2、DeepSeek-v4、Kimi-K2.6 等 | — | — | — | — |
| **高速推理 — DTU** | 支持微调模型（全参/LoRA）部署 | — | — | — | — |

> **注意**：模型训练覆盖的模型类型最广（含决策模型），高速推理的 Prime 模式当前仅支持特定第三方模型的加速版本，吞吐预留覆盖面较广但以文本生成为主。

### 4. API 端点与接入方式

| 方案 | 核心 API 路径 | 域名 | 协议 |
|------|-------------|------|------|
| **模型训练 — 控制台** | 控制台 UI 操作 | bailian.console.aliyun.com | Web |
| **模型训练 — REST API** | `POST /api/v1/fine-tunes` | dashscope.aliyuncs.com | DashScope HTTP |
| **模型训练 — RL/OPD** | `AgenticRL().run()` SDK | DashScope SDK 内部路由 | Python SDK |
| **模型生产 — 调优/压缩** | `/api/v1/fine-tunes/*` | dashscope.aliyuncs.com | DashScope HTTP |
| **模型生产 — 部署** | `POST /api/v1/deployments` | dashscope.aliyuncs.com 或 maas.aliyuncs.com | DashScope HTTP |
| **模型生产 — DTU 部署** | `POST /api/v1/deployments` | `{WorkspaceId}.{region}.maas.aliyuncs.com`（**必须**） | DashScope HTTP |
| **高速推理 — Prime** | `/compatible-mode/v1/chat/completions` | `{workspace_id}.cn-beijing.maas.aliyuncs.com` | OpenAI 兼容 |
| **高速推理 — 吞吐预留** | `/compatible-mode/v1/chat/completions` | dashscope.aliyuncs.com 或业务空间域名 | OpenAI / Anthropic 兼容 |
| **高速推理 — 智能路由** | `/api/v1/deployments`（plan=mr） | dashscope.aliyuncs.com | DashScope HTTP |

> **关键差异**：DTU 部署**强制要求**业务空间专属域名（maas.aliyuncs.com），不可使用公共 dashscope 域名；Prime 模式同样需要业务空间域名。吞吐预留通过 Responses 协议调用时**不消耗预留容量**，需注意协议选择。

### 5. 计费方式

| 方案 | 计费模式 | 计费单位 | 备注 |
|------|---------|---------|------|
| **模型训练 — SFT/DPO/CPT（控制台）** | 按 Token 或训练单元 | Token 数 / 训练单元·小时 | 控制台可选训练单元 |
| **模型训练 — SFT/DPO/CPT（API）** | 仅按 Token | Token 数 | API 创建不支持训练单元 |
| **模型训练 — RL** | 按训练单元·小时 | IV 型 24 实例约 984 元/小时 | 需联系商务开通 |
| **模型生产 — 部署（MU/DTU）** | TPM × 时长 | 按月预付费 | DTU 独占 GPU |
| **模型生产 — Token 按量部署** | 按 Token 用量 | 不使用不计费 | 适合 LoRA 验证 |
| **高速推理 — Prime** | 按 Token（与标准 API 一致） | 输入/输出分别计价 | 速度提升但单价不变 |
| **高速推理 — 吞吐预留（标准）** | kTPM × 时长 | 预付费/按天或 8 小时时段 | 速度与标准 API 相同 |
| **高速推理 — 吞吐预留（高速）** | kTPM × 时长 | 预付费/按天或后付费/按小时 | TPS 提升 1.5~2 倍 |
| **高速推理 — 批量推理** | 按 Token（半价） | 实时推理价格的 50% | 异步处理 |
| **高速推理 — 机密推理** | 按 Token 目录价 | TEE 硬件加密 | 金融/医疗场景 |
| **高速推理 — 智能路由** | 按实际路由模型计费 | 仅后付费 | 动态匹配最优模型 |

### 6. 地域可用性

| 能力 | 华北2（北京） | 新加坡 | 弗吉尼亚 |
|------|:-----------:|:-----:|:-------:|
| SFT 微调（高效/全参） | ✅ | ✅ | — |
| DPO / CPT / RL / OPD | ✅ | ❌ | — |
| 数据集 OSS 挂载 | ✅ | ❌ | — |
| 模型压缩 | ✅ | ❌ | — |
| Checkpoint 管理 API | ✅ | ❌ | — |
| 图像/视频/语音微调 | ✅ | 部分图像模型 | — |
| Prime 模式 | ✅ | ✅（价格略高） | — |
| 吞吐预留 | ✅ | 以控制台为准 | — |
| DTU 部署 | ✅ | ✅ | ✅ |
| 数据清洗与增强 | ✅ | ❌ | — |
| 日志回流 | ✅ | ✅ | — |

---

## 典型场景与适用建议

### 场景一：从零构建领域专属模型

**推荐路径**：模型训练 → 模型生产（部署）→ 高速推理（DTU）

| 阶段 | 推荐方案 | 理由 |
|------|---------|------|
| 领域知识注入 | CPT 持续预训练 | ≥5000 万 Token 的领域语料注入 |
| 任务适配 | SFT 监督微调 | ≥1000 条指令数据，学会特定任务格式 |
| 质量对齐 | DPO 偏好优化 | 引入负反馈降低幻觉 |
| 上线部署 | DTU 独占吞吐 | 物理隔离，支持全参微调模型 |
| 性能保障 | DTU 本身即独占 GPU | 高并发低延迟 |

### 场景二：快速提升现有 API 调用速度

**推荐路径**：高速推理（Prime 模式）

- **零改动接入**：仅替换 `model` 参数为 Prime 模型 ID
- **成本不变**：计费逻辑与标准 API 完全一致
- **典型场景**：AI 编程助手、Agent 多步推理、实时对话
- **限制**：当前仅支持 GLM-5.3/5.2、Kimi-K3.1-Pro、wan3.0-video 等特定模型

### 场景三：业务高峰期吞吐保障

**推荐路径**：高速推理（吞吐预留）

| 子场景 | 推荐模式 | 理由 |
|--------|---------|------|
| 延迟敏感 + 高峰保障 | 吞吐预留·高速模式 | TPS 提升 1.5~2 倍 + 锁定容量 |
| 稳定负载 + 成本优先 | 吞吐预留·标准模式 | 价格较低，速度够用 |
| 突发流量兜底 | 开启自动溢出策略 | 超出预留部分自动转按量计费 |

> **容量规划提示**：长输入（>32K）存在阶梯放大系数，前缀缓存命中可降低消耗。购买前务必使用控制台 TPM 容量计算器估算，并自行上浮长输入场景的建议值。

### 场景四：LoRA 微调模型效果验证

**推荐路径**：模型训练（SFT-LoRA）→ 模型生产（Token 按量部署）

- 训练成本低（高效训练）
- 部署不使用不计费，适合 A/B 测试
- 验证通过后可升级为 DTU 部署获取性能保障

### 场景五：离线批量评测与数据标注

**推荐路径**：高速推理（批量推理）

- 成本仅为实时推理的 **50%**
- 异步处理，无延迟要求
- 适合模型评测、大规模数据标注、离线内容生成

### 场景六：高安全等级行业应用

**推荐路径**：高速推理（机密推理）

- TEE 硬件级加密，端到端安全
- 独立资源池，数据不出 enclave
- 适合金融风控、医疗影像分析等合规场景

### 场景七：多模型混合调度

**推荐路径**：高速推理（智能路由）

- 动态匹配最优模型，平衡成本与效果
- 仅后付费，按实际路由到的模型计费
- 适合模型矩阵管理、A/B 测试自动化

---

## 技术选型决策树

```
你的需求是什么？
│
├─ 需要定制模型效果
│   ├─ 有领域语料（≥5000万Token）→ CPT 持续预训练
│   ├─ 有指令数据（≥

## 被对比主题页

- [model training](../guides/model-training.md)
- [model production](../api/model-production.md)
- [model high speed inference](../guides/model-high-speed-inference.md)


