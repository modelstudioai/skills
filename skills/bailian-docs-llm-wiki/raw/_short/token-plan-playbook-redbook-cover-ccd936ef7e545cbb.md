---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover
---

# 小红书封面与文案生成

文本模型写标题正文与标签，文生图出竖版封面并把标题渲染进画面。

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

本篇以“夏日清凉系家居布置”为主题跑通两步：先让文本模型写出标题、正文与话题标签，再用文生图出一张 3:4 竖版封面，并把标题文字直接渲染进画面。

调用链：`qwen3.7-plus`（标题 + 正文 + 标签）→ `wan2.7-image`（3:4 封面，含标题文字渲染）。

<a id="实测产出"></a>

<a id="tp-pb-redbook-result"></a>

## 实测产出

以“夏日清凉系家居布置”为主题跑通全链路，输出的小红书封面（含标题文字渲染）：

![小红书封面](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f9e33.png)

<a id="操作步骤"></a>

## 操作步骤

<a id="步骤-1-生成爆款文案"></a>

<a id="tp-pb-redbook-step1"></a>

### 步骤 1：生成爆款文案

将主题发给 `qwen3.7-plus`，产出标题、正文与话题标签：

<a id="code-block"></a>

```text
你是小红书爆款写手，就【夏日清凉系家居布置】写一篇笔记：
1个吸睛标题（≤20字，带emoji），正文200字左右，分3-4段，口语化，
结尾3个话题标签
```

<a id="步骤-2-文生图出封面"></a>

<a id="tp-pb-redbook-step2"></a>

### 步骤 2：文生图出封面

把标题与画面描述发给 `wan2.7-image`，尺寸 768\*1024 竖版：

<a id="code-block-2"></a>

```text
小红书封面图，竖版3:4，夏日清凉系家居布置场景：白色亚麻沙发、薄荷绿抱枕、藤编凉席、
玻璃茶几上一杯加冰柠檬水与薄荷叶，窗边白纱帘被微风吹起、阳光洒进来，龟背竹绿植点缀，
画面上方醒目手写风标题文字「夏日清凉系家居」，清爽冷色调，ins风，高级感，留白构图
```

<a id="accordion-查看步骤一的文案原始输出-qwen3-7-plus"></a>

查看步骤一的文案原始输出（qwen3.7-plus）

<a id="code-block-3"></a>

```text
降温10度！夏日清凉家居布置指南

最近天气热到融化，回家只想一秒降温！今天分享几招，把家里变成清凉避暑胜地。

首先换掉厚重抱枕，换上冷色调的亚麻和冰丝材质。视觉上多用薄荷绿、海盐蓝，看着就降温5度！

其次增加通透感！玻璃花瓶配上几支绿植，再点个海盐味香薰。傍晚用好看的冰块杯喝杯气泡水，氛围感直接拉满。

花点小钱换个心情，夏日宅家也能清清爽爽，舒服到不想出门啦！

#夏日清凉家居 #降温感布置 #我的避暑小家
```

<a id="说明"></a>

<a id="tp-pb-redbook-notes"></a>

## 说明

-   **消耗**：本玩法涉及文案生成（`qwen3.7-plus`）与封面图生成（`wan2.7-image`，768\*1024 竖版，含标题文字渲染）两部分。
-   **文字渲染**：把标题写进画面提示词，可让封面直接带上文字，省去后期加字。
