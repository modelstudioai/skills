---
source_url: https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-overview
---

# API概览

<a id="api标准及多语言预置sdk"></a>

<a id="api-overview-tips-wrapper"></a>

## API标准及多语言预置SDK

本产品（`ContactCenterAI/2024-06-03`）的OpenAPI采用[ROA](https://help.aliyun.com/zh/sdk/product-overview/roa-mechanism)签名风格。我们已经为开发者封装了常见编程语言的SDK，开发者可通过[下载SDK](https://api.aliyun.com/api-tools/sdk/ContactCenterAI?version=2024-06-03)直接调用本产品OpenAPI而无需关心技术细节。如果现有SDK不能满足使用需求，可通过签名机制进行自签名对接。由于自签名细节非常复杂，需花费 5个工作日左右。因此建议加入我们的服务钉钉群（147535001692），在专家指导下进行签名对接。

在使用API前，您需要准备好身份账号及访问密钥（AccessKey），才能有效通过客户端工具（SDK、CLI等）访问API。细节请参见[获取AccessKey](https://help.aliyun.com/zh/ram/user-guide/create-an-accesskey-pair)。

<a id="自定义签名场景"></a>

<a id="827da20f55ut1"></a>

## 自定义签名场景

若您的业务场景有特殊需求，需通过自签名方式对接 API，建议优先咨询我们的技术支持团队（服务钉钉群：147535001692），获取专业指导以确保高效接入。

<a id="账号与安全准备"></a>

<a id="f43f05eefcm13"></a>

## 账号与安全准备

阿里云账号具备对所有资源的完全管理权限。一旦 AccessKey 泄露，所有相关资源都将面临未经授权访问的风险。为确保安全，建议创建一个仅具备 API 访问权限的[RAM用户](https://help.aliyun.com/zh/ram/user-guide/create-a-ram-user)并配置其 AccessKey，同时基于最小权限原则 (PoLP) 配置 RAM 策略。仅在明确需要阿里云账号权限的特定场景下，才使用阿里云账号。

<a id="api目录"></a>

<a id="api-overview-table-section-header-4962820"></a>

## API目录

| API | 标题 | API概述 |
| --- | --- | --- |
| [RunCompletion](api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) | 通过模版ID调用通义晓蜜CCAI-对话分析AIO应用 | 支持调用通义晓蜜CCAI-对话分析AIO应用获取对话摘要、关键信息抽取、质检结果、对话分析结果，应用调用支持 HTTP 调用来完成客户的响应，目前提供普通 HTTP 和 HTTP SSE 两种协议，您可根据自己的需求自行选择。 |
| [RunCompletionMessage](api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) | 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用 | 支持以Message协议格式调用通义晓蜜CCAI-对话分析AIO应用获取对话摘要、关键信息抽取、质检结果、对话分析结果，应用调用支持 HTTP 调用来完成客户的响应，目前提供普通 HTTP 和 HTTP SSE 两种协议，您可根据自己的需求自行选择。 |
| [AnalyzeConversation](api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) | 通过任务类型调用通义晓蜜CCAI-对话分析AIO应用 | 获取对话摘要、标题生成、关键词、字段信息抽取、问题及解决方案、服务质检、代办事项、满意度、情绪检测、QA抽取、用户画像、标签分类等对话分析结果，应用调用支持 HTTP 调用来完成客户的响应。 |
| [CreateTask](api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) | 通过上传离线任务数据进行通义晓蜜CCAI-对话分析 | 通过创建离线异步任务，进行对话分析。应用调用支持 HTTP 调用来完成客户的响应。 |
| [GetTaskResult](api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) | 通过任务ID获取离线任务分析结果 | 通过任务ID获取离线任务对话分析结果。应用调用支持 HTTPS调用来完成客户的响应。 |
| [AnalyzeImage](api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) | 图片内容分析 | 通过通义晓蜜CCAI-对话分析AIO应用进行图片内容分析。具体包括以下场景：水印检测。应用调用支持 HTTP 调用来完成客户的响应。 |
| [GeneralAnalyzeImage](api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) | 通用图片分析 | 通用图片分析。 |

<a id="热词管理"></a>

<a id="api-overview-table-section-header-reciguanli"></a>

## 热词管理

| API | 标题 | API概述 |
| --- | --- | --- |
| [CreateVocab](api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) | 创建热词 | 将一组语音热词上传到服务端，并获取返回热词ID。 |
| [UpdateVocab](api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) | 修改热词 | 根据词表的ID可以更新对应的词表信息，包括词表名称、词表描述信息、词表的词和权重。 |
| [ListVocab](api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) | 获取热词列表 | 列举指定业务空间下的热词列表信息。 |
| [DeleteVocab](api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) | 删除热词 | 根据词表的ID删除对应的词表。 |
| [GetVocab](api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) | 获取热词 | 根据词表的ID获取对应的词表信息。 |

<a id="不推荐或白名单开放"></a>

<a id="api-overview-table-section-header-butuijianhuobaimingchankaifang"></a>

## 不推荐或白名单开放

| API | 标题 | API概述 |
| --- | --- | --- |
| [AnalyzeAudioSync](api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) | 语音文件实时分析 | 对进行语音文件进行实时对话分析。应用调用支持 HTTPS 调用来完成客户的响应。 |
