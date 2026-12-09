# agent development official application lingque ccai dialogue analysis aio

伶鹊CCAI-对话分析AIO（All-in-One API）是百炼平台提供的官方应用，基于深度调优的对话大模型，为客服、营销等场景提供生成式摘要、质检、信息抽取、标签分类等一站式对话分析能力。开发者通过标准API即可集成，无需自行进行SFT或Prompt工程，支持文本、语音、图片三种分析对象类型。

## 支持的模型与核心功能

### 模型规格

| 模型 | 适用场景 | 说明 |
|------|----------|------|
| 伶鹊-Turbo | 文本/语音对话分析 | 轻量级，适合高并发低成本场景 |
| 伶鹊-Plus | 文本/语音对话分析 | 效果更优，适合复杂分析任务 |
| 伶鹊-VLMax | 图片识别与分析 | 多模态模型，分析对象为图片时自动启用，不可手动选择 |

> **注意**：[产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md)中仅列出Turbo和Plus两种模型，而[如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md)及计费文档已包含VLMax多模态能力。VLMax于2025年8月14日上线，早期文档未覆盖此模型。

### 功能清单

- **总结摘要**：生成对话摘要、标题、关键词
- **信息抽取**：按指令抽取结构化字段（如地区、日期、办理事项等）
- **服务质检**：情绪检测、敏感词检测、服务规范检查等
- **标签分类**：支持级联分类
- **多指令任务**：一次调用完成多种分析，返回结构化JSON结果
- **图片分析**：水印检测、图片文字识别与内容推理
- **语音识别**：实时语音识别与离线语音转译

## 关键参数与API接口

### API版本与接入点

- **产品代码**：`ContactCenterAI/2024-06-03`
- **签名风格**：ROA
- **公网接入地址**：`contactcenterai.cn-shanghai.aliyuncs.com`
- **VPC接入地址**：`contactcenterai-vpc.cn-shanghai.aliyuncs.com`
- **地域**：华东2（上海）`cn-shanghai`

### 核心API列表

| API | 路径 | 用途 |
|-----|------|------|
| RunCompletion | `POST /{workspaceId}/ccai/app/{appId}/completion` | 通过模板ID调用，支持HTTP/SSE |
| RunCompletionMessage | `POST /{workspaceId}/ccai/app/{appId}/completion_message` | 原生Prompt（Message协议）调用 |
| AnalyzeConversation | `POST /{workspaceId}/ccai/app/{appId}/analyze_conversation` | 通过任务类型调用（summary/title/fields等） |
| CreateTask | `POST /{workspaceId}/ccai/app/{appId}/createTask` | 创建离线异步任务（含语音转译） |
| GetTaskResult | `GET /ccai/app/getTaskResult` | 查询离线任务结果 |
| AnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/analyzeImage` | 图片水印检测等特定场景 |
| GeneralAnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/generalanalyzeImage` | 通用图片分析（OCR/推理） |

热词管理API：CreateVocab、UpdateVocab、ListVocab、DeleteVocab、GetVocab。

### 关键请求参数

**RunCompletionMessage 示例参数：**

```json
{
  "Messages": [
    {"Role": "system", "Content": "You are a helpful assistant."},
    {"Role": "user", "Content": "请阅读以下对话内容，按照要求执行指令任务。"}
  ],
  "ModelCode": "tyxmTurbo",
  "Stream": false
}
```

- `Role` 枚举：`user`（客户）、`assistant`（客服）、`system`（系统消息）、`function`（函数）
- `ModelCode`：`tyxmTurbo` 或对应Plus编码
- `Stream`：设为 `true` 开启SSE流式响应

**AnalyzeConversation 的 resultTypes 可选值：**
`summary`、`title`、`fields`、`keywords`、`service_inspection`、`question_solution`、`questions_and_answer`、`custom_prompt`

## 使用方式

### 开通与创建应用

1. 进入百炼控制台 → 应用广场 → 全部应用 → 选择"伶鹊CCAI-对话分析AIO" → 免费开通
2. 在"我的应用"中创建应用，选择创建方式：
   - **基于对话分析Agent创建**：使用预置最佳实践模板，快速体验
   - **自定义创建**：编写自定义Prompt，适合有经验的开发者

详见[如何开通伶鹊CCAI-对话分析AIO](../../raw/_short/product-activation-e9f218355eed4465.md)。

### SDK安装

**Java（同步）：**
```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>contactcenterai20240603</artifactId>
  <version>3.6.4</version>
</dependency>
```

**Python：**
```bash
pip install alibabacloud_contactcenterai20240603
```

### 获取调用凭证

- **AccessKeyID / AccessKeySecret**：通过RAM控制台创建，建议使用RAM子账号并授予 `AliyunSFMFullAccess` 权限
- **WorkspaceID**：百炼控制台 → 业务空间管理页面获取
- **AppID**：我的应用 → 应用卡片上显示的应用ID
- **TemplateIDs**（模板ID调用时）：应用管理 → 自定义指令 → 专业构建模式 → 指令模板管理中获取

子账号需同时在RAM控制台和百炼控制台完成双重授权，详见[伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md)。

### 知识库与热词组

- **知识库**：仅对自定义创建应用的纯文本/语音场景生效，支持文档、表格、图片类知识。调用方式分"必定调用"和"智能调用"。相似度阈值范围0.01~1（默认0.2），权重范围0.5~2（默认1）。
- **热词组**：仅对语音场景生效，每个应用绑定一个热词组。当前版本热词仅支持纯汉字，不支持英文/数字/特殊字符。每组最多128个热词，权重1~5。

> **注意**：控制台热词组限制为每组128个热词、权重1~5；而API（CreateVocab）允许每词表500个词、权重范围[-6, 5]。两者限制不一致，以实际调用方式为准。

## 计费规则

| 功能 | 模型/类型 | 单价 |
|------|-----------|------|
| 大模型分析 | 伶鹊-Turbo | 0.001元/次 |
| 大模型分析 | 伶鹊-Plus | 0.01元/次 |
| 图片识别 | 伶鹊-VLMax | 0.01元/次 |
| 离线语音识别 | — | 0.33元/小时 |
| 实时语音识别 | — | 1.0元/小时（限时免费体验中） |

**计量规则**：输入+输出token总数以2000 tokens为一个计量单位，向上取整。例如总token数为2500则计为2次调用。新开通账号赠送1000次免费体验。

图像token换算：512×512像素≈334 tokens，最小单位28×28像素=1 token，单张图最少4 tokens。

## 限制与注意事项

- **文本长度**：Agent方式创建应用上传文本不超过15000字；CreateTask离线任务对话内容限制2万字，超出自动截断
- **音频要求**：建议8k采样率；AnalyzeAudioSync实时分析限3分钟以内，超过请用离线任务；仅支持双轨录音
- **离线任务数据保留**：服务端保存90天
- **图片分析时不可使用知识库**
- **指令模板名称**：不超过20个字符
- **热词组名称**：不超过10个字
- **API签名**：采用ROA风格ACS3-HMAC-SHA256签名，自签名实现复杂度高（约5个工作日），建议优先使用官方SDK
- **技术支持**：钉钉群 78410016550（集成咨询）/ 147535001692（API签名对接）

## 来源文档

- [官方应用-伶鹊CCAI-对话分析AIO](../../raw/_short/official-application-lingque-ccai-dialogue-analy-a6297841ec8d6fa8.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-dialogue-analysis-aio)
- [通义晓蜜CCAI更新公告](../../raw/_short/tongyi-xiaomi-ccai-update-announcement-23f5ca768ec8555b.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-update-announcement)
- [2024年7月4日官方应用伶鹊CCAI-对话分析AIO上线通告](../../raw/_short/july-4-2024-official-application-of-lingque-ccai-29e46d429afe2934.md) · [官网](https://help.aliyun.com/zh/model-studio/july-4-2024-official-application-of-lingque-ccai-dialogue-analysis-aio-online-announcement)
- [CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md) · [官网](https://help.aliyun.com/zh/model-studio/chai-dialogue-analysis-aio-model-calls-price-reduction-notification)
- [伶鹊CCAI-对话分析AIO计费项变更通知](../../raw/_short/lingque-ccai-dialogue-analysis-aio-billing-item--5692e45ed39ca4f1.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-dialogue-analysis-aio-billing-item-change-notice)
- [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-1)
- [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-magpie-ccai-dialogue-analysis-aio)
- [使用指南](../../raw/_short/lingque-ccai-aio-user-guide-d428f7e859327f56.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-aio-user-guide)
- [如何开通伶鹊CCAI-对话分析AIO](../../raw/_short/product-activation-e9f218355eed4465.md) · [官网](https://help.aliyun.com/zh/model-studio/product-activation)
- [如何对应用进行编辑、删除等管理,如何进行API调用、如何查看调用量](../../raw/_short/application-management-fd11f02f2f4a7fde.md) · [官网](https://help.aliyun.com/zh/model-studio/application-management)
- [如何进行基于对话分析Agent方式创建应用](../../raw/_short/create-an-application-based-on-dialogue-analysis-509a77cb254ce631.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-dialogue-analysis-agent)
- [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-a-custom-method)
- [热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) · [官网](https://help.aliyun.com/zh/model-studio/hot-phrase-management)
- [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md) · [官网](https://help.aliyun.com/zh/model-studio/using-the-knowledge-base)
- [CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) · [官网](https://help.aliyun.com/zh/model-studio/technology-integration-scheme)
- [API参考](../../raw/_short/api-reference-2-ed95dc1955e8e13b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-2)
- [API概览](../../raw/_short/api-contactcenterai-2024-06-03-overview-69d7c8ed37b7963e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-overview)
- [服务接入点](../../raw/_short/api-contactcenterai-2024-06-03-endpoint-f5c22f38d106cba8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-endpoint)
- [API目录](../../raw/_short/api-contactcenterai-2024-06-03-dir-f5fdcb398b72451f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir)
- [RunCompletion](../../raw/_short/api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletion)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)


