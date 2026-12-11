# 快速示例

## 示例 1：海外市场分析

```
用户：请分析美国的宠物用品市场，包含规模趋势、消费者需求、主流平台、竞争格局和进入机会
路由：场景 1
步骤：
1. amz_category_query → 找到宠物用品类目 ID（webSiteId=1）
2. amz_market_size → 美国站宠物用品市场规模
3. amz_market_price → 价格带分布
4. amz_market_seller → 卖家集中度
5. amz_keyword_research → 热门搜索词
6. tt_commodity_statistics_get_total_statistics → TT 美国站大盘
7. tt_commodity_statistics_get_category_statistics → 品类热力图
8. 综合分析输出市场报告
```

## 示例 2：竞品经营对比

```
用户：请对比 ASIN B07ABC、B08DEF、B09GHI 的价格、销量、评价表现
路由：场景 2
步骤：
1. amz_product_competitor → 竞品对比数据
2. amz_sales_query → 各 ASIN 销量预估
3. amz_traffic_listing_stat → 流量对比
4. amz_market_rating → 评分分布对比
5. 综合分析输出竞品对比报告
```

## 示例 3：商品机会挖掘

```
用户：请结合亚马逊美国站数据识别家居收纳的潜力商品
路由：场景 3
步骤：
1. amz_keyword_research → "home storage" 搜索量与增长
2. amz_market_size → 相关类目市场规模
3. amz_market_seller → 竞争集中度
4. amz_product_selection → 筛选高增长低竞争商品
5. 综合分析输出选品建议
```

## 示例 4：销售表现诊断

```
用户：请分析以下销售数据，定位增长或下滑原因：[数据]
路由：场景 4
步骤：
1. 解析用户提供的销售数据
2. amz_sales_query / tt_commodity_sales_trend → 补充平台数据
3. amz_traffic_listing_stat → 流量来源分析
4. 交叉分析定位变化原因
5. 输出诊断报告与改进建议
```

## 示例 5：经营周报生成

```
用户：请根据本周经营数据生成跨境电商周报
路由：场景 5
步骤：
1. 收集用户提供的经营数据（或从 MCP 拉取）
2. amz_product_selection / tt_commodity_info_list → 商品表现
3. tt_shop_market_info → 店铺经营指标
4. 汇总核心指标、识别异常
5. 生成周报与下周行动计划
```
