# agent development official application lingque ccai dialogue analysis aio

伶鹊 CCAI-对话分析 AIO（All-in-One API）是百炼应用广场中的官方应用，基于深度调优的对话大模型，面向客服/营销/服务场景提供摘要总结、信息抽取、服务质检、标签分类等能力，一次调用即可返回结构化结果。开发者可在控制台创建应用、调试指令模板，再通过 `ContactCenterAI/2024-06-03` OpenAPI 集成到自有系统；支持文本、语音（实时/离线）与图片三类分析对象。本文汇总模型规格、关键参数、调用方式与限制，详见 [产品概述](../../raw/_short/product-overview-1-6a11a1004586a778.md)。

## 支持的模型与功能

| 分析对象 | 模型规格 | 说明 |
| --- | --- | --- |
| 文本 / 语音转写文本 | 伶鹊-Turbo（`tyxmTurbo`）、伶鹊-Plus | 可在应用配置中手动切换 |
| 图片 | 伶鹊-VLMax（控制台亦称"通义晓蜜 VL"） | 分析对象为图片时系统默认使用，**不可手动选择** |
| 语音 | 实时语音识别、离线语音识别 | 转写后的文本再交由大模型分析 |

核心能力（多指令可在一次调用中并行执行）：

- **标准指令**：标题、摘要、关键词、Q&A、问题解决方案（Agent 方式下至少选一项）。
- **高级指令**：服务质检、关键信息（字段抽取）、标签分类（支持级联分类）。
- **其他任务类型**：代办事项、满意度、情绪检测、用户画像、自定义指令（`custom_prompt`）。
- **图片任务**：水印检测（`watermark`）、通用图片 OCR/总结/推理。
- **辅助能力**：知识库（RAG）、热词组（提升语音转写准确率）、调用量报表（按时/按日）。

> **注意**：产品早期名称为"通义晓蜜 CCAI"，2024 年 7 月上线后逐步更名为"伶鹊 CCAI"。API 名称、`modelCode`（`tyxmTurbo`）、SDK 包名仍沿用旧标识，文档中两种名称混用，指同一产品。

## 应用创建与配置

开通路径：应用广场 → 全部应用 → 伶鹊 CCAI-对话分析 AIO → 免费开通（子账号需先完成 RAM 授权，见下文）。创建应用有两种方式，参见 [如何进行基于对话分析Agent方式创建应用](../../raw/_short/create-an-application-based-on-dialogue-analysis-509a77cb254ce631.md) 与 [如何基于自定义方式创建应用](../../raw/_short/create-an-application-based-on-a-custom-method-956ff5816e13f4e9.md)。

### 基于对话分析 Agent 创建

- 勾选对话分析维度（标准指令 + 高级指令），平台自动拼装预置 [prompt](prompt.md)。
- 对话文本建议按 `客户：xxx` / `客服：xxx` 逐行填写，可直接插入内置行业示例。
- 分为**简单构建模式**与**专业构建模式**；热词组、知识库等高级配置仅在专业构建模式下可见。

### 自定义创建

- **模型配置**：伶鹊-Plus / 伶鹊-Turbo。
- **指令信息**：自行编写 Prompt，编辑器中输入 `/` 触发变量补全；官方预置模板共五类——总结摘要、信息抽取、服务质检、标签分类、多指令任务。
- **指令模板保存**：支持"新增指令模板"或"覆盖已有指令模板"；模板名称不超过 20 个字符。保存后在**指令模板管理 → 自定义模板**中可获取 `templateIds`（API 入参）。
- **指令优化**：对已编写指令做 AI 优化。

> **注意**：上线通告中提示词变量写法为 `$(dialogue)`、`$(fields)`，同一文档另一处又写作 `${dialogue}`。以控制台变量补全实际插入的写法为准，不要手写变量占位符。

### 知识库（RAG）

仅对**自定义创建应用**或**自定义指令专业模式**下的**纯文本、语音**场景生效；分析对象为图片时不可用。

- 调用方式：`必定调用`（每轮都检索）/ `智能调用`（模型判断是否检索）。
- 知识类型：文档、表格（含数据库类）、图片。
- 相似度阈值：0.01～1，默认 0.2；过高会导致全部召回被丢弃。
- 权重：0.5～2，默认 1；多路召回分数相同时优先返回高权重知识库的切片。
- 可选开关：知识库过滤（二次智能过滤召回结果）、对话摘要总结。

### 热词组

仅对离线/实时语音质检场景生效，每个应用**只能绑定一个热词组**。控制台侧限制：组名 ≤10 字，每组 ≤128 个热词，**仅支持纯汉字**（含英文/数字/特殊字符的词不生效），权重 1～5 的整数，默认 2。

> **注意**：控制台与 API 的热词限制不一致。[热词组配置管理与使用](../../raw/_short/hot-phrase-management-a3c4fddc233da120.md) 规定每组 ≤128 词、权重 1～5；而 [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) 允许最多 10 个词表、每表 500 词、单词 ≤10 字、权重 [-6,5]（负值表示抑制识别）。通过 API 创建的词表在控制台可能无法完整展示或编辑，建议统一从一侧管理。

## API 使用方式

### 接入点与鉴权

- 产品/版本：`ContactCenterAI/2024-06-03`，**ROA 签名风格**，UTF-8 编码，推荐使用官方 SDK。
- 地域：华东2（上海）`cn-shanghai`
  - 公网：`contactcenterai.cn-shanghai.aliyuncs.com`
  - VPC：`contactcenterai-vpc.cn-shanghai.aliyuncs.com`
- 鉴权：AccessKey ID / Secret（建议使用仅具备 API 权限的 RAM 用户，遵循最小权限原则）；STS 场景需传 `x-acs-security-token`。
- 自签名需实现 V3 签名（`ACS3-HMAC-SHA256`），公共头包含 `x-acs-action`、`x-acs-version`、`x-acs-date`（UTC，请求前 15 分钟内）、`x-acs-content-sha256`、`x-acs-signature-nonce`、`host`，详见 [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md)。

> **注意**：[CCAI如何进行集成；查看技术集成方案](../../raw/_short/technology-integration-scheme-2b207823f6f75637.md) 中推荐的 OpenAPI 版本 `2019-01-15` 属于智能对话分析（SCA）产品，与本应用的 `ContactCenterAI/2024-06-03` 不是同一套接口，新集成请以后者为准。

### 主要接口

| API | 请求语法 | 用途 |
| --- | --- | --- |
| RunCompletion | `POST /{workspaceId}/ccai/app/{appId}/completion` | 通过模板 ID 调用，入参 `Dialogue.Sentences` |
| RunCompletionMessage | `POST /{workspaceId}/ccai/app/{appId}/completion_message` | 原生 Prompt（Message 协议）调用 |
| AnalyzeConversation | `POST /{workspaceId}/ccai/app/{appId}/analyze_conversation` | 通过 `resultTypes` 任务类型调用 |
| CreateTask | `POST /{workspaceId}/ccai/app/{appId}/createTask` | 上传离线任务（含录音）异步分析 |
| GetTaskResult | `GET /ccai/app/getTaskResult` | 按 `taskId` 拉取离线结果 |
| AnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/analyzeImage` | 图片内容分析（如 `watermark`） |
| GeneralAnalyzeImage | `POST /{workspaceId}/ccai/app/{appId}/generalanalyzeImage` | 通用图片分析，支持 `customPrompt` / `templateIds` |
| AnalyzeAudioSync | `POST /{workspaceId}/ccai/app/{appId}/analyzeAudioSync` | 语音文件实时分析（**不推荐/白名单开放**） |
| CreateVocab / UpdateVocab / GetVocab / ListVocab / DeleteVocab | `POST /vocab/{action}` | 热词表 CRUD，入参含 `workspaceId`、`vocabularyId` |

### 关键参数

- `workspaceId`：百炼控制台 **业务空间管理** 页面的 Workspace ID（形如 `llm-xxxx`）。
- `appId`：应用广场 → 伶鹊 CCAI-对话分析 AIO → 我的应用 → 应用卡片上的应用 ID。
- `templateIds`：应用 → 自定义指令 → 专业构建模式 → 指令模板管理 → 自定义模板的模板 ID。**与 `customPrompt` 同时传入时优先使用模板 ID**。
- `ModelCode`：模型规格，如 `tyxmTurbo`。
- `Stream` / `stream`：`true` 开启 SSE 流式返回，默认 `false`（RunCompletion / RunCompletionMessage / AnalyzeConversation 支持 HTTP 与 HTTP SSE 两种协议）。
- `Messages[].Role`：`user`（客户）、`assistant`（客服）、`system`、`function`；CreateTask 的 `sentences[].role` 取值为 `user` / `agent`（客服）/ `system`。
- `resultTypes`：`summary`、`title`、`fields`、`keywords`、`service_inspection`、`question_solution`、`questions_and_answer`、`custom_prompt` 等。
- `fields[]`：字段抽取定义，含 `code`、`name`、`desc`、`enumValues`（枚举值 + 描述）。
- `categoryTags[]`：标签分类定义，含 `tagName`、`tagDesc`。
- 返回：`RequestId`、`FinishReason`（流式生成中为 `null`，结束为 `stop`）、`text`、`inputTokens` / `outputTokens` / `totalTokens`；离线任务返回 `taskStatus`（`QUEUE` / `FINISH` / `ERROR`）、`taskErrorMessage`、`asrResult`（含 `begin`/`end` 毫秒偏移、`role` 音轨、`speechRate`、`emotionValue` 1～10）。

> **注意**：`Role` 枚举在不同接口中不一致——Message 协议用 `assistant` 表示客服，离线任务 `sentences` 用 `agent`。跨接口复用对话数据时需做角色映射。

### SDK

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

异步 Java 在部分文档中给出的是 `com.aliyun:alibabacloud-contactcenterai20240603:3.0.12`。

> **注意**：各调用示例文档对异步 SDK 的 groupId/artifactId 写法不统一（`com.aliyun:contactcenterai20240603` 与 `com.aliyun:alibabacloud-contactcenterai20240603` 混用）。以 [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) 及 Maven 中央仓库实际坐标为准，版本号请以最新发布版覆盖示例中的 `3.6.4` / `3.0.12`。

控制台调试页也提供 Python（`dashscope.Application.call`）、Java、Curl 示例，可用于快速验证；生产集成建议统一走 `ContactCenterAI` OpenAPI。

### RAM 子账号授权

需**两处**授权，缺一不可：

1. RAM 控制台：为子账号添加系统策略 `AliyunSFMFullAccess`（资源范围选账号级别，注意区分同名自定义策略）。
2. 百炼控制台 **权限管理**：添加 RAM 用户/角色 → 权限管理 → 添加权限（如"管理员"）。

详见 [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md)。

## 计费

产品免费开通，按量后付费。

| 功能 | 规格 | 价格 |
| --- | --- | --- |
| 大模型分析 | 伶鹊-Plus | 0.01 元/次调用 |
| 大模型分析 | 伶鹊-Turbo | 0.001 元/次调用 |
| 图片识别 | 伶鹊-VLMax | 0.01 元/次调用 |
| 语音识别 | 离线语音识别 | 0.33 元/小时 |
| 语音识别 | 实时语音识别 | 1.0 元/小时 |

计量规则：

- **调用次数**：输入 + 输出 token 总数，以 2000 tokens 为 1 次调用向上取整（≤2000 记 1 次，2001～4000 记 2 次）。
- **图像 token 换算**：512×512 像素 ≈ 334 tokens；最小单位 28×28 像素 = 1 token，长宽非 28 整数倍向上取整；单图最少计 4 tokens。
- **语音**：按实际时长计费（15 分钟 = 0.25 小时）；转写出的文本会再触发一次大模型分析计费。
- 新开通的阿里云 UID 赠送 1000 次模型调用体验；免费额度按整次扣减，跨过额度的那一次调用整体计费（如已用 999 次，下次计 2 次调用则全部收费）。
- 调用量按小时上报，当天查询展示小时曲线，区间查询展示按天曲线。

> **注意**：计费文档正文称"实时语音限时免费体验"，但同页价格表已列出 1.0 元/小时；离线语音在 2025-08-14 前为免费邀测，之后商业化收费（调试窗口仍可免费测试）。以 [伶鹊CCAI-对话分析AIO产品计费](../../raw/_short/billing-description-magpie-ccai-dialogue-analysi-2cd68a31f38aafd0.md) 的最新价格表为准；[CCAI降价通知](../../raw/_short/chai-dialogue-analysis-aio-model-calls-price-red-b8765be12cdbdd87.md) 中的 0.033 元/次（Plus）、0.01 元/次（Turbo）为调价前的历史价格，已失效。

## 限制与注意事项

- **文本长度**：Agent 方式调试窗口上传文本不超过 15000 字；`CreateTask` 对话内容上限 2 万字，超出部分自动截断。
- **音频**：建议使用 8k 采样率，其他采样率会影响识别效果；`AnalyzeAudioSync` 仅支持双轨录音并需指定声轨角色，超过 3 分钟请改用离线任务。
- **离线任务数据**：服务端保存 90 天，需及时通过 `GetTaskResult` 拉取并落库。
- **知识库**：图片分析场景不支持知识库；知识库仅在自定义应用/专业模式的文本、语音场景生效。
- **热词组**：每个应用仅绑定一个；控制台侧仅支持纯汉字热词；权重过大可能导致其他词识别错误。
- **模型选择**：图片分析强制使用 VL 模型，无法通过 `ModelCode` 切换到 Turbo/Plus。
- **地域**：目前仅提供 `cn-shanghai` 接入点，跨地域调用需评估网络时延，VPC 内网请使用 VPC 接入地址。
- **接口状态**：`AnalyzeAudioSync` 位于"不推荐或白名单开放"目录，需申请白名单；`RunCompletion` 曾于 2024-06-14 变更错误码，升级 SDK 时注意兼容。
- **安全**：不要将 AccessKey 硬编码在代码中，建议使用环境变量或 STS；自签名对接复杂度高（约 5 个工作日），优先使用官方 SDK。
- **技术支持**：集成问题可加服务钉钉群咨询（API/签名相关：147535001692；集成方案相关：78410016550）。

## 最佳实践参考

- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md)：文本/录音的服务质量检测。
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md)：自动填充工单字段（地区、时间、办理事项等）。
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md)。

三者流程一致：开通百炼 → 开通并创建 CCAI-AIO 应用 → 获取 AccessKey、Workspace ID、App ID → 安装 SDK → 填充对话内容与指令/质检项/字段定义 → 调用并解析结构化结果。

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
- [RunCompletion](../../raw/_short/api-contactcenterai-2024-06-03-runcompletion-7dcc174ef04963f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletion)
- [API目录](../../raw/_short/api-contactcenterai-2024-06-03-dir-f5fdcb398b72451f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir)
- [RunCompletionMessage - 使用原生Prompt调用通义晓蜜CCAI-对话分析AIO应用](../../raw/_short/api-contactcenterai-2024-06-03-runcompletionmess-a34e85fda86f1974.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-runcompletionmessage)
- [AnalyzeConversation](../../raw/_short/api-contactcenterai-2024-06-03-analyzeconversati-7fdbf0156794c01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeconversation)
- [CreateTask - 通过上传离线任务数据进行通义晓蜜CCAI-对话分析](../../raw/_short/api-contactcenterai-2024-06-03-createtask-5a2c55983199b9f1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createtask)
- [GetTaskResult](../../raw/_short/api-contactcenterai-2024-06-03-gettaskresult-09b81184e8565859.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-gettaskresult)
- [AnalyzeImage - 图片内容分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeimage-1ff8066ef453905d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeimage)
- [热词管理](../../raw/_short/api-contactcenterai-2024-06-03-dir-hot-word-mana-aef468fb2c45a6fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-hot-word-management)
- [GeneralAnalyzeImage - 通用图片分析](../../raw/_short/api-contactcenterai-2024-06-03-generalanalyzeima-7e3e42846bcc2009.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-generalanalyzeimage)
- [CreateVocab - 创建热词](../../raw/_short/api-contactcenterai-2024-06-03-createvocab-3f8eb1cae390097d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-createvocab)
- [UpdateVocab - 修改热词](../../raw/_short/api-contactcenterai-2024-06-03-updatevocab-806fb15867f8d0ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-updatevocab)
- [ListVocab - 获取热词列表](../../raw/_short/api-contactcenterai-2024-06-03-listvocab-2f5534dc367efd74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-listvocab)
- [DeleteVocab - 删除热词](../../raw/_short/api-contactcenterai-2024-06-03-deletevocab-86094f64bc76c52d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-deletevocab)
- [不推荐或白名单开放](../../raw/_short/api-contactcenterai-2024-06-03-dir-not-recommend-14d8df9a8940f8a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-dir-not-recommended-or-whitelisted-open)
- [GetVocab - 获取热词](../../raw/_short/api-contactcenterai-2024-06-03-getvocab-80dfdcb496646b53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-getvocab)
- [AnalyzeAudioSync - 语音文件实时分析](../../raw/_short/api-contactcenterai-2024-06-03-analyzeaudiosync-5c87d6a571d53ab6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-analyzeaudiosync)
- [最佳实践](../../raw/_short/best-practices-034285e60dd14786.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices)
- [版本说明](../../raw/_short/api-contactcenterai-2024-06-03-changeset-cebd994927d77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-contactcenterai-2024-06-03-changeset)
- [客服服务质检最佳实践](../../raw/_short/customer-service-quality-inspection-best-practic-5832e83bc023737d.md) · [官网](https://help.aliyun.com/zh/model-studio/customer-service-quality-inspection-best-practices)
- [摘要生成（含摘要/标题/关键词）最佳实践](../../raw/_short/summary-best-practices-a9fcc6147afd1468.md) · [官网](https://help.aliyun.com/zh/model-studio/summary-best-practices)
- [字段信息抽取最佳实践](../../raw/_short/best-practices-for-automatic-work-order-generati-00c37a99889835fb.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-automatic-work-order-generation)
- [通过原生Prompt调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio-f686b0950c9fa7a4.md) · [官网](https://help.aliyun.com/zh/model-studio/use-native-prompt-to-call-tongyi-xiaomi-ccai-aio)
- [接口调用示例](../../raw/_short/call-tyxm-ccai-aio-api-6481bb4f0a95b4d0.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tyxm-ccai-aio-api)
- [通过模板ID调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/use-template-id-to-call-tongyi-xiaomi-ccai-aio-09d39bf2b4a1559b.md) · [官网](https://help.aliyun.com/zh/model-studio/use-template-id-to-call-tongyi-xiaomi-ccai-aio)
- [通过任务类型调用伶鹊CCAI-对话分析AIO应用](../../raw/_short/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-ap-5d36a2914bf2586c.md) · [官网](https://help.aliyun.com/zh/model-studio/call-tongyi-xiaomi-ccai-dialogue-analysis-aio-application-through-task-type)
- [通过上传离线任务数据进行伶鹊CCAI-对话分析](../../raw/_short/tongyi-xiaomi-ccai-dialogue-analysis-by-uploadin-d118854b9148d16e.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-xiaomi-ccai-dialogue-analysis-by-uploading-offline-task-data)
- [ROA风格请求体&签名机制](../../raw/_short/roa-style-request-body-signature-mechanism-78a312ef8ff761e0.md) · [官网](https://help.aliyun.com/zh/model-studio/roa-style-request-body-signature-mechanism)
- [通过伶鹊CCAI-对话分析AIO应用进行图片分析](../../raw/_short/picture-analysis-through-tongyi-xiaomi-ccai-dial-8b63a91eba57b63c.md) · [官网](https://help.aliyun.com/zh/model-studio/picture-analysis-through-tongyi-xiaomi-ccai-dialogue-analysis-aio-application)
- [伶鹊CCAI-对话分析RAM子账号使用方式和授权操作](../../raw/_short/use-and-authorize-ram-users-for-ccai-dialogue-an-e83b0ec9dc63d2ff.md) · [官网](https://help.aliyun.com/zh/model-studio/use-and-authorize-ram-users-for-ccai-dialogue-analysis)


