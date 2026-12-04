# test 1

百炼平台的计费体系涵盖模型调用（按量后付费）、模型训练与部署、吞吐预留（专属容量）三大计费场景，并提供新人免费额度、节省计划、资源包等成本优化方案。开发者可通过账单查询、分账管理和预算管理对费用进行监控与控制。本文汇总各计费模块的核心规则与关键参数，便于快速查阅。

## 计费模式总览

平台默认采用**按量后付费**模式，主要计费维度如下：

| 计费场景 | 计费方式 | 说明 |
| --- | --- | --- |
| 模型调用（推理） | 按 Token / 张数 / 时长 | 输入与输出分别计价，部分模型支持阶梯计费 |
| 模型训练（微调） | 按训练 Token | 训练完成后需先部署才能调用 |
| 吞吐预留 | 预付费（按天/8h）或后付费（按小时） | 购买专属推理容量，容量内调用不额外收费 |
| 模型部署 | 按算力单元/模型单元/预置吞吐 | 不同部署方式对应不同商品 Code |

详细目录结构参见 [模型计费](../../raw/model-user-guide/test-1.md)。

## 模型调用计费

### 阶梯计费规则

部分模型实行阶梯计费：单价取决于**单次请求的输入 Token 总量**，该请求所有 Token 均按对应阶梯单价结算。例如输入 100K Token 落在 (32K, 128K] 区间时，全部按第二档单价计费。

### 关键价格示例（华北2·北京）

| 模型 | 输入单价（元/百万Token） | 输出单价（元/百万Token） |
| --- | --- | --- |
| qwen4-max | 10 | 30 |
| qwen3.8-max | 12 | 36 |
| qwen3.7-max | 12 | 36 |
| qwen-max | 2.4 | 9.6 |

- **Batch 调用**：支持的模型输入输出均按实时推理价格的 **50%** 计费。
- **上下文缓存**：命中部分按标准输入单价的 **10%** 计费，显式缓存创建按 **125%** 计费。Batch 与缓存折扣不可同时生效。
- 不同地域（新加坡、弗吉尼亚、法兰克福等）价格有差异，以控制台为准。

完整价格表参见 [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md)。

## 模型训练计费

训练费用 = 训练数据 Token 总数 × 循环次数 × 训练单价。

| 模型类别 | 代表模型 | 训练单价（元/千Token） |
| --- | --- | --- |
| 文本生成-千问 | qwen3-32b | 0.04 |
| 文本生成-千问 | qwen3-8b | 0.006 |
| 视觉理解-千问VL | qwen3-vl-8b-instruct | 0.012 |
| 图像生成-万相 | wan2.7-image-pro | 0.08 |
| 图像生成-千问 | qwen-image-2.0 | 0.02 |
| 视频生成-万相 | wan2.7-i2v | 2.00 |

> **注意**：万相图像生成模型的调优目前仅支持华北2（北京）地域；千问图像生成模型的新加坡地域仅支持 Qwen-Image-2.0 与 Qwen-Image-2.0-Pro。GPU 系数随任务调度动态调整，实际消耗以 API 返回的 `usage` 字段为准。

详细公式与计费示例参见 [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md)。

## 吞吐预留计费

吞吐预留按 kTPM（1 kTPM = 1,000 Tokens/分钟）购买专属推理容量，分为**标准模式**和**高速模式**（1.5~2 倍 TPS 提升）。

### 核心参数

- **输入容量**：起步 200 kTPM，步长 10 kTPM
- **输出容量**：起步 20 kTPM，步长 1 kTPM
- **购买时长**：1~30、60、90、120、365 天（按自然日计费）
- **8 小时时段**：仅标准模式部分模型支持，限 22:00–次日 08:00 冷门时段

### 容量换算

长输入按阶梯系数折算，缓存命中部分按缓存折算系数折算。例如 qwen3.7-flash 输入超过 32K 的部分按 3 倍系数消耗容量，缓存命中部分再乘 0.2 折算系数。

详细价格与换算规则参见 [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md)。

## 成本优化方案

### 新人免费额度

- 首次开通百炼自动发放，每个模型通常 **100 万 Token**，有效期 **90 天**。
- 仅限**华北2（北京）**地域的**实时推理**调用，不适用于 Batch、训练、部署。
- 主账号与 RAM 子账号共享额度；不同模型（含快照版本）额度独立。
- 可开启**免费额度用完即停**（返回 HTTP 403），避免意外扣费。

> **注意**：生产环境不建议开启"用完即停"，以免额度耗尽导致服务中断。关闭该开关后状态同步存在约半小时延迟。

详见 [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md)。

### AI 通用型节省计划

通过承诺月消费金额换取阶梯折扣，最高 **5.3 折**（B 类模型、全预付、24 个月、月承诺 ≥100 万元）。

- **A 类**（千问系列、向量、排序等）：享折扣抵扣
- **B 类**（图像/语音/视频生成）：享更深折扣
- **C 类**（DeepSeek、Kimi、GLM 等阿里直供版本）：可抵扣但**无折扣**，1:1 消耗额度
- 月承诺 1,000 元起，周期 3/6/12/24 个月，支持全预付或零预付
- **不支持抵扣**：模型训练/部署、联网搜索插件、MCP 广场等费用
- 额度按动态月分配，当月未用完自动清零，不累积

详见 [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md)。

## 账单查询与成本管理

- **出账时效**：模型推理分钟级（2~10 分钟），批量推理/训练/知识库小时级。
- **账单实例 ID 格式**：推理账单以 `;` 分隔（ApiKeyID;业务空间ID;模型名称;输入输出类型;调用渠道;免费额度标识），训练账单以 `!` 分隔。
- **分账**：通过给业务空间绑定标签实现按部门/项目归集费用，T+1 天生效。
- **欠费隔离**：按商品 Code 隔离，某商品欠费不影响其他商品的服务。
- **停止计费**：删除 API Key 防止意外调用；预付费吞吐需额外在退订管理页面退订（已使用部分按 1.2 倍系数结算）。

详见 [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md)。

## 预算管理

支持按**账号**、**业务空间**、**API Key** 三个粒度设置月度预算与告警。

- **统计范围**：仅阿里直供模型的 API 按量付费实付金额（节省计划/优惠券抵扣部分不计入）。
- **达预算即停**：开启后费用达预算额度时返回 **429** 错误，自动限制调用。
- **告警阈值**：可设百分比（如 80%），通过站内信/邮件/短信/Webhook 通知。

> **注意**：生产环境不建议开启"达到预算后立即停止"。PTU 溢出部分和应用产生的调用暂不支持自动停止；服务停止存在延迟，延迟期间费用仍正常收取。三方直供模型费用虽不计入预算，但阿里直供模型达预算后三方直供调用也会被限制。

详见 [预算管理](../../raw/model-user-guide/test-1/budget-management.md)。

## 来源文档

- [模型计费](../../raw/model-user-guide/test-1.md) · [官网](https://help.aliyun.com/zh/model-studio/test-1)
- [模型训练与部署计费](../../raw/model-user-guide/test-1/model-training-and-deployment-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)
- [吞吐预留计费](../../raw/model-user-guide/test-1/tpm-reservation-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/tpm-reservation-billing)
- [节省计划与资源包](../../raw/model-user-guide/test-1/savings-plan-and-resource-package.md) · [官网](https://help.aliyun.com/zh/model-studio/savings-plan-and-resource-package)
- [账单查询与成本管理](../../raw/model-user-guide/test-1/bill-query-and-cost-management.md) · [官网](https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management)
- [预算管理](../../raw/model-user-guide/test-1/budget-management.md) · [官网](https://help.aliyun.com/zh/model-studio/budget-management)
- [新人免费额度](../../raw/model-user-guide/test-1/new-free-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/new-free-quota)
- [模型调用价格](../../raw/model-user-guide/test-1/model-pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/model-pricing)



