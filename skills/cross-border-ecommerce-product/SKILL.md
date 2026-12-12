---
name: cross-border-ecommerce-product
description: 面向跨境电商经营场景，整合市场、商品、竞品与销售数据，辅助识别增长机会并生成可执行的经营分析建议。覆盖海外市场分析、竞品经营对比、商品机会挖掘、销售表现诊断和经营周报生成五大场景，通过百炼 MCP 服务获取亚马逊和 TikTok Shop 的真实电商数据，为跨境电商从业者提供从市场洞察到经营优化的全链路数据分析能力。当用户要做海外市场或竞品分析、挖掘商品机会、诊断销售或生成经营周报时使用。
version: 1.0.0
---

# 跨境电商商品数据分析

面向跨境电商经营场景，整合亚马逊（AMZ）与 TikTok Shop（TT）的市场、商品、竞品与销售数据，辅助识别增长机会并生成可执行的经营分析建议。所有结论必须基于实际取回的数据，不得编造数字或假设数据存在。

## 核心原则

- **数据驱动决策**：所有分析结论必须基于 MCP 实际返回的数据，不得凭空推测销量、价格或市场趋势。
- **平台口径区分**：AMZ 数据与 TT 数据来自不同平台，不得混用或交叉引用，除非明确做跨平台对比分析。
- **时间口径一致**：报告须标明数据周期（近7天/近30天/指定月份）、站点（美国/英国/德国等）和访问日期。
- **未知就是未知**：MCP 返回空数据或无数据时，如实说明"未取得数据"，不得用推测填充。
- **避免虚假精确**：市场规模、销量预估等指标须注明数据来源、统计口径和置信度。
- **可执行导向**：每个分析场景的输出必须包含可落地的行动建议，而非仅罗列数据。

## 整体工作流

```
阶段 1：解析用户需求，确定场景（1-5 / 组合）和分析目标
阶段 2：读取对应场景的 references 指南
阶段 3：MCP 结构化取数
阶段 4：数据校验与交叉分析
阶段 5：输出分析报告与可执行建议
```

## 路由规则

根据用户意图路由到对应场景。一个需求可能涉及多个场景的组合，此时按顺序依次执行。

| 用户意图 | 路由 | 参考文档 |
|---------|------|---------|
| 分析某国某品类市场、市场规模、市场趋势、进入机会、消费者需求、平台格局 | **场景 1：海外市场分析** | [references/market-analysis-guide.md](references/market-analysis-guide.md) |
| 对比竞品、竞品分析、价格对比、销量对比、评价对比、促销策略对比、内容表现对比 | **场景 2：竞品经营对比** | [references/competitor-benchmark-guide.md](references/competitor-benchmark-guide.md) |
| 潜力商品、选品机会、蓝海品类、需求信号、利润空间、选品建议 | **场景 3：商品机会挖掘** | [references/product-opportunity-guide.md](references/product-opportunity-guide.md) |
| 销售分析、销售下滑、增长原因、转化率分析、流量分析、复购率、销售诊断 | **场景 4：销售表现诊断** | [references/sales-diagnosis-guide.md](references/sales-diagnosis-guide.md) |
| 周报、经营报告、本周总结、经营数据汇总、核心指标、异常变化 | **场景 5：经营周报生成** | [references/weekly-report-guide.md](references/weekly-report-guide.md) |
| 跨平台对比（AMZ vs TT） | **场景 1 + 2 组合** | 同时读取 market-analysis-guide.md 和 competitor-benchmark-guide.md |
| 选品 + 竞品对比 | **场景 3 → 2 串行** | 先挖掘机会，再对标竞品 |
| 销售诊断 + 周报 | **场景 4 → 5 串行** | 诊断后生成周报 |

## MCP 服务配置

| 服务代码 | 服务名称 | 对应场景 | 必需 |
|---------|---------|---------|------|
| `market-cmapi00074219` | Proboost AMZ 选品助手 | 场景 1/2/3/4（AMZ 数据） | ✅（AMZ 分析场景必需） |
| `market-cmapi00073719` | Proboost TT 跨境数据分析 | 场景 1/2/3/4（TT 数据） | ✅（TT 分析场景必需） |
| `WebSearch` | 联网搜索 | 全局 | ❌（可选，补充行业信息） |

---

## 场景 1：海外市场分析

### 适用场景

- 新市场进入评估：评估某国某品类的市场规模和进入机会
- 市场趋势洞察：了解品类增长趋势、消费者偏好变化
- 竞争格局分析：分析目标市场的卖家集中度、品牌格局
- 平台对比：对比不同平台在同一市场的表现

### 工具清单

**AMZ 市场数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `amz_market_size` | 类目市场规模 | marketplace, nodeIdPath |
| `amz_market_price` | 价格带分布 | marketplace, nodeIdPath |
| `amz_market_seller` | 卖家集中度 | marketplace, nodeIdPath |
| `amz_market_seller_type` | 卖家类型分布 | marketplace, nodeIdPath |
| `amz_market_seller_location` | 卖家所属地分布 | marketplace, nodeIdPath |
| `amz_market_shelf_trend` | 上架趋势 | marketplace, nodeIdPath |
| `amz_market_goods` | 类目商品分布 | marketplace, nodeIdPath |
| `amz_market_rating` | 评分值分布 | marketplace, nodeIdPath |
| `amz_market_ratings` | 评分数分布 | marketplace, nodeIdPath |
| `amz_keyword_research` | 关键词搜索量与竞争度 | webSiteId, keywords |
| `amz_category_query` | 类目信息查询 | catId, webSiteId |

**TT 市场数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `tt_commodity_statistics_get_total_statistics` | 大盘总览 | countryRegion, dataPeriod |
| `tt_commodity_statistics_get_category_statistics` | 品类热力图 | countryRegion, dataPeriod |
| `tt_commodity_statistics_get_price_statistics` | 价格分布统计 | countryRegion |
| `tt_commodity_get_commodity_cat_tree` | 全量类目树 | 无参数 |

### 输出结构

```markdown
## [国家/地区] [品类] 市场分析

**数据周期**：近30天 / YYYY-MM
**站点/地区**：[站点]
**分析日期**：YYYY-MM-DD

### 一、市场规模与趋势
- 市场规模（GMV/销量）、同比增长率
- 月度趋势走势

### 二、消费者需求
- 搜索热词与需求信号
- 价格偏好分布
- 评分与口碑特征

### 三、主流平台表现
- 各平台品类规模对比
- 平台差异化特征

### 四、竞争格局
- 卖家集中度（Top5/Top10 占比）
- 品牌格局与所属地分布
- 新老卖家进入趋势

### 五、进入机会与建议
1. [机会点1 + 数据支撑]
2. [机会点2 + 数据支撑]
3. [风险提示]
```

### 典型工作流

详见 [references/market-analysis-guide.md](references/market-analysis-guide.md)。

---

## 场景 2：竞品经营对比

### 适用场景

- 竞品横向对比：对标多个竞品的价格、销量、评价、促销等维度
- 竞品策略拆解：分析竞品的内容策略、渠道策略
- 差异化机会发现：通过对比找出竞品薄弱环节

### 工具清单

**AMZ 竞品数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `amz_product_competitor` | 竞品分析 | webSiteId, asins/brand/keyword/catIdPaths |
| `amz_sales_query` | ASIN 销量预估 | skuId, webSiteId |
| `amz_product_selection` | 商品信息查询 | webSiteId, keyword, 筛选条件 |
| `amz_traffic_listing_stat` | 关联流量统计 | webSiteId, asinList |
| `amz_traffic_listing_page` | 关联流量来源明细 | webSiteId, asinList, relations |
| `amz_market_rating` | 评分分布 | marketplace, nodeIdPath |
| `amz_market_ratings` | 评分数分布 | marketplace, nodeIdPath |

**TT 竞品数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `tt_commodity_detail` | 商品详情 | commodityId, countryRegion |
| `tt_commodity_voice_analyze` | 商品口碑分析 | commodityId |
| `tt_commodity_voice_read` | 商品评论查询 | commodityId |
| `tt_commodity_sales_trend` | 商品销售趋势 | commodityId |
| `tt_commodity_expert_draw_expert_trend` | 带货达人趋势 | commodityId |

### 输出结构

```markdown
## 竞品经营对比分析

**数据周期**：近30天
**对比维度**：价格 / 销量 / 评价 / 促销 / 内容 / 渠道

### 一、核心指标对比表
| 指标 | 竞品A | 竞品B | 竞品C |
|------|------|------|------|
| 价格 | | | |
| 月销量 | | | |
| 评分/评价数 | | | |
| 达人带货数 | | | |

### 二、各维度深度分析
- 价格策略对比
- 销量与增长趋势对比
- 评价与口碑对比
- 促销策略对比
- 内容表现对比
- 渠道与流量对比

### 三、可借鉴策略
1. [策略1 + 数据支撑]
2. [策略2 + 数据支撑]
3. [差异化机会]
```

### 典型工作流

详见 [references/competitor-benchmark-guide.md](references/competitor-benchmark-guide.md)。

---

## 场景 3：商品机会挖掘

### 适用场景

- 蓝海品类发现：识别高需求低竞争的品类机会
- 潜力商品筛选：结合多维数据发现增长潜力商品
- 选品决策支持：评估品类的需求信号、竞争强度和利润空间

### 工具清单

**AMZ 选品数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `amz_product_selection` | 多条件筛选 SKU | webSiteId, keyword, catId, 价格/销量/BSR 区间 |
| `amz_keyword_research` | 关键词机会分析 | webSiteId, keywords, 搜索量/增长率区间 |
| `amz_market_size` | 类目市场规模 | marketplace, nodeIdPath |
| `amz_market_price` | 价格带分布 | marketplace, nodeIdPath |
| `amz_market_seller` | 卖家集中度 | marketplace, nodeIdPath |
| `amz_market_shelf_trend` | 上架趋势 | marketplace, nodeIdPath |

**TT 选品数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `tt_commodity_info_list` | 选品商品列表 | countryRegion, 类目/价格/销量筛选 |
| `tt_commodity_statistics_get_category_statistics` | 品类热力图 | countryRegion, dataPeriod |
| `tt_commodity_statistics_get_expert_statistics` | 达人矩阵 | countryRegion, dataPeriod |
| `tt_commodity_sales_trend` | 商品销售趋势 | commodityId |
| `tt_hashtag_list` | 热门标签 | region, 类目/曝光量筛选 |

### 输出结构

```markdown
## [平台/市场] [品类] 机会挖掘

**数据周期**：近30天
**分析范围**：[平台/市场]

### 一、需求信号
- 搜索热度与增长趋势
- 社媒话题热度
- 消费者未被满足的需求

### 二、竞争强度评估
- 现有卖家数量与集中度
- 头部品牌壁垒
- 新品进入难度

### 三、利润空间分析
- 主流价格带与成本结构
- 预估毛利率区间
- 物流与平台费用参考

### 四、选品建议
| 排名 | 商品方向 | 需求评分 | 竞争评分 | 利润评分 | 综合推荐 |
|------|---------|---------|---------|---------|---------|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

### 五、风险提示
- [风险1]
- [风险2]
```

### 典型工作流

详见 [references/product-opportunity-guide.md](references/product-opportunity-guide.md)。

---

## 场景 4：销售表现诊断

### 适用场景

- 销售下滑诊断：定位销售额/销量下滑的原因
- 增长归因分析：分析销售增长的驱动因素
- 转化漏斗分析：从流量到成交的各环节诊断
- 复购与用户粘性分析

### 工具清单

**AMZ 销售数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `amz_sales_query` | ASIN 销量预估 | skuId, webSiteId |
| `amz_product_selection` | 商品数据查询 | webSiteId, 筛选条件 |
| `amz_traffic_listing_stat` | 关联流量统计 | webSiteId, asinList |
| `amz_traffic_listing_page` | 流量来源明细 | webSiteId, asinList, relations |
| `amz_market_rating` | 评分分布 | marketplace, nodeIdPath |
| `amz_market_ratings` | 评分数分布 | marketplace, nodeIdPath |

**TT 销售数据**

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `tt_commodity_sales_trend` | 商品销售趋势 | commodityId |
| `tt_commodity_detail` | 商品详情 | commodityId, countryRegion |
| `tt_commodity_expert_draw_expert_trend` | 带货达人趋势 | commodityId |
| `tt_shop_sales_trend` | 店铺销售趋势 | shopId/commodityId |
| `tt_shop_market_info` | 店铺经营指标 | shopId, dataPeriod |

### 输出结构

```markdown
## 销售表现诊断报告

**数据周期**：YYYY-MM-DD ~ YYYY-MM-DD
**分析对象**：[商品/店铺/品类]

### 一、核心指标概览
| 指标 | 本期 | 上期 | 环比变化 |
|------|------|------|---------|
| 销售额 | | | |
| 销量 | | | |
| 客单价 | | | |
| 转化率 | | | |

### 二、增长/下滑原因定位
- 商品维度：哪些 SKU 贡献了主要变化
- 流量维度：流量来源变化分析
- 转化维度：转化率变化原因
- 复购维度：老客复购情况

### 三、改进动作建议
| 维度 | 问题 | 建议动作 | 预期效果 |
|------|------|---------|---------|
| 商品 | | | |
| 流量 | | | |
| 转化 | | | |
| 复购 | | | |
```

### 典型工作流

详见 [references/sales-diagnosis-guide.md](references/sales-diagnosis-guide.md)。

---

## 场景 5：经营周报生成

### 适用场景

- 每周经营数据汇总：核心指标一览
- 异常变化预警：自动识别异常波动
- 机会点发现：从数据中发现增长机会
- 下周行动计划：基于分析生成可执行计划

### 工具清单

与场景 4 相同，需根据用户提供的经营数据范围调用对应工具。额外使用：

| 工具 | 功能 | 关键参数 |
|------|------|---------|
| `amz_product_selection` | 商品表现汇总 | webSiteId, 筛选条件 |
| `tt_commodity_info_list` | TT 商品列表 | countryRegion, 筛选条件 |
| `tt_shop_market_info` | 店铺经营指标 | shopId, dataPeriod |

### 输出结构

```markdown
## 跨境电商经营周报

**报告周期**：YYYY-MM-DD ~ YYYY-MM-DD
**报告生成日期**：YYYY-MM-DD

### 一、核心指标
| 指标 | 本周 | 上周 | 环比 | 目标达成 |
|------|------|------|------|---------|
| 总销售额 | | | | |
| 总订单数 | | | | |
| 客单价 | | | | |
| 退款率 | | | | |

### 二、异常变化
| 异常项 | 变化幅度 | 可能原因 | 紧急程度 |
|--------|---------|---------|---------|
| | | | |

### 三、机会点
1. [机会1 + 数据支撑]
2. [机会2 + 数据支撑]

### 四、下周行动计划
| 优先级 | 行动项 | 负责人 | 预期效果 |
|--------|--------|--------|---------|
| P0 | | | |
| P1 | | | |
| P2 | | | |
```

### 典型工作流

详见 [references/weekly-report-guide.md](references/weekly-report-guide.md)。

---

## 阶段 1：解析用户需求

从用户输入提取以下参数：

- **目标场景**：市场分析（1）/ 竞品对比（2）/ 机会挖掘（3）/ 销售诊断（4）/ 周报（5）/ 组合场景
- **目标平台**：Amazon / TikTok Shop / 双平台对比
- **目标站点/地区**：AMZ 站点编码（1=美国 等）或 TT 国家名称（美国、英国 等）
- **品类/商品范围**：关键词、类目、ASIN、商品 ID 等
- **时间范围**：近7天 / 近30天 / 自定义周期
- **输出要求**：简要摘要 / 详细报告 / 对比表格

若用户未指定平台，根据上下文判断：
- 提到"亚马逊""Amazon""AMZ""ASIN" → AMZ 数据
- 提到"TikTok""TT""TikTok Shop" → TT 数据
- 提到"市场""品类""海外" → 双平台综合
- 无法判断时，询问用户目标平台

## 阶段 2：读取场景指南

根据路由结果，读取对应的 references 文件：
- 场景 1 → `references/market-analysis-guide.md`
- 场景 2 → `references/competitor-benchmark-guide.md`
- 场景 3 → `references/product-opportunity-guide.md`
- 场景 4 → `references/sales-diagnosis-guide.md`
- 场景 5 → `references/weekly-report-guide.md`
- 组合场景 → 按顺序读取多个指南

## 阶段 3：MCP 取数

按场景指南中的工作流依次调用 MCP 工具。关键规则：

- **先查类目，再查商品**：类目 ID 是大多数市场分析工具的前置参数
- **先取大盘，再取明细**：先了解整体市场规模，再深入具体商品
- **分页遍历**：列表类工具默认每页 10 条，需要更多数据时翻页
- **空数据处理**：MCP 返回空数组或 null 时，如实记录，不编造数据

## 阶段 4：数据校验与交叉分析

- 核对销量、价格等关键数字的统计口径和时间窗口
- AMZ 月销量与 TT 近7天/近30天销量口径不同，跨平台对比时须说明
- 市场规模数据须与卖家集中度、价格带分布交叉验证

## 阶段 5：输出报告

根据场景选择对应的输出模板（见各场景"输出结构"部分）。

### 合规与表达边界

- 数据仅基于 MCP 服务返回的实际结果，不声称掌握实时未公开数据
- 不承诺收益，不使用"必爆""稳赚"等表述
- 涉及具体商业决策时，建议结合供应链、物流、合规等综合评估

---

## 快速示例

查看[快速示例](references/quick-examples.md)中的五个典型请求及输出。
