# Token 计量、计费与限流

Token 是百炼平台衡量模型输入输出规模的基本单位，也是按量计费与调用限流的共同基准：账单金额由输入/输出 Token 分别折算得出，调用频率则受 RPM（每分钟请求数）与 TPM（每分钟 Token 数）约束。理解 Token 的统计口径、价格折算规则与配额边界，是接入前估算成本、运行中控制费用与避免 429 的前提。

## 一、Token 的计量口径

| 场景 | 计量对象 | 要点 |
| --- | --- | --- |
| 实时推理 | 输入 Token + 输出 Token | 思考模式下**思维链 + 回答**一并计入输出 |
| 上下文缓存 | 缓存创建 / 缓存命中 Token | 单独计价，不含在标准输入单价内 |
| 模型训练 | 训练数据 Token 总量 | 最小计费单位 1 token，`batch_size` 通常不参与计费 |
| 吞吐预留 | kTPM（1 kTPM = 1,000 Tokens/分钟） | 按**折算后**消耗扣减容量，非原始 token 数 |
| Token Plan | Credits | Credits ≠ Token，按模型单价把各类 Token 折算后累加 |
| 多模态 | 图片张数 / 视频时长 / 语音字数 | 不走 Token 口径，按各自单位计费 |

用量核对入口分三层：控制台「模型用量」看计费用量与免费额度；Managed Agents Usage API 看 Agent/Session 级 Token 明细；账单 API 看金额。**监控与日志数据不作为计费依据**，对账一律以费用中心账单为准。

## 二、计费方式与折扣规则

### 按量付费（默认）

输入、输出分别计价，单位为元/百万 Token。华北2（北京）部分旗舰模型原价：

| 模型 ID | 输入 | 输出 |
| --- | --- | --- |
| qwen4-max | 10 元 | 30 元 |
| qwen3.8-max | 12 元 | 36 元 |
| qwen-max | 2.4 元 | 9.6 元 |

影响实际单价的四条规则：

- **阶梯计费**：单价档位由**单次请求的输入 Token 总量**决定，落档后该请求全部 Token 按该档单价结算（K=1,000，M=1,000,000）。长上下文会整体抬价，不是只对超出部分加价。
- **Batch 调用**：输入、输出均按实时推理的 50% 计费。
- **上下文缓存**：显式缓存创建按标准输入单价的 125%，命中按 10%。隐式缓存对支持的模型自动生效且无法关闭。
- **Batch 折扣与缓存折扣不能同时生效**。

海外地域区分「全球 / 国际 / 本地」服务部署范围，单价不同且无免费额度。新人免费额度有效期 90 天，仅抵扣实时推理 Token；已下架额度的模型不再发放，实际以控制台展示为准。

### 预付费与容量类

| 方式 | 计费公式 / 口径 |
| --- | --- |
| 吞吐预留（按天） | `天数 × (输入单价 × 输入 kTPM + 输出单价 × 输出 kTPM)` |
| 吞吐预留（按 8h / 按小时） | 8h 仅标准模式部分模型；按小时后付费仅高速模式 |
| 节省计划 / 资源包 | 抵扣按量账单金额或固定 Token 量 |
| 专属部署 | TPM × 时长 或 模型单元 × 时长 |
| Prime 模式 | 按 Token 计费，单价与标准 API 一致 |

### 订阅制（独立体系）

Token Plan 以 Credits 计量，Coding Plan 以**请求次数**计量，两者与按量计费的免费额度、资源包、账户余额**互不打通**。凭证必须严格区分：`sk-sp-` + 专属 Base URL 才走套餐额度，误用通用 `sk-` Key 或 `dashscope.aliyuncs.com` 会产生按量扣费，且无法事后用 Credits 抵扣。

### Agent 与轻应用

Agent 各组件**分项独立出账**：运行时按小时、模型调用按 Token、工具/MCP 按次、知识库按规格、记忆按读写次数与存储。免费额度只抵扣其指定项（如 Managed Agents 赠送的 10 小时仅抵扣运行时费，不抵扣模型 Token）。全妙轻应用多数按所选模型的输入/输出 Token 后付费，但场景化封装模型单价可能远高于通用千问（如全妙-Max 0.06 元/千 Token），不要按通用价格估算。

## 三、限流机制

### 按量调用的限流

- 按**主账号维度合并计算**，涵盖所有 RAM 子账号、业务空间与 API Key；不同模型额度独立。
- 主流模型采用**同步动态限流（软限流）**：TPM 随月消费档位按月调整，资源充裕时可短时超出限流值；异步任务另有并发限制。
- 触发限流返回 **HTTP 429**，在模型监控页体现为「限流错误次数」。

### 配额管理 API

| 操作 | 方法与路径 |
| --- | --- |
| 查询限额（账号级 / 业务空间级 RPM、TPM） | `GET /api/v1/models/limits` |
| 设置或删除模型 QPM/TPM 配额 | `POST /api/v1/models/limits` |
| 查询模型定价与上下文长度 | `GET /api/v1/models`（返回 `prices`、`model_info`） |

认证 `Authorization: Bearer <API_KEY>`，Endpoint 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models`。建议在上线前用 `models` 接口拉取目标模型的单价与最大输入/输出 Token，作为预算与截断策略的输入。

### 吞吐预留与容量保障

购买专属容量后生成**专属模型 code**，替换 `model` 参数调用，不受公共限流影响。溢出策略二选一：

- **自动溢出**（默认）：超出部分转按量计费；
- **仅使用预留容量**：超出直接返回 429。

容量扣减按折算系数计算：命中缓存的 Token 乘折扣系数（如 GLM-5.2 为 0.25），长输入超边界部分按倍数放大（如 Qwen3.7-Flash 超 32K 部分按 3x）。示例：50K 输入无缓存消耗 86 kTPM（32×1 + 18×3），前 30K 命中缓存则降至 62 kTPM。通过响应 `service_tier` 字段确认是否命中预留（`ptu_default` / `ptu_fast`）。

> **注意**：专属模型 code 经 OpenAI Responses 协议调用时当前不消耗预留容量而是按量计费，需要容量保障请改用 OpenAI Chat 兼容或 Anthropic 兼容协议。

### 订阅制的额度窗口

Coding Plan Pro 按请求次数三级限制：每 5 小时 6,000 次（滚动恢复）、每周 45,000 次（周一 00:00 UTC+8 重置）、每月 90,000 次（订阅日重置）。一次提问按实际模型调用次数扣减，复杂任务可达 10–30+ 次。`hour/week/month allocated quota exceeded` 表示时段额度耗尽，`429 usage allocated quota exceeded` 表示短时过密或 Token 峰值过高。

## 四、观测与成本控制

**关键监控指标**（模型监控详情页，支持 P50/P95/P99 分位的有调用时长、首 Token 延时等）：

| 指标 | 用途 | 支持告警 |
| --- | --- | --- |
| 调用量 / 模型调用总 Token 消耗 | Token 用量趋势 | 是 |
| 限流错误次数（429） | 判断是否触顶配额 | 是 |
| RPM / TPM | 对照限流阈值 | 否 |
| 缓存命中量 / 命中率 | 评估缓存降本效果 | 否 |
| 平均单次请求调用量 | 定位长上下文成本 | 否 |

对「限流错误次数」「模型调用总 Token 消耗」配置告警模板（最多 10 个指标条件，`&&`/`||` 组合，统计周期 1~10080 分钟），可在费用或配额异常时及时通知。前置需完成云监控服务角色授权。

**程序化对账**：

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [billing api](../api/billing-api.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [model management](../api/model-management.md)
- [token plan guide](../guides/token-plan-guide.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [agent development light application billing document](../guides/agent-development-light-application-billing-document.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [get started with models](../guides/get-started-with-models.md)


