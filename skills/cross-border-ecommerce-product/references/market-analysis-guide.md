# 海外市场分析工作流指南

## 场景定位

面向跨境电商经营者的海外市场进入评估与趋势洞察，整合 AMZ 和 TT 双平台数据，输出包含市场规模、消费者需求、竞争格局和进入机会的综合分析报告。

## 工作流

### 步骤 1：明确分析范围

从用户输入中提取：
- **目标国家/地区**：确定 AMZ 站点编码和/或 TT 国家名称
- **目标品类**：关键词或类目名称
- **分析深度**：快速概览 / 深度分析

### 步骤 2：AMZ 市场数据获取

#### 2.1 定位类目

```
amz_category_query → 根据关键词找到对应类目 ID
amz_keyword_research → 关键词搜索量、增长率、竞争度
```

- 若用户给出关键词，先用 `amz_keyword_research` 确认搜索量和竞争度
- 再用 `amz_category_query` 找到对应类目 ID，后续市场分析工具依赖此 ID

#### 2.2 市场规模与趋势

```
amz_market_size → 类目整体市场规模（GMV/销量）
amz_market_shelf_trend → 上架趋势（新品进入速度）
```

- `marketplace` 参数使用 AMZ 站点编码（1=美国 等）
- `nodeIdPath` 使用步骤 2.1 获取的类目路径

#### 2.3 价格与竞争

```
amz_market_price → 价格带分布
amz_market_seller → 卖家集中度（topN=10）
amz_market_seller_type → 卖家类型分布（AMZ/FBA/FBM）
amz_market_seller_location → 卖家所属地分布
```

#### 2.4 商品与口碑

```
amz_market_goods → 类目 Top 销量商品
amz_market_rating → 评分值分布
amz_market_ratings → 评分数分布
```

### 步骤 3：TT 市场数据获取

#### 3.1 大盘总览

```
tt_commodity_statistics_get_total_statistics → 目标国家大盘数据
tt_commodity_statistics_get_category_statistics → 品类热力图
tt_commodity_statistics_get_price_statistics → 价格分布
```

- `countryRegion` 使用中文国家名称（美国、英国 等）
- `dataPeriod` 使用近30天

#### 3.2 类目确认

```
tt_commodity_get_commodity_cat_tree → 获取全量类目树，匹配目标品类
```

### 步骤 4：交叉分析与报告输出

#### 数据校验

- AMZ 与 TT 数据口径不同，须分别标注统计周期
- 市场规模数据须与卖家集中度交叉验证（规模大但集中度高 → 进入难度大）
- 价格带分布须与评分分布交叉验证（低价高评分 → 性价比市场）

#### 报告结构

```markdown
## [国家/地区] [品类] 市场分析

**数据周期**：近30天
**站点/地区**：[站点]
**分析日期**：YYYY-MM-DD

### 一、市场规模与趋势
- AMZ 市场规模：[数据]
- TT 市场规模：[数据]
- 增长趋势：[数据]
- 新品进入速度：[数据]

### 二、消费者需求
- 搜索热词 Top10：[列表]
- 价格偏好：[主力价格带]
- 口碑特征：[平均评分、高频好评/差评关键词]

### 三、主流平台表现
| 维度 | Amazon | TikTok Shop |
|------|--------|-------------|
| 品类规模 | | |
| 主力价格带 | | |
| 头部品牌 | | |
| 增长趋势 | | |

### 四、竞争格局
- 卖家集中度：Top5 占比 [X]%
- 卖家类型：AMZ [X]% / FBA [X]% / FBM [X]%
- 主要卖家所属地：[分布]
- 新品进入趋势：[上升/平稳/下降]

### 五、进入机会与建议
1. [机会点1 + 数据支撑]
2. [机会点2 + 数据支撑]
3. [风险提示]
```

## 注意事项

- AMZ 站点编码：1=美国, 2=英国, 3=德国, 4=法国, 5=日本, 6=加拿大 等
- TT 国家名称使用中文：美国、英国、越南、印尼、泰国 等
- 市场规模数据须注明来源和统计口径
- 若 MCP 返回空数据，如实说明"未取得数据"，不编造
