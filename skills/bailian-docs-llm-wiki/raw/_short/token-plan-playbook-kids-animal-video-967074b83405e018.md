---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video
---

# 儿童动物故事短视频生成

一个动物词生成儿童童话与三拍脚本，再文生视频出 5 秒动画。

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

本篇以动物词“狐獴”跑通一条文本转视频的链路：先让文本模型写出一个儿童友好的童话故事和三拍分镜脚本，再把合并后的提示词交给文生视频模型，输出一段 5 秒温暖动画样片。

调用链：`qwen3.7-plus`（故事 + 脚本 + 视频提示词）→ `happyhorse-1.1-t2v`（5s / 720P / 16:9）。

<a id="实测产出"></a>

<a id="tp-pb-kids-video-result"></a>

## 实测产出

以动物词“狐獴”跑通全链路，输出的 5 秒动画样片：

<a id="操作步骤"></a>

## 操作步骤

<a id="步骤-1-生成故事-三拍脚本与视频提示词"></a>

<a id="tp-pb-kids-video-step1"></a>

### 步骤 1：生成故事、三拍脚本与视频提示词

用 `qwen3.7-plus` 一次性产出故事、分镜脚本和可直接喂给视频模型的提示词。将以下内容发给模型：

<a id="code-block"></a>

```text
动物词：狐獴。请为3-6岁儿童创作一个温暖友好的童话小故事（100字以内），
并规划三拍视频脚本（每拍一句画面描述）。
最后单独一行以「视频提示词：」开头，给出一条合并的5秒文生视频提示词
（含画面主体、动作、光线、温暖治愈3D动画风格）。
```

<a id="步骤-2-文生视频"></a>

<a id="tp-pb-kids-video-step2"></a>

### 步骤 2：文生视频

将上一步的视频提示词发给 `happyhorse-1.1-t2v`。该模型为异步接口，约 90 秒出片：

<a id="code-block-2"></a>

```text
温暖治愈3D动画风格，一只可爱的小狐獴抱着发光的太阳花和朋友们开心跳舞，
温暖的金色阳光洒在它们身上，画面明亮柔和
```

<a id="accordion-查看步骤一的文本原始输出-qwen3-7-plus"></a>

查看步骤一的文本原始输出（qwen3.7-plus）

<a id="code-block-3"></a>

```text
小狐獴豆豆站在沙丘上，踮脚看远方。他看到迷路的小蝴蝶，便伸出毛茸茸的爪子，让蝴蝶停在鼻尖上。"别怕，我带你回家！"豆豆笑着，迎着温暖的夕阳，护送小蝴蝶踏上归途。

第一拍：小狐獴豆豆站在金色沙丘上，踮起脚尖四处张望。
第二拍：一只小蝴蝶飞来，轻轻停在豆豆毛茸茸的鼻尖上。
第三拍：豆豆露出甜甜的微笑，迎着温暖的夕阳向前走去。

视频提示词：一只毛茸茸的可爱小狐獴站在沙丘上踮脚张望，随后一只小蝴蝶停在它的鼻尖，小狐獴露出微笑迎着夕阳向前走，柔和温暖的夕阳逆光，温暖治愈3D动画风格，皮克斯渲染，细节丰富。
```

<a id="说明"></a>

<a id="tp-pb-kids-video-notes"></a>

## 说明

-   **消耗**：本玩法涉及文本生成（`qwen3.7-plus`）与视频生成（`happyhorse-1.1-t2v`，5s / 720P / 16:9）。视频生成的 Credits 消耗明显高于文本，且随时长与分辨率上升。
-   首次试跑时，使用较短的时长和较低的分辨率。  
    在[**个人版用量详情**](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)中确认单次消耗后，再增加用量。
