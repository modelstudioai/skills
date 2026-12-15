# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

AI 妙笔（AiMiaoBi）创作文章 API 集合提供了从智能写作、内容润色到辅助生成的一站式文本处理能力。该模块支持多种写作场景（如政务、传媒、营销），并集成了联网检索、多轮对话及异步配图等高级功能，旨在帮助开发者快速构建高质量的自动化内容生产应用。

## 核心功能与接口概览

该目录下的 API 主要划分为以下几类能力：

### 1. 智能写作系列
这是最核心的功能模块，支持不同复杂度的写作需求：
*   **RunWritingV2**：推荐的智能写作接口，支持模板模式（Template）和高级提示词模式（PE）。它允许通过 `DistributeWriting` 参数开启分步骤写作（先生成大纲，再根据大纲写作），并支持引用特定文章作为上下文 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)。
*   **RunAiHelperWriting**：AI 助手写作接口，侧重于交互式引导，需指定具体的 `WritingScene`（场景）和 `WritingStyle`（文体），适合需要严格遵循特定公文或新闻格式的场景 [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md)。
*   **RunStepByStepWriting**：专门用于“大纲+摘编”的分步骤写作模式，适用于长篇内容的结构化生成。
*   **RunQuickWriting**：快速写作接口，直接输入指令即可生成，支持自定义搜索源（SystemSearch, CustomSemanticSearch, ThirdSearch）。

> **注意**：旧版接口 `RunWriting` 已被标记为过时，官方文档明确建议迁移至 `RunWritingV2`。新接入项目请勿使用 `RunWriting` [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md)。

### 2. 内容处理与优化
针对已有文本的二次加工能力：
*   **RunTextPolishing**：文本润色，支持传入原始内容和自定义润色要求。
*   **RunContinueContent**：内容续写，基于给定片段自动补全后续内容。
*   **RunExpandContent / RunAbbreviationContent**：分别用于内容的扩写和缩写。
*   **RunWriteToneGeneration**：文风改写，可将文本转换为抒情、豪放、含蓄等不同风格。
*   **RunTranslateGeneration**：中英及其他多语种翻译，支持英语、日语、韩语、法语等主流语言互译。

### 3. 辅助生成与信息提取
*   **RunTitleGeneration**：根据正文生成多个候选标题，支持去重逻辑。
*   **RunSummaryGenerate**：生成文章摘要，可自定义摘要长度和 Prompt。
*   **RunKeywordsExtractionGeneration**：从文本中抽取关键词。
*   **SearchNews**：互联网新闻检索，目前仅支持夸克检索源（QuarkCommonNews），可用于获取实时素材。

### 4. 多媒体与反馈
*   **GenerateImageTask / FetchImageTask**：异步生成智能配图任务及其结果查询。支持人像、3D卡通、水彩等多种风格。
*   **FeedbackDialogue**：用户反馈接口，支持点赞/点踩及具体标签反馈，用于模型效果优化。

## 关键参数说明

调用上述 API 时，以下参数最为关键：

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| **WorkspaceId** | string | 是 | 阿里云百炼业务空间唯一标识。部分旧接口或特定配置接口可能使用 `AgentKey`，请根据具体接口文档确认。 |
| **Prompt** | string | 视情况 | 核心指令。在 `RunWritingV2` 中，若 `PromptMode` 为空，推荐格式为：“写作主题+写作篇幅+写作要求+禁止事项”。 |
| **WritingScene** | string | 否/是 | 写作场景枚举值：`government`(政务), `media`(传媒), `market`(营销), `office`(办公), `custom`(自定义)。 |
| **WritingStyle** | string | 否/是 | 写作文体标识。可通过 `ListWritingStyles` 接口获取当前场景下支持的文体列表（如“新闻评论”、“通知”等）。 |
| **TaskId** | string | 否 | 任务 ID。默认系统自动生成。若传入相同的 TaskId，表示这些请求属于同一组多轮对话上下文。 |
| **Articles** | array | 否 | 引用文章列表。**注意**：传递此参数后，系统将不再进行联网检索，这会影响 `SearchSources` 相关参数的生效。 |

## 使用方式与限制

### 1. 协议与调试
*   **SSE 流式输出**：大多数写作类接口（如 `RunWritingV2`, `RunQuickWriting`）采用 Server-Sent Events (SSE) 协议返回数据。这意味着响应是分段到达的，客户端需处理流式数据拼接。
*   **OpenAPI Explorer**：由于 SSE 协议的特殊性，部分接口在 OpenAPI Explorer 中可能无法直接调试或显示完整结果，建议使用 SDK 或 Postman 等工具进行联调。

### 2. 权限控制
所有接口均需在 RAM 策略中授予对应的 Action 权限，例如 `aimiaobi:RunWritingV2`。访问级别通常为 `create` 或 `get`。

### 3. 注意事项
*   **联网检索冲突**：在 `RunWritingV2` 中，如果手动传入了 `Articles` 参数，内置的联网检索功能将被禁用。若需结合外部素材和实时新闻，需自行编排逻辑。
*   **SessionId 过期**：在 `RunWritingV2` 中，`SessionId` 参数已标记为过期且不推荐传递，应优先使用 `TaskId` 来维持多轮对话状态。
*   **图片任务异步性**：`GenerateImageTask` 是异步接口，提交后需通过 `FetchImageTask` 轮询获取结果，注意处理任务状态（PENDING, RUNNING, SUCCEEDED, FAILED）。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)


