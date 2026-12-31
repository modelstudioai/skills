---
source_url: https://help.aliyun.com/zh/model-studio/coding-plan
---

# Coding Plan概述

Coding Plan 整合了千问、GLM、Kimi、MiniMax 等模型，并兼容主流 AI 编程工具。通过固定月费模式订阅，成本可控，可有效防范欠费风险。

<a id="套餐详情"></a>

<a id="2bbc4faf2ej0e"></a>

## 套餐详情

> **说明**
>
> 1.  Lite 套餐自 2026 年 3 月 20 日 00:00:00（UTC+08:00）起停止新购（详见[公告](https://www.aliyun.com/notice/118094)）；4 月 13 日 18:00:00（UTC+08:00）起停止续费与升级（详见[公告](https://www.aliyun.com/notice/118175)）。
> 2.  Lite 套餐支持所有套餐模型（含千问、GLM、Kimi、MiniMax），与 Pro 套餐一致。

<table><thead><tr><th></th><th><p><strong>Pro 高级套餐</strong></p></th></tr></thead><tbody><tr><td><p>支持的模型</p></td><td><p>仅支持以下精确版本：</p><p>推荐模型：<strong>qwen3.7-plus</strong>（支持图片理解）、<strong>qwen3.6-plus</strong>（支持图片理解）、<strong>kimi-k2.5</strong>（支持图片理解）、<strong>glm-5</strong>、<strong>MiniMax-M2.5</strong></p><p>更多模型：qwen3.5-plus（支持图片理解）</p></td></tr><tr><td><p>价格</p></td><td><p><strong>¥ 200</strong>/月</p></td></tr><tr><td><p>用量限制</p></td><td><ul><li><p>每 5 小时<strong>6,000</strong> 次请求</p></li><li><p>每周<strong>45,000</strong> 次请求</p></li><li><p>每月<strong>90,000</strong> 次请求</p></li></ul></td></tr></tbody></table>

-   **新客首月特惠：**首次订阅 Pro 套餐可享首月 ¥39.90（官网目录价 ¥200/月），后续按 ¥200/月 续费，具体以下单页为准。
    
-   **限量抢购**：名额有限、先到先得。每日 09:30:00（UTC+08:00）补充，可前往[Coding Plan 页面](https://common-buy.aliyun.com/coding-plan)抢购。
    
-   **额度消耗：**单次提问将按实际“模型调用次数”扣除额度。简单任务约消耗 5-10 次，复杂任务约 10-30+ 次，实际消耗受任务难度、上下文及工具使用影响。在[Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)可以查看用量。
    
-   **额度恢复**：
    
    1.  每 5 小时额度：滚动恢复，每分钟自动释放 5 小时前的额度。 例：10:00 使用 100 次，11:00 使用 200 次。 → 15:00 先恢复 100 次，16:00 再恢复 200 次。
    2.  每周额度：每周一 00:00:00（UTC+08:00）重置。
    3.  每月额度：在下一个月订阅日的 00:00:00 (UTC+08:00) 重置。

<a id="快速开始"></a>

<a id="5ebfd53ae8b1q"></a>

## 快速开始

<a id="步骤一-订阅-coding-plan"></a>

<a id="d8bfda628cox3"></a>

### 步骤一：订阅 Coding Plan

访问[Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan)，根据实际需求选择并购买套餐。

主账号可直接订阅该服务，RAM 子账号需完成以下步骤授权后，再进行订阅。

<a id="accordion-ram-子账号授权步骤"></a>

RAM 子账号授权步骤

1.  使用主账号打开[**权限管理**](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission)，确认当前业务空间。  
    单击**添加用户**，再选择目标 RAM 用户。  
    填写用户名，然后单击**确定**。![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4734072771/p1057319.png)
2.  **授予权限：**点击该用户右侧的**权限管理**，添加**管理员**权限，然后点击**确定**完成授权。![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4734072771/p1057328.png)

<a id="步骤二-获取套餐-api-key-和-base-url"></a>

<a id="2531c37fd64f9"></a>

### 步骤二：获取套餐 API Key 和 Base URL

您需要获取并配置套餐的 API Key 和 Base URL，才能正确使用并抵扣套餐额度。

-   **API Key**：在[Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)，获取 Coding Plan API Key（格式为`sk-sp-xxxxx`）。
    
-   **Base URL**：后续需在 AI 工具中配置以下其中一个Base URL（因工具而异），具体操作请参见对应的AI工具文档。
    
    -   **OpenAI 兼容协议**：`https://coding.dashscope.aliyuncs.com/v1`
    -   **Anthropic 兼容协议**：`https://coding.dashscope.aliyuncs.com/apps/anthropic`

> **说明**
>
> Coding Plan 的 API Key 和 Base URL 与百炼按量计费的 API Key（`sk-` 开头）和 Base URL（`https://dashscope.aliyuncs.com/compatible-mode/v1`）不互通，请勿混用。

<a id="步骤三-接入ai工具"></a>

<a id="5f8507878alf8"></a>

### 步骤三：接入AI工具

|  |  |  |
| --- | --- | --- |
| ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923f.svg)**[OpenClaw](../use-chat-client-or-development-tool/openclaw.md)**<br><br>开源、自托管个人 AI 助手 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923e.svg)**[Hermes Agent](../use-chat-client-or-development-tool/hermes-agent.md)**<br><br>开源 AI 代理框架，内置自学习循环 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923d.svg)**[Claude Code](../use-chat-client-or-development-tool/claude-code.md)**<br><br>AI 终端编码助手，支持自然语言编程 |
| ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923c.svg)**[OpenCode](../use-chat-client-or-development-tool/opencode.md)**<br><br>开源 AI 编程代理工具 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9233.svg)**[Grok Build](../use-chat-client-or-development-tool/more-tools-guide/cursor.md)**<br><br>AI 原生代码编辑器 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9232.svg)**[Codex](../use-chat-client-or-development-tool/codex.md)**<br><br>OpenAI 推出的命令行编程工具 |
| ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9231.svg)**[Qwen Code](../use-chat-client-or-development-tool/qwen-code.md)**<br><br>开源命令行 AI 编码工具 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9237.png)**[QwenPaw](../use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)**<br><br>开源个人 AI 助手，支持本地与云端部署 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9230.svg)**[Cherry Studio](../use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)**<br><br>多模型桌面客户端 |
| ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9236.png)**[Chatbox](https://help.aliyun.com/zh/model-studio/cline-tool)**<br><br>跨平台 AI 桌面客户端 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9235.svg)**[Cline](../use-chat-client-or-development-tool/more-tools-guide/cline.md)**<br><br>VS Code 扩展，智能代码补全和调试 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9234.svg)**[Qoder](../use-chat-client-or-development-tool/qoder-agent.md)**<br><br>面向真实软件开发的 Agentic 编码平台 |
| ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f924a.svg)**[Kilo CLI](../use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)**<br><br>轻量高性能命令行编程工具 | ![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9248.svg)**[WorkBuddy](../use-chat-client-or-development-tool/workbuddy.md)**<br><br>桌面 AI Agent 工作台 |  |
| **[更多工具](../use-chat-client-or-development-tool/more-tools-guide/more-tools.md)**<br><br>其他编程工具 |  |  |

<a id="步骤四-开始使用"></a>

<a id="h8k6l4m2n1o3p"></a>

### 步骤四：开始使用

配置完成后，在所选编程工具中开始对话。

<a id="订阅前须知"></a>

<a id="d489c2bd21rap"></a>

## 订阅前须知

Coding Plan 服务**不支持退款**。因此在订阅前请知悉以下重要内容：

1.  **严禁 API 调用**：仅限在编程工具（如 Claude Code、Qoder、OpenClaw 等）中使用，禁止以 API 调用的形式用于自动化脚本、自定义应用程序后端或任何非交互式批量调用场景。**将套餐 API Key 用于允许范围之外的调用将被视为违规或滥用，可能会导致订阅被暂停或 API Key 被封禁。**
2.  **数据使用授权**：使用 Coding Plan 期间，模型输入以及模型生成的内容将用于服务改进与模型优化。停止使用 Coding Plan 服务可终止后续数据授权，但终止授权的范围不涵盖已授权使用的 Coding Plan 数据。详细条款请参见[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.28197581.0.0.16e829a4HTC9FE)第 5.2 条。
3.  **账号使用规范**：套餐为订阅人专享使用，禁止共享。账号共享可能导致订阅权益受限。

<a id="常见问题"></a>

<a id="50095a467eg3p"></a>

## 常见问题

<a id="首次续费为什么没有-5-折优惠"></a>

<a id="5e337a8a8cm5c"></a>

### 首次续费为什么没有 5 折优惠？

首次续费 5 折活动已于 2026 年 4 月 1 日 00:00:00（UTC+08:00）结束，当前续费价格以下单页为准。

<a id="已购买-coding-plan-为何仍显示欠费-被扣费"></a>

<a id="db649df68086n"></a>

### 已购买 Coding Plan，为何仍显示欠费/被扣费？

误用了百炼通用 API Key 和 Base URL，系统会识别为按量付费，导致额外扣费。请改用 Coding Plan API Key（以`sk-sp-`开头）和套餐 Base URL（含`coding.dashscope.aliyuncs.com`），配置方法请参见[获取套餐 API Key 和 Base URL](coding-plan.md#2531c37fd64f9)。

<a id="lite-版为什么停止新购"></a>

<a id="b2c3d4e5f6g7h"></a>

### Lite 版为什么停止新购？

因产品升级需要，Coding Plan Lite 基础版本已于 2026 年 3 月 20 日起停止新购（详见[停止新购公告](https://www.aliyun.com/notice/118094)），并于 4 月 13 日起停止续费与升级（详见[停止续费公告](https://www.aliyun.com/notice/118175)）。已购买的用户可继续使用至服务到期。

<a id="已购买-lite-版的用户权益是否受影响"></a>

<a id="f6g7h8i9j0k1l"></a>

### 已购买 Lite 版的用户权益是否受影响？

已购买 Coding Plan Lite 基础套餐的用户可继续使用至服务到期。Lite 套餐已于 2026 年 4 月 13 日起停止续费与升级，如需继续使用，请订阅 Pro 套餐。

更多问题请参考[常见问题](coding-plan-faq.md)。
