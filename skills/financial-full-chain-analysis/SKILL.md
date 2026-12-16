---
name: financial-full-chain-analysis
description: 金融全链路分析——覆盖基础金融分析（个股诊断、交易复盘、盯盘监控、研报解读、行业洞察、持仓与个股分析）与产业研究深度分析（主题研究、产业分析、基金优选、产业链研究、事件驱动跟踪）共 11 个场景。通过百炼 MCP 金融综合问数服务获取结构化数据，辅以联网搜索补充资讯与原文验证。产物为自包含单文件 HTML 报告。
version: 1.0.0
---

# 金融全链路分析

# Financial Full-Chain Analysis

## 百炼 CLI 依赖

通过 `finance_api.py` 或 `bl mcp call` 取数时需要百炼 CLI。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 场景路由

收到用户请求后，先识别意图并路由到对应场景。每个场景的完整工作流、约束和输出规范在对应的参考文件中，**进入场景后必须先读取该场景的 skill.md 参考文件**。

| # | 场景名称 | 路由关键词 | 参考文件 |
|---|---------|-----------|---------|
| 1 | **个股诊断** | 诊断个股、分析XX股票、个股分析、基金诊断、ETF分析、指数分析、贵金属分析、汇率分析、加密资产、技术分析、估值分析、条件化交易方案 | [references/market-diagnostics/skill.md](references/market-diagnostics/skill.md) |
| 2 | **交易复盘** | 复盘、交易回顾、持仓回顾、月度复盘、周度复盘、单笔交易分析、组合回顾、盈亏分析、回撤分析 | [references/investment-review/skill.md](references/investment-review/skill.md) |
| 3 | **盯盘监控** | 盯盘、监控、实时行情、异动、盘前、盘中、收盘总结、板块排名、资金流向、定时监控、每日行情 | [references/market-monitor/skill.md](references/market-monitor/skill.md) |
| 4 | **研报解读** | 研报解读、公告梳理、财报解读、盘面分析、横向对比、业绩解读、公告点评 | [references/financial-hotspot-analysis/skill.md](references/financial-hotspot-analysis/skill.md) |
| 5 | **行业洞察** | 行业洞察、市场快照、大盘分析、板块分析、盘前分析、盘中分析、收盘分析、周度分析、市场情绪、行业调研 | [references/market-insight/skill.md](references/market-insight/skill.md) |
| 6 | **持仓与个股分析** | 持仓分析、七维分析、组合分析、个股研究、持仓跟踪、盈亏计算、风险评估 | [references/stock-holding-analysis/skill.md](references/stock-holding-analysis/skill.md) |
| 7 | **主题研究** | 主题研究、概念研究、概念成分股、主题投资、概念板块分析 | [references/theme-research/skill.md](references/theme-research/skill.md) |
| 8 | **产业分析** | 产业分析、产业对比、多产业对比、产业周期、宏微观验证 | [references/industry-comparative-analysis/skill.md](references/industry-comparative-analysis/skill.md) |
| 9 | **基金优选** | 基金优选、选基、基金筛选、基金分析、基金对比、选股选基联动 | [references/fund-selection/skill.md](references/fund-selection/skill.md) |
| 10 | **产业链研究** | 产业链研究、产业链梳理、上下游分析、产业链全景图、环节估值 | [references/industry-chain-research/skill.md](references/industry-chain-research/skill.md) |
| 11 | **事件驱动跟踪** | 事件驱动、并购重组、股权激励、增减持、回购、定增、政策事件、股价跟踪 | [references/event-driven-tracking/skill.md](references/event-driven-tracking/skill.md) |

### 路由歧义处理

- 用户请求可能同时命中多个场景（如"帮我分析一下宁德时代"可能命中个股诊断或持仓与个股分析）。此时按以下优先级选择：
  1. 如果用户提供了交易流水/持仓数据 → **交易复盘**
  2. 如果用户要求监控/盯盘/定时任务 → **盯盘监控**
  3. 如果用户要求对比多只股票/组合分析 → **持仓与个股分析**
  4. 如果用户要求分析公告/财报/研报 → **研报解读**
  5. 如果用户要求分析产业链/上下游 → **产业链研究**
  6. 如果用户要求对比多个产业 → **产业分析**
  7. 如果用户要求筛选基金/选基 → **基金优选**
  8. 如果用户要求分析主题/概念 → **主题研究**
  9. 如果用户要求跟踪事件 → **事件驱动跟踪**
  10. 如果用户要求行业/板块/大盘分析 → **行业洞察**
  11. 默认 → **个股诊断**

- 拿不准时，最多问 1 个澄清问题，不要反复确认。

## MCP 服务配置

| 服务代码 | 服务名称 | 必需 | 用途 |
|---------|---------|------|------|
| `market-cmapi00073529` | 金融综合问数 | ✅ | 个股/指数/ETF行情、估值、技术指标、财务、一致预期、公告、研报、资讯、选股、宏观数据、基金数据 |
| `market-cmapi00074209` | 全市场多维资金流向智能分析 | 可选 | 资金流向分析（网页搜索可回退） |
| `WebSearch` | 联网搜索 | ✅ | 公告原文、新闻、资金流、市场宽度、贵金属、汇率、产业资讯等 |

数据来源说明：原 iFinD 数据已迁移至百炼 MCP 金融综合问数服务（`market-cmapi00073529`），通过共享数据服务 `commons/ifind-data-service/finance_api.py` 统一调用。

## 全局通用规则

以下规则适用于全部 11 个场景，各场景的专属规则在其参考文件中定义。

### 1. 操作建议边界

研究辅助用途，不自动下单、不代客交易、不保证收益，不把条件化判断表述为确定性预测。

- 用户要交易建议时，基于已完成的分析给出**触发条件式表述**（如"突破 XX 位可关注，跌破 XX 位需警惕"），必须写明触发条件、验证信号、失效条件
- **不给**"买/卖/加仓/减仓"确定性指令，不给具体买卖数量或目标仓位，不执行交易所或券商操作
- 未收集用户目标、期限、流动性需求、风险承受能力、成本和仓位时，不输出与其持仓绑定的结论

### 2. 数据取数优先级

1. **金融综合问数服务优先**：行情、估值、日频技术指标、财务基本面、一致预期、交易日历和代码解析，先调用 `commons/ifind-data-service/finance_api.py`
2. **WebSearch 次之**：金融综合问数服务不覆盖或返回有效缺口时，用网页补充公告/财报原文、新闻、政策、舆情、基金持仓披露、实时/盘中/小时线、黄金、汇率、BTC
3. **browseuse 再次之**：WebSearch 无法获得精确表格、排名或动态页面数据时使用
4. **如实标缺**：仍未取得时统一写"未获得"，不得用旧值、零值或其他标的数据替代

金融综合问数服务结果必须检查 `status`、标的覆盖、日期和所需字段。`null`、全空行、缺标的、逗号拼接的多代码、样本不足和最新日期不一致都属于有效缺口。`no_data`、`partial`、`capability_unavailable`、`rate_limited`、`auth_required`、`upstream_error` 及实质空值按字段回落网页。

### 3. 数据质量与合规

- 关键数据至少交叉核验两个独立来源；只有单一来源时明确说明
- 实时、延迟、收盘和历史数据严格区分
- 财务数据注明报告期、披露日、币种、单位和会计口径
- 基金数据注明净值日期、分红处理、持仓报告期和规模日期
- 技术指标注明周期、数据区间和计算口径
- 不把新闻标题直接判定为利好或利空，优先读正文和原始公告
- 多来源数字不一致时保留差异并解释原因，不静默选择更有利的数字
- 缺失数据写"未获得/未披露"，不填零、不插值、不猜测、不用静态值冒充

### 4. 报告交付契约

**产物必须是一份自包含、可离线打开的单文件 HTML**，保存到用户指定位置。只要本次请求调用了本 skill 就必须出这份文件，请求轻量不构成省略文件的理由。文件未生成或门禁未通过不得宣称完成。

流程与规范以共享指南为准：
1. 复用主 Agent 已读取的 [`commons/structure-guide.md`](commons/structure-guide.md) 与 `report_context` 写完整 Markdown 并完成结构自检
2. 读一次 [`commons/html-guide.md`](commons/html-guide.md) 渲染
3. 进入图表层再读一次 [`commons/chart-guide.md`](commons/chart-guide.md)（A 模式 ≥3 张、B 模式 ≥4 张是硬下限）
4. 落盘后按 `html-guide.md`「交付门禁」跑一次门禁

禁止从工具输出、JSON 或分析草稿直接生成 HTML。

### 5. 标准免责声明

报告末尾统一附加以下标准免责话术（全套件统一措辞，不得改写）：

> 本内容由人工智能基于公开信息及相关数据生成，仅供研究与交流，不构成任何投资建议、收益承诺或交易依据。市场有风险，投资需谨慎。数据可能存在延迟、遗漏或误差，请独立判断并根据自身风险承受能力审慎决策。

### 6. 去冗余规则

- 同一数字只在最相关的一节出现一次，其他节引用结论而不重复列数
- 结论段给方向和阈值，不复述已在证据表里的指标数值
- 未获得的字段集中在收尾的数据质量说明里一次列出
- 不写"本节将分析""首先其次""综上所述"这类元叙述和过渡话
- 没有实质内容的章节直接不写，不留"暂无数据"占位节

## 各场景快速参考

### 场景 1：个股诊断

**定位**：个股/基金/ETF/指数/贵金属/汇率/加密资产多资产诊断。

**核心能力**：行情趋势分析、技术指标、基本面、估值、资金、公告资讯等多维度分析，输出条件式研判。

**关键门禁**：
- **策略回测拦截**：要求回测统计量（胜率、年化收益、最大回撤等）时，进入分析前先拦截，明确告知不支持，给出替代方案（条件化交易方案设计、当前截面验证、公开研究参照）
- 硬性禁止：不安装 akshare/tushare、不自行编写回测脚本、不输出自行计算的回测统计量

**专属参考文件**：
- [data-sources.md](references/market-diagnostics/data-sources.md)：数据源清单与查询模板
- [evidence-rules.md](references/market-diagnostics/evidence-rules.md)：来源等级与交叉验证
- [stock-research.md](references/market-diagnostics/stock-research.md)：个股七维分析框架
- [fund-research.md](references/market-diagnostics/fund-research.md)：基金研究流程

---

### 场景 2：交易复盘

**定位**：单笔交易、日/周/月度复盘、组合回顾。通过用户提供的交易流水进行确定性会计计算。

**核心能力**：移动加权平均成本、已实现/未实现盈亏、最大回撤、行为标签、账户权益曲线。

**关键机制**：
- **沙箱机制**：所有文件位于 `$DUMATE_WORKSPACE/.investment_review/<task_id>/`，必须先用 `scripts/review.py init` 创建任务
- **零确认执行**：收到复盘请求后直接完成，不因数据缺失暂停询问
- **outline.json 驱动**：先搭报告框架再决定取什么数，框架跟着用户问题长出来
- **模块互斥**：纯亏损诉求不出现收益分析模块，纯收益诉求不出现亏损原因模块

**脚本清单**：
- `scripts/review.py`：创建任务 + 确定性计算
- `scripts/normalize_input.py`：标准化 CSV/XLSX/JSON
- `scripts/incomplete_trade.py`：缺失日期/数量的守恒推导
- `scripts/workspace_utils.py`：沙箱路径管理
- `scripts/numeric_guard.py`：数值校验
- `scripts/technical_indicators.py`：MA/RSI/MACD/BOLL
- `scripts/web_history.py`：WebSearch 行情证据合并

**专属参考文件**：
- [input-schema.md](references/investment-review/input-schema.md)：标准化输入字段
- [metrics-and-behavior.md](references/investment-review/metrics-and-behavior.md)：口径定义
- [numeric-validation.md](references/investment-review/numeric-validation.md)：校验规则
- [report-contract.md](references/investment-review/report-contract.md)：报告数据契约
- [web-search-history.md](references/investment-review/web-search-history.md)：WebSearch 规范

---

### 场景 3：盯盘监控

**定位**：金融行情盯盘监控——实时异动、收盘简报、深度分析。

**核心能力**：四轴定位（标的类型 × 监控维度 × 时机 × 输出形态），覆盖任意金融行情监控请求。

**关键机制**：
- **定时任务集成**：识别周期性意图（"每日/每周/定时"等），主动创建定时任务，并在当前对话先执行一次
- **三层结构**（顺序固定）：① 客观事实层 → ② 研判/推荐层 → ③ 风险提醒层
- **并行取数**：金融综合问数 + WebSearch 并行，冲突以金融综合问数为准

**专属参考文件**：
- [market-rules.md](references/market-monitor/market-rules.md)：交易时段、异动判定标准
- [data-sources.md](references/market-monitor/data-sources.md)：数据源与查询模板

---

### 场景 4：研报解读

**定位**：研报解读与财经热点分析——公告梳理/个股盘面分析/财报解读/横向对比。

**核心能力**：四大场景——市场公告批量梳理、单只个股收盘盘面分析、单家公司财报深度解读、多家企业财务横向对比。

**关键门禁**：
- 财报数据一致性门禁：财报数字必须交叉核验，搜索约束防止引用错误报告期
- 不把新闻标题直接判定为利好或利空

**专属参考文件**：
- [analysis-templates.md](references/financial-hotspot-analysis/analysis-templates.md)：四大场景分析模板
- [data-gates.md](references/financial-hotspot-analysis/data-gates.md)：财报数据门禁

---

### 场景 5：行业洞察

**定位**：行情洞察与市场分析——大盘/板块/资金/情绪/行业调研。

**核心能力**：市场快照（A/B 两类报告）、行业/产业链深度调研、盘前/盘中/收盘/周度分析、贵金属/汇率研判。

**关键机制**：
- **两类报告**：A 类（市场快照类）六段式 + B 类（行业深度调研类）SOP 六步法
- **依赖 qianfan-deepresearch**：调研执行引擎
- **评分体系**：0-100 分，偏冷/中性/偏暖/过热

**专属参考文件**：
- [report-templates.md](references/market-insight/report-templates.md)：两类报告模板
- [data-gates.md](references/market-insight/data-gates.md)：数据门禁与异动认定

---

### 场景 6：持仓与个股分析

**定位**：基于公开可验证信息的股票研究与持仓分析。

**核心能力**：单只股票七维分析、多只股票组合分析、持仓跟踪与盈亏计算、技术指标分析、估值分析、风险评估。

**关键脚本**：
- `scripts/portfolio_history_summary.py`：组合历史行情摘要（收益/波动率/最大回撤/相关性）
- `scripts/technical_summary.py`：多标的技术指标摘要（MA/RSI/MACD/BOLL/KDJ）

**专属参考文件**：
- [analysis-guide.md](references/stock-holding-analysis/analysis-guide.md)：数据源、查询模板、计算口径（含行业专用口径替换：银行/保险/REITs/周期行业）

---

### 场景 7：主题研究

**定位**：投资主题/概念研究——成分股筛选、业务分析、财务对比。

**核心能力**：概念成分股筛选、主营业务相关度分析、财务指标横向对比、主题资讯汇总。

**分析方法**：五步法——概念成分股查询 → 主营业务相关度筛选 → 业务定位与差异分析 → 财务指标对比 → 主题最新资讯动态。

**专属参考文件**：
- [analysis-workflow.md](references/theme-research/analysis-workflow.md)：五步法详细流程与 MCP 调用示例
- [report-template.md](references/theme-research/report-template.md)：报告模板与质量检查清单

---

### 场景 8：产业分析

**定位**：多产业对比分析——宏观数据、专家观点、企业财务交叉验证。

**核心能力**：宏观行业数据分析、专家观点获取、代表企业财务分析、宏微观交叉验证、产业周期判断、产业间对比。

**分析方法**：五步法——行业宏观数据查询 → 专家观点与研报获取 → 代表企业筛选与财务分析 → 宏微观交叉验证 → 产业间对比与周期判断。

**专属参考文件**：
- [analysis-workflow.md](references/industry-comparative-analysis/analysis-workflow.md)：五步法详细流程与典型案例
- [report-template.md](references/industry-comparative-analysis/report-template.md)：报告模板与质量检查清单

---

### 场景 9：基金优选

**定位**：基金优选与基金分析——智能选基、深度分析、选股选基联动。

**核心能力**：智能选基预筛选、基金深度分析（持仓/经理/风格/业绩归因）、选股选基联动、基金横向对比。

**分析方法**：四步法——基金预筛选 → 基金深度分析 → 选股选基联动 → 基金对比与优选。

**专属参考文件**：
- [analysis-workflow.md](references/fund-selection/analysis-workflow.md)：四步法详细流程与 MCP 调用示例
- [report-template.md](references/fund-selection/report-template.md)：报告模板与质量检查清单

---

### 场景 10：产业链研究

**定位**：产业链深度研究——上下游梳理、标的筛选、财务对比、宏观分析。

**核心能力**：产业链全景图、各环节标的筛选、财务指标横向对比、宏观行业数据分析、环节间估值差异分析。

**分析方法**：六步法——产业链资讯搜索与上下游梳理 → 各环节代表性公司筛选 → 财务指标对比分析 → 宏观行业经济指标 → 宏观指标对企业盈利的影响分析 → 环节间估值差异分析。

**专属参考文件**：
- [analysis-workflow.md](references/industry-chain-research/analysis-workflow.md)：六步法详细流程与典型案例
- [report-template.md](references/industry-chain-research/report-template.md)：报告模板与质量检查清单

---

### 场景 11：事件驱动跟踪

**定位**：事件驱动跟踪与分析——事件识别、标的筛选、业务分析、股价跟踪。

**核心能力**：事件识别（并购重组/股权激励/增减持/回购/定增/政策事件）、标的筛选、业务共性与协同分析、股价表现跟踪。

**分析方法**：四步法——事件识别与标的筛选 → 标的信息查询 → 业务共性与协同分析 → 股价表现跟踪。

**专属参考文件**：
- [analysis-workflow.md](references/event-driven-tracking/analysis-workflow.md)：四步法详细流程与 MCP 调用示例
- [report-template.md](references/event-driven-tracking/report-template.md)：报告模板与质量检查清单

## 资源说明

### commons/

- `ifind-data-service/finance_api.py`：百炼 MCP 金融综合问数服务结构化数据统一入口
- `structure-guide.md`：报告结构指南（前置区、章节锚点、report_mode）
- `html-guide.md`：HTML 渲染指南（交付门禁）
- `chart-guide.md`：图表可视化指南（图数下限、图型白名单、配色语义）

### scripts/

- `review.py`：交易复盘确定性计算引擎
- `normalize_input.py`：输入标准化
- `incomplete_trade.py`：不完整交易推导
- `workspace_utils.py`：沙箱路径管理
- `numeric_guard.py`：数值校验
- `technical_indicators.py`：技术指标计算
- `web_history.py`：WebSearch 行情证据合并
- `portfolio_history_summary.py`：组合历史表现摘要
- `technical_summary.py`：多标的技术分析摘要

### assets/

- `normalized-input.example.json`：交易复盘通用输入示例
