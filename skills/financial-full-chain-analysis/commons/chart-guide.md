# 金融分析图表规范

> 本文件定义所有金融分析类 skill 的图表/可视化规则。  
> 图表是报告的核心证据载体，必须准确、清晰、符合金融行业惯例。

---

## 1. 图表数量规则

图表数量是 **硬性约束**，不是建议。

| 报告模式 | 最低图表数 | 最大图表数 | 说明 |
|----------|-----------|-----------|------|
| **A 模式**（轻量） | 3 | 8 | 单标的 / 聚焦分析 |
| **B 模式**（综合） | 4 | 12 | 多标的 / 组合分析 |

### 1.1 计数规则

- 每个独立的 ECharts 图表实例计为 1 个图表
- 同一容器内的 tab 切换多视图计为 **多个** 图表（因为每个视图独立渲染）
- 数据缺口说明卡 **不计入** 图表数量
- 表格、指标卡片 **不计入** 图表数量

### 1.2 数量不足处理

当数据不足以支撑最低图表数时：

1. 优先尝试从可用数据中提取有意义的可视化
2. 若确实无法生成足够图表，在「证据强度与信息缺口」中明确说明
3. 用「数据缺口说明卡」替代空图表容器
4. 在结构自检中标注图表数量未达标的原因

### 1.3 数量超限处理

- 超过最大图表数时，合并相似图表或移除信息量最低的图表
- 优先保留：趋势图 > 对比图 > 分布图 > 其他

---

## 2. 图表类型白名单

**仅允许以下图表类型**，不可使用白名单外的图表类型：

| 图表类型 | ECharts type | 适用场景 | 禁止场景 |
|----------|-------------|----------|----------|
| 折线图 | `line` | 时间序列、趋势对比、归一化曲线 | 非时间序列数据 |
| 柱状图 | `bar` | 分类对比、排名、贡献分解 | 连续分布数据 |
| 饼图 / 环形图 | `pie`（`radius: ['40%', '70%']`） | 构成分析、权重分布 | 超过 8 个分类（应合并为"其他"） |
| 热力图 | `heatmap` | 相关性矩阵、时间×类别交叉 | 非矩阵数据 |
| 组合图（柱+线） | `bar` + `line` 混合 | 双轴指标（如营收+增速） | 两指标量纲相同（应直接用双柱） |

### 2.1 明确禁止的图表类型

| 禁止类型 | 禁止原因 |
|----------|----------|
| 雷达图 | 维度量纲不一致时误导，金融数据少用 |
| 3D 图表 | 视觉扭曲，数据解读困难 |
| 漏斗图 | 适用于转化率场景，金融分析不适用 |
| 散点图 | 除非明确展示相关性，否则信息密度低 |
| 箱线图 | 受众理解门槛高，用分位描述替代 |
| 桑基图 | 过于复杂，用表格描述资金流向更清晰 |
| 词云 | 非量化信息，不适合金融报告 |

---

## 3. 颜色语义

### 3.1 涨跌色（中国惯例）

| 语义 | 颜色 | 色值 | 用途 |
|------|------|------|------|
| 涨 / 正面 / 收益 | 🔴 红色 | `#CF1322`（深色）/ `#E74C3C`（亮色） | 上涨、正收益、利好 |
| 跌 / 负面 / 损失 | 🟢 绿色 | `#3F8608`（深色）/ `#27AE60`（亮色） | 下跌、负收益、利空 |
| 中性 / 基准 / 参考 | 🔵 蓝色 | `#1890FF` | 基准线、参考值、中性指标 |
| 不可用 / 缺失 / 禁用 | ⚫ 灰色 | `#8C8C8C` | 数据缺失、不可用状态 |

> **重要**：中国金融市场惯例为 **红涨绿跌**，与国际惯例相反。本规范遵循中国惯例。

### 3.2 多系列配色

当图表包含多个系列时，使用以下调色板（按顺序分配）：

```javascript
const FINANCIAL_PALETTE = [
  '#1890FF',   // 蓝 - 主系列
  '#CF1322',   // 红 - 涨/正面
  '#3F8608',   // 绿 - 跌/负面
  '#FA8C16',   // 橙 - 辅助1
  '#722ED1',   // 紫 - 辅助2
  '#13C2C2',   // 青 - 辅助3
  '#EB2F96',   // 粉 - 辅助4
  '#8C8C8C',   // 灰 - 参考/基准
];
```

### 3.3 颜色一致性

- 同一报告中，同一指标 / 系列的颜色必须一致
- 如 "贵州茅台" 在图表 1 中为蓝色，则在图表 2 中也必须为蓝色
- 涨跌色在整个报告中含义不可反转

---

## 4. 坐标轴与标签规则

### 4.1 基本规则

- **必须** 显示坐标轴标签，包含单位
- **必须** 显示数据刻度值
- **禁止** 截断坐标轴以夸大差异（Y 轴必须从 0 开始，除非有明确理由并标注断轴符号）
- **必须** 在图表描述中注明数据来源和时间范围

### 4.2 日期轴

```javascript
xAxis: {
  type: 'time',
  axisLabel: {
    formatter: '{yyyy}-{MM}-{dd}',   // 使用 YYYY-MM-DD 格式
    rotate: 45,                       // 标签过多时旋转
  },
  axisLine: { lineStyle: { color: '#D9D9D9' } },
}
```

- 日期格式统一使用 `YYYY-MM-DD`
- 当数据点密集时，自动调整标签间隔，避免重叠
- 季度数据标注为 `2025Q1`，年度数据标注为 `2024`

### 4.3 货币轴

```javascript
yAxis: {
  axisLabel: {
    formatter: function(value) {
      if (Math.abs(value) >= 1e8) return (value / 1e8).toFixed(1) + '亿';
      if (Math.abs(value) >= 1e4) return (value / 1e4).toFixed(1) + '万';
      return value.toFixed(2) + '元';
    }
  },
  name: '单位：亿元',                // 轴名称标注单位
  nameTextStyle: { color: '#8C8C8C', fontSize: 12 }
}
```

- 大数值自动缩放：元 → 万元 → 亿元
- 轴名称标注实际使用的单位
- 保留合理精度：金额 ≤2 位小数，百分比 ≤1 位小数

### 4.4 百分比轴

```javascript
yAxis: {
  axisLabel: {
    formatter: '{value}%'
  },
  name: '百分比'
}
```

- 所有百分比值显示 `%` 符号
- 精度统一为 1 位小数（如 `16.2%`）

---

## 5. 业务场景图表规范

### 5.1 持仓权重 → 环形图

```javascript
option = {
  title: { text: '持仓权重分布', left: 'center' },
  tooltip: {
    trigger: 'item',
    formatter: '{b}: {c}% ({d}%)'
  },
  legend: { orient: 'vertical', right: '5%', top: 'middle' },
  series: [{
    type: 'pie',
    radius: ['40%', '70%'],
    center: ['40%', '50%'],
    avoidLabelOverlap: true,
    itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 2 },
    label: { show: true, formatter: '{b}\n{d}%' },
    emphasis: {
      label: { show: true, fontSize: 14, fontWeight: 'bold' }
    },
    data: [
      { value: 25.3, name: '贵州茅台', itemStyle: { color: '#1890FF' } },
      { value: 18.7, name: '招商银行', itemStyle: { color: '#CF1322' } },
      { value: 15.2, name: '宁德时代', itemStyle: { color: '#3F8608' } },
      { value: 12.8, name: '中国平安', itemStyle: { color: '#FA8C16' } },
      { value: 10.5, name: '腾讯控股', itemStyle: { color: '#722ED1' } },
      // 前 5 之外合并为 "其他"
      { value: 17.5, name: '其他', itemStyle: { color: '#8C8C8C' } },
    ]
  }]
};
```

规则：
- 前 5 大持仓单独标注名称和百分比
- 第 6 名及以后合并为 **"其他"**
- 使用环形图（`radius: ['40%', '70%']`），不使用实心饼图
- 标签显示名称 + 百分比

### 5.2 收益贡献 → 水平柱状图

```javascript
option = {
  title: { text: '收益贡献归因', left: 'center' },
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  grid: { left: '15%', right: '10%' },
  xAxis: {
    type: 'value',
    name: '贡献（%）',
    axisLabel: { formatter: '{value}%' }
  },
  yAxis: {
    type: 'category',
    data: ['贵州茅台', '招商银行', '宁德时代', '中国平安', '腾讯控股'],
    inverse: true,                    // 按绝对值降序
    axisLabel: { fontSize: 13 }
  },
  series: [{
    type: 'bar',
    data: [
      { value: 5.2, itemStyle: { color: '#CF1322' } },    // 正贡献红色
      { value: 3.1, itemStyle: { color: '#CF1322' } },
      { value: -1.8, itemStyle: { color: '#3F8608' } },   // 负贡献绿色
      { value: 0.9, itemStyle: { color: '#CF1322' } },
      { value: -0.5, itemStyle: { color: '#3F8608' } },
    ],
    label: {
      show: true,
      position: 'right',
      formatter: function(p) { return p.value > 0 ? '+' + p.value + '%' : p.value + '%'; }
    },
    barMaxWidth: 30
  }]
};
```

规则：
- 水平柱状图，按绝对贡献值降序排列
- 正贡献红色，负贡献绿色
- 标签显示带正负号的百分比

### 5.3 组合 vs 基准收益 → 双轴折线图（归一化）

```javascript
option = {
  title: { text: '组合 vs 基准收益（归一化）', left: 'center' },
  tooltip: { trigger: 'axis' },
  legend: { data: ['组合', '沪深300'], top: 'bottom' },
  grid: { left: '8%', right: '8%', bottom: '15%' },
  xAxis: { type: 'time' },
  yAxis: {
    type: 'value',
    name: '归一化净值',
    axisLabel: { formatter: '{value}' },
    min: function(value) { return Math.floor(value.min * 0.95); }
  },
  series: [
    {
      name: '组合',
      type: 'line',
      smooth: true,
      showSymbol: false,
      lineStyle: { width: 2, color: '#1890FF' },
      areaStyle: { color: 'rgba(24, 144, 255, 0.1)' },
      data: portfolioNormalizedData
    },
    {
      name: '沪深300',
      type: 'line',
      smooth: true,
      showSymbol: false,
      lineStyle: { width: 2, color: '#8C8C8C', type: 'dashed' },
      data: benchmarkNormalizedData
    }
  ]
};
```

规则：
- 归一化为起始值 = 1（或 100）的净值曲线
- 组合用实线（蓝色），基准用虚线（灰色）
- 组合可加淡色面积填充突出走势
- 不使用双 Y 轴（归一化后量纲一致）

### 5.4 组合风险指标 → 配对柱状图

波动率和最大回撤分别用独立图表展示，不使用同一图表：

**波动率图**：
```javascript
option = {
  title: { text: '波动率对比', left: 'center' },
  tooltip: { trigger: 'axis' },
  legend: { data: ['组合', '基准'], top: 'bottom' },
  xAxis: {
    type: 'category',
    data: ['1个月', '3个月', '6个月', '1年', '3年']
  },
  yAxis: {
    type: 'value',
    name: '年化波动率',
    axisLabel: { formatter: '{value}%' }
  },
  series: [
    { name: '组合', type: 'bar', data: [12.3, 14.5, 15.8, 16.2, 18.1], itemStyle: { color: '#1890FF' }, barMaxWidth: 25 },
    { name: '基准', type: 'bar', data: [10.1, 12.3, 14.2, 15.0, 17.5], itemStyle: { color: '#8C8C8C' }, barMaxWidth: 25 }
  ]
};
```

**最大回撤图**：结构同上，Y 轴改为 "最大回撤"，值为负数。

### 5.5 相关性 → 热力图

```javascript
// 相关性矩阵数据
const stocks = ['茅台', '招行', '宁德', '平安', '腾讯'];
const corrData = [
  [0,0,1], [0,1,0.65], [0,2,0.42], [0,3,0.58], [0,4,0.51],
  [1,0,0.65], [1,1,1], [1,2,0.38], [1,3,0.72], [1,4,0.45],
  // ...
];

option = {
  title: { text: '持仓相关性矩阵', left: 'center' },
  tooltip: {
    formatter: function(p) {
      return stocks[p.value[0]] + ' vs ' + stocks[p.value[1]] + ': ' + p.value[2].toFixed(2);
    }
  },
  xAxis: { type: 'category', data: stocks, splitArea: { show: true } },
  yAxis: { type: 'category', data: stocks, splitArea: { show: true } },
  visualMap: {
    min: -1, max: 1,
    calculable: true,
    orient: 'horizontal',
    left: 'center', bottom: '0%',
    inRange: {
      color: ['#3F8608', '#FFFFFF', '#CF1322']   // 负相关绿 → 正相关红
    }
  },
  series: [{
    type: 'heatmap',
    data: corrData,
    label: {
      show: true,
      formatter: function(p) { return p.value[2].toFixed(2); }
    },
    emphasis: {
      itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' }
    }
  }]
};
```

规则：
- **必须** 使用热力图，不可用矩阵表格替代
- 每个格子标注相关系数数值
- 颜色映射：负相关 → 绿色，零相关 → 白色，正相关 → 红色
- 样本不足时不输出相关性结论，显示数据缺口卡

### 5.6 行情走势 → 折线图 + 成交量柱状图

```javascript
option = {
  title: { text: '贵州茅台（600519.SH）行情走势', left: 'center' },
  tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
  grid: [
    { left: '8%', right: '3%', height: '55%' },        // 价格区
    { left: '8%', right: '3%', top: '72%', height: '18%' }  // 成交量区
  ],
  xAxis: [
    { type: 'time', gridIndex: 0, axisLabel: { show: false } },
    { type: 'time', gridIndex: 1 }
  ],
  yAxis: [
    { type: 'value', gridIndex: 0, name: '价格（元）', scale: true },
    { type: 'value', gridIndex: 1, name: '成交量（万手）', axisLabel: { formatter: '{value}' } }
  ],
  series: [
    {
      name: '收盘价',
      type: 'line',
      xAxisIndex: 0, yAxisIndex: 0,
      showSymbol: false,
      lineStyle: { color: '#1890FF', width: 1.5 },
      data: priceData
    },
    {
      name: '成交量',
      type: 'bar',
      xAxisIndex: 1, yAxisIndex: 1,
      itemStyle: {
        color: function(params) {
          // 涨红跌绿
          return params.data[1] >= params.data[0] ? '#CF1322' : '#3F8608';
        }
      },
      data: volumeData
    }
  ]
};
```

规则：
- 上方为价格折线图，下方为成交量柱状图
- 成交量柱状图按涨跌着色（红涨绿跌）
- 两个区域共享时间轴
- 价格区 Y 轴可 `scale: true`（自动缩放），但需标注

### 5.7 估值分位 → 柱状图 + 历史分位标记

```javascript
option = {
  title: { text: 'PE(TTM) 历史分位', left: 'center' },
  tooltip: { trigger: 'axis' },
  grid: { left: '8%', right: '5%', bottom: '12%' },
  xAxis: {
    type: 'category',
    data: ['PE(TTM)', 'PB(MRQ)', 'PS(TTM)', 'EV/EBITDA']
  },
  yAxis: {
    type: 'value',
    name: '近5年分位',
    axisLabel: { formatter: '{value}%' },
    max: 100
  },
  series: [{
    type: 'bar',
    data: [
      { value: 65, itemStyle: { color: '#FA8C16' } },   // 65% 分位 - 偏高
      { value: 42, itemStyle: { color: '#1890FF' } },   // 42% 分位 - 中性
      { value: 78, itemStyle: { color: '#CF1322' } },   // 78% 分位 - 高估
      { value: 55, itemStyle: { color: '#1890FF' } },   // 55% 分位 - 中性
    ],
    barMaxWidth: 40,
    label: {
      show: true,
      position: 'top',
      formatter: '{c}%'
    },
    markLine: {
      silent: true,
      data: [
        { yAxis: 50, label: { formatter: '中位数', position: 'end' }, lineStyle: { color: '#8C8C8C', type: 'dashed' } }
      ]
    }
  }]
};
```

规则：
- 柱状图展示各估值指标的历史分位
- 分位着色：0-30% 绿色（低估）、30-70% 蓝色（中性）、70-100% 红色（高估）
- 添加 50% 分位虚线作为中位数参考
- 标签显示具体分位百分比

---

## 6. 数据缺口处理

### 6.1 核心原则

**绝不创建空图表容器**。当数据不足时，必须用数据缺口说明卡替代。

### 6.2 缺口卡模板

```html
<div class="data-gap-card">
  <div class="gap-title">📊 数据缺口：相关性矩阵</div>
  <div class="gap-reason">
    <strong>缺失原因：</strong>持仓中 3 只标的上市不足 60 个交易日，样本量不足以计算统计显著的相关性系数。<br>
    <strong>影响范围：</strong>无法输出组合层面的相关性结论和风险分散评估。<br>
    <strong>建议操作：</strong>待标的交易数据满 60 日后重新计算。
  </div>
</div>
```

### 6.3 常见缺口场景

| 场景 | 处理方式 |
|------|----------|
| 相关性样本不足 | 缺口卡："样本不足，不输出相关性结论" |
| 财报数据缺失 | 缺口卡：说明缺失的具体字段和原因 |
| 实时行情延迟 | 缺口卡：标注数据延迟时间，建议刷新 |
| 估值数据不可得 | 缺口卡：说明标的类型（如未盈利企业无 PE） |
| 历史数据过短 | 缺口卡：说明上市时间短，分位数据不可靠 |

---

## 7. 响应式设计

### 7.1 容器规则

```css
.chart-container {
  width: 100%;
  min-height: 300px;
  max-height: 500px;
  margin: var(--spacing-md) 0;
}
```

- 图表宽度始终为容器的 100%
- 最小高度 300px（确保可读性）
- 最大高度 500px（避免过长滚动）

### 7.2 移动端适配

```css
@media (max-width: 768px) {
  .chart-container {
    min-height: 250px;
    max-height: 400px;
  }
}
```

- 移动端降低最小/最大高度
- 双轴图表在移动端保持单容器，通过 ECharts grid 自适应
- tooltip 使用触摸友好的配置

### 7.3 窗口缩放

```javascript
// 监听窗口 resize 事件
window.addEventListener('resize', function() {
  chartInstances.forEach(function(chart) {
    chart.resize();
  });
});

// 使用 debounce 避免频繁触发
function debounce(fn, delay) {
  let timer = null;
  return function() {
    clearTimeout(timer);
    timer = setTimeout(fn, delay);
  };
}

window.addEventListener('resize', debounce(function() {
  chartInstances.forEach(function(chart) {
    chart.resize();
  });
}, 200));
```

---

## 8. ECharts 实现模板

### 8.1 完整初始化模板

```html
<!-- 图表容器 -->
<div class="chart-section">
  <h3 class="chart-title">图表标题</h3>
  <p class="chart-description">图表描述和数据来源说明。</p>
  <div class="chart-container" id="chart-xxx"
       role="img"
       aria-label="图表内容的文字描述">
  </div>
  <p class="chart-note">补充说明（如有）。</p>
</div>

<!-- 初始化脚本 -->
<script>
document.addEventListener('DOMContentLoaded', function() {
  // 图表实例管理
  var chartInstances = [];

  // 初始化单个图表
  function initChart(domId, option) {
    var dom = document.getElementById(domId);
    if (!dom) return null;

    var chart = echarts.init(dom, null, { renderer: 'canvas' });
    chart.setOption(option);
    chartInstances.push(chart);
    return chart;
  }

  // 图表配置
  var revenueChart = initChart('chart-revenue-trend', {
    // ... ECharts option ...
  });

  // 统一 resize 处理
  window.addEventListener('resize', function() {
    chartInstances.forEach(function(chart) {
      if (chart && !chart.isDisposed()) {
        chart.resize();
      }
    });
  });

  // ECharts 加载失败降级
  if (typeof echarts === 'undefined') {
    document.querySelectorAll('.chart-container').forEach(function(el) {
      el.innerHTML = '<div class="data-gap-card">' +
        '<div class="gap-title">⚠️ 图表无法加载</div>' +
        '<div class="gap-reason">ECharts 库未加载，请连接网络后刷新页面。</div>' +
        '</div>';
    });
  }
});
</script>
```

### 8.2 暗色 / 亮色模式适配

```javascript
// 检测系统主题
function getThemeMode() {
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

// 根据主题生成 ECharts 配色
function getChartTheme() {
  var isDark = getThemeMode() === 'dark';
  return {
    backgroundColor: isDark ? '#141414' : '#FFFFFF',
    textStyle: { color: isDark ? '#E8E8E8' : '#262626' },
    title: { textStyle: { color: isDark ? '#E8E8E8' : '#262626' } },
    legend: { textStyle: { color: isDark ? '#B0B0B0' : '#595959' } },
    categoryAxis: {
      axisLine: { lineStyle: { color: isDark ? '#434343' : '#D9D9D9' } },
      axisTick: { lineStyle: { color: isDark ? '#434343' : '#D9D9D9' } },
      axisLabel: { textStyle: { color: isDark ? '#B0B0B0' : '#595959' } }
    },
    valueAxis: {
      axisLine: { lineStyle: { color: isDark ? '#434343' : '#D9D9D9' } },
      splitLine: { lineStyle: { color: isDark ? '#303030' : '#F0F0F0' } },
      axisLabel: { textStyle: { color: isDark ? '#B0B0B0' : '#595959' } }
    }
  };
}

// 应用主题到 option
function applyTheme(option) {
  var theme = getChartTheme();
  option.backgroundColor = theme.backgroundColor;
  option.textStyle = Object.assign({}, theme.textStyle, option.textStyle || {});
  if (option.title) {
    option.title.textStyle = Object.assign({}, theme.title.textStyle, option.title.textStyle || {});
  }
  if (option.legend) {
    option.legend.textStyle = Object.assign({}, theme.legend.textStyle, option.legend.textStyle || {});
  }
  return option;
}

// 监听主题变化
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function() {
  chartInstances.forEach(function(chart) {
    if (chart && !chart.isDisposed()) {
      var currentOption = chart.getOption();
      chart.setOption(applyTheme(currentOption), true);
    }
  });
});
```

### 8.3 Tooltip 触摸优化

```javascript
tooltip: {
  trigger: 'axis',
  confine: true,                      // 限制在容器内，避免溢出
  backgroundColor: 'rgba(255,255,255,0.96)',
  borderColor: '#D9D9D9',
  textStyle: { color: '#262626', fontSize: 13 },
  extraCssText: 'box-shadow: 0 2px 8px rgba(0,0,0,0.15); border-radius: 8px;',
  // 触摸设备优化
  enterable: true,                    // 允许进入 tooltip 区域
  hideDelay: 300                      // 延迟隐藏，方便触摸操作
}
```

---

## 9. 图表检查清单

每张图表在输出前，必须通过以下检查：

| 检查项 | 通过条件 |
|--------|----------|
| 类型在白名单内 | line / bar / pie / heatmap / bar+line 组合 |
| 颜色语义正确 | 红涨绿跌（中国惯例），中性色为蓝/灰 |
| 坐标轴有标签 | 所有轴有名称和单位 |
| 日期格式正确 | YYYY-MM-DD |
| 数值精度合理 | 金额 ≤2 位小数，百分比 ≤1 位小数 |
| 有标题和描述 | 图表前后有文字说明 |
| 有数据来源 | 标注 `[^N]` 脚注 |
| 无空容器 | 数据不足时用缺口卡替代 |
| aria-label 存在 | 图表容器有无障碍描述 |
| 响应式正常 | 移动端可正常显示 |
| 暗色模式兼容 | 暗色背景下文字可读 |
