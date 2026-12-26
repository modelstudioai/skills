---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game
---

# 单文件小游戏生成

一句话描述玩法，模型直接生成可运行的单文件小游戏，打开即玩。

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

本篇以“贪吃蛇”跑通：把一句话玩法需求发给 `qwen3.8-max`，一次产出 Canvas 手绘、零外部依赖的单文件 HTML，浏览器打开即玩，可做 demo、互动营销、教学趣味题。

调用链：`qwen3.8-max`（一句话需求 → 完整可玩 HTML）。纯文本生成、零外部依赖，浏览器打开即玩。

<a id="实测产出"></a>

<a id="tp-pb-game-result"></a>

## 实测产出

以“贪吃蛇”跑通，输出的可玩小游戏：

![贪吃蛇小游戏截图](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f9e22.png)

可点击试用：[贪吃蛇小游戏](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/files/6a4b3c2d1e0f9e23.html)

<a id="操作步骤"></a>

## 操作步骤

<a id="步骤-1-一句话出游戏"></a>

<a id="tp-pb-game-step1"></a>

### 步骤 1：一句话出游戏

把下面的需求发给 `qwen3.8-max`：

<a id="code-block"></a>

```text
用一句话需求给我一个可玩的单文件小游戏（纯 HTML+CSS+JS，Canvas 手绘，无外部依赖）：
做一个「贪吃蛇」：方向键/WASD 控制、吃食物加分变长、撞墙或撞自己结束并可重开、
顶部显示得分与最高分(存 localStorage)、配色清爽治愈。只输出完整可运行单文件 HTML。
```

<a id="说明"></a>

<a id="tp-pb-game-notes"></a>

## 说明

-   **消耗**：本玩法涉及文本生成（`qwen3.8-max`，一次产出完整可玩游戏）。完整游戏含较多前端逻辑与思考过程，单次消耗明显偏高属正常现象。
-   **产出**：产出为可直接运行、真实可玩的单文件网页。
