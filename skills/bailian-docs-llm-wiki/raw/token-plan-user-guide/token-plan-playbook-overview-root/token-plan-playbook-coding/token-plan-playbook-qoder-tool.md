---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool
---

# Qoder 个人小工具开发

在 Qoder 里对话式搭记账、单词卡等个人小应用，零基础也能上手。

[

**购买套餐**

选择适合的 Token Plan 套餐。



](https://bailian.console.aliyun.com/cn-beijing/subscription/overview)[

**获取 API Key**

购买后在控制台获取 API Key。



](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)

> **说明**
>
> **免责声明**：本页展示内容均为 AI 模型生成，仅供参考，不构成任何效果承诺；实际产出效果与 Credits 消耗以控制台“用量详情”为准。

本篇以一个单文件 HTML 记账本跑通“出码 → 自审修复”两轮 Agent 编码循环：先让模型出码，再让它以代码审查者身份自查边界问题并修复，最终产出可直接运行的记账本。

工具：Qoder · `qwen3.7-max` 两轮编码循环。

<a id="实测产出"></a>

<a id="tp-pb-qoder-result"></a>

## 实测产出

以一个单文件 HTML 记账本跑通，输出的运行界面（示例数据）：

![记账本运行截图](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f9e3c.png)

可点击试用：[小记账本](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/files/6a4b3c2d1e0f9e3d.html)

<a id="操作步骤"></a>

## 操作步骤

<a id="步骤-1-一句话需求"></a>

<a id="tp-pb-qoder-step1"></a>

### 步骤 1：一句话需求

在 Qoder 里把下面的需求发给 `qwen3.7-max`：

<a id="code-block"></a>

```text
帮我做一个单文件 HTML 记账本：
支持记录 日期/分类/金额/备注，数据存 localStorage，
顶部显示本月支出总额和分类饼图（不用外部库，Canvas 手绘），
手机浏览器可用，配色清爽治愈系。输出完整可运行的单文件 HTML。
```

<a id="步骤-2-自审修复-agent-循环关键步"></a>

<a id="tp-pb-qoder-step2"></a>

### 步骤 2：自审修复（Agent 循环关键步）

<a id="code-block-2"></a>

```text
请你以严格代码审查者身份自查上面的代码：找出功能缺陷、边界问题
（如金额非法输入、localStorage 解析失败、饼图无数据时的显示），
修复后输出最终完整单文件 HTML。只输出最终版。
```

<a id="说明"></a>

<a id="tp-pb-qoder-notes"></a>

## 说明

-   **消耗**：本玩法涉及 2 轮编码循环（出码 → 自审修复），第 2 轮要回读全部代码，所以明显比第 1 轮贵。
-   **产出**：最终产出 23.8K 字符、可直接运行的单文件记账本。
