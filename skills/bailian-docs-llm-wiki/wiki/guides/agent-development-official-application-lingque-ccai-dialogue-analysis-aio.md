# agent development official application lingque ccai dialogue analysis aio

伶鹊CCAI-对话分析AIO是阿里云百炼平台提供的官方应用，基于深度调优的对话大模型，为营销服类产品提供生成式摘要、质检、信息抽取及多模态分析能力。该应用支持通过API集成或SaaS调试窗口使用，旨在帮助企业免去模型微调（SFT）和Prompt探索成本，快速实现服务记录的智能化处理与分析。

## 核心功能与模型支持

### 主要能力
*   **多指令精准执行**：支持总结摘要、信息抽取、质检分析（情绪、敏感词等）、多指令任务（标题、关键词、维度检测等）。
*   **多模态分析**：
    *   **文本/语音**：支持纯文本对话分析及离线/实时语音转译后的分析。
    *   **图片识别**：支持图片文字识别、内容总结与语义推理（如水印检测），由通义晓蜜VL模型驱动。
*   **知识库增强 (RAG)**：在自定义创建应用中，可接入文档、表格、图片作为知识源，提升分析准确性。
*   **热词优化**：针对语音场景，支持配置热词组以提升ASR转译准确率。

### 模型规格
平台提供多种专属模型供选择，不同模型对应不同的计费标准和适用场景：
*   **伶鹊-Turbo**：轻量级模型，适合高并发、对延迟敏感的场景。
*   **伶鹊-Plus**：效果更优，适合复杂逻辑分析和高精度要求场景。
*   **通义晓蜜-VLMax**：专门用于图片分析场景，当分析对象为图片时系统默认调用，不可手动切换。

> **注意**：根据[产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md)，企业对于一次服务记录所需的所有质检、分析动作可通过一次调用完成，得到结构化结果。但在实际配置中，若需结合知识库或特定热词，需在“自定义创建”模式下进行详细配置。

## 关键参数与配置指南

### 应用创建方式
开发者可通过两种路径创建应用，详见[如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md)：
1.  **基于对话分析Agent创建**：预置最佳实践模板，适合快速体验标准场景（如标题、摘要、质检）。
2.  **自定义创建**：允许编写自定义Prompt、管理指令模板、配置知识库和热词，适合有特定业务逻辑需求的开发者。

### 重要配置项
*   **指令模板变量**：在Prompt中可使用 `$(dialogue)` 引用对话内容，`$(fields)` 引用质检维度或抽取字段。
*   **知识库配置**：
    *   仅对“自定义指令的专业模式”或“自定义创建的应用”生效。
    *   支持设置相似度阈值（默认0.2）和权重（默认1），以控制召回精度。
    *   **限制**：当分析对象类型为“图片”时，无法使用知识库。
*   **热词组限制**：
    *   每个应用仅支持绑定一个热词组。
    *   当前版本热词仅支持**纯汉字**，不支持英文、数字及特殊字符。
    *   权重范围通常为1-5（控制台配置）或 -6到5（API配置），过高可能导致其他词语识别不准。

## API 使用方式

所有API调用均需准备 `Workspace ID` 和 `App ID`，并使用 AccessKey 进行鉴权。OpenAPI采用 ROA 签名风格。

### 主要接口
1.  **RunCompletion**：通过模板ID调用，获取摘要、抽取、质检等结果。支持 HTTP 和 SSE 流式响应。
2.  **RunCompletionMessage**：使用原生 Prompt 格式调用，灵活性更高。
3.  **AnalyzeConversation**：通过指定任务类型（如 `summary`, `service_inspection`）直接调用分析能力。
4.  **CreateTask / GetTaskResult**：用于离线异步任务处理，适用于长音频或批量文本分析。
5.  **AnalyzeImage / GeneralAnalyzeImage**：专门用于图片内容分析（如OCR、水印检测）。

### SDK 集成示例
推荐使用 Java 或 Python SDK。以 Java 为例，Maven 依赖如下：
```xml
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>contactcenterai20240603</artifactId>
    <version>3.6.4</version>
</dependency>
```
具体代码实现请参考[接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md)中的各子文档。

## 计费说明与限制

### 计费模式
*   **开通费用**：免费开通。
*   **后付费**：按调用次数或使用时长计费。
    *   **大模型分析**：伶鹊-Turbo 约 0.001元/次，伶鹊-Plus 约 0.01元/次。计量单位为2000 tokens，向上取整。
    *   **图片识别**：0.01元/次调用。
    *   **语音识别**：离线语音 0.33元/小时；实时语音目前限时免费（后续可能调整，请以控制台为准）。

> **注意**：根据[CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md)，伶鹊-Turbo单次调用成本已大幅下调至0.001元/次。此外，新开通账号通常享有1000次模型调用的免费体验额度，但需注意第999次之后的调用规则可能涉及计费单位的变化（如计为2次），建议查阅最新[计费说明](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md)。

### 技术限制
*   **对话长度**：在线同步接口建议不超过一定字数（具体视模型上下文而定），离线任务支持更长文本（如2万字以内，超出截断）。
*   **音频采样率**：建议使用8k采样率，其他采样率可能影响最终效果。
*   **图片Token换算**：512×512像素图像约等于334 tokens，最小单位为28×28像素（1 token）。
*   **RAM权限**：子账号调用需同时完成 RAM 控制台授权（AliyunSFMFullAccess）和百炼控制台用户添加及权限配置。

## 来源文档

- [官方应用-伶鹊CCAI-对话分析AIO](../../raw/_short/official-application-lingque-ccai-dialogue-analy-a6297841ec8d6fa8.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-dialogue-analysis-aio)
- [2024年7月4日官方应用伶鹊CCAI-对话分析AIO上线通告](../../raw/_short/july-4-2024-official-application-of-lingque-ccai-29e46d429afe2934.md) · [官网](https://help.aliyun.com/zh/model-studio/july-4-2024-official-application-of-lingque-ccai-dialogue-analysis-aio-online-announcement)
- [通义晓蜜CCAI更新公告](../../raw/_short/tongyi-xiaomi-ccai-update-announcement-23f5ca768ec8555b.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-update-announcement)
- [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-1)
- [CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md) · [官网](https://help.aliyun.com/zh/model-studio/chai-dialogue-analysis-aio-model-calls-price-reduction-notification)
- [伶鹊CCAI-对话分析AIO计费项变更通知](../../raw/_short/lingque-ccai-dialogue-analysis-aio-billing-item--5692e45ed39ca4f1.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-dialogue-analysis-aio-billing-item-change-notice)
- [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-magpie-ccai-dialogue-analysis-aio)
- [使用指南](../../raw/_short/lingque-ccai-aio-user-guide-d428f7e859327f56.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-aio-user-guide)
- [如何对应用进行编辑、删除等管理,如何进行API调用、如何查看调用量](../../raw/_short/application-management-fd11f02f2f4a7fde.md) · [官网](https://help.aliyun.com/zh/model-studio/application-management)
- [如何进行基于对话分析Agent方式创建应用](../../raw/_short/create-an-application-based-on-dialogue-analysis-509a77cb254ce631.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-dialogue-analysis-agent)
- [如何开通伶鹊CCAI-对话分析AIO](../../raw/_short/product-activation-e9f218355eed4465.md) · [官网](https://help.aliyun.com/zh/model-studio/product-activation)
- [热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) · [官网](https://help.aliyun.com/zh/model-studio/hot-phrase-management)
- [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-a-custom-method)
- [CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) · [官网](https://help.aliyun.com/zh/model-studio/technology-integration-scheme)
- [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md) · [官网](https://help.aliyun.com/zh/model-studio/using-the-knowledge-base)
- [API参考](../../raw/_short/api-reference-2-ed95dc1955e8e13b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-2)
- [API概览](../../raw/_short/api-contactcenterai-2024-06-03-overview-69d7c8ed37b7963e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-overview)
- [服务接入点](../../raw/_short/api-contactcenterai-2024-06-03-endpoint-f5c22f38d106cba8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-endpoint)
- [RunCompletion](../../raw/_short/api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletion)
- [API目录](../../raw/_short/api-contactcenterai-2024-06-03-dir-f5fdcb398b72451f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)


