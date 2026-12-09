# agent development official application lingque ccai dialogue analysis aio

伶鹊CCAI-对话分析AIO（All-in-One API）是阿里云百炼平台的官方应用，基于深度调优的对话大模型，为客服、营销、服务类场景提供生成式摘要、信息抽取、服务质检、标签分类等一站式对话分析能力。开发者通过一次 API 调用即可完成多维度分析任务，获得结构化 JSON 结果，免去自行 SFT 和 Prompt 工程的成本。产品支持文本、语音、图片三种分析对象类型，按调用次数后付费。

## 支持的模型与功能

### 模型规格

| 模型 | 用途 | 单价 |
|------|------|------|
| 伶鹊-Turbo | 文本/语音对话分析 | 0.001 元/次 |
| 伶鹊-Plus | 文本/语音对话分析 | 0.01 元/次 |
| 伶鹊-VLMax | 图片文字识别、总结、推理 | 0.01 元/次 |

> **注意**：[CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md) 中记录了 Turbo 从 0.01→0.001 元、Plus 从 0.033→0.01 元的调价历史。当前价格以 [产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) 为准。

### 核心分析能力

- **总结摘要**：对话摘要、标题生成、关键词提取
- **信息抽取**：自定义字段抽取（地区、时间、办理事项等）
- **服务质检**：情绪检测、敏感词、过度承诺等维度检测
- **标签分类**：支持级联分类
- **多指令任务**：一次调用组合执行上述多种任务
- **图片分析**：水印检测、OCR、图片内容总结与推理

### 辅助能力

- **知识库（RAG）**：支持文档/表格/图片类知识辅助分析，可配置相似度阈值（0.01~1，默认 0.2）和权重（0.5~2，默认 1）。仅对自定义创建应用的纯文本和语音场景生效，图片分析时不可用。详见 [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md)。
- **热词组**：提升语音转译准确性，每个应用绑定一个热词组，每组最多 128 个热词（控制台）或 500 个词（API），仅支持纯汉字。

> **注意**：控制台热词组限制为每组 128 个热词、权重 1~5；而 [CreateVocab API](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) 允许每词表 500 个词、权重 [-6, 5]。两处限制不一致，集成时以 API 文档为准。

## 关键参数与计费规则

### 调用计量

- 1 次调用 = 输入 + 输出总计 ≤ 2000 tokens；超出部分按 2000 tokens 向上取整计为多次调用。
- 图片 token 换算：512×512 ≈ 334 tokens，最小单位 28×28 = 1 token，单张图最少 4 tokens。
- 语音识别按时长计费：离线 0.33 元/小时，实时 1.0 元/小时（限时免费体验中）。
- 新开通账号赠送 1000 次免费调用额度。

### API 接入点

| 地域 | 公网地址 | VPC 地址 |
|------|----------|----------|
| 华东2（上海） | `contactcenterai.cn-shanghai.aliyuncs.com` | `contactcenterai-vpc.cn-shanghai.aliyuncs.com` |

API 版本：`ContactCenterAI/2024-06-03`，采用 ROA 签名风格。

## 使用方式

### 1. 开通与创建应用

1. 进入百炼控制台 → 应用广场 → 全部应用 → 选择「伶鹊CCAI-对话分析AIO」→ 免费开通。
2. 在「我的应用」中创建应用，选择创建方式：
   - **基于对话分析 Agent 创建**：使用预置最佳实践模板，快速选择分析维度（标题/摘要/关键词/Q&A/服务质检/标签分类等）。
   - **自定义创建**：编写自定义 Prompt，支持变量引用（`${dialogue}`、`${fields}`），适合有经验的开发者。

详见 [如何开通](../../raw/_short/product-activation-e9f218355eed4465.md) 和 [基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md)。

### 2. API 调用方式

产品提供三类主要调用接口：

| 接口 | 路径 | 说明 |
|------|------|------|
| **RunCompletion** | `POST /{workspaceId}/ccai/app/{appId}/completion` | 通过模板 ID 调用，传入 Dialogue 结构 |
| **RunCompletionMessage** | `POST /{workspaceId}/ccai/app/{appId}/completion_message` | 原生 Prompt（Message 协议），支持 system/user/assistant 角色 |
| **AnalyzeConversation** | `POST /{workspaceId}/ccai/app/{appId}/analyze_conversation` | 通过 resultTypes 指定任务类型（summary/title/fields/service_inspection 等） |

离线异步任务：
- **CreateTask**：上传离线数据创建异步任务
- **GetTaskResult**：通过 taskId 轮询获取结果（状态：QUEUE/FINISH/ERROR）

图片分析：
- **AnalyzeImage**：指定 resultTypes（如 watermark）进行图片内容分析
- **GeneralAnalyzeImage**：通用图片分析，支持 customPrompt 或 templateIds

所有同步接口支持 HTTP 和 HTTP SSE（流式）两种协议，通过 `Stream=true` 开启。

### 3. SDK 安装

```xml
<!-- Java 同步 -->
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>contactcenterai20240603</artifactId>
  <version>3.6.4</version>
</dependency>
```

```bash
# Python
pip install alibabacloud_contactcenterai20240603
```

调用前需准备：AccessKey ID/Secret、Workspace ID、App ID。子账号需同时完成 RAM 控制台授权（AliyunSFMFullAccess）和百炼控制台权限配置，详见 [RAM子账号授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md)。

### 4. 典型集成流程

参考 [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md)：

1. 开通百炼服务 → 开通 CCAI-AIO → 创建应用
2. 获取 AccessKey、Workspace ID、App ID
3. 安装 SDK，构造请求（填入对话内容 + 质检维度），调用 API
4. 解析返回的结构化 JSON（每个维度含 `is_match` 和 `remarks` 字段）

## 限制与注意事项

- **文本长度**：Agent 创建方式上传文本不超过 15,000 字；CreateTask 离线任务对话内容限制 20,000 字，超出自动截断。
- **音频要求**：建议 8k 采样率；AnalyzeAudioSync 仅支持 ≤3 分钟音频且需双轨录音，超过请使用 CreateTask 离线任务。
- **热词限制**：仅支持纯汉字，不支持英文、数字及特殊字符；权重过高可能导致其他词语识别不准。
- **知识库限制**：图片分析场景不可使用知识库；Agent 创建方式需在专业构建模式下才能配置知识库和热词组。
- **离线任务数据保留**：服务端保存 90 天。
- **指令模板名称**：不超过 20 个字符。
- **签名机制**：自签名对接复杂度高（约 5 个工作日），建议优先使用官方 SDK 或联系技术支持（钉钉群 147535001692）。

> **注意**：[计费项变更通知](../../raw/_short/lingque-ccai-dialogue-analysis-aio-billing-item--5692e45ed39ca4f1.md) 指出 2025 年 8 月 14 日起离线语音识别从免费邀测转为商业化收费（0.33 元/小时），同时新增图片识别计费。调试窗口仍可免费测试。

## 来源文档

- [官方应用-伶鹊CCAI-对话分析AIO](../../raw/_short/official-application-lingque-ccai-dialogue-analy-a6297841ec8d6fa8.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-dialogue-analysis-aio)
- [CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md) · [官网](https://help.aliyun.com/zh/model-studio/chai-dialogue-analysis-aio-model-calls-price-reduction-notification)
- [通义晓蜜CCAI更新公告](../../raw/_short/tongyi-xiaomi-ccai-update-announcement-23f5ca768ec8555b.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-update-announcement)
- [2024年7月4日官方应用伶鹊CCAI-对话分析AIO上线通告](../../raw/_short/july-4-2024-official-application-of-lingque-ccai-29e46d429afe2934.md) · [官网](https://help.aliyun.com/zh/model-studio/july-4-2024-official-application-of-lingque-ccai-dialogue-analysis-aio-online-announcement)
- [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-1)
- [伶鹊CCAI-对话分析AIO计费项变更通知](../../raw/_short/lingque-ccai-dialogue-analysis-aio-billing-item--5692e45ed39ca4f1.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-dialogue-analysis-aio-billing-item-change-notice)
- [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-magpie-ccai-dialogue-analysis-aio)
- [使用指南](../../raw/_short/lingque-ccai-aio-user-guide-d428f7e859327f56.md) · [官网](https://help.aliyun.com/zh/model-studio/lingque-ccai-aio-user-guide)
- [如何开通伶鹊CCAI-对话分析AIO](../../raw/_short/product-activation-e9f218355eed4465.md) · [官网](https://help.aliyun.com/zh/model-studio/product-activation)
- [如何对应用进行编辑、删除等管理,如何进行API调用、如何查看调用量](../../raw/_short/application-management-fd11f02f2f4a7fde.md) · [官网](https://help.aliyun.com/zh/model-studio/application-management)
- [如何进行基于对话分析Agent方式创建应用](../../raw/_short/create-an-application-based-on-dialogue-analysis-509a77cb254ce631.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-dialogue-analysis-agent)
- [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-a-custom-method)
- [热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) · [官网](https://help.aliyun.com/zh/model-studio/hot-phrase-management)
- [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md) · [官网](https://help.aliyun.com/zh/model-studio/using-the-knowledge-base)
- [CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) · [官网](https://help.aliyun.com/zh/model-studio/technology-integration-scheme)
- [服务接入点](../../raw/_short/api-contactcenterai-2024-06-03-endpoint-f5c22f38d106cba8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-endpoint)
- [API概览](../../raw/_short/api-contactcenterai-2024-06-03-overview-69d7c8ed37b7963e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-overview)
- [API参考](../../raw/_short/api-reference-2-ed95dc1955e8e13b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-2)
- [API目录](../../raw/_short/api-contactcenterai-2024-06-03-dir-f5fdcb398b72451f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir)
- [RunCompletion](../../raw/_short/api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletion)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)


