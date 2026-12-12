# 报告数据字段契约

> 本文档是「交易复盘」Skill 的配套参考手册，定义 `review.json` 和 `report.json` 的数据层字段契约。只管数据层口径，不管 HTML 渲染。HTML 渲染规范见 `../commons/html-guide.md` 和 `../commons/chart-guide.md`。

---

## 第一节：review.json 字段契约

`review.json` 是确定性计算的核心产物，由 `scripts/review.py run` 生成，包含所有分析结果的结构化数据。

### 1.1 顶层结构

```json
{
  "meta": {},
  "summary": {},
  "returns": {},
  "drawdown": {},
  "attribution": {},
  "trades_detail": [],
  "behavior_labels": [],
  "batch_exit_analysis": {},
  "concentration": {},
  "data_quality": {}
}
```

### 1.2 meta 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `task_id` | string | 任务唯一标识 |
| `period_start` | string | 复盘起始日 `YYYY-MM-DD` |
| `period_end` | string | 复盘结束日 `YYYY-MM-DD` |
| `currency` | string | 计价货币 |
| `nature` | string | 任务性质：`loss_only` / `profit_only` / `mixed` / `forward_looking` |
| `review_type` | string | 复盘类别：`trade` / `day` / `week` / `month` / `custom` |
| `data_level` | string | 数据级别：`L1` / `L2` / `L3` / `L4` / `L5` |
| `generated_at` | string | 生成时间 ISO-8601 |

### 1.3 summary 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `initial_assets` | number\|null | 期初总资产 |
| `final_assets` | number\|null | 期末总资产 |
| `net_cashflow` | number\|null | 净外部现金流（入金-出金） |
| `total_pnl` | number | 总盈亏 |
| `realized_pnl` | number | 已实现盈亏 |
| `unrealized_pnl` | number | 未实现盈亏 |
| `total_fees` | number | 总手续费 |
| `trade_count` | integer | 交易笔数 |
| `buy_count` | integer | 买入笔数 |
| `sell_count` | integer | 卖出笔数 |

### 1.4 returns 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `simple_return` | number\|null | 简单收益率 |
| `twr` | number\|null | 时间加权收益率 |
| `irr` | number\|null | 金额加权收益率（IRR） |
| `irr_annualized` | number\|null | 年化 IRR |
| `sub_periods` | array | 子期间列表（TWR 用） |

**sub_periods 元素：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `start` | string | 子期间起始日 |
| `end` | string | 子期间结束日 |
| `start_value` | number | 期初市值 |
| `end_value` | number | 期末市值 |
| `return` | number | 子期间收益率 |
| `cashflow` | number | 子期间内的外部现金流 |

### 1.5 drawdown 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `max_drawdown` | number | 最大回撤（正数，如 0.15 表示 15%） |
| `peak_date` | string\|null | 峰值日期 |
| `trough_date` | string\|null | 谷值日期 |
| `recovery_date` | string\|null | 恢复日期（null 表示未恢复） |
| `recovery_days` | integer\|null | 恢复天数（交易日） |
| `method` | string | 计算口径：`daily_nav` / `observed_path` |
| `top_drawdowns` | array | 前 3 大回撤列表 |

**top_drawdowns 元素：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `rank` | integer | 排名 |
| `drawdown` | number | 回撤幅度 |
| `peak_date` | string | 峰值日期 |
| `trough_date` | string | 谷值日期 |
| `recovery_date` | string\|null | 恢复日期 |
| `duration_days` | integer | 持续天数 |

### 1.6 attribution 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `by_symbol` | array | 标的层归因 |
| `by_timing` | array | 时点层归因 |
| `by_behavior` | array | 行为层归因 |

**by_symbol 元素：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbol` | string | 证券代码 |
| `name` | string | 证券名称 |
| `weight` | number | 期初权重 |
| `return` | number | 区间收益率 |
| `contribution` | number | 贡献值 |
| `contribution_pct` | number | 贡献占比 |

**by_timing 元素：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `date` | string | 交易日期 |
| `symbol` | string | 证券代码 |
| `direction` | string | 买入/卖出 |
| `price` | number | 成交价格 |
| `position_in_range` | number | 区间位置 (0-100%) |
| `evaluation` | string | 时点评价 |

**by_behavior 元素：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `behavior` | string | 行为类型 |
| `amount_impact` | number\|null | 金额影响 |
| `description` | string | 说明 |

### 1.7 trades_detail 字段

每笔交易的详细分析：

| 字段 | 类型 | 说明 |
|------|------|------|
| `index` | integer | 交易序号 |
| `date` | string\|null | 交易日期 |
| `symbol` | string\|null | 证券代码 |
| `name` | string | 证券名称 |
| `direction` | string | 买入/卖出 |
| `price` | number | 成交价格 |
| `quantity` | number\|null | 成交数量 |
| `amount` | number | 成交金额 |
| `fee` | number | 手续费 |
| `cost_after` | number\|null | 交易后加权成本 |
| `realized_pnl` | number\|null | 本笔已实现盈亏（卖出时） |
| `note` | string\|null | 备注 |

### 1.8 behavior_labels 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `label` | string | 标签名称 |
| `date` | string\|null | 触发日期 |
| `symbol` | string\|null | 涉及标的 |
| `indicator_value` | string | 指标值描述 |
| `threshold` | string | 阈值描述 |
| `evidence` | string | 证据描述 |
| `is_primary` | boolean | 是否为主标签 |

### 1.9 batch_exit_analysis 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbol` | string | 证券代码 |
| `actual_total` | number | 实际分批退出总金额 |
| `counterfactual_total` | number | 反事实一次性退出金额 |
| `difference` | number | 差异金额 |
| `evaluation` | string | 评价（有利/不利/持平） |
| `details` | array | 各批次明细 |

### 1.10 concentration 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbol_weights` | array | 各标的仓位占比 |
| `turnover_rate` | number\|null | 区间换手率 |
| `avg_holding_days` | number\|null | 平均持仓天数 |

### 1.11 data_quality 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `data_level` | string | 数据级别 |
| `missing_fields` | array | 缺失字段列表 |
| `derived_fields` | array | 推导字段列表 |
| `warnings` | array | 数据警告列表 |
| `price_coverage` | number\|null | 行情覆盖率 (0-100%) |
| `web_search_used` | boolean | 是否使用了 WebSearch |

---

## 第二节：report.json 字段契约

`report.json` 为可视化报告提供数据，由 `scripts/review.py run` 同步生成。

### 2.1 顶层结构

```json
{
  "equity_curve": {},
  "drawdown_chart": {},
  "attribution_charts": {},
  "trade_timeline": {},
  "behavior_summary": {},
  "concentration_chart": {}
}
```

### 2.2 equity_curve 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `dates` | array[string] | 日期序列 |
| `nav` | array[number] | 单位净值序列 |
| `total_assets` | array[number]\|null | 总资产序列 |
| `method` | string | 口径：`daily_nav` / `observed_path` |

### 2.3 drawdown_chart 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `dates` | array[string] | 日期序列 |
| `drawdown` | array[number] | 在途回撤序列 (0-1) |
| `peak_date` | string\|null | 最大回撤峰值日期 |
| `trough_date` | string\|null | 最大回撤谷值日期 |

### 2.4 attribution_charts 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbol_contribution` | object | 标的贡献柱状图数据 |
| `timing_scatter` | object | 时点评价散点图数据 |
| `behavior_impact` | object | 行为影响瀑布图数据 |

### 2.5 trade_timeline 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `dates` | array[string] | 交易日期序列 |
| `prices` | array[number] | 对应价格序列 |
| `actions` | array[object] | 交易动作标记（买入/卖出、数量、标签） |

### 2.6 behavior_summary 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `labels` | array[string] | 标签名称列表 |
| `counts` | array[integer] | 各标签触发次数 |
| `total_cost` | array[number\|null] | 各标签估算代价 |

### 2.7 concentration_chart 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `symbols` | array[string] | 标的名称列表 |
| `weights` | array[number] | 仓位占比列表 |

---

## 第三节：数据缺失处理

### 3.1 缺失值展示规则

| 场景 | 展示方式 |
|------|----------|
| 字段值为 `null` | 显示"不可计算/未获得" |
| 字段为推导值 | 显示数值 + "(推导)" |
| 字段因数据不足无法计算 | 显示"数据不足" |
| 字段因脚本报错无法计算 | 显示"脚本未能执行" + 报错摘要 |

### 3.2 禁止操作

- **不填零**：缺失值不得以 `0` 或 `0.00%` 展示；
- **不推断**：不得根据其他数据推测缺失字段的值；
- **不混排**：推导值不得与真实值混在同一列/行中不加标注。

### 3.3 缺失信息汇总

所有缺失、推导和警告信息集中在 `data_quality` 字段中统一列出，报告正文引用 `data_quality` 的编号即可，不在多处重复说明。

---

## 第四节：版本与兼容性

### 4.1 版本号

`review.json` 和 `report.json` 均包含 `schema_version` 字段：

```json
{
  "schema_version": "1.0.0"
}
```

### 4.2 向后兼容规则

- 新增字段不破坏旧版解析（新增字段均为可选）；
- 删除字段先标记为 `deprecated`，保留至少一个版本；
- 字段类型变更必须通过新版本号标识。
