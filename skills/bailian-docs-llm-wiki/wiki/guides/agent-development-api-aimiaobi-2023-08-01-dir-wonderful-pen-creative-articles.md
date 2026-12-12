# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

本页汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本下「创作文章」目录的全部 OpenAPI 接口，覆盖整篇写作、片段级文本加工、素材检索、智能配图与效果反馈。所有接口均为阿里云 POP 风格 HTTP 接口，生成类接口以 SSE 流式返回，配图类接口为「提交任务 + 轮询结果」的异步模式。目录清单见 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md)。

## 接口总览

### 整篇写作

| 接口 | 请求路径 | 说明 |
| --- | --- | --- |
| RunWritingV2 | `POST /quanmiao/aimiaobi/runWritingV2` | 智能写作，推荐入口，支持模板/PE 模式与分步骤写作 |
| RunAiHelperWriting | `POST /quanmiao/aimiaobi/runAiHelperWriting` | AI 助手写作，按场景+文体表单帮写 |
| RunQuickWriting | `POST /quanmiao/aimiaobi/runQuickWriting` | 直接输入写作指令的快速写作 |
| RunStepByStepWriting | `POST /quanmiao/miaobi/runStepByStepWriting` | 大纲 + 摘编的分步骤写作 |
| RunWriting | `POST /quanmiao/aimiaobi/runWriting` | 直接写作，**已过时** |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 的接口说明明确标注「该接口已过时，请参考 RunWritingV2」，但目录页仍将其与新接口并列列出。新接入请一律使用 RunWritingV2。另外 RunStepByStepWriting 的路径前缀是 `/quanmiao/miaobi/`，与其余接口的 `/quanmiao/aimiaobi/` 不同，拼接 URL 时不要统一替换。

### 片段级文本加工

| 接口 | 请求路径（均在 `/quanmiao/aimiaobi/` 下） | 必填入参 |
| --- | --- | --- |
| RunTextPolishing（润色） | `runTextPolishing` | `WorkspaceId`、`Content` |
| RunContinueContent（续写） | `runContinueContent` | `WorkspaceId`、`Content` |
| RunExpandContent（扩写） | `runExpandContent` | `WorkspaceId`、`Content` |
| RunAbbreviationContent（缩写） | `runAbbreviationContent` | `WorkspaceId`、`Content` |
| RunSummaryGenerate（摘要） | `runSummaryGenerate` | `WorkspaceId`、`Content` |
| RunWriteToneGeneration（文风改写） | `runWriteToneGeneration` | `WorkspaceId`、`ReferenceData.Contents`、`Prompt`（文风） |
| RunTranslateGeneration（翻译） | `runTranslateGeneration` | `WorkspaceId`、`ReferenceData.Contents`、`Prompt`（目标语种） |
| RunTitleGeneration（标题生成） | `runTitleGeneration` | `WorkspaceId`、`ReferenceData.Contents` |
| RunKeywordsExtractionGeneration（关键词抽取） | `runKeywordsExtractionGeneration` | `WorkspaceId`、`ReferenceData.Contents` |

### 辅助能力

| 接口 | 用途 |
| --- | --- |
| SearchNews | 互联网新闻检索，为写作提供素材 |
| ListBuildConfigs | 获取内置写作选项（文体、篇幅、输出语言、篇数等） |
| GenerateImageTask / FetchImageTask | 按段落异步生成配图 / 拉取配图结果 |
| FeedbackDialogue | 对生成结果点赞点踩、提交修改后文本 |

## 关键参数

### 身份标识：WorkspaceId 与 AgentKey

- 生成类接口（Run* 系列）统一使用 `WorkspaceId`（百炼业务空间 ID，形如 `llm-xxxxx`）。
- 检索、配置、配图、反馈类接口（SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue）使用 `AgentKey`（形如 `xxxxx_p_efm`）。

> **注意**：两套标识不可混用，取值来源不同（业务空间 ID vs AgentKey 获取指南）。绝大多数接口在 `WorkspaceId` 赋值错误时返回 HTTP 403 `NoPermission`。

### 会话标识：TaskId / SessionId / OriginSessionId

- `TaskId`：任务（会话组）唯一标识，默认由系统生成；后续请求传入相同 `TaskId` 表示属于同一组对话，是多轮上下文的推荐载体。润色接口中同一 `TaskId` 共享会话，**任务超时时间 12 小时**。
- `SessionId`：单轮对话 ID。
- `OriginSessionId`：重新生成时原始对话的 ID（RunWriting / RunStepByStepWriting）。

> **注意**：[RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) 已把 `SessionId` 标注为「已过期，不推荐传递」，而 FeedbackDialogue 仍将 `SessionId` 列为必填。新链路请以 `TaskId` 组织多轮，反馈时从响应 Header 中取回 `SessionId` 使用。

### 写作控制参数（RunWritingV2 / RunAiHelperWriting）

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| `WritingScene` | `government` / `media` / `market` / `office` / `custom` | 写作场景。RunAiHelperWriting 中必填，RunWritingV2 中可选 |
| `WritingStyle` | 文体 KEY，如「通知」「新闻评论」 | 通过 `ListWritingStyles` 获取对应场景下的文体列表 |
| `PromptMode` | 空 / `Template` / `PE` | 决定 `Prompt` 与 `WritingParams` 的搭配方式 |
| `WritingParams` | `map<string,string>` | 表单参数键值对 |
| `DistributeWriting` | boolean | 是否分步骤写作 |
| `Step` | `OutlineGenerate` / `Writing` | 分步骤写作时默认先生成大纲再写作 |
| `Articles` | `array<object>{Title, Content, Url}` | 引用文章 |

`PromptMode` 的三种组合：

1. 为空：只传 `Prompt`，推荐格式「写作主题 + 写作篇幅 + 写作要求 + 禁止事项」。
2. `Template`：传 `WritingParams`，字段定义取自 `ListWritingStyles` 返回的 `.Data.TemplateDefine[].Fields`。
3. `PE`：传 `WritingParams`，固定两个字段——`topic`（必填，主题）、`prompt`（选填，其他写作要求）。

> **注意**：传入 `Articles` 后**联网检索不再执行**，`SearchSources` 相关参数随之失效。若既要引用文章又要联网素材，需自行先调 SearchNews 取素材再合并进 `Articles`。

RunStepByStepWriting 使用的是另一套参数体系：`WritingConfig.Domain`（`media` 默认 / `government`）、`Scene`（如「新闻写作」「通知」）、`Keywords`、`PromptTag`（`Theme`/`Position`/`NecessaryTips`/`ReverseWords`）、`Tags`（`Tag`+`Keyword`，如 `gcNumberSizeTag=10`），`Step` 多一个 `MiniDocSummary`（生成摘编）。内置 `Tag`/`Keyword` 选项可通过 [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) 查询（按 `Type=media/government/market/office` 过滤，`BuildIn=true` 的内置配置无 `Id` 字段）。

### 加工类接口的 Prompt 语义

- 翻译：`Prompt` 传目标语种英文名，源语言自动识别。支持 `English`、`Chinese`、`Japanese`、`Korean`、`Spanish`、`French`、`Portuguese`、`German`、`Italian`。
- 文风改写：`Prompt` 传文风词，如「抒情」「豪放」「含蓄」「激动」「亲切」「励志」，必填。
- 润色 / 扩写 / 缩写 / 摘要 / 关键词抽取：`Prompt` 为可选的自定义要求，例如摘要可传「请为上述内容生成一段摘要，字数在 100~200 字以内」。
- 标题生成：`TitleCount` 最多 10 个；`DeduplicatedTitles` 为待去重标题集合，**所有标题合计不超过 5K 字**。

## 使用方式

### 1. 流式生成接口的调用与解析

生成类接口返回 SSE 流，单帧结构统一为 `Header` + `Payload`（+ `RequestId`，部分接口含 `End`）：

```json
{
  "Header": {
    "Event": "result-generated",
    "SessionId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "TraceId": "0abb781d17146157564845243e20b5",
    "ErrorCode": "",
    "ErrorMessage": ""
  },
  "Payload": {
    "Output": { "Text": "生成文本" },
    "Usage": { "InputTokens": 256, "OutputTokens": 1024, "TotalTokens": 1280 }
  },
  "RequestId": "DA021073-17CE-5CCF-9FEB-93226C766887"
}
```

- `Event` 常见取值：`task-started`（开始）、`result-generated`（生成中）、`task-finished`（结束）、`task-failed`（失败）。
- `End=true` 表示输出完成（续写/扩写/缩写/摘要/快速写作等接口返回该字段）。
- `Payload.Output.Text` 为文本增量/结果；`Usage` 用于计费与用量统计。
- RunAiHelperWriting 的 `Payload.Output.WritingParams` 会回传本轮表单参数，可作为下一轮 `WritingParams` 的输入。

请求示例（AI 助手写作）：

```json
{
  "WorkspaceId": "llm-xxx",
  "WritingScene": "office",
  "WritingStyle": "speech",
  "Prompt": "关于“人工智能伦理与社会影响”主题的演讲稿"
}
```

> **注意**：[RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) 的接入说明指出：OpenAPI 门户对 SSE 推理协议不兼容，无法直接调试，需通过 SDK（Java 异步 SDK）调用。其余生成类接口文档虽写有「可在 OpenAPI Explorer 直接运行」，实际流式调试同样受限，建议统一走 SDK。此外该接口 `Prompt` 在参数表中标为「必填」，描述却是「prompt 和 writingParams 二选一」，以实际业务语义为准并做容错。

### 2. 素材检索

SearchNews 目前仅支持互联网搜索，`SearchSources` 仅支持 `QuarkCommonNews`（夸克检索）。分页参数 `Page`（默认 1）、`PageSize`（默认 10），`IncludeContent` 控制是否返回正文，`FilterNotNull` 过滤空内容。返回 `Data[]` 中 `Title`、`Content`、`Url`、`PubTime`、`DocUuid`、`SearchSource` 必返回，`Author`、`Source`、`Summary`、`Tag` 可能缺失。

> **注意**：SearchNews 的 `ImageUrls` 与 `UpdateTime` 已标注「已经不会返回，不建议使用」，但返回示例中仍保留这两个字段，请勿依赖。

RunQuickWriting 的 `SearchSources` 是对象数组，支持 `Code`（`SystemSearch` 系统内置 / `CustomSemanticSearch` 自建语义索引 / `ThirdSearch` 三方 API）与 `DatasetName`（如 `QuarkCommonNews`），与 SearchNews 的字符串数组形式不同。

### 3. 智能配图（异步两步）

1. 调用 [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) 提交 `ParagraphList`（每段含 `Id`、`Content`）、`Style`、`Size`、`ArticleTaskId`（无文章任务时可填 UUID），返回每个段落对应的 `TaskId`。
   - `Style` 枚举：`<auto>`、`<portrait>`、`<3d cartoon>`、`watercolor`、`<photography>`、`<flat illustration>`、`<sketch>`、`<oil painting>`、`<chinese painting>`、`<anime>`。
   - `Size` 枚举：`1024*1024`、`720*1280`、`1280*720`。
2. 用 `TaskIdList` + `ArticleTaskId` 轮询 FetchImageTask，从 `Data.TaskInfoList[].ImageList[].Url` 取图片地址；未生成时该元素返回 `Code`（如 `NoData`）与 `Message`。

> **注意**：配图任务状态枚举在文档内部不一致——GenerateImageTask 入参说明为 `PENDING/RUNNING/SUSPENDED/SUCCEEDED/FAILED/UNKNOWN`，而两个接口的返回值说明与示例均为 `SUCCESSED/FAILED/CANCELED/PENDIN/SUSPENDE/RUNNIN`。实现轮询时建议对两套拼写同时兼容，或以实际返回为准。

### 4. 效果反馈

FeedbackDialogue 以 `AgentKey` + `SessionId`（必填）定位单轮结果，`Rating` 取 `thumbsUp` / `thumbsDown`，可附带 `RatingTags`（单个标签长度 < 20 字）、`ModifiedResponse`（人工修改后的结果）、`CustomerResponse`、`GoodText`。

## 限制和注意事项

- **权限**：所有接口的 RAM Action 形如 `aimiaobi:<接口名>`，资源类型为「全部资源」，不支持资源级授权，无条件关键字与关联操作。多数接口访问级别标为 `create`，部分（RunContinueContent、RunExpandContent、RunAbbreviationContent、RunSummaryGenerate、ListBuildConfigs、FetchImageTask）标为 `get`，但请求方法一律为 `POST`（SearchNews、ListBuildConfigs 等文档未给出请求语法行）。
- **常见错误码**：HTTP 403 `NoPermission` —「You are not authorized to perform this action.」，通常是 `WorkspaceId`/`AgentKey` 赋值错误或未授权；流式响应中还可能见到 `AccessForbid`、`InvalidParameter`、`Pop sign mismatch, please check.`（签名不匹配）。完整列表见 AiMiaoBi 2023-08-01 错误中心。
- **上下文有效期**：同一 `TaskId` 的会话超时时间为 12 小时（润色接口明示），跨天续写请重新发起任务。
- **数量/长度上限**：标题生成最多 10 个，去重标题集合合计 ≤ 5K 字；反馈标签单条 < 20 字。
- **互斥关系**：`Articles` 与联网检索互斥；`PromptMode` 决定 `Prompt`/`WritingParams` 的必填组合。
- **iframe 嵌入**：RunWritingV2、RunAiHelperWriting、RunWriting、RunStepByStepWriting 均支持全妙公有云 iframe 定制方案，需要页面级集成时优先参考该方案而非自行拼装 API。
- **变更跟踪**：RunTextPolishing 在 2025-12-25、2025-12-29 两次发生「入参 + 错误码」变更，SearchNews、ListBuildConfigs、RunQuickWriting 也有变更历史记录，升级 SDK 前请核对对应接口的变更详情。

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
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)


