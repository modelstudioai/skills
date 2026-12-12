# 金融分析报告 HTML 渲染规范

> 本文件定义如何将 Markdown 格式的金融分析报告渲染为自包含的单文件 HTML。  
> 所有金融分析类 skill 共享本规范，确保输出风格一致、可离线查看、可分享。

---

## 1. 渲染管线

```
Markdown 报告
    │
    ▼
┌─────────────────────┐
│  结构解析            │  解析 report_context、sections、脚注
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Markdown → HTML    │  标题、段落、表格、列表、脚注
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  注入 CSS           │  内联样式、CSS 变量、响应式规则
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  注入 ECharts       │  CDN 引入 + 图表初始化脚本
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  交付门禁检查        │  自检清单（见第 5 节）
└─────────┬───────────┘
          │
          ▼
    自包含 HTML 文件
```

### 1.1 核心原则

- **自包含**：单个 `.html` 文件，除 ECharts CDN 外无任何外部依赖
- **可离线**：打开即可阅读，图表在无网络时降级为静态描述
- **可分享**：直接发送文件，接收方无需安装任何工具
- **可打印**：支持 `Ctrl+P` 打印为 PDF，打印样式独立优化

---

## 2. HTML 模板结构

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{report_title}}</title>
  <style>
    /* ===== CSS 变量 ===== */
    :root {
      /* 主色 */
      --color-primary: #1890FF;
      --color-primary-light: #E6F7FF;
      --color-primary-dark: #0050B3;

      /* 语义色 */
      --color-up: #CF1322;          /* 涨 / 正面（中国惯例） */
      --color-down: #3F8608;        /* 跌 / 负面 */
      --color-up-bg: #FFF1F0;
      --color-down-bg: #F6FFED;

      /* 中性色 */
      --color-text: #262626;
      --color-text-secondary: #595959;
      --color-text-muted: #8C8C8C;
      --color-border: #D9D9D9;
      --color-bg: #FFFFFF;
      --color-bg-secondary: #FAFAFA;
      --color-bg-card: #FFFFFF;

      /* 排版 */
      --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
        "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC",
        "Source Han Sans SC", sans-serif;
      --font-mono: "SF Mono", "Fira Code", "JetBrains Mono", Consolas, monospace;
      --font-size-base: 16px;
      --line-height: 1.75;

      /* 间距 */
      --spacing-xs: 4px;
      --spacing-sm: 8px;
      --spacing-md: 16px;
      --spacing-lg: 24px;
      --spacing-xl: 32px;

      /* 圆角 */
      --radius-sm: 4px;
      --radius-md: 8px;
      --radius-lg: 12px;

      /* 阴影 */
      --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.06);
      --shadow-hover: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    /* ===== 暗色模式 ===== */
    @media (prefers-color-scheme: dark) {
      :root {
        --color-text: #E8E8E8;
        --color-text-secondary: #B0B0B0;
        --color-text-muted: #8C8C8C;
        --color-border: #434343;
        --color-bg: #141414;
        --color-bg-secondary: #1F1F1F;
        --color-bg-card: #1F1F1F;
        --color-primary-light: #111D2C;
        --color-up-bg: #2A1215;
        --color-down-bg: #162312;
        --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.3);
        --shadow-hover: 0 4px 16px rgba(0, 0, 0, 0.4);
      }
    }

    /* ===== 基础样式 ===== */
    /* ... 见第 3 节详细样式规范 ... */
  </style>
</head>
<body>
  <main class="report-container">
    <!-- 前置区 -->
    <header class="report-prelude">
      <div class="report-header-card">...</div>
      <div class="conclusion-summary">...</div>
      <div class="key-metrics-snapshot">...</div>
    </header>

    <!-- 目录 -->
    <nav class="toc">...</nav>

    <!-- 正文 -->
    <article class="report-body">
      <!-- 各 section -->
    </article>

    <!-- 参考来源 -->
    <section class="references">...</section>

    <!-- 免责声明 -->
    <footer class="disclaimer">...</footer>
  </main>

  <!-- ECharts CDN -->
  <script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
  <script>
    /* ===== 图表初始化 ===== */
    /* ... 见 chart-guide.md ... */
  </script>
</body>
</html>
```

---

## 3. 样式规范

### 3.1 排版

```css
body {
  font-family: var(--font-family);
  font-size: var(--font-size-base);
  line-height: var(--line-height);
  color: var(--color-text);
  background: var(--color-bg);
  margin: 0;
  padding: 0;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* 标题层级 */
h1 { font-size: 1.8em; font-weight: 700; margin: 1.5em 0 0.5em; }
h2 { font-size: 1.5em; font-weight: 600; margin: 1.3em 0 0.4em; border-bottom: 2px solid var(--color-primary); padding-bottom: 0.3em; }
h3 { font-size: 1.25em; font-weight: 600; margin: 1.2em 0 0.3em; }
h4 { font-size: 1.1em; font-weight: 600; margin: 1em 0 0.3em; }

/* 段落与文本 */
p { margin: 0.6em 0; }
strong { font-weight: 600; }
em { font-style: italic; }
code {
  font-family: var(--font-mono);
  font-size: 0.9em;
  background: var(--color-bg-secondary);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
}

/* CJK 特殊处理 */
:lang(zh) {
  word-break: break-all;       /* 中文允许在任意位置断行 */
  word-wrap: break-word;
}
```

### 3.2 报告容器

```css
.report-container {
  max-width: 960px;
  margin: 0 auto;
  padding: var(--spacing-lg);
}

@media (max-width: 768px) {
  .report-container {
    padding: var(--spacing-md);
  }
}
```

### 3.3 报告头卡片

```css
.report-header-card {
  background: var(--color-bg-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--spacing-lg);
  box-shadow: var(--shadow-card);
  margin-bottom: var(--spacing-lg);
}

.report-header-card .dates {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-sm);
  margin: var(--spacing-md) 0;
}

.report-header-card .date-tag {
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-xs);
  padding: var(--spacing-xs) var(--spacing-sm);
  background: var(--color-primary-light);
  border-radius: var(--radius-sm);
  font-size: 0.85em;
  color: var(--color-primary-dark);
}

.report-header-card .date-tag.missing {
  background: var(--color-bg-secondary);
  color: var(--color-text-muted);
}

.report-header-card .target-confirm {
  padding: var(--spacing-sm) var(--spacing-md);
  background: var(--color-primary-light);
  border-left: 3px solid var(--color-primary);
  border-radius: var(--radius-sm);
  margin-top: var(--spacing-md);
  font-size: 0.95em;
}
```

### 3.4 表格样式

```css
table {
  width: 100%;
  border-collapse: collapse;
  margin: var(--spacing-md) 0;
  font-size: 0.92em;
  overflow-x: auto;
  display: block;              /* 移动端横向滚动 */
}

@media (min-width: 769px) {
  table { display: table; }    /* 桌面端正常表格 */
}

thead {
  position: sticky;
  top: 0;
  z-index: 1;
}

th {
  background: var(--color-bg-secondary);
  font-weight: 600;
  text-align: left;
  padding: var(--spacing-sm) var(--spacing-md);
  border-bottom: 2px solid var(--color-border);
  white-space: nowrap;
}

td {
  padding: var(--spacing-sm) var(--spacing-md);
  border-bottom: 1px solid var(--color-border);
}

/* 斑马纹 */
tbody tr:nth-child(even) {
  background: var(--color-bg-secondary);
}

tbody tr:hover {
  background: var(--color-primary-light);
}

/* 数值右对齐 */
td.numeric {
  text-align: right;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

/* 涨跌色 */
.value-up { color: var(--color-up); font-weight: 600; }
.value-down { color: var(--color-down); font-weight: 600; }
```

### 3.5 卡片组件

```css
.metric-card {
  background: var(--color-bg-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--spacing-md);
  box-shadow: var(--shadow-card);
  transition: box-shadow 0.2s;
}

.metric-card:hover {
  box-shadow: var(--shadow-hover);
}

.metric-card .metric-label {
  font-size: 0.85em;
  color: var(--color-text-muted);
  margin-bottom: var(--spacing-xs);
}

.metric-card .metric-value {
  font-size: 1.5em;
  font-weight: 700;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.metric-card .metric-change {
  font-size: 0.85em;
  margin-top: var(--spacing-xs);
}

/* 卡片网格 */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-md);
  margin: var(--spacing-lg) 0;
}
```

### 3.6 脚注样式

```css
.footnotes {
  margin-top: var(--spacing-xl);
  padding-top: var(--spacing-md);
  border-top: 1px solid var(--color-border);
  font-size: 0.85em;
  color: var(--color-text-secondary);
}

.footnote-ref {
  font-size: 0.75em;
  vertical-align: super;
  color: var(--color-primary);
  text-decoration: none;
  padding: 0 2px;
}

.footnote-ref:hover {
  text-decoration: underline;
}

.footnote-backref {
  color: var(--color-primary);
  text-decoration: none;
  margin-left: var(--spacing-xs);
}
```

### 3.7 数据缺口卡

```css
.data-gap-card {
  background: #FFFBE6;
  border: 1px solid #FFE58F;
  border-left: 4px solid #FAAD14;
  border-radius: var(--radius-md);
  padding: var(--spacing-md);
  margin: var(--spacing-md) 0;
}

@media (prefers-color-scheme: dark) {
  .data-gap-card {
    background: #2B2111;
    border-color: #594214;
  }
}

.data-gap-card .gap-title {
  font-weight: 600;
  color: #D48806;
  margin-bottom: var(--spacing-xs);
}

.data-gap-card .gap-reason {
  font-size: 0.9em;
  color: var(--color-text-secondary);
}
```

### 3.8 免责声明

```css
.disclaimer {
  margin-top: var(--spacing-xl);
  padding: var(--spacing-md);
  border-top: 1px solid var(--color-border);
  font-size: 0.85em;
  color: var(--color-text-muted);
  line-height: 1.6;
}
```

---

## 4. ECharts 集成

### 4.1 CDN 引入

```html
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
```

> 不使用其他 CDN 源，确保版本一致性。ECharts 版本锁定为 5.x 最新稳定版。

### 4.2 图表容器

```html
<div class="chart-section">
  <h3 class="chart-title">营收趋势（2020-2025）</h3>
  <p class="chart-description">数据来源：公司年报 [^1]。单位：亿元。</p>
  <div class="chart-container" id="chart-revenue-trend" style="width:100%; min-height:300px; max-height:500px;"></div>
  <p class="chart-note">注：2025 年数据为 Q2 年化值。</p>
</div>
```

规则：
- 每个图表必须有 **标题**（`chart-title`）和 **描述**（`chart-description`）
- 图表容器使用 `chart-container` 类，设置 `id` 用于初始化
- 容器宽度 100%，最小高度 300px，最大高度 500px
- 图表前后必须有文字说明，不可出现孤立图表

### 4.3 离线降级

当无网络时 ECharts CDN 加载失败，图表容器应显示降级内容：

```html
<noscript>
  <div class="data-gap-card">
    <div class="gap-title">⚠️ 图表无法加载</div>
    <div class="gap-reason">当前环境无法加载 ECharts 库。请连接网络后刷新，或查看下方文字描述。</div>
  </div>
</noscript>
```

同时在 `<script>` 中检测加载状态：

```javascript
if (typeof echarts === 'undefined') {
  document.querySelectorAll('.chart-container').forEach(el => {
    el.innerHTML = '<div class="data-gap-card"><div class="gap-title">⚠️ 图表无法加载</div>' +
      '<div class="gap-reason">ECharts 库未加载，请连接网络后刷新页面。</div></div>';
  });
}
```

---

## 5. 交付门禁（Delivery Gate）

在输出最终 HTML 文件前，必须通过以下全部检查：

### 5.1 检查清单

| 检查项 | 通过条件 | 失败处理 |
|--------|----------|----------|
| 自包含 | 除 ECharts CDN 外无外部请求 | 内联所有资源 |
| 图表渲染 | 所有 `chart-container` 有对应初始化代码 | 补充初始化或替换为数据缺口卡 |
| 空容器 | 不存在无数据的空图表容器 | 替换为数据缺口说明卡 |
| 脚注完整 | 所有 `[^N]` 引用在参考来源中有对应条目 | 补充来源或删除引用 |
| 悬空引用 | 参考来源中无未被引用的条目 | 删除或在正文中添加引用 |
| 数据缺口说明 | 所有数据缺口卡有原因说明 | 补充说明文字 |
| 免责声明 | 包含标准措辞且未改写 | 追加标准免责声明 |
| 文件大小 | ≤ 5MB | 超过 5MB 发出警告，检查是否有冗余资源 |
| HTML 合法性 | 标签正确闭合，无语法错误 | 修复 HTML 错误 |
| 标题层级 | h1 → h2 → h3 不跳级 | 调整标题层级 |

### 5.2 门禁输出

在 HTML 注释中嵌入交付门禁结果：

```html
<!-- delivery-gate:
  self-contained: ✓
  charts: 5/5 initialized ✓
  empty-containers: 0 ✓
  footnotes: 12/12 resolved ✓
  dangling-refs: 0 ✓
  data-gap-cards: 2 (all explained) ✓
  disclaimer: present ✓
  file-size: 284KB ✓
  html-valid: ✓
  heading-hierarchy: h1>h2>h3 ✓
-->
```

### 5.3 文件大小指引

| 文件大小 | 状态 | 处理 |
|----------|------|------|
| < 1MB | ✅ 正常 | 直接输出 |
| 1-5MB | ⚠️ 偏大 | 检查是否有冗余 base64 图片 |
| > 5MB | ❌ 超限 | 必须压缩或移除冗余资源后重新检查 |

---

## 6. 可访问性（Accessibility）

### 6.1 标题层级

- 报告标题使用 `<h1>`（全局唯一）
- 各 section 使用 `<h2>`
- 子章节使用 `<h3>`，最多到 `<h4>`
- 不可跳级（如 h2 直接到 h4）

### 6.2 表格

```html
<table>
  <caption>关键财务指标一览</caption>
  <thead>...</thead>
  <tbody>...</tbody>
</table>
```

- 每个表格必须有 `<caption>` 描述表格内容
- 表头使用 `<th>` 并设置 `scope="col"` 或 `scope="row"`

### 6.3 图表

```html
<div class="chart-container" id="chart-xxx"
     role="img"
     aria-label="营收趋势折线图：2020年至2025年营收从500亿元增长至800亿元，年均复合增长率约10%">
</div>
```

- 每个图表容器设置 `role="img"` 和 `aria-label`
- `aria-label` 包含图表类型和关键数据趋势描述

### 6.4 颜色对比

- 正文文字与背景对比度 ≥ 4.5:1（WCAG AA）
- 大号文字（≥18px 或 ≥14px bold）对比度 ≥ 3:1
- 不可仅依赖颜色传达信息，需辅以文字或符号

### 6.5 键盘导航

- 所有交互元素可通过 Tab 键访问
- 目录链接支持键盘焦点
- 图表容器可通过 Tab 聚焦，显示文字替代内容

---

## 7. 打印样式

```css
@media print {
  body {
    background: white;
    color: black;
    font-size: 12pt;
  }

  .report-container {
    max-width: 100%;
    padding: 0;
  }

  .toc { display: none; }           /* 打印时隐藏目录 */
  .chart-container { break-inside: avoid; }  /* 图表不跨页 */

  .metric-card, table {
    box-shadow: none;
    border: 1px solid #ccc;
  }

  a { color: black; text-decoration: none; }
  a[href]::after { content: " (" attr(href) ")"; font-size: 0.8em; }
}
```

---

## 8. 响应式设计

### 8.1 断点定义

| 断点 | 宽度 | 布局调整 |
|------|------|----------|
| 桌面 | ≥1024px | 全功能布局，最大宽度 960px 居中 |
| 平板 | 768-1023px | 全宽布局，减少侧边空白 |
| 手机 | <768px | 单列布局，卡片堆叠，表格横向滚动 |

### 8.2 移动端适配

```css
@media (max-width: 768px) {
  /* 卡片网格变单列 */
  .metrics-grid {
    grid-template-columns: 1fr;
  }

  /* 日期标签换行 */
  .report-header-card .dates {
    flex-direction: column;
  }

  /* 表格横向滚动 */
  .table-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }

  /* 图表高度自适应 */
  .chart-container {
    min-height: 250px;
  }
}
```

---

## 9. 性能优化

- CSS 放在 `<head>` 的 `<style>` 中，避免 FOUC
- ECharts 脚本放在 `</body>` 前，避免阻塞渲染
- 图表初始化使用 `DOMContentLoaded` 事件
- 避免内联大体积 base64 图片（如图标用 SVG inline 或 Unicode 符号）
- 文件总大小控制在 1MB 以内（不含图表数据）

---

## 10. 文件命名

输出文件命名规则：

```
{标的代码}_{报告类型}_{日期}.html
```

示例：
- `600519_个股诊断_20250826.html`
- `PORTFOLIO_持仓分析_20250826.html`
- `BANKING_行业洞察_20250826.html`
