# 金融全链路分析 Skill

> 融合「基础金融分析」（6 个 skill）与「产业研究深度分析」（5 个 skill）的统一金融分析 skill，覆盖投资研究全链路。

## 11 个场景一览

### 基础金融分析（6 个场景）

| # | 场景 | 核心能力 | 典型诉求 |
|---|------|---------|---------|
| 1 | **个股诊断** | 多资产诊断（个股/基金/ETF/指数/贵金属/汇率/加密资产），条件化交易方案 | "帮我诊断一下贵州茅台" |
| 2 | **交易复盘** | 单笔/日/周/月度复盘，组合回顾，确定性会计计算 | "帮我复盘一下这个月的交易" |
| 3 | **盯盘监控** | 实时异动、收盘简报、深度分析，支持定时任务 | "帮我盯一下今天的盘面" |
| 4 | **研报解读** | 公告梳理、个股盘面分析、财报解读、横向对比 | "帮我解读一下这份研报" |
| 5 | **行业洞察** | 市场快照、行业调研、盘前/盘中/收盘/周度分析 | "今天 A 股行情怎么样" |
| 6 | **持仓与个股分析** | 七维分析、组合分析、持仓跟踪、盈亏计算 | "分析一下我的持仓组合" |

### 产业研究深度分析（5 个场景）

| # | 场景 | 核心能力 | 典型诉求 |
|---|------|---------|---------|
| 7 | **主题研究** | 概念成分股筛选、业务相关度分析、财务横向对比 | "帮我研究一下可控核聚变主题" |
| 8 | **产业分析** | 多产业对比、宏微观交叉验证、产业周期判断 | "对比新能源汽车、光伏、动力电池三个产业" |
| 9 | **基金优选** | 智能选基、深度分析、选股选基联动 | "帮我选几只新能源主题基金" |
| 10 | **产业链研究** | 上下游梳理、标的筛选、环节间估值差异分析 | "帮我梳理光伏产业链" |
| 11 | **事件驱动跟踪** | 事件识别、标的筛选、业务协同分析、股价跟踪 | "跟踪一下最近的并购重组事件" |

## 依赖的 MCP 服务

| 服务代码 | 服务名称 | 必需 | 用途 |
|---------|---------|------|------|
| `market-cmapi00073529` | 金融综合问数 | ✅ | 行情/估值/技术指标/财务/一致预期/公告/研报/资讯/选股/宏观数据/基金数据 |
| `market-cmapi00074209` | 全市场多维资金流向智能分析 | 可选 | 资金流向分析（网页搜索可回退） |
| `WebSearch` | 联网搜索 | ✅ | 公告原文/新闻/资金流/市场宽度/贵金属/汇率/产业资讯 |

## 目录结构

```
金融全链路分析-skill/
├── SKILL.md              # 路由文档（场景路由 + 全局规则）
├── skill.yaml            # 配置清单
├── README.md             # 本文件
├── references/           # 各场景执行细节
│   ├── market-diagnostics/          # 个股诊断
│   ├── investment-review/           # 交易复盘
│   ├── market-monitor/              # 盯盘监控
│   ├── financial-hotspot-analysis/  # 研报解读
│   ├── market-insight/              # 行业洞察
│   ├── stock-holding-analysis/      # 持仓与个股分析
│   ├── theme-research/              # 主题研究
│   ├── industry-comparative-analysis/ # 产业分析
│   ├── fund-selection/              # 基金优选
│   ├── industry-chain-research/     # 产业链研究
│   └── event-driven-tracking/       # 事件驱动跟踪
├── commons/              # 共享指南
│   ├── structure-guide.md    # 报告结构指南
│   ├── html-guide.md         # HTML 渲染指南
│   ├── chart-guide.md        # 图表可视化指南
│   └── ifind-data-service/
│       └── finance_api.py    # 金融数据统一入口
├── scripts/              # 计算脚本
│   ├── review.py             # 交易复盘引擎
│   ├── normalize_input.py    # 输入标准化
│   ├── incomplete_trade.py   # 不完整交易推导
│   ├── workspace_utils.py    # 沙箱路径管理
│   ├── numeric_guard.py      # 数值校验
│   ├── technical_indicators.py # 技术指标计算
│   ├── web_history.py        # WebSearch 行情合并
│   ├── portfolio_history_summary.py # 组合历史摘要
│   └── technical_summary.py  # 技术分析摘要
└── assets/
    └── normalized-input.example.json # 交易复盘输入示例
```

## 能力融合说明

本 skill 由以下 11 个独立 skill 融合而成，能力零缺失：

**基础金融分析**：
- 个股诊断 (market-diagnostics)
- 交易复盘 (investment-review)
- 盯盘监控 (market-monitor)
- 研报解读 (financial-hotspot-analysis)
- 行业洞察 (market-insight)
- 持仓与个股分析 (stock-holding-analysis)

**产业研究深度分析**：
- 主题研究 (theme-research)
- 产业分析 (industry-comparative-analysis)
- 基金优选 (fund-selection)
- 产业链研究 (industry-chain-research)
- 事件驱动跟踪 (event-driven-tracking)

**融合策略**：
- 每个场景的完整工作流、约束、门禁规则保留在 `references/<场景>/SKILL.md`
- 共享规则（操作建议边界、数据取数优先级、数据质量合规、报告交付契约、免责声明）提取到主 SKILL.md
- 共享 commons（structure-guide、html-guide、chart-guide、finance_api）提取到公共目录
- 交易复盘的 7 个脚本 + 持仓分析的 2 个脚本合并到统一 scripts 目录
