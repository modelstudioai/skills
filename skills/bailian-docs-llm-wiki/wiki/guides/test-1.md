# test 1

本页面汇总阿里云百炼平台的计费体系，涵盖新人免费额度、按量调用价格、训练与部署计费、吞吐预留、节省计划及预算管理等核心模块。开发者可据此了解各计费方式的适用场景、关键参数和成本控制手段。

---

## 计费体系概览

百炼平台默认采用**按量后付费**模式，同时提供多种成本优化方案。完整计费文档索引见 [模型计费](../../raw/model-user-guide/test-1.md)，主要包含以下子模块：

| 计费类型 | 适用场景 | 核心机制 |
|---------|---------|---------|
| 新人免费额度 | 首次开通试用 | 每模型独立发放约 100 万 Token，90 天有效 |
| 按量调用计费 | 日常实时推理 | 按输入/输出 Token 数 × 单价结算 |
| 训练与部署计费 | 模型微调和专属部署 | 按训练 Token 或算力时长计费 |
| 吞吐预留（PTU） | 稳定高并发场景 | 预购专属容量，容量内不额外收费 |
| 节省计划 | 长期稳定使用 | 承诺月消费换阶梯折扣，最高 5.3 折 |
| 预算管理 | 费用上限控制 | 按账号/空间/Key 设月度预算与告警 |

---

## 新人免费额度

首次开通百炼并完成实名认证后，系统自动发放各模型的免费额度，无需手动领取。详细规则参见 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

### 关键规则

- **地域限制**：仅华北2（北京）地域享有免费额度，其他地域无免费额度。
- **有效期**：90 天，从开通百炼、模型发布或申请通过之日起计算（取较晚者）。到期或用尽后不可补发、延期或重置。
- **额度独立性**：不同模型（含同一模型的不同快照版本，如 `qwen-max` 与 `qwen-max-2026-05-17`）各自拥有独立额度，不互通、不共享。
- **适用范围**：仅抵扣实时推理费用。Batch 调用、模型调优、模型部署、自定义模型等不支持用免费额度抵扣。
- **主账号与 RAM 子账号共享**同一模型的免费额度。

### 免费额度用完即停

开启后，额度耗尽时返回 HTTP 403（错误码 `AllocationQuota.FreeTierOnly`），不会继续扣费。该功能**默认关闭**，可在控制台免费额度页面单个或批量开启。

> **注意**：生产环境不建议开启此功能，以免额度耗尽导致服务不可用。开关配置生效存在延迟，变更期间仍可能产生计费。

---

## 模型调用价格

模型调用按输入 Token 和输出 Token 分别计费，部分模型实行阶梯计费（单价取决于单次请求的输入 Token 总量）。完整价格表参见 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。

### 千问 Max 系列参考价格（华北2·北京）

| 模型 ID | 输入单价（元/百万Token） | 输出单价（元/百万Token） | 免费额度 |
|---------|----------------------|----------------------|---------|
| qwen4-max | 10 | 30 | 100 万 Token |
| qwen3.8-max | 12 | 36 | 100 万 Token |
| qwen3.7-max | 12 | 36 | 无 |
| qwen-max（旧版） | 2.4 | 9.6 | 无 |

### 影响计费的因素

- **Batch 调用**：支持 Batch 的模型，输入和输出单价均按实时推理价格的 **50%** 计费。
- **上下文缓存**：缓存命中的输入 Token 按标准输入单价的 **10%** 计费；显式缓存创建按 **125%** 计费。
- Batch 折扣与缓存折扣**不能同时生效**。
- 不同地域（新加坡、弗吉尼亚、法兰克福等）价格不同，海外地域通常高于北京。

> **注意**：[新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md) 中列出的已下架免费额度模型（如 `qwen-max`、`qwen-plus`、`deepseek-r1` 等），新用户不再获得这些模型的免费额度，但价格表中仍可能列出其调用单价。请以控制台实际展示为准。

---

## 模型训练与部署计费

训练完成后的模型需先完成**部署**才能评测和调用。详细计费规则参见 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。

### 文本生成模型训练

计费公式：

```
训练费用 = (训练数据 Token 总数 + 混合训练数据 Token 总数) × 循环次数 × 训练单价
```

部分参考价格（华北2·北京）：

| 模型 | 训练单价（元/千Token） |
|-----|---------------------|
| qwen3.8-27b | 0.05 |
| qwen3-32b | 0.04 |
| qwen3-8b | 0.006 |
| qwen2.5-72b-instruct | 0.15 |

### 图像/视频生成模型训练

- **万相图像**（wan2.7-image-pro）：0.08 元/千Token，训练 Token 总量 ≈ `max_steps × L_step`。
- **千问图像**（qwen-image-2.0）：0.02 元/千Token，训练 Token 总量 = `n_epochs × N × (max_pixels / 1024) × GPU系数`。
- **万相视频**（wan2.7-i2v）：2 元/千Token，单条视频最多按 10 秒计费。

> **注意**：GPU 系数随任务调度动态调整，示例中取 8 仅用于演示。实际消耗以微调任务状态接口返回的 `usage` 字段为准。`batch_size` 不参与计费。

---

## 吞吐预留计费

吞吐预留按所选周期购买专属推理容量，容量内调用不额外收费。详细规则参见 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

### 核心参数

- **计量单位**：kTPM（1 kTPM = 1,000 Tokens/分钟）
- **输入容量**：起步 200 kTPM，步长 10 kTPM
- **输出容量**：起步 20 kTPM，步长 1 kTPM
- **购买时长**：1~30、60、90、120、365 天（按自然日计费）

### 推理模式与付费方式

| 模式 | TPS | 付费方式 |
|-----|-----|---------|
| 标准模式 | 与标准 API 相同 | 预付费（按天）、预付费（按 8h，仅冷门时段） |
| 高速模式 | 1.5~2 倍提升 | 预付费（按天）、后付费（按小时） |

计费公式（预付费按天）：

```
预留费用 = 购买天数 × (输入单价 × 输入kTPM + 输出单价 × 输出kTPM)
```

### 容量换算

长输入按阶梯系数折算，缓存命中部分按缓存折算系数折算。例如 qwen3.7-flash 在 32K~256K 区间系数为 3x，缓存折算系数 0.2。

---

## 节省计划与资源包

详见 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

### AI 通用型节省计划（推荐）

通过承诺月消费金额换取阶梯折扣，覆盖阿里直供的绝大部分模型：

- **A 类**（千问、向量、排序等）：最高 6.8 折（全预付 24 个月 100 万+）
- **B 类**（图像、语音、视频）：最高 5.3 折
- **C 类**（DeepSeek、Kimi、GLM 等）：可抵扣但**无折扣**，按原价 1:1 消耗额度；仅阿里直供版本支持

关键约束：
- 月承诺金额 1,000 元起，购买时长 3/6/12/24 个月
- 额度按**动态月**分配，当月未用完自动清零，不累积
- 不支持抵扣：模型调优、模型部署、联网搜索插件、MCP 广场等费用
- 购买后自动生效，使用百炼通用 API Key 接入，费用自动抵扣

---

## 账单查询与成本管理

详见 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

### 出账时效

- **大模型推理**：分钟级出账（通常 2~10 分钟）
- **批量推理、模型训练、知识库**：小时级出账

### 账单实例 ID 格式（推理）

以英文分号 `;` 分隔：`ApiKeyID;业务空间ID;模型名称;输入/输出类型;调用渠道;免费额度用完即停标识`

常见调用渠道值：空（API 调用）、`bmp`（控制台体验）、`batch`（批量推理）、`app`（应用）、`RAG`（知识库）等。

### 停止计费

- **停止推理**：停止 API 调用或删除 API Key
- **停止训练**：确保无进行中的训练任务
- **停止部署**：下线或删除已部署模型；预付费按天的还需在退订管理页面退订（已使用部分按 1.2 倍系数结算）

---

## 预算管理

详见 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

支持按**账号**、**业务空间**、**API Key** 三个粒度设置月度预算上限与告警阈值。

### 关键限制

- 仅统计**阿里直供模型**的 API 按量付费费用（实付金额）
- 三方直供模型费用、训练费用、PTU/DTU 费用**不计入**预算
- 节省计划抵扣、优惠券抵扣等未产生实付的部分**不计入**
- 开启"达到预算后立即停止"后，调用返回 **HTTP 429** 错误
- PTU 溢出部分和通过应用产生的调用暂不支持自动停止
- 服务停止存在延迟，延迟期间的费用仍正常收取

> **注意**：生产环境不建议开启"达到预算后立即停止"，可能导致业务中断。建议设置 80% 告警阈值并及时关注。

## 来源文档

- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/new-free-quota)
- [模型计费](../../raw/model-user-guide/test-1.md) · [官网](https://help.aliyun.com/zh/model-studio/test-1)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-pricing)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-billing)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md) · [官网](https://help.aliyun.com/zh/model-studio/savings-plan-and-resource-package)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md) · [官网](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md) · [官网](https://help.aliyun.com/zh/model-studio/budget-management)



