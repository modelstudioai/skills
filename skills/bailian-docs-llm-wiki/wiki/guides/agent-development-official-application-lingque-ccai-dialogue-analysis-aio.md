# agent development official application lingque ccai dialogue analysis aio

伶鹊 CCAI-对话分析 AIO（Contact Center AI - Dialogue Analysis All-In-One）是阿里云百炼应用广场中的官方应用，基于深度调优的对话大模型，通过一次 API 调用即可完成摘要总结、信息抽取、服务质检、标签分类等多指令任务，并返回结构化结果。它面向呼叫中心、客服工单、营销服务等场景，支持文本、语音（实时/离线）与图片三类分析对象，按调用次数或音频时长后付费。本文汇总模型规格、API 接口、关键参数、集成方式与限制项，供开发者集成时参考。

## 一、能力与模型规格

核心能力见 [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md)：

- **多指令精准执行**：总结摘要、标题生成、关键词、Q&A 抽取、问题与解决方案、字段信息抽取、服务质检、情绪/满意度检测、用户画像、标签分类（支持级联分类）、待办事项。
- **一次调用多任务**：同一通话记录的所有质检/分析动作可在一次请求中完成，输出结构化 JSON。
- **指令模板**：官方预置 5 类模板（总结摘要、信息抽取、服务质检、标签分类、多指令任务），支持自定义与覆盖保存。

| 分析对象 | 模型规格 | 说明 |
| --- | --- | --- |
| 文本 / 语音转写文本 | 伶鹊-Plus、伶鹊-Turbo（API 中 `ModelCode`，如 `tyxmTurbo`） | 可手动切换 |
| 图片 | 伶鹊-VLMax（控制台显示为通义晓蜜 VL 模型） | 分析对象为图片时系统默认使用，**不可手动选择** |
| 语音 | 实时语音识别、离线语音识别 | 转写后的文本再送入大模型分析 |

> **注意**：文档中模型命名不统一，早期文档使用「通义晓蜜 CCAI」「伶鹊对话大模型-Turbo/Plus」，新版统一为「伶鹊 CCAI」「伶鹊-Turbo/Plus/VLMax」；API 参数值仍沿用 `tyxm` 前缀（如 `tyxmTurbo`）。集成时以 API 参数枚举为准。

## 二、应用创建与配置

### 开通与创建

1. 应用广场 → 全部应用 → 选择 **伶鹊CCAI-对话分析AIO** → **免费开通** → 选择付费类型 → 立即开通（详见 [如何开通伶鹊CCAI-对话分析AIO](../../raw/_short/product-activation-e9f218355eed4465.md)）。
2. **我的应用** → **创建应用**，选择创建方式：
   - **基于对话分析 Agent 创建**：勾选预置维度即可，适合快速验证。标准指令（标题、摘要、关键词、Q&A、问题解决方案）至少选一项；高级指令（服务质检、关键信息、标签分类）带业务属性，建议在「专业构建模式」中改写 prompt。
   - **自定义创建**：自行编写 Prompt，支持简单/专业构建模式、变量配置（编辑器输入 `/` 触发变量补全）、指令 AI 优化、模板保存（新增或覆盖）。

### 知识库（RAG）

仅对**自定义指令专业模式**或**自定义创建应用**的**纯文本/语音**场景生效；分析对象为图片时不可用。关键配置见 [知识库的使用](../../raw/_short/using-the-knowledge-base-45443dab8b55a045.md)：

| 配置项 | 取值 | 默认 |
| --- | --- | --- |
| 调用方式 | 必定调用 / 智能调用 | — |
| 相似度阈值 | 0.01 ~ 1（过高会丢弃全部相关文本） | 0.2 |
| 知识库权重 | 0.5 ~ 2（同分时优先返回高权重库切片） | 1 |
| 其他 | 知识库过滤（二次 LLM 过滤）、对话摘要总结 | 关闭 |

### 热词组

仅对**离线/实时语音**场景生效，用于提升 ASR 准确率。控制台限制：热词组名 ≤10 字、每组 ≤128 个热词、**仅支持纯汉字**（含英文/数字/特殊字符不生效）、权重 1~5 整数（默认 2）、**每个应用只能绑定一个热词组**。Agent 创建的应用需在「专业构建模式」下才能配置。

> **注意**：控制台与 OpenAPI 的热词限制不一致。[热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) 规定每组 ≤128 词、权重 1~5；而 [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) 规定默认最多 10 个词表、每表 ≤500 词、单词 ≤10 字、权重范围 `[-6, 5]`（负值抑制识别，-6 表示尽量不识别）。以 API 方式接入时按 API 文档取值，并注意两者字符集要求不同。

## 三、API 参考

产品代号 `ContactCenterAI/2024-06-03`，采用 **ROA 签名风格**（V3 签名，`ACS3-HMAC-SHA256`）。

**服务接入点**（仅华东2·上海）：

- 公网：`contactcenterai.cn-shanghai.aliyuncs.com`
- VPC：`contactcenterai-vpc.cn-shanghai.aliyuncs.com`
- RegionId：`cn-shanghai`

### 主要接口

| API | 请求语法 | 用途 |
| --- | --- | --- |
| RunCompletion | `POST /{workspaceId}/ccai/app/{appId}/completion` | 通过模板 ID 调用应用 |
| RunCompletionMessage | `POST /{workspaceId}/ccai/app/{appId}/completion_message` | 原生 Prompt（Message 协议）调用 |
| AnalyzeConversation | `POST /{workspaceId}/ccai/app/{appId}/analyze_conversation` | 按任务类型（`resultTypes`）调用 |
| CreateTask | `POST /{workspaceId}/ccai/app/{appId}/createTask` | 上传离线任务数据，异步分析 |
| GetTaskResult | `GET /ccai/app/getTaskResult` | 按 `taskId` 拉取离线结果 |
| AnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/analyzeImage` | 图片内容分析（如 `watermark` 水印检测） |
| GeneralAnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/generalanalyzeImage` | 通用图片分析，支持 `customPrompt` / `templateIds` |
| AnalyzeAudioSync | `POST /{workspaceId}/ccai/app/{appId}/analyzeAudioSync` | 语音文件实时分析（**不推荐/白名单开放**） |
| CreateVocab / UpdateVocab / ListVocab / DeleteVocab / GetVocab | `POST /vocab/{action}` | 热词表 CRUD |

### 关键参数

- **路径参数**：`workspaceId`（业务空间管理页获取）、`appId`（我的应用卡片上的应用 ID）。
- **`templateIds`**：应用管理 → 自定义指令 → 专业构建模式 → 指令模板管理 → 自定义模板列表中的模板 ID。与 `customPrompt` 同时存在时**优先使用模板 ID**。
- **`ModelCode`**：模型规格，如 `tyxmTurbo`。
- **`Stream` / `stream`**：`true` 开启 SSE 流式返回，默认 `false`。流式生成中 `FinishReason` 为 `null`，结束为 `stop`。
- **`Messages[].Role`**：`user`（客户）、`assistant`（客服）、`system`、`function`；离线任务 `dialogue.sentences[].role` 使用 `user` / `agent`（客服）/ `system`。
- **`resultTypes`**：`summary`、`title`、`fields`、`keywords`、`service_inspection`、`question_solution`、`questions_and_answer`、`custom_prompt` 等。
- **`fields`**：字段抽取定义，含 `code`、`name`、`desc`、`enumValues`（枚举值 + 描述），用于约束抽取结果。
- **`categoryTags`**：标签分类列表，含 `tagName`、`tagDesc`。
- **返回**：`RequestId`、`Text`（结构化 JSON 字符串，如质检维度含 `is_match` / `remarks`）、`FinishReason`、`InputTokens` / `OutputTokens` / `TotalTokens`。
- **GetTaskResult**：`taskStatus` 为 `QUEUE` / `FINISH` / `ERROR`；`requiredFieldList` 可传 `asr_result` 返回 ASR 明细（`begin`/`end` 毫秒、`role` 音轨、`speechRate` 字/分钟、`emotionValue` 1~10）。

> **注意**：`AnalyzeImage` 文档将 `stream` 标为必填，`GeneralAnalyzeImage` 的 `stream` 标为非必填但描述写「必填」；建议两个接口均显式传值。另外 [CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) 中推荐的 OpenAPI 版本 `2019-01-15` 属于旧智能对话分析（SCA）产品，本产品应使用 `2024-06-03`。

### SDK 与鉴权

```xml
<!-- 同步 Java -->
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

异步 Java 使用 `com.aliyun:alibabacloud-contactcenterai20240603`（图片分析示例中为 `3.0.12`）。

- 使用 **AccessKey ID / Secret** 鉴权（非百炼 API-KEY）；建议使用仅具备 API 权限的 RAM 用户并按最小权限原则配置策略。
- 子账号需**双重授权**：RAM 控制台授予系统策略 `AliyunSFMFullAccess`（资源范围选账号级别，注意区分同名自定义策略）+ 百炼控制台「权限管理」添加 RAM 用户并授予管理员权限。详见 [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md)。
- 自签名对接成本高（约 5 个工作日），优先使用官方 SDK 或 OpenAPI Explorer 生成示例；签名细节见 [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md)。

## 四、计费

| 功能 | 规格 | 价格 |
| --- | --- | --- |
| 大模型分析 | 伶鹊-Plus | 0.01 元/次调用 |
| 大模型分析 | 伶鹊-Turbo | 0.001 元/次调用 |
| 图片识别 | 伶鹊-VLMax | 0.01 元/次调用（含调试窗口） |
| 离线语音识别 | — | 0.33 元/小时（调试窗口免费） |
| 实时语音识别 | — | 1.0 元/小时 |

计量规则（见 [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md)）：

- **1 次调用 = 2000 tokens**（输入 + 输出合计），向上取整：≤2000 记 1 次，2001~4000 记 2 次，以此类推。
- 图像换算：512×512 ≈ 334 tokens；最小单位 28×28 像素 = 1 token，长宽非 28 倍数向上取整；单图最少 4 tokens。
- 语音按实际时长计费（15 分钟 = 0.25 小时），转写文本会再触发一次大模型分析计费。
- 每个新开通的阿里云 UID 提供 **1000 次免费模型调用**；免费额度按计量单位扣减（如已用 999 次，下一次消耗 2 个计量单位时这 2 次均计费）。

> **注意**：计费文档正文称「实时语音限时免费体验」，但同页价格表列出实时语音识别 1.0 元/小时，实际以控制台账单为准。历史价格已下调（Turbo 0.01→0.001 元/次，Plus 0.033→0.01 元/次）；离线语音自 2025-08-14 起由免费邀测转为商业化收费，同期上线图片识别计费，旧文档中的价格与免费说明已过时。

## 五、限制与注意事项

- **文本长度**：Agent 调试窗上传文本 ≤15000 字；`CreateTask` 离线任务对话内容上限 2 万字，超出自动截断。
- **音频**：建议 8k 采样率，其他采样率影响效果；`AnalyzeAudioSync` 仅支持双轨录音并需指定音轨角色，**超过 3 分钟请改用离线任务**。
- **离线任务数据**：服务端保存 90 天，需及时通过 `GetTaskResult` 拉取。
- **知识库**：图片分析场景不支持知识库；仅专业模式/自定义创建应用生效。
- **热词**：控制台仅支持纯汉字；每个应用仅绑定一个热词组；权重过大可能导致其他词识别不准。
- **地域**：目前仅提供 `cn-shanghai` 接入点。
- **Prompt 变量**：早期文档写作 `$(dialogue)` / `$(fields)`，新版控制台使用 `${dialogue}` 形式并通过 `/` 补全插入，请以控制台实际变量列表为准。
- **安全**：AccessKey 不要硬编码，建议通过环境变量注入；主账号 AK 泄露风险覆盖全部资源。

## 六、典型集成路径

1. 开通百炼 → 开通伶鹊 CCAI-AIO → 创建应用并调试指令模板。
2. 获取 `workspaceId`、`appId`、`templateIds` 与 AccessKey。
3. 选择调用方式：
   - 固定业务规则 → **RunCompletion**（模板 ID）或 **AnalyzeConversation**（任务类型 + fields/categoryTags）。
   - 灵活 Prompt → **RunCompletionMessage**（Message 协议，支持 SSE）。
   - 批量录音/工单 → **CreateTask** + 轮询 **GetTaskResult**。
   - 图片工单/截图 → **GeneralAnalyzeImage** 或 **AnalyzeImage**。
4. 解析返回的结构化 `Text`，落库或回写业务系统。

场景化示例可参考 [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md)、字段信息抽取与摘要生成最佳实践，以及 [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) 目录下的分接口 SDK 代码。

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
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)


