# Token 计费与额度管理

Token 是百炼平台计量模型调用消耗的基本单位，平台围绕它提供按量付费、订阅套餐（Credits）、吞吐预留等多种计费模式，以及免费额度、用量包、预算告警等额度管控手段。理解 Token 的计量口径与额度扣减顺序，是控制调用成本、避免服务中断的前提。

## 核心概念

| 概念 | 说明 |
|------|------|
| **Token** | 模型输入/输出的计量单位，输入与输出通常分别定价（元/百万 Token 或元/千 Token） |
| **Credits** | Token Plan 订阅套餐的统一额度单位，跨模型通用，不同模型每次调用的 Credits 消耗不同 |
| **TPM / kTPM** | 每分钟 Token 吞吐，吞吐预留的容量单位（1 kTPM = 1,000 Tokens/分钟） |
| **免费额度** | 新人开通赠送的调用额度，以及各服务自带的一次性试用额度 |
| **用量包** | 预付费额度补充包，有有效期，到期未用清零 |

> 不同模型的 Token 计算方式可能存在差异（多模态、长上下文、思考内容等），务必以对应模型的计费规则为准，不要跨模型套用单价。

## 计费模式选型

| 模式 | 计量方式 | 适用场景 |
|------|----------|----------|
| 按量付费 | 按实际 Token / 次数计费，分钟级出账、按月结算 | 低频、探索性调用 |
| Token Plan 订阅 | 按月发放 Credits，超额转用量包或限流 | 稳定个人/团队使用 |
| 节省计划与资源包 | 预付费折扣，抵扣指定模型族用量 | 长期高频调用降本 |
| 吞吐预留 | TPM 额度 × 时长（预付费按天 / 后付费按小时） | 需要保障延迟与吞吐的生产环境 |
| 独占算力部署（DTU） | TPM 额度 × 时长（预付费按月） | 数据隔离、微调模型部署 |
| 批量推理 | 按 Token 半价异步计费 | 评测、标注等离线作业 |

## 各场景中的使用方式

### 1. 标准模型调用（按量付费）

- 在控制台模型市场查看目标模型的输入/输出单价，结合预估调用量估算月度费用。
- 新账号优先消耗新人免费额度做功能验证。
- 支持隐式缓存的模型自动生效前缀缓存，命中部分按折扣计入，无需配置也无法关闭。
- 智能路由（`auto` / AUTO 智能模式）按统一刊例价计费，与实际路由到的底层模型无关；直接选择性能/均衡/经济档时按所选档位计费。

### 2. Token Plan 个人版

按月订阅，Credits 用于抵扣模型调用：

| 档位 | 月价 | 每月 Credits | 并发 Agent | Harness 权益 |
|------|------|--------------|-----------|--------------|
| Lite | 39 元 | 20,000 | 1–2 | ✗ |
| Essential | 79 元 | 45,000 | 2–3 | ✗ |
| Standard | 139 元 | 80,000 | 3–4 | ✓ |
| Pro | 312 元 | 200,000 | 6–8 | ✓ |

- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个，有效期 1 个月，到期作废且不退款；仅补充模型 Credits，不抵扣 Harness 服务费。
- **夜间折扣**：每晚 22:00–次日 08:00，部分千问模型 4 折、部分 DeepSeek 模型 5 折。
- **API Key 区分**：模型调用使用 `sk-sp-xxx`（Token Plan Key），Harness/MCP 工具调用使用 `sk-xxx`（普通百炼 Key）。用错 Key 会导致 Credits 不扣减。

### 3. Token Plan 团队版

以席位为最小订阅单位，每席位绑定一名成员并生成独立 API Key，仅支持华北2（北京）。

| 坐席类型 | 价格 | 月度 Credits |
|----------|------|--------------|
| 标准坐席 | ¥150/坐席/月 | 25,000 |
| 高级坐席 | ¥550/坐席/月 | 100,000 |
| 尊享坐席 | ¥1,298/坐席/月 | 250,000 |

- 席位 Credits **独立计量，不跨席位共享**。
- 超出部分由**共享用量包**（¥5,000/个，625,000 Credits，有效期 1 个月）抵扣。管理员可为每位成员设置上限，实际可用额度取「设置上限」与「组织剩余余量」的较小值，按当前订阅周期重置。
- 成员无法自行查看订阅与余量，需联系管理员；所有者/管理员可查看全部用量。

### 4. Coding Plan（旧版）

面向 AI 编码工具的订阅套餐，可能使用独立 Base URL 与专用 model 标识。接入前需确认：额度是按 Token、请求数还是时间窗口计量，重置周期，以及**额度耗尽后是拒绝请求还是转按量计费**。该版本已标注为旧版，新接入建议先评估 Token Plan。

### 5. Agent 与应用场景

Agent 相关能力按服务独立计费，Token 费只是其中一项：

- **Managed Agents**：会话运行时费（0.5 元/小时）+ 模型 Token 费 + 工具/MCP 调用费 + 沙箱持久化费。一次性 10 小时免费额度**仅抵扣运行时费**，不抵扣 Token 费。
- **Flow Agent（智能体/工作流应用）**：编排本身不收费，费用全部来自模型与组件。**知识库召回的文本切片会计入模型输入 Token**，可能显著抬高费用；工作流仅对实际执行路径上的计费节点求和。
- **分享链接**产生的费用由应用创建者 UID 账号承担。

### 6. Harness 权益（独立额度池）

Standard/Pro 附赠的 Harness 权益独立计量，**不占用套餐 Credits 或用量包**。扣减顺序固定为：

1. 服务本身的免费额度（产品自带试用额度）
2. Token Plan 附赠的 Harness 权益额度
3. 权益用尽后按目录价 **88 折**后付费

### 7. 吞吐预留的容量折算

吞吐预留扣减的是**折算后**的 Token，而非原始 Token 数：

- **长输入阶梯系数**：超出阶梯边界的部分按倍数放大（如 Qwen3.7-Flash 超过 32K 部分按 3x 计入）。
- **前缀缓存折算系数**：命中缓存的输入按折扣计入（如 GLM-5.2 系数 0.25，30K 命中仅计 7.5 kTPM）。

购买前用控制台的 **TPM 容量计算器**估算，并按折算规则自行上浮。

## 关键参数与配置

### 调用侧

| 配置项 | 要点 |
|--------|------|
| `model` | 必须使用套餐/方案允许的模型标识；吞吐预留需替换为系统生成的专属模型 code |
| API Key | 区分 `sk-sp-xxx`（订阅）与 `sk-xxx`（按量/Harness） |
| Base URL | Prime 模式与吞吐预留使用专属域名，不能套用通用地址 |
| 溢出策略 | 吞吐预留可选「自动溢出」（超出转按量）或「仅使用预留容量」（超出返回 429） |
| 到期自动续费 | 默认开启，到期前 1 天 8:20–20:00 扣款，最多尝试 4 次 |

> `auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`、`thinking_budget` 参数。

### CLI 凭据切换

```bash
bl auth status --output json          # 检查当前生效凭据
bl auth login --config token-plan --api-key <sk-sp-Key>
bl config use --name token-plan       # 切换到订阅 Profile
```

若发现 Token Plan 未扣减，多半是当前仍在使用 `default` Profile 的普通 API Key。

### 账单查询 API

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 单月账单聚合，按维度返回 TopN |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 跨周期趋势，`granularity` 取 `DAY` / `MONTH` |

常用分组维度：`MAAS_TYPE`（`inference` / `training` / `model_units` / `capacity_reserved`）、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [agent billing](../guides/agent-billing.md)
- [test 1](../guides/test-1.md)
- [billing api](../api/billing-api.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [support](../guides/support.md)


