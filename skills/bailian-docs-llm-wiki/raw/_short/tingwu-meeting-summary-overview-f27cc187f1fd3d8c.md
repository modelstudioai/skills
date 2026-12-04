---
source_url: https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview
---

# 产品概述

通义听悟智能纪要 Agent 基于语音识别和大语言模型，对会议、访谈、课堂等场景下的实时或离线录音进行智能总结分析。

![01](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5687050671/p1011879.webp)

<a id="产品优势"></a>

<a id="13a83ccf49h3e"></a>

## 产品优势

**高精度语音识别**

-   能够将实时音频流或音视频文件中的语音转写成文字，支持中文、英文、粤语、日语、韩语、德语、法语、俄语的转写及实时双向互译。
-   转写结果可返回段落、句子划分和词级别的起止时间，用于对应字幕展示。

**大模型全面加持**

-   支持章节速览、大模型摘要总结（全文摘要、发言总结、要点回顾、思维导图）、要点提炼（关键词、待办事项、场景识别）、PPT提取及摘要、口语书面化、自定义prompt等功能。

<a id="应用场景"></a>

<a id="f5ba17b40athv"></a>

## 应用场景

面向企业智慧办公、教育培训、金融、媒体等业务场景。

<a id="计费规则"></a>

<a id="e45fcdec88m1w"></a>

## 计费规则

<a id="音视频-按时长计费"></a>

<a id="271c321410zwo"></a>

### 音视频（按时长计费）

<table><thead><tr><th><p>模型</p></th><th><p>功能</p></th><th><p>是否可选</p></th><th><p>标准价格</p></th></tr></thead><tbody><tr><td><p>ASR</p></td><td><ul><li><p>实时会议转写（送说话人分离）</p></li><li><p>音视频文件转写（送说话人分离、自动语种识别）</p></li></ul></td><td><p>二选一即可</p></td><td><p><strong>0.6</strong>元/小时</p></td></tr><tr><td><p>大模型</p></td><td><ul><li><p>章节速览</p></li><li><p>全文摘要</p></li><li><p>发言总结</p></li><li><p>要点回顾</p></li><li><p>思维导图</p></li><li><p>待办事项</p></li><li><p>关键词</p></li><li><p>口语书面化</p></li><li><p>自定义 Prompt</p></li></ul></td><td><p>分别可选，各项能力按照处理的音视频时长，独立计费。</p><p>使用多个能力和多个Prompt时，叠加计费（如使用关键词和章节速览，计费为0.064+0.064=0.128元/小时）。</p></td><td><p><strong>0.064</strong>元/小时</p></td></tr><tr><td><p>多模态</p></td><td><ul><li><p>多模态（视频 PPT 提取+ PPT摘要）</p></li></ul></td><td><p>可选</p></td><td><p><strong>0.64</strong>元/小时</p></td></tr><tr><td><p>翻译</p></td><td><ul><li><p>实时翻译</p></li><li><p>离线翻译</p></li></ul></td><td><p>可选</p></td><td><p><strong>4</strong>元/小时</p><p><strong>0.5</strong>元/小时</p></td></tr></tbody></table>

<a id="纯文本处理"></a>

<a id="2bf282300dl6n"></a>

### 纯文本处理

**0.95**元/千次

> **说明**
>
> 根据输入文本量统计，输入内容每150个tokens计为1次，不满150个也计为1次。（如：输入文字=400个tokens，则计为3次。）
