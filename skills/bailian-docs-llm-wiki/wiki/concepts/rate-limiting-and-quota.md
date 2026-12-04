# 限流与配额管理

限流与配额管理是百炼平台对模型调用施加的速率与用量约束机制，通过 RPM（每分钟请求数）、TPM（每分钟 Token 数）等维度控制资源消耗，保障服务稳定性并帮助开发者规划成本。平台提供账号级与业务空间级两层配额体系，支持查询、设置和监控，超限请求返回 HTTP 429 状态码。

---

## 配额层级结构

百炼采用两级配额模型：

| 层级 | 字段 | 说明 |
|------|------|------|
| **账号级** | `model_limit` | 该模型在当前阿里云账号下的总限流上限，由平台分配 |
| **业务空间级** | `workspace_limit` | 可为每个业务空间单独设置；所有空间的配额总和不得超过账号级上限。值为 `null` 表示未单独设置，共享账号级额度 |

这意味着：如果你有多个业务空间同时调用同一模型，需要主动分配各空间的配额，避免某个空间耗尽全部额度导致其他空间不可用。

---

## 核心限流指标

| 指标 | 对应字段 | 含义 |
|------|----------|------|
| **RPM / QPS** | `request_limit` + `request_limit_period` | 请求频率限制。`period=60` 即 RPM，`period=1` 即 QPS |
| **TPM** | `usage_limit` + `usage_limit_period` | Token 用量限制，通常以分钟为周期 |
| **异步排队上限** | `async_user_queue_limit` | 异步任务（如批量推理、视频生成）的最大排队数 |
| **异步并发上限** | `async_user_concurrency_limit` | 异步任务的最大同时执行数 |

不同模型和账户等级的默认配额不同，具体值通过 API 或控制台查询。

---

## 在不同场景中的使用

### 1. 日常 API 调用与错误处理

所有模型推理请求均受限流约束。当请求频率或 Token 消耗超出配额时，API 返回 **HTTP 429**。开发者应在集成初期就实现重试逻辑：

```python
import time
from openai import OpenAI, RateLimitError

client = OpenAI(api_key="YOUR_KEY", base_url="https://...")

for attempt in range(3):
    try:
        resp = client.chat.completions.create(model="qwen-plus", messages=[...])
        break
    except RateLimitError:
        time.sleep(2 ** attempt)  # 指数退避
```

建议结合客户端令牌桶或滑动窗口做本地流控，在请求发出前主动限速，减少 429 的发生。

### 2. 多业务空间的配额分配

通过模型管理 API 为各业务空间设置独立的 QPM/TPM：

- **查询当前配额**：`GET /api/v1/models/limits`，返回账号级和各空间级限额。
- **更新空间配额**：`POST /api/v1/models/limits`，操作模式为 `OVERLAY`（合并覆盖），可逐模型设置或清除限制。

典型做法：按业务优先级分配——核心生产空间分配较高配额，测试/开发空间分配较低配额，总和不超过账号上限。

### 3. 吞吐预留绕过公共限流

对于延迟敏感或吞吐要求高的场景，可购买吞吐预留容量。创建后生成专属模型 code，替换请求中的 `model` 参数即可消耗预留容量，**不受公共限流影响**。

关键配置：
- 容量单位为 kTPM（1 kTPM = 1,000 Tokens/分钟），输入起步 200 kTPM，输出起步 20 kTPM。
- 溢出策略可选"自动溢出"（超出部分转按量计费）或"仅预留"（超出直接返回 429）。
- 注意缓存命中和长输入阶梯会影响实际 kTPM 消耗折算。

### 4. Token Plan 额度管控

Token Plan 提供更上层的用量计划能力，适用于多项目/多应用的 Token 预算管理：

- 为不同项目分配 Token 额度上限。
- 配置额度预警阈值，接近上限时触发通知。
- 超出额度后调用将被限流或拒绝。

Token Plan 与底层 RPM/TPM 限流互补：前者管总量预算，后者管瞬时速率。

### 5. 监控与告警

模型监控页面提供限流相关的可观测性：

| 监控指标 | 用途 |
|----------|------|
| **限流错误次数** | 429 触发次数，支持配置告警 |
| **RPM / TPM** | 实时请求率和 Token 消耗率，用于判断是否接近配额上限 |
| **失败率** | 综合失败比例，限流是常见失败原因之一 |

推荐告警配置：
- 对"限流错误次数"设置突增告警，及时发现配额不足。
- 对"模型调用总 Token 消耗"设置阈值告警，控制成本。

告警检查周期默认 60 秒，统计周期可设 1~10080 分钟，支持持续 N 分钟才触发的防抖策略。

---

## 关键 API 参考

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 查询模型限额 | GET | `/api/v1/models/limits` | 返回账号级 + 各空间级配额详情 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或清除业务空间级 QPM/TPM |

认证方式：`Authorization: Bearer <API_KEY>`，请求地址格式 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/...`。

---

## 实践建议

1. **上线前查配额**：通过 API 确认目标模型的 RPM/TPM 上限，评估是否满足业务峰值需求。
2. **客户端主动限速**：不要依赖服务端 429 做流控，本地令牌桶 + 指数退避重试是基本范式。
3. **多空间隔离配额**：生产与测试环境使用不同业务空间并分配独立配额，防止互相影响。
4. **高吞吐场景用预留**：稳定大流量业务优先考虑吞吐预留，避免公共池争抢。
5. **监控先行**：接入模型监控的限流错误次数告警，在用户感知之前发现瓶颈。

## 关联主题页

- [model management](../api/model-management.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [get started with models](../guides/get-started-with-models.md)
- [model monitoring](../guides/model-monitoring.md)
- [use cases](../guides/use-cases.md)
- [token plan guide](../guides/token-plan-guide.md)


