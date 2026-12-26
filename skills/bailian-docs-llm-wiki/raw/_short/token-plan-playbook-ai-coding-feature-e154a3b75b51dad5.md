---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature
---

# 现有系统增量功能开发

一句话描述需求，AI 读入现有代码增量加功能不动老逻辑。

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

本篇用一套销售 CRM 跑通：它缺“客户跟进提醒”，超期客户没人管——在 Qoder 里把现有代码交给 `qwen3.7-max`，一句话让它在不动搜索、筛选等老功能的前提下增量补上提醒。

工具：Qoder · `qwen3.7-max` 读入现有代码 → 增量开发。

<a id="实测产出"></a>

<a id="tp-pb-crm-result"></a>

## 实测产出

同一套现有代码、仅追加一条功能指令，加功能前后（均可点击试用）：

|  |  |
| --- | --- |
| 加功能前的基础 CRM<br><br>![基础 CRM](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f9e1d.png)<br><br>[点击试用](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/files/6a4b3c2d1e0f9e1e.html) | 新增跟进提醒后<br><br>![新增跟进提醒](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f9e1f.png)<br><br>[点击试用](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/files/6a4b3c2d1e0f9e1c.html) |

<a id="操作步骤"></a>

## 操作步骤

<a id="步骤-1-一句话加功能"></a>

<a id="tp-pb-crm-step1"></a>

### 步骤 1：一句话加功能

在 Qoder 里把现有代码连同下面的指令发给 `qwen3.7-max`：

<a id="code-block"></a>

```text
这是我现有的 CRM 系统代码（见下方）。请在不改动现有功能（搜索、状态筛选）
的前提下，新增「客户跟进提醒」功能：
1. 超过 7 天未跟进的客户整行标红置顶（已成交、已流失客户不参与提醒）；
2. 页面顶部显示统计条「待跟进提醒：N 位客户超过 7 天未跟进」；
3. 新增「距上次跟进」列，显示天数并对提醒客户标红加粗；
保持现有代码风格，输出完整修改后的文件。
【现有代码】{粘贴文件内容}
```

<a id="说明"></a>

<a id="tp-pb-crm-notes"></a>

## 说明

-   **消耗**：本玩法涉及单轮增量开发（Qoder 工具内，需读入现有代码全文）。存量开发的消耗与代码库大小正相关——现有代码要进上下文，代码越大单轮输入越高。
-   **一致性**：功能一次通过，超期置顶标红、成交与流失客户正确排除、恰好 7 天不误报。
