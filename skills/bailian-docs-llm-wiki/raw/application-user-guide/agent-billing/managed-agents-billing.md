---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-billing
---

# 计费说明

Managed Agents 的计费项、免费额度与计费示例。

> **说明**
>
> Managed Agents 自 2026-08-17 09:00:00（UTC+8）起正式商业化计费。以下价格与额度以该版本为准，实际计费时间与金额以控制台账单为准。

<a id="计费项"></a>

<a id="i1bnvx56bjye1"></a>

<a id="zpwbrahun3vwz"></a>

## 计费项

Managed Agents 的费用由四部分组成，分别独立计费。

| 计费项 | 计费标准 | 说明 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 基础计费项。按创建并启用（运行中）的会话运行时长计费，不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按所调用模型的实际标准；智能模式档位按 Auto 模型计费页价格 | 运行时调用大模型（如 Qwen 系列）产生的 token 消耗，不含在运行时费中。智能模式档位（auto、performance、balanced、economy）按 [Auto 模型计费](auto-model-billing.md) 的价格计费；其他模型按阿里云百炼对应模型的公开按量标准收取 |
| 工具及 MCP 调用费 | 按所调用工具或 MCP 的实际标准 | 调用工具或 MCP 服务产生的费用，单独计费。例如内置工具 `web_search` 按 0.03 元/次计费，`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 开启沙箱持久化后，按快照实际存在时长计费，不足 1 小时按实际时长精确计算；未开启不收费 |

> **说明**
>
> 会话处于运行中状态即产生运行时费，空闲状态不收取。及时终止不再使用的会话可减少运行时费。会话状态管理详见 [管理会话](../agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md)。

<a id="免费额度"></a>

<a id="s6axiz833v76v"></a>

<a id="gevw4z2mzoqe4"></a>

## 免费额度

正式商业化后，赠送 10 小时的会话运行时免费额度。

| 项目 | 说明 |
| --- | --- |
| 赠送额度 | 总计 10 小时运行时，不限会话数，可任意抵扣 |
| 抵扣范围 | 仅抵扣会话运行时费（0.5 元/小时），不抵扣模型调用费、工具/MCP 调用费及沙箱持久化 |
| 有效期 | 自额度生效日起 30 天内有效，逾期失效 |

<a id="沙箱持久化"></a>

<a id="h-sandbox-persistence-fee"></a>

## 沙箱持久化

开启沙箱持久化后，每个快照按实际存在时长计费，单价 0.003 元/个/小时；不足 1 小时按实际时长精确计算。再次运行会话时从上一快照恢复，上一快照不会立即释放；本次运行成功生成新快照后，系统释放上一快照。本会话累计的快照保留时长可在会话详情页的**用量**标签页查看。

示例（仅计算快照保留时长，不计运行时长）：快照保留 3 天。某次运行结束后，快照保留 2 天后再次运行；本次运行成功生成新快照后释放上一快照。旧快照保留 2 天，新快照保留 3 天，累计 5 天（120 小时），沙箱持久化费用为 120 × 0.003 = 0.36 元。

<a id="计费示例"></a>

<a id="75tx9lg0xx52i"></a>

<a id="p674bbewkuejy"></a>

## 计费示例

以下示例未开启沙箱持久化。运行 2 个会话，每个运行 5 小时；期间两个会话共调用 qwen-plus 模型，消耗 100 万 Input Token 和 20 万 Output Token（Input 0.004 元/千 Token，Output 0.012 元/千 Token）。

| 项目 | 计算 | 金额 |
| --- | --- | --- |
| 会话运行时费 | (5 + 5) 小时 × 0.5 元/小时 | 5.0 元 |
| 模型调用费 | (1000 × 0.004) + (200 × 0.012) | 6.4 元 |
| **总计** |  | **11.4 元** |

如有计费工具类调用，需在此基础上加上工具调用费用。

<a id="查看用量"></a>

<a id="h-billing-usage"></a>

## 查看用量

在控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看运行时长、交互轮数、Token 用量、模型用量和工具调用明细。也可调用 [Usage API](../../application-api-reference/managed-agents-api/usage-api.md) 获取相同口径的数据：`POST /usage/summary` 获取工作空间、Agent 或 Session 的汇总，`POST /usage/trend` 按小时、UTC+8 自然日或自然月查看变化。实际费用以控制台账单为准。

<a id="账单出账与对账"></a>

<a id="h-billing-reconciliation"></a>

## 账单出账与对账

Managed Agents 的四类费用分别出账到不同的商品。在[费用与成本](https://billing-cost.console.aliyun.com/home)的[账单详情](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail)中按以下口径筛选和对账。

| 计费项 | 商品名称（商品 Code） | 计费项名称 | 在账单中识别归属 |
| --- | --- | --- | --- |
| 会话运行时费 | **Agent运行时**（`agent_managedagent_public_cn`） | 会话运行时费 | 实例 ID（出账粒度）以英文分号 `;` 分隔，格式如 `llm-xxx;sesn_xxx;duration;managed agent`（历史会话末段为 `agent`） |
| 沙箱持久化 | **Agent运行时**（`agent_managedagent_public_cn`） | 快照保存时长 | 按商品名称 **Agent运行时** 和计费项名称 **快照保存时长** 筛选，并结合业务空间 ID 核对归属 |
| 模型调用费 | **百炼大模型推理**（`sfm_inference_public_cn`） | 大模型文本消耗量 | 实例 ID（出账粒度）第 5 段调用渠道为 `managed agent`，字段规则见[解读关键字段（模型推理账单）](../../model-user-guide/test-1/bill-query-and-cost-management.md#cedcb54e55m2y) |
| 工具及 MCP 调用费 | **阿里云百炼自研工具**（`sfm_plugin_public_cn`） | 调用次数 | 实例 ID 以英文分号 `;` 分隔，例如 `;llm-xxx;tool_search_pro_count;agent_mcp_count;managed_agent-sesn_xxx`，实例配置包含 `调用次数模式:增强联网搜索`；内置工具 `web_search` 按 MCP 服务「联网搜索增强版」（`EnhancedSearch`）出账，与 MCP 服务共享免费额度；`web_fetch` 限时免费，暂不产生单独账单项 |

> **说明**
>
> 账单中的实例 ID 以英文分号分隔的各段取值核对归属；同一工作空间的费用可结合实例 ID 中的业务空间 ID（`llm-xxx`）和账单的实例标签分账核对。实际出账字段以阿里云账单详情展示为准。

<a id="免费额度抵扣"></a>

<a id="h-billing-free-quota"></a>

### 免费额度抵扣

在[账单详情](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail)页面点击账单列表右上角的设置图标，在**用量信息**中勾选**用量**；筛选商品名称 **Agent运行时** 后，**费用类型**为**免费额度**的记录即 10 小时运行时额度的抵扣记录，**用量**为已抵扣的运行时长（单位小时）。免费额度仅抵扣会话运行时费；用尽后，同一计费项按 0.5 元/小时正常出账。

<a id="对账示例"></a>

<a id="h-billing-reconcile-example"></a>

### 对账示例

例如某月账单筛选商品名称 **Agent运行时** 后包含以下记录：

-   费用类型为**免费额度**、计费项名称为**会话运行时费**：用量 2 小时，应付金额 0 元。
-   费用类型为**按量付费**、计费项名称为**会话运行时费**：用量 4 小时，应付金额 2 元。
-   计费项名称为**快照保存时长**：用量 72 小时，应付金额 72 × 0.003 = 0.216 元。

核对结果：运行时长共 6 小时，其中 2 小时由免费额度抵扣，会话运行时费应付 2 元；沙箱持久化费应付 0.216 元。模型调用费在商品名称 **百炼大模型推理** 下核对实例 ID 第 5 段为 `managed agent` 的记录，工具调用费在商品名称 **阿里云百炼自研工具** 下核对内置 `web_search` 的**增强联网搜索**调用次数记录。
