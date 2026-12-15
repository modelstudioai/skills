# agent billing

百炼平台的 Agent 相关服务采用模块化独立计费机制，费用主要由运行时、模型调用及特定组件（如知识库、沙箱、安全等）的使用量构成。各服务的免费额度仅抵扣其指定的计费项，超出部分按公开标准自动转为后付费，开发者需分别核对不同组件的实际消耗以控制成本。

## 核心服务计费概览

Agent 生态包含多种运行模式与辅助组件，其计费逻辑存在显著差异：

*   **Managed Agents**：由会话运行时费、模型调用费、工具/MCP 调用费及沙箱持久化费四部分组成。其中运行时费为固定单价，模型与工具费则依赖具体调用的资源 [Managed Agents 计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
*   **Flow Agent**：编排能力本身不收费，费用完全来自应用实际调用的模型、知识库及 MCP 服务。智能体应用与工作流应用的计费节点不同，后者仅对执行路径上的计费节点收费 [Flow Agent 计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
*   **Harness Sandbox**：分为会话运行费（按基础/进阶/旗舰款区分单价）和数据保留费（针对暂停状态或 Snapshot 的存储占用）。默认包含 15 GiB 系统盘不另行收费 [Harness Sandbox 计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
*   **RAG (知识库)**：费用由“规格费用”（标准版/旗舰版运行时长）和“模型调用费用”（Embedding、Rerank、问答模型等）两部分构成。自 2026 年 1 月 4 日起正式商业化 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
*   **Memory (记忆库)**：按写入次数、检索次数及存储时长计费。Pro 版本开启 Rerank 重排序，Lite 版本关闭以提升性价比 [记忆库计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
*   **ParseX**：文档解析与字段抽取分项计量。图文按页、音视频按秒计费，支持在线与离线业务两种价格体系 [ParseX 计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。
*   **Security**：默认防护免费；高级防护目前处于限时免费阶段，未来将按“防御席位费 + 超额 Credits”组合计费 [Agent 安全计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

## 关键参数与费率

### Managed Agents 费率
| 计费项 | 单价 | 备注 |
| :--- | :--- | :--- |
| 会话运行时 | 0.5 元/小时 | 不足 1 小时精确计算；空闲状态不计费 |
| 沙箱持久化 | 0.003 元/个/小时 | 仅开启持久化时产生；快照恢复后旧快照延迟释放 |
| 内置工具 | web_search: 0.03 元/次<br>web_fetch: 限时免费 | 其他工具按各自标准计费 |

### Harness Sandbox 费率
| 规格 | 运行费 (元/小时) | 数据保留费 (元/GiB·小时) |
| :--- | :--- | :--- |
| 基础款 | 0.156 | 0.0021 |
| 进阶款 | 0.312 | 0.0021 |
| 旗舰款 | 0.624 | 0.0021 |

### Memory 策略版本对比
| 特性 | Pro 版本 | Lite 版本 |
| :--- | :--- | :--- |
| **Rerank** | 开启（二次精排） | 关闭（跳过重排序） |
| **适用场景** | 高准确性要求 | 高频调用、成本敏感 |
| **写入单价** | 事实记忆 ¥0.03/次 | 事实记忆 ¥0.018/次 |
| **检索单价** | ¥0.001/次 | ¥0.00002/次 |

### ParseX 计量维度
*   **PDF/PPT/图片**：按实际处理页数计量。
*   **文本容器 (Word/MD等)**：按 `文本量 / 2000` 折算为页数。
*   **音频/视频**：按实际处理时长（秒）计量。

## 使用方式与成本控制

1.  **及时终止会话**：Managed Agents 仅在“运行中”状态收取运行时费，空闲不收费。开发调试结束后应主动终止不再使用的会话以减少开销 [Managed Agents 计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
2.  **优化检索配置**：在 RAG 应用中，Rerank 模型的费用取决于**初步召回的总切片数**而非最终返回数量。调整“初步向量检索 TopK”和“初步关键词检索 TopK”参数可直接影响成本 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
3.  **利用离线业务**：对于非实时要求的 ParseX 任务，使用离线业务接口（batch_job_url）提交，单价通常为在线业务的 50% [ParseX 计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。
4.  **监控用量**：通过控制台“用量”页面或 API (`POST /usage/summary`) 查看 Token 消耗、运行时长及工具调用明细，以便进行预算预警。

## 限制与注意事项

> **注意**：**商业化时间节点差异**。不同模块的商业化启动时间不同，请留意各自的生效日期：
> *   **知识库 (RAG)**：已于 2026-01-04 正式计费。老用户免费额度有效期至 2026-02-03，新用户自开通起 30 天内有效。
> *   **Managed Agents**：将于 2026-08-17 09:00:00 (UTC+8) 起正式商业化计费。
> *   **Memory (记忆库)**：将于 2026-08-20 10:00 (北京时间) 起正式开始商业化计费。
> *   **Security (高级防护)**：截至 2026 年 9 月仍处于限时免费阶段，正式收费前至少提前一个月通知。

> **注意**：**免费额度抵扣范围严格受限**。
> *   Managed Agents 赠送的 10 小时运行时额度**仅抵扣会话运行时费**，不抵扣模型调用、工具调用及沙箱持久化费用。
> *   知识库的 720 小时免费额度**仅抵扣标准版规格费用**，不适用于旗舰版，且不包含任何模型调用费用。
> *   ParseX 的免费额度为一次性赠送，不按日或按月重新发放，用尽即止。

> **注意**：**数据删除风险**。知识库若长期未开通服务或欠费，数据可能被永久删除。例如，2026 年 1 月 4 日前创建但未开通服务的知识库数据，若未在 2026 年 6 月 30 日前开通，将被永久清除 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


