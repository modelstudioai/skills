> 本节为宿主 agent 按 SKILL「回报」结构撰写的研判综述示例；配套数据见 `examples/sample_insight.json`，模型名与数值均为演示数据。

## 结论

近 30 天失败集中在 **example-model-a**（失败率 **95.00%**，集中在 09-15~09-16，峰值时段 09-15 11:00），定性 = **额度或 TPM 用尽（限流）**：429 族占 99.37%，其中额度/token 族 217,000 次 > 超频族 65,000 次，**不是欠费**；该模型不在任何告警规则覆盖内。等级 alert（待办 P0）。

其余失败模型逐一定性：example-model-c（3.50%）→ 请求参数不符（URL 端点不匹配）；example-model-d（3.00%）→ 音频内容不合格（无人声/空音频）；example-model-b（0.09%）→ 4xx 主导、失败率极低，记 warning、优先级最低。

## 研判过程摘要

按最佳实践五步执行（全程只读）：

1. 首层查询拿总量、分模型成功率与调用趋势（monitor overview / models / metrics / usage summary）；
2. 日级失败序列锁定峰值日 09-15（约 473,000 次），显式窗口小时级 429 锁定峰值时段 09-15 11:00（3,200 次）；
3. 拆错误码构成并采样失败日志（audit/inference 日志开关均 On，但 a 的失败已超出 168 小时保留期）；
4. 交叉核对：quota check 当下无调用、quota history 失败模型无下调记录、alert list 6 条规则均未覆盖失败模型、监控投递 Off；
5. 按最高频错误码逐模型定性，汇总建议与 P0/P1/P2 待办。

**example-model-a 错误码构成**（占该模型失败请求；演示值）：

| HTTP 状态码 | 错误码 | 次数 | 占比 |
|---|---|---|---|
| 429 | （平台未返回错误码） | 190,000 | 40.00% |
| 429 | Throttling.UserOutputToken | 120,000 | 25.26% |
| 429 | Throttling.UserInputToken | 85,000 | 17.89% |
| 429 | limit_requests | 65,000 | 13.68% |
| 429 | insufficient_quota | 12,000 | 2.53% |
| 400 | InvalidParameter | 3,000 | 0.63% |

## 证据粒度声明

example-model-a 的失败发生在 09-15~09-16，超出审计日志 168 小时保留期，**证据只到错误码粒度**——报错原文与来源 Key 无法回捞，不编造请求内容；补证动作是抓客户端请求日志，或开启推理日志后在下次失败时重跑。c/d 的采样行 `supportedInferenceLog=false`，参数级结论由错误码与报错原文推得。
