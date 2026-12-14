# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

AI妙笔（AiMiaoBi）创作文章 API 提供了一套完整的智能写作能力，涵盖从大纲生成、正文撰写到润色、翻译及配图的全流程。开发者可通过该系列接口实现政务、传媒、营销等多场景的自动化内容生产，支持[流式输出](../concepts/streaming-output.md)与多轮对话上下文管理。

## 核心功能与接口概览

该模块主要包含以下几类接口，建议优先使用 V2 版本以获得更好的扩展性：

### 1. 智能写作
*   **RunWritingV2**：推荐的智能写作接口，支持分步骤写作（大纲+正文）、模板模式及高级 PE 模式。详见 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)。
*   **RunAiHelperWriting**：AI 助手写作，适用于需要结合特定文体和场景的快速生成。
*   **RunQuickWriting**：快速写作，直接输入指令即可生成，适合轻量级场景。
*   **RunStepByStepWriting**：旧版分步骤写作接口，功能已被 `RunWritingV2` 覆盖。

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 接口已标记为过时，官方文档明确建议迁移至 `RunWritingV2`。新接入项目请勿使用此接口。

### 2. 文本处理与优化
*   **RunTextPolishing**：对已有文本进行润色，提升表达质量。
*   **RunContinueContent**：基于给定开头或段落进行内容续写。
*   **RunExpandContent**：对简短内容进行扩写，增加细节和篇幅。
*   **RunAbbreviationContent**：对长文本进行缩写或精简。
*   **RunWriteToneGeneration**：文风改写，如将正式公文改为亲切口语等。
*   **RunTranslateGeneration**：中英互译及其他多语言翻译支持。

### 3. 辅助生成与信息提取
*   **RunTitleGeneration**：根据正文自动生成多个候选标题。
*   **RunSummaryGenerate**：生成文章摘要。
*   **RunKeywordsExtractionGeneration**：抽取文章关键词。
*   **SearchNews**：联网检索新闻素材，用于增强写作的事实依据。

### 4. 配置与反馈
*   **ListBuildConfigs**：获取系统预设的写作参数（如文体、篇幅选项）。
*   **FeedbackDialogue**：提交用户对生成结果的点赞/点踩反馈，用于模型优化。
*   **GenerateImageTask / FetchImageTask**：异步生成智能配图并查询结果。

## 关键参数说明

所有写作类接口均依赖以下核心参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。需确保 RAM 用户拥有对应权限。 |
| `Prompt` | string | 视情况 | 提示词。在 `RunWritingV2` 中，若 `PromptMode=Template`，则需配合 `WritingParams` 使用；若为空，则直接作为自然语言指令。 |
| `WritingScene` | string | 否 | 写作场景枚举值：`government`(政务), `media`(传媒), `market`(营销), `office`(办公), `custom`(自定义)。 |
| `WritingStyle` | string | 否 | 文体标识 KEY。可通过 `ListWritingStyles` 接口获取具体场景下的可用文体列表。 |
| `TaskId` | string | 否 | 任务 ID。用于关联多轮对话上下文。若不传，系统自动生成；传入相同 ID 表示属于同一组对话。 |
| `DistributeWriting` | boolean | 否 | 是否启用分步骤写作（先生成大纲，再生成正文）。仅在 `RunWritingV2` 等新版接口中推荐显式控制。 |

## 使用方式与最佳实践

### 1. 调用流程
大多数写作接口采用 **SSE (Server-Sent Events)** 流式返回机制。客户端需建立长连接，监听 `Header.Event` 字段：
*   `task-started`: 任务开始
*   `result-generated`: 中间结果片段
*   `task-finished`: 任务完成
*   `task-failed`: 任务失败

### 2. 分步骤写作示例 (`RunWritingV2`)
若需精细控制写作过程，可设置 `DistributeWriting=true` 并通过 `Step` 参数指定阶段：
1.  **第一步**：设置 `Step="OutlineGenerate"`，获取文章大纲。
2.  **第二步**：设置 `Step="Writing"`，复用相同的 `TaskId`，基于上一步的大纲生成正文。

### 3. 引用外部素材
在 `RunWritingV2` 或 `RunQuickWriting` 中，可通过 `Articles` 参数传入参考文章数组（包含 `Title`, `Content`, `Url`）。
> **注意**：一旦传递了 `Articles` 参数，系统将**不再执行**自动联网检索（即忽略 `UseSearch` 或 `SearchSources` 相关逻辑），完全依赖提供的素材。

### 4. 智能配图
配图功能为异步操作：
1.  调用 `GenerateImageTask` 提交段落内容和风格要求，获取 `TaskId`。
2.  轮询调用 `FetchImageTask`，传入 `TaskIdList` 和 `ArticleTaskId`，直到状态变为 `SUCCEEDED` 后获取图片 URL。

## 限制与注意事项

1.  **权限配置**：调用前需在 RAM 控制台授予 `aimiaobi:RunWritingV2` 等对应的 Action 权限。常见错误 `NoPermission` 通常由 `WorkspaceId` 错误或权限不足导致。
2.  **Token 消耗**：响应体中的 `Usage` 字段会返回 `InputTokens` 和 `OutputTokens`，请据此监控成本。
3.  **会话超时**：部分接口（如 `RunTextPolishing`）的任务 ID 共享会话有效期通常为 12 小时，超时后上下文丢失。
4.  **搜索源限制**：`SearchNews` 目前仅支持互联网搜索（如夸克检索），不支持私有知识库的直接检索（除非通过自建语义索引 `CustomSemanticSearch` 配置）。
5.  **iframe 嵌入**：全妙产品支持 iframe 嵌入方案，若需前端集成而非纯 API 调用，请参考 [客户对接_全妙公有云 iframe 定制方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)


