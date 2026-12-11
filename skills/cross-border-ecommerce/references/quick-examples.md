# 快速示例

## 示例 1：达人精准筛选

```
用户：请根据美国市场、美妆品类、预算 5 万美元筛选适合合作的达人
路由：场景 1
步骤：
1. tt_commodity_get_commodity_cat_tree → 获取美妆类目名
2. tt_expert_info_list → countryRegion=美国, expertCategory=美妆, 按粉丝/互动率筛选
3. tt_expert_detail → Top 达人查看详情
4. tt_expert_fans_portrait → 查看粉丝画像
5. tk_expert_sale_show → 查看带货表现
6. 综合排序输出推荐列表
```

## 示例 2：达人账号诊断

```
用户：请分析达人 @beautyguru 近期内容与经营数据
路由：场景 2
步骤：
1. tt_expert_info_list → 搜索达人，获取 expertId
2. tt_expert_detail → 达人基础信息
3. tt_expert_fans_portrait → 粉丝画像
4. tt_expert_basic_analyze → 内容趋势分析
5. tk_expert_sale_show → 带货表现
6. tt_video_info_list → 近期视频列表
7. 综合输出诊断报告
```

## 示例 3：竞品达人策略分析

```
用户：请分析竞品品牌 XYZ 近期合作的达人策略
路由：场景 3
步骤：
1. tt_commodity_detail → 竞品商品信息
2. tt_commodity_expert_draw_expert_trend → 带货达人趋势
3. tt_expert_detail → 合作达人详情
4. tt_video_detail → 合作视频详情
5. tt_video_voice_summary → 评论分析
6. 综合输出竞品达人策略报告
```

## 示例 4：投放效果复盘

```
用户：请复盘本次达人投放数据，分析曝光、互动、点击、转化和投入产出
路由：场景 4
步骤：
1. 收集用户提供的投放数据（达人列表、视频 ID、投放金额）
2. tt_video_detail → 各视频播放/互动数据
3. tk_expert_sale_show → 达人带货数据
4. tt_commodity_sales_trend → 商品销售趋势
5. 漏斗分析与 ROI 计算
6. 输出复盘报告与优化建议
```

## 示例 5：达人合作方案

```
用户：请为一款新型蓝牙耳机制定面向美国市场的达人合作方案
路由：场景 5
步骤：
1. tt_commodity_get_commodity_cat_tree → 确认类目
2. tt_commodity_statistics_get_expert_statistics → 达人矩阵
3. tt_expert_info_list → 筛选候选达人
4. tt_expert_fans_portrait → 目标达人粉丝画像
5. tk_expert_sale_show → 带货表现参考
6. 综合制定合作方案
```
