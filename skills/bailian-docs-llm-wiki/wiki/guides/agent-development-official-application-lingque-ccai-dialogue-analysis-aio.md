# agent development official application lingque ccai dialogue analysis aio

伶鹊CCAI-对话分析AIO（All-in-One）是百炼平台提供的官方应用，基于深度调优的对话大模型，为客服、营销等场景提供生成式摘要、质检、信息抽取、标签分类等一站式对话分析能力。开发者通过 API 一次调用即可完成多维度分析任务，获取结构化 JSON 结果，免去自行 SFT 和 Prompt 工程的成本。产品支持文本、语音、图片三种分析对象类型，按调用次数后付费。

---

## 支持的模型与核心功能

### 模型规格

| 模型 | 适用场景 | 单价 |
|------|---------|------|
| 伶鹊-Turbo | 文本/语音对话分析 | 0.001 元/次 |
| 伶鹊-Plus | 文本/语音对话分析（效果更优） | 0.01 元/次 |
| 伶鹊-VLMax | 图片文字识别、总结、推理 | 0.01 元/次 |

> **注意**：早期文档中 Turbo 定价为 0.01 元/次、Plus 为 0.033 元/次，已经过降价调整。当前价格以 [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) 为准。

### 功能清单

- **总结摘要**：对话摘要、标题生成、关键词提取
- **信息抽取**：按字段定义抽取关键信息（地区、日期、办理事项等）
- **服务质检**：情绪检测、敏感词检出、自定义质检规则
- **标签分类**：支持级联分类
- **多指令任务**：一次调用同时执行上述多种任务
- **图片分析**：水印检测、OCR、图片内容总结与推理
- **语音识别**：实时语音识别（限时免费）、离线语音识别（0.33 元/小时）

详细产品能力说明参见 [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md)。

---

## 计费规则

- **免费开通**，每个新 UID 赠送 1000 次大模型调用体验额度。
- **调用次数计量**：输入 + 输出 token 总数以 2000 tokens 为一个计量单位，向上取整。≤2000 tokens = 1 次，2001–4000 tokens = 2 次，以此类推。
- **图片 token 换算**：512×512 像素 ≈ 334 tokens；最小单位 28×28 像素 = 1 token；单张图最少计 4 tokens。
- **语音识别**：按实际使用时长计费（如 15 分钟 = 0.25 小时）。

> **注意**：2025年8月14日起，离线语音识别从免费邀测转为商业化收费（0.33 元/小时），同时新增图片识别计费项。调试窗口仍可免费测试。详见 [计费项变更通知](../../raw/_short/lingque-ccai-dialogue-analysis-aio-billing-item--5692e45ed39ca4f1.md)。

---

## 应用创建方式

平台提供两种创建方式：

### 1. 基于对话分析 Agent 创建

适合快速上手。选择预置维度即可生成结果：

- **标准指令**：标题、摘要、关键词、Q&A、问题解决方案（至少选一项）
- **高级指令**：服务质检、关键信息、标签分类

对话内容上限 **15000 字**，格式建议：
```
客户：xxx
客服：xxx
```

### 2. 基于自定义方式创建

适合有 Prompt 经验的开发者，支持简单构建和专业构建两种模式：

- **模型配置**：可选伶鹊-Plus / 伶鹊-Turbo；图片分析时自动使用 VLMax
- **指令模板**：官方预置五类（总结摘要、信息抽取、服务质检、标签分类、多指令任务），支持自定义保存
- **变量引用**：在指令编辑器中输入 `/` 触发变量补全，使用 `${dialogue}`、`${fields}` 等引用对话内容和字段
- **知识库**：开启后可添加文档/表格/图片类知识辅助分析（RAG），支持必定调用和智能调用两种模式
- **热词组**：提升语音转译准确性，仅对语音场景生效

详细操作参见 [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md)。

---

## API 接口概览

API 版本：`ContactCenterAI/2024-06-03`，采用 ROA 签名风格。

**服务接入点**：`contactcenterai.cn-shanghai.aliyuncs.com`（华东2上海）

### 主要接口

| 接口 | 路径 | 用途 |
|------|------|------|
| RunCompletion | `POST /{workspaceId}/ccai/app/{appId}/completion` | 通过模板 ID 调用，支持 HTTP/SSE |
| RunCompletionMessage | `POST /{workspaceId}/ccai/app/{appId}/completion_message` | 原生 Prompt（Message 协议）调用 |
| AnalyzeConversation | `POST /{workspaceId}/ccai/app/{appId}/analyze_conversation` | 通过任务类型调用（resultTypes 指定） |
| CreateTask | `POST /{workspaceId}/ccai/app/{appId}/createTask` | 创建离线异步任务 |
| GetTaskResult | `GET /ccai/app/getTaskResult` | 查询离线任务结果 |
| AnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/analyzeImage` | 图片水印检测等 |
| GeneralAnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/generalanalyzeImage` | 通用图片分析（支持自定义 Prompt） |

### 关键参数

- **workspaceId**（必填）：业务空间 ID，在百炼控制台「业务空间管理」获取
- **appId**（必填）：应用 ID，在「我的应用」卡片上获取
- **ModelCode**：模型规格，如 `tyxmTurbo`、`tyxmPlus`
- **Stream**：`true` 开启 SSE 流式响应，默认 `false`
- **resultTypes**（AnalyzeConversation）：`summary`、`title`、`keywords`、`fields`、`service_inspection`、`question_solution`、`questions_and_answer`、`custom_prompt` 等

### SDK 安装

**Java（同步）**：
```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>contactcenterai20240603</artifactId>
  <version>3.6.4</version>
</dependency>
```

**Python**：
```bash
pip install alibabacloud_contactcenterai20240603
```

认证使用 AccessKey（建议使用 RAM 子账号），需同时在 RAM 控制台授予 `AliyunSFMFullAccess` 策略并在百炼控制台完成权限配置。详见 [RAM子账号授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md)。

---

## 热词组管理

通过 API 或控制台管理热词，提升语音转译准确率：

| 接口 | 路径 |
|------|------|
| CreateVocab | `POST /vocab/createVocab` |
| UpdateVocab | `POST /vocab/updateVocab` |
| ListVocab | `POST /vocab/listVocab` |
| DeleteVocab | `POST /vocab/deleteVocab` |
| GetVocab | `POST /vocab/getVocab` |

**限制**：
- 每个 workspace 最多 10 个词表
- 每个词表最多 500 个词，每词最长 10 字
- 权重范围 [-6, 5]，常用值 2；负值降低识别概率
- 热词必须为纯汉字 UTF-8 编码，不支持英文、数字及特殊字符
- 每个应用仅支持绑定一个热词组

> **注意**：控制台热词组管理界面显示每组上限 128 个热词、权重 1–5，而 API 文档（CreateVocab）标注上限 500 个词、权重 [-6, 5]。两处存在差异，建议以 API 文档为准并实测验证。

---

## 限制与注意事项

1. **对话字数限制**：Agent 方式上传文本不超过 15000 字；离线任务（CreateTask）对话内容限制 2 万字，超出自动截断。
2. **离线任务数据保留**：服务端保存 90 天。
3. **音频建议**：使用 8k 采样率，其他采样率可能影响效果。
4. **实时语音分析**（AnalyzeAudioSync）：音频不超过 3 分钟，超过请使用离线任务；该接口为白名单开放，不推荐常规使用。
5. **知识库限制**：仅在自定义指令专业模式或自定义创建应用的纯文本/语音场景下生效；图片分析时不可使用知识库。
6. **地域**：当前仅支持华东2（上海）区域。
7. **技术支持**：集成问题可加钉钉群 78410016550 或 147535001692 咨询。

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
- [如何进行基于对话分析Agent方式创建应用](../../raw/_short/create-an-application-based-on-dialogue-analysis-509a77cb254ce631.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-dialogue-analysis-agent)
- [如何对应用进行编辑、删除等管理,如何进行API调用、如何查看调用量](../../raw/_short/application-management-fd11f02f2f4a7fde.md) · [官网](https://help.aliyun.com/zh/model-studio/application-management)
- [热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) · [官网](https://help.aliyun.com/zh/model-studio/hot-phrase-management)
- [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md) · [官网](https://help.aliyun.com/zh/model-studio/create-an-application-based-on-a-custom-method)
- [CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) · [官网](https://help.aliyun.com/zh/model-studio/technology-integration-scheme)
- [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md) · [官网](https://help.aliyun.com/zh/model-studio/using-the-knowledge-base)
- [API参考](../../raw/_short/api-reference-2-ed95dc1955e8e13b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-2)
- [API概览](../../raw/_short/api-contactcenterai-2024-06-03-overview-69d7c8ed37b7963e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-overview)
- [API目录](../../raw/_short/api-contactcenterai-2024-06-03-dir-f5fdcb398b72451f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir)
- [服务接入点](../../raw/_short/api-contactcenterai-2024-06-03-endpoint-f5c22f38d106cba8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-endpoint)
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [RunCompletion](../../raw/_short/api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletion)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)


